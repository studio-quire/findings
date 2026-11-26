"""Controlled-memory probe: why does an island's winner win?

E1 (4B, p0): "bobber" (object 7) wins every n = 32 island though almost no agent says it first, and the mixed-memory
probe (probe.py: memories of random first-word pairs) gives it ~1% at every L. So it isn't the answer to the
first-round mix. Traces (transitions.py) show agents flowing into it from drift/float clashes early, and holding it
much harder than drift late. Here single calls with fixed, hand-built memories separate the candidate mechanisms:

  keep    (A,A,+) x3 / (B,B,+) x3        does a matched word stick?  (is A abandoned even after matching?)
  hold    (A,C,-) x3 / (B,C,-) x3        is a word kept through failures against a third word?
  adopt   (A,B,-) x3 / (B,A,-) x3        failing against the other: who yields to whom?
  clash   (A,C,-),(C,A,-),(A,C,-)        a clash of the two early words: does the model coin B?
  mixed   (A,A,+),(A,B,-),(B,B,+)        one success each: which wins the tie?

A = the individual mode / early leader, B = the n = 32 winner, C = a common third word. Per object and condition,
`per` samples at the experiment's temperature; output runs/society/<exp>-cond/cond.jsonl (resumable). The sets are
the exp's "cond_sets" ([[object, A, B, C], ...]) if it has them, else the 4B's below. Started by the share runner with
CUDA hidden (`--cpu-fallback`), the server runs on the CPU with "cpu_slots" and "cpu_server_extra", as in keeping.py.

Dominance (the rule since 2026-11-13): X dominates Y if X is the likelier next word in both adopt orders ((X,Y,-) x3 and
(Y,X,-) x3) and both mixed orders. With "cond_rr": true in the exp, every pair of the set's words gets those four
cells (the round robin; X against C from X's side is holdX), and a set may name a fourth word D ([object, A, B, C, D]),
e.g. the commonest word outside A, B, C in the set's own cells. `show` then prints each pair's verdict.

  python society/cond.py run EXP.json [EXP2.json ...] [--per 200]
  python society/cond.py show EXP.json [EXP2.json ...]
"""
import collections, concurrent.futures as cf, itertools, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects
import gate

# (object, A, B, C), from e1-q4b-p0's analysis and traces; object 3 (moss) is the control where A wins.
SETS = [(7, "drift", "bobber", "float"), (1, "gum", "caulk", "cork"), (2, "amber", "propolis", "honey"),
        (3, "moss", "lichen", "mushroom"), (0, "knot", "snake", "float")]


def adopt_name(x, y):
    """The cell (X,Y,-) x3 for letters x, y: speaker said X, partner Y, three times."""
    return {("A", "B"): "adoptA", ("B", "A"): "adoptB", ("A", "C"): "holdA", ("B", "C"): "holdB"}.get((x, y), f"adopt{x}{y}")


def mixed_name(x, y):
    """The cell (X,X,+),(X,Y,-),(Y,Y,+): one match each, X's the older."""
    return {("A", "B"): "mixedAB", ("B", "A"): "mixedBA"}.get((x, y), f"mixed{x}{y}")


def letters(s):
    return dict(zip("ABCD", s[1:]))


def conds(A, B, C, D=None, rr=False):
    c = {"keepA": [(A, A)] * 3, "keepB": [(B, B)] * 3,
         "holdA": [(A, C)] * 3, "holdB": [(B, C)] * 3,
         "adoptA": [(A, B)] * 3, "adoptB": [(B, A)] * 3,
         "clash": [(A, C), (C, A), (A, C)],
         "mixedAB": [(A, A), (A, B), (B, B)], "mixedBA": [(B, B), (B, A), (A, A)]}
    if rr:
        w = {"A": A, "B": B, "C": C, **({"D": D} if D else {})}
        for x, y in itertools.permutations(w, 2):
            c.setdefault(adopt_name(x, y), [(w[x], w[y])] * 3)
            c.setdefault(mixed_name(x, y), [(w[x], w[x]), (w[x], w[y]), (w[y], w[y])])
    return c


def verdict(cells, w, x, y):
    """X vs Y over the four deciding cells: ("X"|"Y"|"neither", [(cell, P(X), P(Y))]), or None if a cell is missing."""
    rows = []
    for name in (adopt_name(x, y), adopt_name(y, x), mixed_name(x, y), mixed_name(y, x)):
        d = cells.get(name)
        if not d:
            return None
        c = collections.Counter(d["answers"])
        rows.append((name, c[w[x]] / d["per"], c[w[y]] / d["per"]))
    kx = sum(px > py for _, px, py in rows); ky = sum(py > px for _, px, py in rows)
    return (x if kx == 4 else y if ky == 4 else "neither"), rows


def out_path(exp):
    return os.path.join(naming.OUT, exp["name"] + "-cond", "cond.jsonl")


def sets(exp):
    return [tuple(s) for s in exp["cond_sets"]] if exp.get("cond_sets") else SETS


def run(exp_path, per):
    exp = json.load(open(exp_path, encoding="utf-8"))
    path = out_path(exp)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    done = set()
    if os.path.exists(path):
        for l in open(path, encoding="utf-8"):
            try:
                d = json.loads(l)
                done.add((d["obj"], d["cond"]))
            except (json.JSONDecodeError, KeyError):
                pass
    objs = objects.objects(exp["objects_seed"], exp["k"])
    rr = exp.get("cond_rr", False)
    cells = [(s[0], letters(s), name, mem) for s in sets(exp) for name, mem in conds(*s[1:], rr=rr).items()
             if (s[0], name) not in done]
    print(f"cond {exp['name']}: {len(done)} cells done, {len(cells)} to go, {per} samples each", flush=True)
    if not cells:
        return
    on_cpu = os.environ.get("CUDA_VISIBLE_DEVICES") == "-1"
    slots = exp.get("cpu_slots", 4) if on_cpu else exp.get("slots", 32)
    # On the CPU, checkpoints back on: a cell is `per` identical prompts, which otherwise each prefill from scratch.
    # Measured 2026-11-14 (4B, 4 slots, 24 calls): 2.36 calls/s against 0.58, the same answer for every seed (24/24).
    extra = exp.get("cpu_server_extra", ["-ngl", "0", "-t", "6", "-tb", "6", "--device", "none",
                                         "--cache-ram", "4096", "-ctxcp", "8"]) if on_cpu \
        else exp.get("server_extra", ())
    srv = llm.Server(exp["model"], ctx_per_slot=exp.get("ctx", 1024), slots=slots, port=8933,
                     extra=tuple(extra), log=os.path.dirname(path) + "/server.log")
    pace = gate.Pacer()
    pool = cf.ThreadPoolExecutor(slots)
    system = naming.SYSTEM[exp["prompt"]].format(n=32)

    def one(msgs, seed):
        for attempt in range(5):
            try:
                text, _ = llm.chat(srv.url, msgs, max_tokens=8, temperature=exp["temperature"], seed=seed,
                                   grammar=naming.GRAMMAR, timeout=300)
                return naming.norm(text or "x")
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(5)

    for j, w, name, mem in cells:
        rng = random.Random(f"{exp['name']}/cond/{j}/{name}")
        msgs = [{"role": "system", "content": system},
                {"role": "user", "content": naming.USER[exp["prompt"]].format(
                    obj=objs[j], hist=naming.hist_text(exp["prompt"], mem))}]
        t0 = time.time()
        futs = [pool.submit(one, msgs, rng.randrange(2**31)) for _ in range(per)]
        answers = collections.Counter(f.result() for f in futs)
        pace(time.time() - t0)
        line = {"obj": j, **w, "cond": name, "per": per, "answers": answers, "at": time.strftime("%FT%T")}
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
        print(f"{line['at']} obj {j} {name}: " + " ".join(f"{k} {answers[v]}" for k, v in w.items())
              + f" top {answers.most_common(4)} [{time.time() - t0:.0f} s]", flush=True)
    srv.stop()


def show(exp_path):
    exp = json.load(open(exp_path, encoding="utf-8"))
    rows = collections.defaultdict(dict)
    for l in open(out_path(exp), encoding="utf-8"):
        d = json.loads(l)
        rows[d["obj"]][d["cond"]] = d
    rr = exp.get("cond_rr", False)
    for s in sets(exp):
        j, w = s[0], letters(s)
        if j not in rows:
            continue
        print(f"\nobject {j}: " + ", ".join(f"{k} = {v}" for k, v in w.items()))
        for name in conds(*s[1:], rr=rr):
            d = rows[j].get(name)
            if not d:
                continue
            c, per = collections.Counter(d["answers"]), d["per"]
            other = ", ".join(f"{x} {k}" for x, k in c.most_common(6) if x not in w.values())[:60]
            print(f"  {name:8s} " + "  ".join(f"{k} {c[v] / per:.2f}" for k, v in w.items()) + f"  | {other}")
        if rr:
            print("  dominance (likelier in both adopt orders and both mixed orders):")
            beats = collections.defaultdict(set)
            for x, y in itertools.combinations(w, 2):
                v = verdict(rows[j], w, x, y)
                if v is None:
                    print(f"    {w[x]} / {w[y]}: cells missing")
                    continue
                win, cells = v
                if win != "neither":
                    beats[win].add(y if win == x else x)
                print(f"    {w[x]} / {w[y]}: " + (f"{w[win]} dominates" if win != "neither" else "neither") + "  ("
                      + ", ".join(f"{n} {px:.2f}/{py:.2f}" for n, px, py in cells) + ")")
            top = [w[x] for x in w if len(beats[x]) == len(w) - 1]
            print(f"  dominates all the others: {top[0] if top else 'none'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    exps = [x for x in a[1:] if x.endswith(".json")]      # several in turn: one server at a time on the fixed port
    opt = dict(zip(a[1:], a[2:]))
    if exps and a[0] == "run":
        for e in exps:
            run(e, int(opt.get("--per", 200)))
    elif exps and a[0] == "show":
        for e in exps:
            print(f"== {e}")
            show(e)
    else:
        print(__doc__)
