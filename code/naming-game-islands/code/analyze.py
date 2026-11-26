"""E1 analysis: do islands agree more or less than individuals?

python society/analyze.py runs/society/<exp>/results.jsonl [--settled 0.8]

Per object and n:
  S_ind  chance two independent individuals' first words match (all first-round words, all islands of that n...
         pooled over n too, since first words come from empty memory and don't depend on n)
  S_pop  chance two independent islands end on the same convention (unbiased: sum k(k-1) / M(M-1)), settled
         islands only; unsettled share reported
  mode?  share of settled islands whose convention is the individual mode
Bootstrap over islands gives a 90% interval for S_pop and S_ind.
"""
import argparse, collections, json, random


def simpson(counts):
    m = sum(counts.values())
    if m < 2:
        return float("nan")
    return sum(k * (k - 1) for k in counts.values()) / (m * (m - 1))


def boot(items, f, reps=500, rng=random.Random(0)):
    vals = sorted(f([rng.choice(items) for _ in items]) for _ in range(reps))
    vals = [v for v in vals if v == v]
    if not vals:
        return (float("nan"), float("nan"))
    return vals[int(0.05 * len(vals))], vals[int(0.95 * len(vals)) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--settled", type=float, default=0.8)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.results, encoding="utf-8") if l.strip()]
    k = len(rows[0]["objects"])
    ns = sorted({r["n"] for r in rows})
    print(f"{len(rows)} islands; n = {ns}; {k} objects; model {rows[0]['model']}, prompt {rows[0]['prompt']}")
    for j in range(k):
        first = collections.Counter(w for r in rows for w in r["objects"][j]["first"])
        mode = first.most_common(1)[0][0]
        firsts = [w for r in rows for w in r["objects"][j]["first"]]
        s_ind = simpson(first)
        lo, hi = boot(firsts, lambda xs: simpson(collections.Counter(xs)))
        print(f"\nobject {j}: individual mode '{mode}' ({first[mode] / len(firsts):.2f}), "
              f"S_ind {s_ind:.3f} [{lo:.3f}, {hi:.3f}], {len(first)} distinct first words")
        for n in ns:
            isl = [r["objects"][j] for r in rows if r["n"] == n]
            sett = [o["top"] for o in isl if o["share"] >= a.settled]
            conv = collections.Counter(sett)
            s = simpson(conv)
            lo, hi = boot(sett, lambda xs: simpson(collections.Counter(xs))) if len(sett) > 1 else (s, s)
            print(f"  n={n:3d}: {len(isl)} islands, settled {len(sett) / len(isl):.2f}, S_pop {s:.3f} "
                  f"[{lo:.3f}, {hi:.3f}], mode-share {conv[mode] / max(1, len(sett)):.2f}, "
                  f"top: " + ", ".join(f"{w} {c}" for w, c in conv.most_common(4)))


if __name__ == "__main__":
    main()
