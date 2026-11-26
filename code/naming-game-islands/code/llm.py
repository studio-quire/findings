"""Local inference for society runs: a llama-server child process and a small client.

The server is always started from inside the share job that uses it (never by hand), so the runner can
suspend or kill it with the rest of the job's tree.
"""
import atexit, json, os, subprocess, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "runs", "llama", "bin", "llama-server.exe")
MODELS = os.path.join(ROOT, "runs", "models")
sys.path.insert(0, os.path.join(ROOT, "tools", "share"))
import gate  # noqa: E402


def slots(exp):
    """The exp's server slots, unless SOCIETY_SLOTS says otherwise (set per job at submit, so the exp keeps saying how
    its earlier islands ran). Fewer slots fit the in-world VRAM budget (3.9 GB at most): the 4B takes ~2.85 GB plus
    ~86 MB a slot (the runner's peaks: 16 slots 4,229 MB, 32 slots 5,611), so 8 slots ~3.5 GB. Results don't depend on it."""
    n = int(os.environ.get("SOCIETY_SLOTS") or exp.get("slots", 32))
    if n != exp.get("slots", 32):
        print(f"slots: {n} (SOCIETY_SLOTS; the exp says {exp.get('slots', 32)})", flush=True)
    return n


class Server:
    def __init__(self, model, ctx_per_slot=4096, slots=8, port=8931, extra=(), log=None):
        path = model if os.path.isabs(model) else os.path.join(MODELS, model)
        self.url = f"http://127.0.0.1:{port}"
        args = [BIN, "-m", path, "-c", str(ctx_per_slot * slots), "-np", str(slots), "-ngl", "999",
                "--port", str(port), "--host", "127.0.0.1", "-fa", "on", "--no-webui",
                "-t", "2", "-tb", "2", "--poll", "0",   # GPU does the work; spinning threads starve in the share pool
                # No host prompt cache or context checkpoints: Qwen3.5's hybrid state makes each entry ~158 MB, and with
                # short distinct prompts the server spent its single main thread saving/evicting them (2 per call), the
                # GPU at ~25 %: 5.8 calls/s on the 4B (2026-10-26). Pass extra=("--cache-ram", "8192") etc. to undo.
                "--cache-ram", "0", "-ctxcp", "0",
                # warnings and errors only: at the default (3, info) every call logs its timings, ~0.55 GB per grid,
                # and nothing reads them (2026-11-15). extra=("-lv", "3") brings them back.
                "-lv", "2", *extra]
        self.log = open(log or os.devnull, "a")
        self.proc = subprocess.Popen(args, stdout=self.log, stderr=subprocess.STDOUT)
        atexit.register(self.stop)
        t0, r0 = time.time(), gate.run_time()
        while True:
            if self.proc.poll() is not None:
                raise RuntimeError(f"llama-server exited {self.proc.returncode} (see {log})")
            try:
                with urllib.request.urlopen(self.url + "/health", timeout=2) as r:
                    if json.load(r).get("status") == "ok":
                        break
            except (urllib.error.URLError, ConnectionError, TimeoutError, json.JSONDecodeError):
                pass
            # run time, not wall time: the runner pausing the job mid-load isn't a server that won't start
            # (e1-q2b-p1 failed on that, 2026-11-13: 35 s of running inside 924 s of wall time)
            if gate.run_time() - r0 > 600:
                raise RuntimeError("llama-server not healthy after 600 s of running")
            time.sleep(1)
        # The health check can be answered by another job's server on the same port; make sure it's ours.
        try:
            with urllib.request.urlopen(self.url + "/v1/models", timeout=10) as r:
                ids = [m.get("id", "") for m in json.load(r).get("data", [])]
        except Exception:
            ids = None
        if ids is not None and not any(os.path.basename(path) in i for i in ids):
            self.stop()
            raise RuntimeError(f"port {port} is serving {ids}, not {os.path.basename(path)}: another server holds it")
        self.load_s = time.time() - t0

    def stop(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


def chat(url, messages, max_tokens=256, temperature=0.8, seed=None, think=False, timeout=600, **kw):
    """One chat completion. Returns (text, usage dict)."""
    body = {"messages": messages, "max_tokens": max_tokens, "temperature": temperature,
            "chat_template_kwargs": {"enable_thinking": think}, **kw}
    if seed is not None:
        body["seed"] = seed
    req = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    return d["choices"][0]["message"].get("content") or "", d.get("usage", {})
