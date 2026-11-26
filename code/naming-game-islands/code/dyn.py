"""A model of the naming game's dynamics, to see whether measured word preferences produce the grids' winners.

A speaker's choice given its memory M (its last H games about the object, (mine, theirs) each):
  word w in M:  u_w = b . [own count, partners' count, last own, last partner's, last game a match on w] + theta_w
  a new word:   u_new = g . [1, matches in M, games in M]
  P = softmax over the words in M and "new"; a new word is drawn from what the model coins after a game (q_after),
  and in round 0 (no memory) from what it coins first (q0).
b and g are general (one set per model and wording), fitted on a grid's decisions with theta free per word as a
nuisance. theta then comes from one of three places: the same in-run fit ("inrun": an upper bound, the runs' own
preferences), the probes ("probe": memprobe.py answers with b and g held fixed, so no island enters), or the pilot's
early decisions ("pilot": rounds 1-5 of islands 0-9 at n = 32, b and g held fixed: what a prospective test on fresh
objects would have, apart from b and g, which come from this grid's fit here and from older grids there).

  python society/dyn.py fit GRID [--n 2,8,32]                 # general weights + in-run theta -> runs/society/dyn/
  python society/dyn.py sim GRID --theta inrun|probe|pilot [--set S] [--reps 200]   # simulate, compare with islands 10-39
Run with runs/venv-gpu's python (numpy, torch); CPU only, 2 threads.
"""
import argparse, collections, gzip, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import naming
import numpy as np
import torch

torch.set_num_threads(2)
OUT = os.path.join(naming.OUT, "dyn")
H = 5
EXT = False                     # set from the command line (--ext) or the fit file


def nb_ng():
    return (7, 4) if EXT else (5, 3)
PILOT = 10                      # islands 0-9 at n = 32 stand in for a pilot; outcomes are scored on the rest


def load(grid, n):
    run = os.path.join(naming.OUT, grid)
    out = []
    for l in open(os.path.join(run, "results.jsonl"), encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        p = os.path.join(run, "traces", r["iid"] + ".json.gz")
        if r["n"] == n and os.path.exists(p):
            with gzip.open(p, "rt", encoding="utf-8") as f:
                out.append(json.load(f))
    return out


def replay(tr, obj):
    """(round, memory before it, word said) for every speaker of every round of one island, one object."""
    mem = collections.defaultdict(list)
    for t, rnd in enumerate(tr):
        games = rnd[obj]
        for a, b, wa, wb in games:
            yield t, tuple(mem[a]), wa
            yield t, tuple(mem[b]), wb
        for a, b, wa, wb in games:
            mem[a].append((wa, wb)); del mem[a][:-H]
            mem[b].append((wb, wa)); del mem[b][:-H]


def feats(M, ext=False):
    """Candidate words (in order of first mention), their features, and the new-word features. ext adds, per word,
    the matches on it and whether every mention is it, and for a new word whether the last game matched."""
    words = []
    for m, t in M:
        for w in (m, t):
            if w not in words:
                words.append(w)
    lm, lt = M[-1]
    F = []
    for w in words:
        f = [sum(1 for m, _ in M if m == w), sum(1 for _, t in M if t == w), float(w == lm), float(w == lt),
             float(lm == lt and w == lm)]
        if ext:
            f += [float(sum(1 for m, t in M if m == t == w)), float(len(words) == 1)]
        F.append(f)
    G = [1.0, float(sum(1 for m, t in M if m == t)), float(len(M))]
    if ext:
        G.append(float(lm == lt))
    return words, F, G


class Data:
    """Decisions as padded tensors: features [N, C, NB], word ids [N, C] (-1 pad), new feats [N, NG], choice [N]
    (C = new)."""

    def __init__(self, decisions, vocab):
        C = 2 * H
        N = len(decisions)
        NB, NG = nb_ng()
        self.F = np.zeros((N, C, NB), np.float32)
        self.W = np.full((N, C), -1, np.int64)
        self.G = np.zeros((N, NG), np.float32)
        self.y = np.zeros(N, np.int64)
        for i, (M, said) in enumerate(decisions):
            words, F, G = feats(M, EXT)
            self.F[i, :len(words)] = F
            self.W[i, :len(words)] = [vocab.id(w) for w in words]
            self.G[i] = G
            self.y[i] = words.index(said) if said in words else C
        self.F, self.W, self.G, self.y = map(torch.from_numpy, (self.F, self.W, self.G, self.y))


class Vocab:
    def __init__(self, words=()):
        self.ids = {}
        for w in words:
            self.id(w)

    def id(self, w):
        if w not in self.ids:
            self.ids[w] = len(self.ids)
        return self.ids[w]


def nll(d, b, g, theta):
    u = (d.F * b).sum(-1) + theta[d.W.clamp(min=0)]
    u = torch.where(d.W >= 0, u, torch.full_like(u, -1e9))
    un = (d.G * g).sum(-1, keepdim=True)
    lp = torch.log_softmax(torch.cat([u, un], 1), 1)
    return -lp.gather(1, d.y[:, None]).sum()


def fit(datas, nvocabs, b=None, g=None, prior=1.0, iters=200):
    """Fit theta per dataset (one per object) and, unless given, the shared b and g. theta has a normal prior of sd
    `prior` (rare words stay near 0 instead of running off)."""
    free_bg = b is None
    NB, NG = nb_ng()
    b = torch.zeros(NB, requires_grad=free_bg) if free_bg else torch.as_tensor(b, dtype=torch.float32)
    g = torch.zeros(NG, requires_grad=free_bg) if free_bg else torch.as_tensor(g, dtype=torch.float32)
    thetas = [torch.zeros(n, requires_grad=True) for n in nvocabs]
    params = thetas + ([b, g] if free_bg else [])
    opt = torch.optim.LBFGS(params, max_iter=iters, line_search_fn="strong_wolfe", tolerance_grad=1e-6)
    ntot = sum(len(d.y) for d in datas)

    def closure():
        opt.zero_grad()
        loss = sum(nll(d, b, g, th) for d, th in zip(datas, thetas))
        loss = (loss + 0.5 * sum((th ** 2).sum() for th in thetas) / prior ** 2) / ntot
        loss.backward()
        return loss
    opt.step(closure)                                     # LBFGS.step returns the starting loss, so re-evaluate
    with torch.no_grad():
        loss = sum(nll(d, b, g, th) for d, th in zip(datas, thetas)) / ntot
    return b.detach().numpy(), g.detach().numpy(), [th.detach().numpy() for th in thetas], float(loss.detach())


def grid_decisions(grid, ns, islands=None):
    """Per object: decisions with memory (round >= 1) from every island at the given sizes."""
    per_obj = collections.defaultdict(list)
    for n in ns:
        trs = load(grid, n)
        if islands is not None and n == 32:
            trs = [trs[i] for i in islands if i < len(trs)]
        for tr in trs:
            for o in range(len(tr[0])):
                for t, M, said in replay(tr, o):
                    if M:
                        per_obj[o].append((M, said))
    return per_obj


def cmd_fit(grid, ns, save=True):
    per_obj = grid_decisions(grid, ns)
    datas, vocabs = [], []
    for o in sorted(per_obj):
        v = Vocab()
        datas.append(Data(per_obj[o], v))
        vocabs.append(v)
    b, g, thetas, loss = fit(datas, [len(v.ids) for v in vocabs])
    os.makedirs(OUT, exist_ok=True)
    res = {"grid": grid, "ns": ns, "ext": EXT, "b": b.tolist(), "g": g.tolist(), "loss": loss,
           "theta": [{w: float(th[i]) for w, i in v.ids.items()} for v, th in zip(vocabs, thetas)],
           "decisions": [len(d.y) for d in datas]}
    if save:
        json.dump(res, open(os.path.join(OUT, grid + (".ext" if EXT else "") + ".fit.json"), "w", encoding="utf-8"))
    print(f"{grid}: {sum(res['decisions'])} decisions, loss {loss:.4f}")
    print("  b (own, partners', last own, last partner's, last match" + (", matches on it, only it" if EXT else "") + "):",
          " ".join(f"{x:+.2f}" for x in b))
    print("  g (new: base, per match, per game" + (", last matched" if EXT else "") + "):", " ".join(f"{x:+.2f}" for x in g))
    for o, th in enumerate(res["theta"]):
        top = sorted(th.items(), key=lambda kv: -kv[1])[:5]
        print(f"  obj {o}: " + ", ".join(f"{w} {x:+.2f}" for w, x in top))
    return res


def sample(counter, rng):
    tot = sum(counter.values())
    r = rng.random() * tot
    for w, c in counter.items():
        r -= c
        if r <= 0:
            return w
    return w


def simulate(n, rounds, b, g, theta, default, q0, qa, rng):
    """One island, one object: the commonest word of its last five rounds."""
    mem = [[] for _ in range(n)]
    tail = collections.Counter()
    for t in range(rounds):
        said = []
        for a in range(n):
            M = mem[a]
            if not M:
                said.append(sample(q0, rng)); continue
            words, F, G = feats(M, EXT)
            u = [sum(bi * fi for bi, fi in zip(b, f)) + theta.get(w, default) for w, f in zip(words, F)]
            u.append(sum(gi * x for gi, x in zip(g, G)))
            m = max(u)
            e = [math.exp(x - m) for x in u]
            r = rng.random() * sum(e)
            k = 0
            while r > e[k]:
                r -= e[k]; k += 1
            said.append(words[k] if k < len(words) else sample(qa, rng))
        order = list(range(n)); rng.shuffle(order)
        for i in range(0, n - 1, 2):
            x, y = order[i], order[i + 1]
            mem[x].append((said[x], said[y])); del mem[x][:-H]
            mem[y].append((said[y], said[x])); del mem[y][:-H]
        if t >= rounds - 5:
            tail.update(said)
    return tail.most_common(1)[0][0]


def probe_theta(grid, setname, obj, b, g):
    """Word strengths for one object from memprobe answers, with b and g held at the grid's fit: every answer to a
    memory is a decision, and an answer outside the memory counts as a new word."""
    import memprobe
    rows = [d for (o, label), d in memprobe.results(setname, grid).items() if o == obj and d["mem"]]
    if not rows:
        raise SystemExit(f"no probes for {grid} obj {obj} in {setname}")
    decisions, words = [], set()
    for d in rows:
        M = tuple(tuple(x) for x in d["mem"])
        words.update(w for m in M for w in m)
        for w, c in d["answers"].items():
            decisions += [(M, w)] * c
    v = Vocab(sorted(words))
    _, _, (th,), _ = fit([Data(decisions, v)], [len(v.ids)], b=b, g=g)
    return {w: float(th[i]) for w, i in v.ids.items()}


def pilot_theta(pilot, obj, b, g):
    """Word strengths for one object from the pilot islands' decisions in rounds 1-5, with b and g held fixed."""
    decisions = [(M, said) for tr in pilot for t, M, said in replay(tr[:6], obj) if M]
    v = Vocab()
    data = Data(decisions, v)
    _, _, (th,), _ = fit([data], [len(v.ids)], b=b, g=g)
    return {w: float(th[i]) for w, i in v.ids.items()}


def leaders(trs, obj):
    c = collections.Counter()
    for tr in trs:
        tail = collections.Counter()
        for rnd in tr[-5:]:
            for a, b, wa, wb in rnd[obj]:
                tail[wa] += 1; tail[wb] += 1
        c[tail.most_common(1)[0][0]] += 1
    return c


def cmd_sim(grid, theta_src, setname, reps, ns, fit_ns=None):
    if fit_ns:  # b and g fitted here on these sizes only (not saved), e.g. 2,8 to keep n = 32's islands out of them
        fitres = cmd_fit(grid, fit_ns, save=False)
    else:
        fitres = json.load(open(os.path.join(OUT, grid + (".ext" if EXT else "") + ".fit.json"), encoding="utf-8"))
    b, g = fitres["b"], fitres["g"]
    trs32 = load(grid, 32)
    pilot, rest = trs32[:PILOT], trs32[PILOT:]
    score = collections.Counter()
    for o in range(len(trs32[0][0])):
        q0 = collections.Counter(w for tr in pilot for a, bb, wa, wb in tr[0][o] for w in (wa, wb))
        qa = collections.Counter()
        for tr in pilot:                                    # new words said after a game, in the pilot's rounds 1-5
            for t, M, said in replay(tr[:6], o):
                if M and all(said not in mt for mt in M):
                    qa[said] += 1
        if theta_src == "inrun":
            theta = fitres["theta"][o]
            default = float(np.median(list(theta.values())))
        elif theta_src == "pilot":
            theta = pilot_theta(pilot, o, b, g)
            default = float(np.median(list(theta.values())))
        else:
            theta = probe_theta(grid, setname, o, b, g)
            default = float(np.median(list(theta.values())))
        rng = random.Random(f"dyn/{grid}/{o}")
        real = {n: leaders(rest if n == 32 else load(grid, n), o) for n in ns}
        tag = ""
        if theta_src in ("probe", "pilot"):
            tag = " theta " + ", ".join(f"{w} {x:+.2f}" for w, x in sorted(theta.items(), key=lambda kv: -kv[1])[:8])
        print(f"obj {o}:{tag}")
        for n in ns:
            sim = collections.Counter(simulate(n, 30, b, g, theta, default, q0, qa, rng) for _ in range(reps))
            print(f"  n = {n:2d}  real {fmt(real[n])}\n          model {fmt(sim)}")
            if n == 32:
                early = collections.Counter(w for tr in pilot for rnd in tr[1:6] for x, y, wa, wb in rnd[o]
                                            for w in (wa, wb))
                top_real = real[n].most_common(1)[0][0]
                score["model"] += sim.most_common(1)[0][0] == top_real
                score["early leader"] += early.most_common(1)[0][0] == top_real
                score["first word"] += q0.most_common(1)[0][0] == top_real
    print("n = 32 leader (islands 10-39) named by:", dict(score), "of", len(trs32[0][0]))


def top(counter):
    """The commonest key, ties broken alphabetically, so the order words were met in never decides."""
    m = max(counter.values())
    return min(w for w, c in counter.items() if c == m)


def pilot_inputs(pilot, o):
    """What a pilot gives for one object: first words (q0), new words said after a game in rounds 1-5 (qa), the words
    said in rounds 1-5 (their commonest is the early leader) and in round 5 alone (the round-5 leader)."""
    q0 = collections.Counter(w for tr in pilot for a, bb, wa, wb in tr[0][o] for w in (wa, wb))
    qa = collections.Counter()
    for tr in pilot:
        for t, M, said in replay(tr[:6], o):
            if M and all(said not in mt for mt in M):
                qa[said] += 1
    early = collections.Counter(w for tr in pilot for rnd in tr[1:6] for x, y, wa, wb in rnd[o] for w in (wa, wb))
    r5 = collections.Counter(w for tr in pilot for x, y, wa, wb in tr[5][o] for w in (wa, wb))
    return q0, qa, early, r5


def cmd_predict(pilot_grid, weights_grid, reps, ns, out, islands=None):
    """A prediction from a pilot alone (its n = 32 islands, rounds 0-5), b and g from an older grid's saved fit,
    theta from the pilot: per object, the simulated leader at each size and three baselines from the same pilot (the
    early leader, the round-5 leader, the commonest first word). Each size has its own random stream (seeded by the
    pilot, object and size), so which sizes are asked for doesn't change any one size's draws."""
    fitres = json.load(open(os.path.join(OUT, weights_grid + (".ext" if EXT else "") + ".fit.json"), encoding="utf-8"))
    b, g = fitres["b"], fitres["g"]
    pilot = load(pilot_grid, 32)[:islands]
    res = {"pilot": pilot_grid, "pilot_islands": len(pilot), "weights": weights_grid, "ext": EXT, "reps": reps,
           "ns": ns, "rounds": 30, "objects": []}
    for o in range(len(pilot[0][0])):
        q0, qa, early, r5 = pilot_inputs(pilot, o)
        theta = pilot_theta(pilot, o, b, g)
        default = float(np.median(list(theta.values())))
        sims = {}
        for n in ns:
            rng = random.Random(f"dyn/{pilot_grid}/{o}/{n}")
            sims[n] = collections.Counter(simulate(n, 30, b, g, theta, default, q0, qa, rng) for _ in range(reps))
        ob = {"obj": o, "predicted": {str(n): top(sims[n]) for n in ns},
              "sim": {str(n): {w: k / reps for w, k in sims[n].most_common(6)} for n in ns},
              "early_leader": top(early), "round5_leader": top(r5), "first_word": top(q0),
              "theta_top": {w: round(x, 3) for w, x in sorted(theta.items(), key=lambda kv: -kv[1])[:8]}}
        res["objects"].append(ob)
        print(f"obj {o}: " + "; ".join(f"n = {n} {fmt(sims[n])}" for n in ns)
              + f"; early leader {ob['early_leader']}, round-5 leader {ob['round5_leader']}, first word {ob['first_word']}")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
    print("wrote", out)


def leaders_split(trs, obj):
    """Islands per leading word (each island's commonest word of its last five rounds); an island whose last five
    rounds tie splits its one count among the tied words."""
    c = collections.Counter()
    for tr in trs:
        tail = collections.Counter()
        for rnd in tr[-5:]:
            for a, b, wa, wb in rnd[obj]:
                tail[wa] += 1; tail[wb] += 1
        m = max(tail.values())
        tied = [w for w, k in tail.items() if k == m]
        for w in tied:
            c[w] += 1 / len(tied)
    return c


def sign_p(wins, losses):
    """One-sided sign test: the chance of at least `wins` of wins + losses under even odds."""
    n = wins + losses
    return sum(math.comb(n, i) for i in range(wins, n + 1)) / 2 ** n if n else 1.0


def cmd_score(grids, preds, skip=0, partial=False):
    """Predictions against their grids (prereg-fresh.md "Scoring"): an object's real leader at a size is the word
    leading the most islands there; if several tie, naming any of them is a hit. Waits for every island unless
    `partial`; `skip` leaves out the first islands at n = 32 (a retrodiction whose pilot was those islands)."""
    tot, disc, late, flips, nobj = collections.Counter(), collections.Counter(), collections.Counter(), [], 0
    for grid, pred_path in zip(grids, preds):
        pred = json.load(open(pred_path, encoding="utf-8"))
        reps = json.load(open(os.path.join(HERE, "exp", grid + ".json"), encoding="utf-8"))["reps"]
        real = {}
        for n in pred["ns"]:
            cut = skip if n == 32 else 0
            real[n] = load(grid, n)[cut:]
            if len(real[n]) != reps - cut and not partial:
                raise SystemExit(f"{grid}: {len(real[n])} of {reps - cut} islands at n = {n} so far; scoring waits for "
                                 "all of them (--partial to look anyway)")
        print(f"== {grid} against {pred_path}")
        seed = collections.Counter()
        for ob in pred["objects"]:
            o = ob["obj"]
            nobj += 1
            lead = {n: leaders_split(real[n], o) for n in pred["ns"] if real[n]}
            m = max(lead[32].values())
            winners = sorted(w for w, k in lead[32].items() if k == m)
            second = max([k for w, k in lead[32].items() if w not in winners], default=0)
            picks = {"model": ob["predicted"]["32"], "round-5 leader": ob["round5_leader"],
                     "early leader": ob["early_leader"], "first word": ob["first_word"]}
            hits = {k: w in winners for k, w in picks.items()}
            for k, h in hits.items():
                seed[k] += h
                tot[k] += h
            if hits["model"] != hits["round-5 leader"]:
                disc["model" if hits["model"] else "round-5 leader"] += 1
            if not hits["early leader"]:
                late["objects whose early leader didn't lead"] += 1
                late["model named their leader"] += hits["model"]
            if 2 in lead and ob["predicted"]["2"] != ob["predicted"]["32"]:
                m2 = max(lead[2].values())
                flips.append((grid, o, ob["predicted"]["2"], ob["predicted"]["32"],
                              "/".join(sorted(w for w, k in lead[2].items() if k == m2)), "/".join(winners)))
            mark = " tie" if len(winners) > 1 else (" near-tie" if m - second <= 2 else "")
            print(f"obj {o}: n = 32 real {fmt(lead[32])} ({len(real[32])} islands){mark}; "
                  + ", ".join(f"{k} {w}{' (hit)' if hits[k] else ''}" for k, w in picks.items()))
        print(f"  named: {dict(seed)} of {len(pred['objects'])}")
    wins, losses = disc["model"], disc["round-5 leader"]
    print(f"all {nobj} objects: n = 32 leader named by {dict(tot)}")
    print(f"model against the round-5 leader where one of them is right: {wins} to {losses}, "
          f"one-sided sign test p = {sign_p(wins, losses):.3f}")
    print("late overtakes:", dict(late))
    for grid, o, p2, p32, r2, r32 in flips:
        print(f"size flip predicted, {grid} obj {o}: n = 2 {p2}, n = 32 {p32}; real n = 2 {r2}, n = 32 {r32}")


def fmt(c):
    tot = sum(c.values())
    return ", ".join(f"{w} {k / tot:.2f}" for w, k in c.most_common(4))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("fit", "sim", "predict", "score"))
    ap.add_argument("grid", help="predict: the pilot grid")
    ap.add_argument("--n", default="2,8,32")
    ap.add_argument("--theta", choices=("inrun", "probe", "pilot"), default="inrun")
    ap.add_argument("--set", default="calib-q4bp1-l3t04")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--ext", action="store_true", help="the extended features (see feats)")
    ap.add_argument("--fit-n", help="sim: fit b and g on these sizes first instead of reading the saved fit")
    ap.add_argument("--weights", help="predict: the grid whose saved fit gives b and g")
    ap.add_argument("--pilot-islands", type=int, help="predict: only the pilot grid's first N islands at n = 32")
    ap.add_argument("--out", help="predict: where the prediction goes (default runs/society/dyn/<pilot>.prediction.json)")
    ap.add_argument("--pred", help="score: the prediction files, comma-separated, one per grid (grid: comma-separated too)")
    ap.add_argument("--skip", type=int, default=0, help="score: leave out the grid's first N islands at n = 32")
    ap.add_argument("--partial", action="store_true", help="score: don't wait for every island")
    a = ap.parse_args()
    EXT = a.ext
    ns = [int(x) for x in a.n.split(",")]
    if a.cmd == "fit":
        cmd_fit(a.grid, ns)
    elif a.cmd == "predict":
        cmd_predict(a.grid, a.weights, a.reps, ns, a.out or os.path.join(OUT, a.grid + ".prediction.json"), a.pilot_islands)
    elif a.cmd == "score":
        cmd_score(a.grid.split(","), a.pred.split(","), a.skip, a.partial)
    else:
        cmd_sim(a.grid, a.theta, a.set, a.reps, ns, [int(x) for x in a.fit_n.split(",")] if a.fit_n else None)
