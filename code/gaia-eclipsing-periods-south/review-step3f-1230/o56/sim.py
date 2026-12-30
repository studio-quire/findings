"""Made-up binaries on the cadences of the stars to solve (step3f/pilot-target.ids), for the runs beside this. ASAS-SN's visits
keep their times, cameras and stated errors, Gaia's readings their times and errors; every real flux is thrown away. Periods and
depths are drawn together from OGLE's list as step 2's prior is (its northern stars); eclipse widths follow Kepler's law with 0.15
dex; the star's own share of ASAS-SN's light is 10^(-0.4 excess). Noise white: ASAS-SN the stated error times the scatter
measured in noise.py, Gaia the stated error plus 0.01 mag.   Claude Opus 5.6, 2026-12-30."""
import path3f as P, numpy as np, pandas as pd
from path3f import N, S3
from step2_draw import wanted
R = P.prior()
T = wanted(pd.read_parquet('table-public.parquet')); T = T[(T.sky == 'ogle') & T.ogle_id.notna()]
L = pd.read_parquet('labels.parquet', columns=['source_id', 'd1', 'd2']).set_index('source_id').reindex(T.source_id)
ok = (L.d1 > .05).to_numpy() & (T.ogle_period.to_numpy() < 60); PP, D1, D2 = T.ogle_period.to_numpy()[ok], L.d1.to_numpy()[ok], L.d2.fillna(0).to_numpy()[ok]
Q = pd.read_csv(P.OUT + '/noise.csv').set_index('id'); Q = Q[(Q.set == 'pilot-target') & Q.sn.notna() & (Q.core < 3)]
G, _ = S3.gaia_for(list(Q.index)); V = {i: P.visits(pd.read_csv(f'asassn/v3/{i}.csv', comment='#')) for i in Q.index}
def mags(t, Pd, t0, dd, s, gap):
    x = (t - t0) / Pd; b = lambda c: np.exp(-.5 * (((x - c + .5) % 1 - .5) / s) ** 2); return dd[0] * b(0) + dd[1] * b(gap)
def make(k, r):
    i = Q.index[k % len(Q)]; j = r.integers(len(PP)); Pd, d1, d2 = PP[j], D1[j], min(D2[j], D1[j]); s = min(.0303 * Pd ** (-2 / 3) * 10 ** r.normal(0, .15), .1)
    rnd = np.interp(np.log10(Pd), [.3, .7, 1., 1.5], [.93, .8, .6, .35]); gap = .5 if r.random() < rnd else r.uniform(.25, .75); t0 = r.random() * Pd
    own = min(1., 10 ** (-.4 * max(Q.excess[i], 0))); v = V[i].copy(); med = v.groupby(['camera', 'band']).f.transform('median').to_numpy()
    m = mags(v.t.to_numpy() - N.T0, Pd, t0, (1.05 * d1, .95 * d2), s, gap); v['f'] = med * (1 - own + own * 10 ** (-.4 * m)) + r.normal(0, 1, len(v)) * v.e.to_numpy() * Q.core[i]; v = v[med > 0]
    g = G[i].copy()
    for b, (a1, a2) in enumerate(((1, 1), (1.05, .95), (.95, 1.03))):
        u = g[:, 3] == b; g[u, 1] = mags(g[u, 0], Pd, t0, (a1 * d1, a2 * d2), s, gap) + r.normal(0, np.hypot(g[u, 2], .01))
    gin = int((mags(g[g[:, 3] == 0, 0], Pd, t0, (d1, d2), s, gap) > .3 * d1).sum())
    return v, g, dict(id=i, G=Q.G[i], sn=Q.sn[i], crowd=Q.crowd[i], own=own, P=Pd, d1=d1, d2=d2, s=s, gap=gap, ng=int((g[:, 3] == 0).sum()), gin=gin)
