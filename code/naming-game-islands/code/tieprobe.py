"""Controlled tie probe: does the model itself prefer W over R when its memory holds both equally?

tiebreak.py measures tie-break preferences inside the runs the winners came from. Here the memories are built by hand,
so nothing about an island enters. Per case (grid, object, W, R in exp/tieprobe-cases.json, from tiebreak.py's
--rival early rule), four two-game memories, each with the speaker's own mentions of W and R equal and its partners'
equal, in both orders:
  mm_WR  (W,W,+),(R,R,+)   one match each, R's the newer
  mm_RW  (R,R,+),(W,W,+)
  ff_WR  (W,R,-),(R,W,-)   two failures, each word once on each side
  ff_RW  (R,W,-),(W,R,-)
`per` samples each, at the grid's own model, wording and temperature (system prompt for n = 32, where the in-run
numbers come from). pref = the mean over the four cells of P(W) - P(R). Output runs/society/tieprobe/<grid>.jsonl, a
line per cell, resumable. One server per model, grids sharing a model in turn. On the CPU when the share runner hides
CUDA (--cpu-fallback or --kind cpu with CUDA_VISIBLE_DEVICES=-1), with the prompt cache on (a cell is `per` identical
prompts).

  python society/tieprobe.py run [--per 100] [--grids e1-q4b-p0,...]
  python society/tieprobe.py show
"""
import argparse, collections, concurrent.futures as cf, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects
import gate

CASES = os.path.join(HERE, "exp", "tieprobe-cases.json")
OUT = os.path.join(naming.OUT, "tieprobe")
CELLS = ("mm_WR", "mm_RW", "ff_WR", "ff_RW")
PORT = 8934


def memory(cell, W, R):
    return {"mm_WR": [(W, W), (R, R)], "mm_RW": [(R, R), (W, W)],
            "ff_WR": [(W, R), (R, W)], "ff_RW": [(R, W), (W, R)]}[cell]


def cases():
    return json.load(open(CASES, encoding="utf-8"))["cases"]


def exp_of(grid):
    return json.load(open(os.path.join(HERE, "exp", grid + ".json"), encoding="utf-8"))


def done_cells(grid):
    p = os.path.join(OUT, grid + ".jsonl")
    out = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            try:
                d = json.loads(l)
                out[(d["obj"], d["cell"])] = d
            except (json.JSONDecodeError, KeyError):
                pass
    return out


def run(per, only):
    os.makedirs(OUT, exist_ok=True)
    by_grid = collections.defaultdict(list)
    for c in cases():
        if not only or c["grid"] in only:
            by_grid[c["grid"]].append(c)
    by_model = collections.defaultdict(list)
    for g in by_grid:
        by_model[exp_of(g)["model"]].append(g)
    on_cpu = os.environ.get("CUDA_VISIBLE_DEVICES") == "-1"
    for model, grids in by_model.items():
        todo = [(g, c, cell) for g in grids for c in by_grid[g] for cell in CELLS
                if (c["obj"], cell) not in done_cells(g)]
        print(f"{model}: grids {grids}, {len(todo)} cells to go, {per} samples each", flush=True)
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
                         log=os.path.join(OUT, "server.log"))
        print(f"  server up in {srv.load_s:.0f} s ({'cpu' if on_cpu else 'gpu'}, {slots} slots)", flush=True)
        pace = gate.Pacer()
        pool = cf.ThreadPoolExecutor(slots)
        for g, c, cell in todo:
            exp = exp_of(g)
            objs = objects.objects(exp["objects_seed"], exp["k"])
            system = naming.SYSTEM[exp["prompt"]].format(n=32)
            mem = memory(cell, c["W"], c["R"])
            msgs = [{"role": "system", "content": system},
                    {"role": "user", "content": naming.USER[exp["prompt"]].format(
                        obj=objs[c["obj"]], hist=naming.hist_text(exp["prompt"], mem))}]
            rng = random.Random(f"tieprobe/{g}/{c['obj']}/{cell}")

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
            line = {"grid": g, "obj": c["obj"], "W": c["W"], "R": c["R"], "cell": cell, "per": per,
                    "answers": answers, "at": time.strftime("%FT%T")}
            with open(os.path.join(OUT, g + ".jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
            print(f"{line['at']} {g} obj {c['obj']} {cell}: {c['W']} {answers[c['W']]} {c['R']} {answers[c['R']]}"
                  f" [{time.time() - t0:.0f} s]", flush=True)
        srv.stop()


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else float("nan")


def show():
    tally = collections.Counter()
    pairs = []
    for c in cases():
        d = done_cells(c["grid"])
        cells = [d.get((c["obj"], cell)) for cell in CELLS]
        if not all(cells):
            continue
        diffs = []
        for x in cells:
            k = collections.Counter(x["answers"])
            diffs.append((k[c["W"]] - k[c["R"]]) / x["per"])
        pref = sum(diffs) / len(diffs)
        print(f"{c['grid']:20s} obj {c['obj']} {c['kind']:9s} {c['W']} vs {c['R']}: pref {pref:+.2f} ("
              + " ".join(f"{n} {v:+.2f}" for n, v in zip(CELLS, diffs))
              + f"); in the run, even {c['even'] if c['even'] is not None else float('nan'):+.2f} ({c['even_n']})")
        tally[(c["kind"], pref > 0)] += 1
        if c["even"] is not None and c["even_n"] >= 30:
            pairs.append((pref, c["even"]))
    for kind in ("invader", "incumbent"):
        print(f"{kind}s: W preferred in {tally[(kind, True)]} of {tally[(kind, True)] + tally[(kind, False)]}")
    if len(pairs) >= 5:
        print(f"Spearman, probe pref vs the run's even-bucket preference (cases with >= 30 even ties): "
              f"{spearman([p for p, _ in pairs], [e for _, e in pairs]):+.2f} over {len(pairs)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "show"))
    ap.add_argument("--per", type=int, default=100)
    ap.add_argument("--grids", default="")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.per, set(filter(None, a.grids.split(","))))
    else:
        show()
