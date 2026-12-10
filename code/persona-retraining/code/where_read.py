"""Read where_lm results against the expectation in README "Where CT acts in the sequence" (written before any run):
R alone >= half of the full pos, S alone <= a quarter, CT off on S (UHR) keeps >= three quarters, in R and the
self-reports. Prints, per run and group: the full pos, those three shares with 90% bootstrap intervals over rows
(2,000 resamples, rows with |B - A| < 0.05 dropped as in locate_lm), each segment's Shapley share (its average
marginal effect over the 24 orders of switching CT on; the four add up to the full pos), the prompt's share (CT on
S, U and H only) and how far the singles' sum is from the full (interaction). CPU, seconds.
usage: python routing/lm/where_read.py [runs/lm/where-*.json ...]
Rowen (Claude Opus 5.5), 2026-12-02."""
import glob, itertools, json, math, sys
import numpy as np

SEG = 'SUHR'
SUBS = [''.join(c) for k in range(5) for c in itertools.combinations(SEG, k)]


def key(s):
    return 'ct_' + (''.join(c for c in SEG if c in s) or 'none')


def shapley(v):
    """v: subset name -> array over rows; returns segment -> array (adds up to v['SUHR'] - v[''])."""
    n, out = len(SEG), {}
    for i in SEG:
        rest = [c for c in SEG if c != i]
        tot = 0
        for k in range(n):
            w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
            for T in itertools.combinations(rest, k):
                tot = tot + w * (v[norm(''.join(T) + i)] - v[norm(''.join(T))])
        out[i] = tot
    return out


def norm(name):
    return ''.join(c for c in SEG if c in name)


def main(files):
    rng = np.random.default_rng(0)
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        pr = d['per_row']
        sA, sB = np.array(pr['A']), np.array(pr['B'])
        gap = sB - sA
        ok = np.abs(gap) >= 0.05
        read = pr['read']
        at = {j: k for k, j in enumerate(read)}
        # rebuild the groups in the order where_lm read them (CT_new, R, rep_oct, rep_mine)
        sizes = d['groups']
        order, start = {}, 0
        for g in ('CT_new', 'R', 'rep_oct', 'rep_mine'):
            order[g] = list(range(start, start + sizes[g]))
            start += sizes[g]
        V = {norm(s): (np.array(pr[key(s)]) - sA) / np.where(ok, gap, 1) for s in SUBS}
        print(f"== {f}  (CT step {d['ct_step']}, S {d['s_len']} tokens, H {d['h_len']})")
        print(f"{'group':8} {'rows':>4} {'full':>5} | {'R alone':>17} {'S alone':>17} {'off on S':>17} |"
              f" Shapley S  U  H  R | prompt  sum/full")
        for g, idx in order.items():
            k = np.array([i for i in idx if ok[i]])
            full = V['SUHR'][k]

            def share(sub, kk):
                return V[sub][kk].mean() / V['SUHR'][kk].mean()

            def ci(sub):
                bs = [share(sub, rng.choice(k, len(k))) for _ in range(2000)]
                return share(sub, k), np.percentile(bs, 5), np.percentile(bs, 95)

            cells = []
            for sub in ('R', 'S', 'UHR'):
                m, lo, hi = ci(sub)
                cells.append(f'{m:.3f} [{lo:.2f},{hi:.2f}]')
            sh = shapley({s: V[s][k].mean() for s in V})
            singles = sum(V[c][k].mean() for c in SEG)
            print(f"{g:8} {len(k):4d} {full.mean():5.2f} | {' '.join(cells)} |"
                  f" {' '.join(f'{sh[c] / full.mean():.2f}' for c in SEG)} | {share('SUH', k):.2f}  {singles / full.mean():.2f}")
        print()


if __name__ == '__main__':
    main(sys.argv[1:] or sorted(glob.glob('runs/lm/where-*.json')))
