"""Made-up binaries (sim.py) through the whole of 3a-flux's path, full search. On the same light: conv (the design), flux (no depth
conversion), 3a's reader (its `joint` not run), Gaia alone.  inject_path.py SEED CPU_SECONDS OUT.csv   Claude Opus 5.6."""
import path3f as P, numpy as np, pandas as pd, sys, time, copy
from sim import make, R, N
from path3f import rel
seed, lim, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; r = np.random.default_rng(seed); rows = []; T0 = time.process_time(); k = int(r.integers(27)); real = N.solve; memo = {}
def solve(a, *x):
    key = (len(a), float(a[:, 1].sum()))
    if key not in memo: memo[key] = real(a.copy(), *x)
    return copy.deepcopy(memo[key])
N.solve = solve
while time.process_time() - T0 < lim:
    memo.clear(); v, g, o = make(k, r); k += 1; zf, z3 = P.reader(v, 'flux'), P.reader(v, '3a')
    for n, q in (('conv', P.star(zf, g, R, True)), ('flux', P.star(zf, g, R)), ('r3a', P.star(z3, g, R, joint=False)), ('gaia', P.star(None, g, R))):
        o.update({n + '_' + a: b for a, b in q.items()}); o[n + '_rel'] = rel(1 / q['period'], o['P']) if 'period' in q else 'none'; o[n + '_rel1'] = rel(1 / q['p1'], o['P']) if 'p1' in q else 'none'
    rows.append(o); pd.DataFrame(rows).to_csv(P.OUT + '/' + out, index=False)
D = pd.DataFrame(rows); two = lambda c: int(D[c].isin(['1/1', '1/2', '2/1']).sum()); print(len(D), 'signals, cpu', round(time.process_time() - T0))
for n in ('conv', 'flux', 'r3a', 'gaia'):
    w = D[D[n + '_route'] == 'witness']; j = D[D[n + '_route'] == 'joint']; ok = lambda X: int(X[n + '_rel'].isin(['1/1', '1/2', '2/1']).sum()); print(n, 'ASAS-SN alone up to two', two(n + '_rel1'), '| witness', len(w), 'up to two', ok(w), 'exact', int((w[n + '_rel'] == '1/1').sum()), '| joint', len(j), 'up to two', ok(j), 'exact', int((j[n + '_rel'] == '1/1').sum()))
pd.set_option('display.width', 250); print(D[['G', 'sn', 'own', 'P', 'd1', 'd2', 'gap', 'gin', 'conv_rel1', 'flux_rel1', 'r3a_rel1', 'conv_route', 'conv_rel', 'flux_rel', 'r3a_route', 'r3a_rel', 'gaia_rel']].round(2).to_string())
