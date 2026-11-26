"""Tie-break preference: which of two words does a speaker pick when its memory mentions both equally often?

A tie memory: the speaker's last H games about the object mention X and Y the same number of times (both > 0, mine
and theirs counted). P(next = X) - P(next = Y) over those decisions is the raw tie preference. It's measured in the
runs the winners came from, so each output controls for something that could fake it where X is rising:
  balanced     the difference averaged over the four last-game types (X X, Y Y, X Y, Y X as mine, theirs) with >= 10
               decisions, each weighted equally (the newest game leans X)
  early        raw, rounds 1-10 only (before most islands are decided)
  Y newer      ties where Y's mentions are the more recent on average (memory position)
  partners said Y more / X more   the two splits by whose mentions they are; in a tie, partners saying Y more means
               the speaker said X more, so one split carries loyalty and the other imitation; "mean of the two" cancels
               them if they're symmetric
  even         the speaker's own mentions of X and Y equal, and so its partners' (neither loyalty nor imitation applies)
  even and Y newer   the strictest: even, and Y the more recent

Cases are picked mechanically per grid and object at n = 32: W1 and W2 lead the most and second most islands
(commonest word of the last five rounds); a case counts if W2 leads >= 3 of them and the pair has >= 50 tie memories.
With --rival early (the rule since 2026-11-16): W = the word leading the most islands, R = the word said most in rounds
1-5 other than W. If W isn't the early leader itself it's an invader, and the claim is that it wins its tie-breaks
against R (balanced > 0); incumbents (W leads early) are reported apart, as they can win on numbers alone.

  python society/tiebreak.py runs/society/<exp> [...] [--n 32] [--rival top2|early] [--pairs OBJ:X,Y ...]
"""
import argparse, collections, gzip, json, os

H = 5


def load(run, n):
    rows = [json.loads(l) for l in open(os.path.join(run, "results.jsonl"), encoding="utf-8") if l.strip()]
    out = []
    for r in rows:
        p = os.path.join(run, "traces", r["iid"] + ".json.gz")
        if r["n"] == n and os.path.exists(p):
            with gzip.open(p, "rt", encoding="utf-8") as f:
                out.append(json.load(f))
    return out


def leads(traces, obj):
    c = collections.Counter()
    for tr in traces:
        tail = collections.Counter()
        for rnd in tr[-5:]:
            for a, b, wa, wb in rnd[obj]:
                tail[wa] += 1; tail[wb] += 1
        c[tail.most_common(1)[0][0]] += 1
    return c


def ties(traces, obj, X, Y):
    """Counters of next word ('X', 'Y', 'o') for tie memories: by last-game type, early (rounds 1-10), and by which
    word's mentions are the more recent on average ('Xnew', 'Ynew', 'same')."""
    by_last = collections.defaultdict(collections.Counter)
    early = collections.Counter()
    by_rec = collections.defaultdict(collections.Counter)
    lab = lambda w: "X" if w == X else "Y" if w == Y else "o"
    for tr in traces:
        mem = collections.defaultdict(list)
        for t, rnd in enumerate(tr):
            for a, b, wa, wb in rnd[obj]:
                for ag, w in ((a, wa), (b, wb)):
                    m = mem[ag]
                    if not m:
                        continue
                    kx = sum((u == X) + (v == X) for u, v in m)
                    ky = sum((u == Y) + (v == Y) for u, v in m)
                    if kx == ky and kx > 0:
                        by_last[lab(m[-1][0]) + lab(m[-1][1])][lab(w)] += 1
                        px = sum(i * ((u == X) + (v == X)) for i, (u, v) in enumerate(m))
                        py = sum(i * ((u == Y) + (v == Y)) for i, (u, v) in enumerate(m))
                        by_rec["Xnew" if px > py else "Ynew" if py > px else "same"][lab(w)] += 1
                        tx = sum(v == X for u, v in m); ty = sum(v == Y for u, v in m)
                        by_rec["Ytheirs" if ty > tx else "Xtheirs" if tx > ty else "eqtheirs"][lab(w)] += 1
                        if tx == ty and py > px:
                            by_rec["eq_Ynew"][lab(w)] += 1
                        if t <= 10:
                            early[lab(w)] += 1
            for a, b, wa, wb in rnd[obj]:
                mem[a].append((wa, wb)); mem[b].append((wb, wa))
                del mem[a][:-H]; del mem[b][:-H]
    return by_last, early, by_rec


def diff(c):
    tot = sum(c.values())
    return (c["X"] - c["Y"]) / tot if tot else float("nan")


def case(traces, obj, X, Y):
    by_last, early, by_rec = ties(traces, obj, X, Y)
    allc = collections.Counter()
    for c in by_last.values():
        allc.update(c)
    types = [k for k in ("XX", "YY", "XY", "YX") if sum(by_last[k].values()) >= 10]
    bal = sum(diff(by_last[k]) for k in types) / len(types) if types else float("nan")
    return sum(allc.values()), diff(allc), bal, len(types), diff(early), sum(early.values()), by_last, by_rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--pairs", nargs="*", default=[], help="OBJ:X,Y, instead of the mechanical W1, W2")
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--rival", choices=("top2", "early"), default="top2")
    ap.add_argument("--save", help="write the cases and their numbers to this JSON (tieprobe.py reads it)")
    a = ap.parse_args()
    tally = collections.Counter()
    saved = []
    for run in a.runs:
        trs = load(run, a.n)
        if not trs:
            continue
        name = os.path.basename(os.path.normpath(run))
        print(f"== {name}: {len(trs)} islands at n = {a.n}")
        nobj = len(trs[0][0])
        specs = []
        if a.pairs:
            for p in a.pairs:
                o, xy = p.split(":"); x, y = xy.split(","); specs.append((int(o), x, y, None))
        elif a.rival == "early":
            for o in range(nobj):
                w, kw = leads(trs, o).most_common(1)[0]
                ec = collections.Counter()
                for tr in trs:
                    for rnd in tr[1:6]:
                        for x1, y1, wa, wb in rnd[o]:
                            ec[wa] += 1; ec[wb] += 1
                el = ec.most_common(1)[0][0]
                r = el if el != w else ec.most_common(2)[1][0]
                specs.append((o, w, r, ("invader" if el != w else "incumbent", kw)))
        else:
            for o in range(nobj):
                ld = leads(trs, o).most_common()
                if len(ld) < 2:
                    print(f"  object {o}: {ld[0][0]} leads all {ld[0][1]}, no second"); continue
                (x, kx), (y, ky) = ld[0], ld[1]
                specs.append((o, x, y, (kx, ky)))
        for o, x, y, k in specs:
            tot, raw, bal, nt, ear, ne, by_last, by_rec = case(trs, o, x, y)
            if a.rival == "early":
                counted = tot >= 50
                kk = f" ({k[0]}, leads {k[1]})"
            else:
                counted = a.pairs or (k[1] >= 3 and tot >= 50)
                kk = f" leads {k[0]}/{k[1]}" if k else ""
            tag = "" if counted else "  (not counted)"
            yn = by_rec["Ynew"]; nyn = sum(yn.values())
            yt = by_rec["Ytheirs"]; nyt = sum(yt.values())
            xt = by_rec["Xtheirs"]; nxt_ = sum(xt.values())
            et = by_rec["eqtheirs"]; net = sum(et.values())
            sym = (diff(yt) + diff(xt)) / 2 if nyt >= 30 and nxt_ >= 30 else float("nan")
            ey = by_rec["eq_Ynew"]; ney = sum(ey.values())
            print(f"  object {o}: {x} vs {y}{kk}: ties {tot}, raw {raw:+.2f}, balanced {bal:+.2f} ({nt} types), "
                  f"early {ear:+.2f} ({ne}), {y} newer {diff(yn):+.2f} ({nyn}), partners said {y} more {diff(yt):+.2f} ({nyt}), "
                  f"{x} more {diff(xt):+.2f} ({nxt_}), mean of the two {sym:+.2f}, mine and theirs even {diff(et):+.2f} ({net}), even and {y} newer {diff(ey):+.2f} ({ney}){tag}")
            if counted and k and k[0] == "invader" and nyn >= 30:
                tally["invader, R newer: " + ("W preferred" if diff(yn) > 0 else "R preferred")] += 1
            if counted and k and k[0] == "invader" and sym == sym:
                tally["invader, mean of the two splits: " + ("W preferred" if sym > 0 else "R preferred")] += 1
            if counted and k and k[0] == "invader" and net >= 30:
                tally["invader, mine and theirs even: " + ("W preferred" if diff(et) > 0 else "R preferred")] += 1
            saved.append({"grid": name, "obj": o, "W": x, "R": y, "kind": k[0] if k else None,
                          "leads": k[1] if k else None, "ties": tot, "counted": bool(counted),
                          "even": round(diff(et), 4) if net else None, "even_n": net,
                          "even_Rnewer": round(diff(ey), 4) if ney else None, "even_Rnewer_n": ney,
                          "mean_splits": round(sym, 4) if sym == sym else None})
            if counted and k and k[0] == "invader" and ney >= 30:
                tally["invader, even and R newer: " + ("W preferred" if diff(ey) > 0 else "R preferred")] += 1
            if counted and k and k[0] == "incumbent" and sym == sym:
                tally["incumbent, mean of the two splits: " + ("W preferred" if sym > 0 else "R preferred")] += 1
            if a.detail:
                for t in ("XX", "YY", "XY", "YX"):
                    c = by_last[t]; s = sum(c.values())
                    if s:
                        print(f"      last {t}: {s:5d}  X {c['X']/s:.2f}  Y {c['Y']/s:.2f}")
            if counted and bal == bal:
                kind = k[0] + ": " if a.rival == "early" else ""
                tally[kind + ("W preferred" if bal > 0 else "R preferred")] += 1
    if tally:
        print("tally (balanced):", dict(tally))
    if a.save:
        with open(a.save, "w", encoding="utf-8") as f:
            json.dump({"rule": "--rival early, n = %d" % a.n, "cases": saved}, f, indent=1)
        print(f"saved {len(saved)} cases to {a.save}")


if __name__ == "__main__":
    main()
