"""Invasion test: does the n = 32 winner take over an island that has already settled on something else?

The cond probe and invade.py say the big-island winners (bobber, caulk, propolis) are dominant invaders: rarely
coined, but once present they win the pairwise contests. This tests that by intervention. An island of n = 8 plays
one object; residents start with a settled convention R (memory: 3 matched games on R), one mutant with 3 matched
games on M. Then the ordinary game runs (naming.Island: random pairs, H = 5) for up to `rounds` rounds.
A neutral mutant fixes with chance ~1/n; a dominant one far more often; a mutant into a resident that is itself
the dominant word should die out. Controls: a non-winning mutant (float into drift, cork into gum) and the null
(R into R, the convention's own stability).

  python society/invasion.py run EXP.json [--reps 50] [--n 8] [--rounds 20]
  python society/invasion.py show EXP.json
Output: runs/society/<exp>-invasion/results.jsonl (one line per island; resumable per island).
"""
import collections, concurrent.futures as cf, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects
import gate

# (object, resident, mutant)
CONDS = [(7, "drift", "bobber"), (7, "drift", "float"), (7, "bobber", "drift"), (7, "drift", "drift"),
         (1, "gum", "caulk"), (1, "gum", "cork"), (1, "caulk", "gum"),
         (2, "amber", "propolis"), (2, "propolis", "amber"),
         (3, "moss", "lichen"), (3, "lichen", "moss")]
DEPTH = 3


def conds(exp):
    """The exp's "invasion_sets" ([[object, resident, mutant], ...]) if it has them, else the 4B p0 pairs above."""
    return [tuple(c) for c in exp["invasion_sets"]] if exp.get("invasion_sets") else CONDS


def out_path(exp):
    return os.path.join(naming.OUT, exp["name"] + "-invasion", "results.jsonl")


def iid(exp, cond, n, rounds, rep):
    key = json.dumps([exp["name"], "invasion", cond, n, rounds, rep, DEPTH])
    return hashlib.sha1(key.encode()).hexdigest()[:12]


def run(exp_path, reps, n, rounds):
    exp = json.load(open(exp_path, encoding="utf-8"))
    path = out_path(exp)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    done = set()
    if os.path.exists(path):
        for l in open(path, encoding="utf-8"):
            try:
                done.add(json.loads(l)["iid"])
            except (json.JSONDecodeError, KeyError):
                pass
    objs = objects.objects(exp["objects_seed"], exp["k"])
    pending = [(c, rep) for rep in range(reps) for c in conds(exp) if iid(exp, c, n, rounds, rep) not in done]
    print(f"invasion {exp['name']}: {len(done)} islands done, {len(pending)} to go (n = {n}, {rounds} rounds)",
          flush=True)
    if not pending:
        return
    nslots = llm.slots(exp)
    srv = llm.Server(exp["model"], ctx_per_slot=exp.get("ctx", 1024), slots=nslots, port=8934,
                     extra=tuple(exp.get("server_extra", ())), log=os.path.dirname(path) + "/server.log")
    pace = gate.Pacer()
    pool = cf.ThreadPoolExecutor(nslots)

    def one(msgs, seed):
        for attempt in range(5):
            try:
                text, _ = llm.chat(srv.url, msgs, max_tokens=8, temperature=exp["temperature"], seed=seed,
                                   grammar=naming.GRAMMAR, timeout=300)
                return text or "x"
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(5)

    def start(c, rep):
        j, R, M = c
        i = iid(exp, c, n, rounds, rep)
        isl = naming.Island(i, n, [objs[j]], rounds, exp["H"], exp["prompt"], exp["temperature"], int(i, 16))
        isl.mem = [[[(R, R)] * DEPTH] for _ in range(n)]
        isl.mem[0] = [[(M, M)] * DEPTH]
        isl.meta = {"obj": j, "R": R, "M": M, "rep": rep}
        return isl

    active = []
    t_start, calls = time.time(), 0
    while pending or active:
        while pending and len(active) < exp.get("active", 10) * 2:
            active.append(start(*pending.pop(0)))
        t0 = time.time()
        batch = [(isl, key, pool.submit(one, msgs, seed)) for isl in active for key, msgs, seed in isl.calls()]
        words = {}
        for isl, key, f in batch:
            words.setdefault(isl.iid, {})[key] = f.result()
        for isl in active:
            isl.apply(words[isl.iid])
        calls += len(batch)
        pace(time.time() - t0)
        for isl in [i for i in active if i.done()]:
            per_round = [collections.Counter(w for a, b, wa, wb in rnd[0] for w in (wa, wb)) for rnd in isl.trace]
            line = {"iid": isl.iid, **isl.meta, "n": n, "rounds_run": isl.round, "model": exp["model"],
                    "counts": [dict(c) for c in per_round], "at": time.strftime("%FT%T")}
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
            active.remove(isl)
            last = per_round[-1]
            print(f"{line['at']} {isl.meta['R']}<-{isl.meta['M']} rep {isl.meta['rep']}: rounds {isl.round}, "
                  f"last {dict(last.most_common(3))} [{calls} calls, {calls / (time.time() - t_start):.1f}/s]",
                  flush=True)
    srv.stop()


def show(exp_path):
    exp = json.load(open(exp_path, encoding="utf-8"))
    rows = collections.defaultdict(list)
    for l in open(out_path(exp), encoding="utf-8"):
        d = json.loads(l)
        rows[(d["obj"], d["R"], d["M"])].append(d)
    print(f"{'resident <- mutant':24s} {'isl':>4s} {'M fixes':>8s} {'R holds':>8s} {'other':>6s} "
          f"{'M share last':>13s}  other winners")
    for c in conds(exp):
        L = rows.get(c)
        if not L:
            continue
        j, R, M = c
        fix = hold = oth = 0; shm = 0.0; others = collections.Counter()
        for d in L:
            last = collections.Counter(d["counts"][-1]); tot = sum(last.values())
            top, k = last.most_common(1)[0]
            shm += last[M] / tot
            if k / tot >= 0.8 and top == M:
                fix += 1
            elif k / tot >= 0.8 and top == R:
                hold += 1
            else:
                oth += 1
                others[top if k / tot >= 0.8 else "(unsettled)"] += 1
        m = len(L)
        if R == M:
            print(f"{R + ' <- ' + M:24s} {m:4d} {'':>8s} {fix:4d}/{m:<3d} {oth:6d} {'':>13s}  {dict(others.most_common(4))}")
        else:
            print(f"{R + ' <- ' + M:24s} {m:4d} {fix:4d}/{m:<3d} {hold:4d}/{m:<3d} {oth:6d} {shm / m:13.2f}  "
                  f"{dict(others.most_common(4))}")
    print(f"(neutral expectation for 'M fixes': ~1/n; settled = top share >= 0.8 in the last round)")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(zip(a[2::2], a[3::2]))
    if len(a) >= 2 and a[0] == "run":
        run(a[1], int(opt.get("--reps", 50)), int(opt.get("--n", 8)), int(opt.get("--rounds", 20)))
    elif len(a) >= 2 and a[0] == "show":
        show(a[1])
    else:
        print(__doc__)
