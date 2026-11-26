"""Per-word transition stats from E1 traces: why does a word win?

For every agent and round t >= 1 of one object: its word last round (w), whether that game matched, and its word now.
Per word: n said, keep|match, keep|fail, partner-adopt|fail (switched to the partner's word), and inflow (times
agents switched *to* it from a different word, and from which words). A winner that's rare as a first word must
have big inflow or keep|fail well above the others.

  python society/transitions.py RESULTS.jsonl OBJ [--n 32] [--top 12] [--tmax 5]  (rounds 0..tmax only)
"""
import collections, gzip, json, os, sys


def load(results, n_filter):
    rows = [json.loads(l) for l in open(results, encoding="utf-8") if l.strip()]
    tdir = os.path.join(os.path.dirname(results), "traces")
    for r in rows:
        if n_filter and r["n"] != n_filter:
            continue
        p = os.path.join(tdir, r["iid"] + ".json.gz")
        if os.path.exists(p):
            yield r, json.load(gzip.open(p, "rt", encoding="utf-8"))


def main(results, obj, n_filter, top, tmax=10**9):
    said = collections.Counter(); keep_m = collections.Counter(); m = collections.Counter()
    keep_f = collections.Counter(); f = collections.Counter(); adopt_f = collections.Counter()
    inflow = collections.Counter(); inflow_from = collections.defaultdict(collections.Counter)
    for r, tr in load(results, n_filter):
        prev = {}
        for t, rnd in enumerate(tr):
            if t > tmax:
                break
            now = {}
            for a, b, wa, wb in rnd[obj]:
                now[a] = (wa, wb); now[b] = (wb, wa)
            for ag, (w, theirs) in now.items():
                said[w] += 1
                if ag in prev:
                    pw, pt = prev[ag]
                    if pw == pt:
                        m[pw] += 1; keep_m[pw] += w == pw
                    else:
                        f[pw] += 1; keep_f[pw] += w == pw; adopt_f[pw] += w == pt
                    if w != pw:
                        inflow[w] += 1; inflow_from[w][pw] += 1
            prev = now
    print(f"object {obj}, n = {n_filter or 'all'}, rounds <= {tmax}")
    print(f"{'word':14s} {'said':>6s} {'keep|match':>11s} {'keep|fail':>10s} {'adopt|fail':>11s} {'inflow':>7s}  from")
    for w, c in said.most_common(top):
        km = keep_m[w] / m[w] if m[w] else float('nan')
        kf = keep_f[w] / f[w] if f[w] else float('nan')
        af = adopt_f[w] / f[w] if f[w] else float('nan')
        src = ", ".join(f"{x} {k}" for x, k in inflow_from[w].most_common(4))
        print(f"{w:14s} {c:6d} {km:6.2f} ({m[w]:4d}) {kf:5.2f} ({f[w]:4d}) {af:6.2f}      {inflow[w]:6d}  {src}")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(zip(a[2::2], a[3::2]))
    main(a[0], int(a[1]), int(opt.get("--n", 0)), int(opt.get("--top", 12)), int(opt.get("--tmax", 10**9)))
