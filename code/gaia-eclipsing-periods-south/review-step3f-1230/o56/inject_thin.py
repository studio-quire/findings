"""inject_path.py's question on more signals, with a thinned search so that it stays small: the scan covers the true orbital frequency,
its simple multiples and its daily aliases (a window of 60 / span about each) and 40 random blocks, 6% of the grid; 10 peaks are
refined, not 25. Noise has a sixteenth of the usual tries, so up to 2 ln 16 = 5.5 in chi2 too easy: an upper bound, checked against the
full search in inject_path.csv. The joint search is thinned alike.  inject_thin.py SEED CPU_SECONDS OUT.csv   Claude Opus 5.6."""
import path3f as P, numpy as np, pandas as pd, sys, time, copy
from sim import make, R, N
from path3f import rel
seed, lim, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; r = np.random.default_rng(seed); rows = []; T0 = time.process_time(); k = 0; real, grid = N.solve, N.grid; memo = {}; F = [1.]
MU = np.array([1/4, 1/3, 1/2, 2/3, 1, 3/2, 2, 3, 4])
def thin(span):
    g = grid(span); u = np.zeros(len(g), bool)
    for c in np.r_[F[0] * MU, F[0] + 1, abs(F[0] - 1), 2 * F[0] + 1, abs(2 * F[0] - 1), 2 * F[0] + 2, abs(2 * F[0] - 2), .5, 1, 2]: u |= np.abs(g - c) < 60 / span
    n = len(g) // 670
    for a in np.random.default_rng(int(F[0] * 1e6)).integers(0, len(g) - n, 40): u[a:a + n] = True
    return g[u]
N.grid = thin
def solve(a, *x):
    key = (len(a), float(a[:, 1].sum()))
    if key not in memo: memo[key] = real(a.copy(), 10)
    return copy.deepcopy(memo[key])
N.solve = solve
while time.process_time() - T0 < lim:
    memo.clear(); v, g, o = make(k, r); k += 1; F[0] = 1 / o['P']; zf, z3 = P.reader(v, 'flux'), P.reader(v, '3a')
    for n, q in (('conv', P.star(zf, g, R, True)), ('flux', P.star(zf, g, R)), ('r3a', P.star(z3, g, R, joint=False)), ('gaia', P.star(None, g, R))):
        o.update({n + '_' + a: b for a, b in q.items()}); o[n + '_rel'] = rel(1 / q['period'], o['P']) if 'period' in q else 'none'; o[n + '_rel1'] = rel(1 / q['p1'], o['P']) if 'p1' in q else 'none'
    rows.append(o); pd.DataFrame(rows).to_csv(P.OUT + '/' + out, index=False)
print(len(rows), 'signals, cpu', round(time.process_time() - T0))
