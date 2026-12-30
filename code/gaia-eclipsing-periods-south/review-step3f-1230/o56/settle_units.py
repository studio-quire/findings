"""Question 1, the settle stage alone (cheap, so many signals): each made-up binary's right orbit handed to settle(), which picks among it, its half and
its double. mixed: ASAS-SN linear, Gaia magnitudes (the design). allflux: both linear, the conversion inside lnprior. r3a: 3a's
reader. Also the depth the table would print against the one put in.  settle_units.py SEED CPU_SECONDS   Claude Opus 5.6."""
import sys, time, numpy as np, pandas as pd, path3f as P
from sim import make, R, N
r = np.random.default_rng(int(sys.argv[1])); lim = float(sys.argv[2]); rows = []; k = 0; t0 = time.process_time(); W = {1: '1/1', 2: '1/2', .5: '2/1'}
def conv_prior(C, R_, scale=1.): return P.LNP(P.convert(dict(cand=C.copy()))['cand'], R_, scale)
while time.process_time() - t0 < lim:
    v, g, o = make(k, r); k += 1; f = 1 / o['P']; zf, z3 = P.reader(v, 'flux'), P.reader(v, '3a'); gf = g.copy(); gf[:, 1] = -P.K * (10 ** (-.4 * g[:, 1]) - 1); gf[:, 2] = g[:, 2] * 10 ** (-.4 * g[:, 1])
    for n, (gg, z, pr) in dict(mixed=(g, zf, P.LNP), allflux=(gf, zf, conv_prior), r3a=(g, z3, P.LNP)).items():
        if z is None or len(z) < 60: o[n] = 'none'; continue
        N.lnprior = pr; s, S = N.settle(dict(freq=f), gg, z, R); N.lnprior = P.LNP; q = s['freq'] / f; o[n] = min(W, key=lambda m: abs(np.log(q / m))); d = max(s['d1'], s['d2']); o[n + '_d'] = float(P.todmag(d, 0)[0]) if n == 'allflux' else d; o[n + '_share'] = s['share']
    rows.append(o)
D = pd.DataFrame(rows); D.to_csv(P.OUT + '/settle_units.csv', index=False); U = ('mixed', 'allflux', 'r3a'); print(len(D), 'signals')
def show(X, t): print(f'{t:28s}', len(X), {n: round(float((X[n] == 1).mean()), 3) for n in U}, 'depth found/put in, median and quartiles', {n: (X[n + '_d'] / X.d1)[X[n] == 1].quantile([.25, .5, .75]).round(2).tolist() for n in U})
show(D, 'all'); show(D[D.own > .7], 'own light over 0.7'); show(D[D.own < .5], 'own light under 0.5'); show(D[D.d1 > .7], 'deeper than 0.7'); show(D[D.d1 < .4], 'under 0.4'); show(D[D.gin <= 2], '2 or fewer G in eclipse'); show(D[D.gin > 2], 'more than 2')
print('mixed right, allflux wrong', int(((D.mixed == 1) & (D.allflux != 1)).sum()), '; the other way', int(((D.mixed != 1) & (D.allflux == 1)).sum()), '; cpu', round(time.process_time() - t0))
