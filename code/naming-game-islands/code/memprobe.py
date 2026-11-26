"""Memory probes: what does the model say next, given a hand-built memory? The general form of tieprobe.py.

A probe set (JSON {"name", "probes": [{"grid", "obj", "label", "mem": [[mine, theirs], ...]}]}) lists memories per
grid and object; each is asked `per` times at the grid's own model, wording and temperature, with the system prompt
for n = 32. An empty mem is the no-memory prompt (what a first round coins). Output runs/society/memprobe/<set>/<grid>.jsonl,
a line per probe with the answers, resumable by (obj, label). One server per model, grids sharing a model in turn; on
the CPU when the share runner hides CUDA, with the prompt cache on (a probe is `per` identical prompts).

  python society/memprobe.py run SET.json [--per 100]
  python society/memprobe.py calib OUT.json GRID [GRID ...] [--k 5] [--pilot 10]   # build the calibration set
"""
import argparse, collections, concurrent.futures as cf, itertools, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects
import gate

OUT = os.path.join(naming.OUT, "memprobe")
PORT = 8935


def exp_of(grid):
    return json.load(open(os.path.join(HERE, "exp", grid + ".json"), encoding="utf-8"))


def results(setname, grid):
    p = os.path.join(OUT, setname, grid + ".jsonl")
    out = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            try:
                d = json.loads(l)
                out[(d["obj"], d["label"])] = d
            except (json.JSONDecodeError, KeyError):
                pass
    return out


def run(path, per):
    spec = json.load(open(path, encoding="utf-8"))
    setname = spec["name"]
    os.makedirs(os.path.join(OUT, setname), exist_ok=True)
    by_grid = collections.defaultdict(list)
    for p in spec["probes"]:
        by_grid[p["grid"]].append(p)
    by_model = collections.defaultdict(list)
    for g in by_grid:
        by_model[exp_of(g)["model"]].append(g)
    on_cpu = os.environ.get("CUDA_VISIBLE_DEVICES") == "-1"
    for model, grids in by_model.items():
        todo = [p for g in grids for p in by_grid[g] if (p["obj"], p["label"]) not in results(setname, g)]
        print(f"{model}: grids {grids}, {len(todo)} probes to go, {per} samples each", flush=True)
        if not todo:
            continue
        exp0 = exp_of(grids[0])
        if on_cpu:
            slots = 4
            extra = ["-ngl", "0", "-t", "6", "-tb", "6", "--device", "none", "--cache-ram", "4096", "-ctxcp", "8",
                     *exp0.get("server_extra", ())]
        else:
            slots = llm.slots(exp0)
            extra = list(exp0.get("server_extra", ()))
        srv = llm.Server(model, ctx_per_slot=exp0.get("ctx", 1024), slots=slots, port=PORT, extra=tuple(extra),
                         log=os.path.join(OUT, setname, "server.log"))
        print(f"  server up in {srv.load_s:.0f} s ({'cpu' if on_cpu else 'gpu'}, {slots} slots)", flush=True)
        pace = gate.Pacer()
        pool = cf.ThreadPoolExecutor(slots)
        for p in todo:
            g = p["grid"]
            exp = exp_of(g)
            objs = objects.objects(exp["objects_seed"], exp["k"])
            mem = [tuple(x) for x in p["mem"]]
            msgs = [{"role": "system", "content": naming.SYSTEM[exp["prompt"]].format(n=32)},
                    {"role": "user", "content": naming.USER[exp["prompt"]].format(
                        obj=objs[p["obj"]], hist=naming.hist_text(exp["prompt"], mem))}]
            rng = random.Random(f"memprobe/{setname}/{g}/{p['obj']}/{p['label']}")

            def one(seed):
                for attempt in range(5):
                    try:
                        text, _ = llm.chat(srv.url, msgs, max_tokens=8, temperature=exp["temperature"], seed=seed,
                                           grammar=naming.GRAMMAR, timeout=300)
                        return naming.norm(text or "x")
                    except Exception:
                        if attempt == 4:
                            raise
                        time.sleep(5)

            t0 = time.time()
            answers = collections.Counter(pool.map(one, [rng.randrange(2**31) for _ in range(per)]))
            pace(time.time() - t0)
            line = {"grid": g, "obj": p["obj"], "label": p["label"], "mem": p["mem"], "per": per,
                    "answers": answers, "at": time.strftime("%FT%T")}
            with open(os.path.join(OUT, setname, g + ".jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
            print(f"{line['at']} {g} obj {p['obj']} {p['label']}: {answers.most_common(3)} [{time.time() - t0:.0f} s]",
                  flush=True)
        srv.stop()


def early_words(trs, obj, k):
    """The k words said most in rounds 1-5 of these islands, with their counts."""
    ec = collections.Counter()
    for tr in trs:
        for rnd in tr[1:6]:
            for a, b, wa, wb in rnd[obj]:
                ec[wa] += 1; ec[wb] += 1
    return ec.most_common(k)


def tie_mems(X, Y):
    """tieprobe.py's four two-game tie memories for X (first named) and Y."""
    return {"mm": [[X, X], [Y, Y]], "ff": [[X, Y], [Y, X]]}


def calib(out, grids, k, pilot):
    """Per grid and object: the k words said most in rounds 1-5 of the first `pilot` islands at n = 32 (a stand-in for
    a pilot run), each pair's four tie memories (both orders), each word after one and after three matches, and the
    no-memory prompt."""
    import tiebreak
    probes = []
    for g in grids:
        trs = tiebreak.load(os.path.join(naming.OUT, g), 32)[:pilot]
        for o in range(len(trs[0][0])):
            words = [w for w, _ in early_words(trs, o, k)]
            probes.append({"grid": g, "obj": o, "label": "none", "mem": []})
            for w in words:
                probes.append({"grid": g, "obj": o, "label": f"keep1:{w}", "mem": [[w, w]]})
                probes.append({"grid": g, "obj": o, "label": f"keep3:{w}", "mem": [[w, w]] * 3})
            for X, Y in itertools.combinations(words, 2):
                for kind, mem in tie_mems(X, Y).items():
                    probes.append({"grid": g, "obj": o, "label": f"{kind}:{X}|{Y}", "mem": mem})
                for kind, mem in tie_mems(Y, X).items():
                    probes.append({"grid": g, "obj": o, "label": f"{kind}:{Y}|{X}", "mem": mem})
    name = os.path.splitext(os.path.basename(out))[0]
    json.dump({"name": name, "rule": f"calib: top {k} words of rounds 1-5 in the first {pilot} islands at n = 32",
               "probes": probes}, open(out, "w", encoding="utf-8"), indent=0)
    print(f"{len(probes)} probes for {grids} -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "calib"))
    ap.add_argument("path")
    ap.add_argument("grids", nargs="*")
    ap.add_argument("--per", type=int, default=100)
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--pilot", type=int, default=10)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.path, a.per)
    else:
        calib(a.path, a.grids, a.k, a.pilot)
