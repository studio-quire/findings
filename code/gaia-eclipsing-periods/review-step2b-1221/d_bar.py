"""Review 2b: Gaia's ratio (own correlation over the best of the null) for the found orbit and OGLE's three, on the development disagreements ZTF backs by more than 50: how the bar of 1.1 decides.
Also: readings fetched twice in lc/step2, and what rule 1's mark means for sets of different sizes. Run from runs/sky with PYTHONPATH=../../sky."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from multiprocessing import Pool
import glob
import numpy as np, pandas as pd
import newp as N, step2_test as T
from scipy.stats import binom

def ratios(j):
    i, oid, found, known, z, g = j; a = T.flattened(z, found); lead, fit = T.lead(a, found, known); orbit = lambda r: dict(freq=r[1][0], c1=r[1][1], s1=r[1][2], c2=r[1][3], s2=r[1][4], d1=r[2][0], d2=r[2][1], w1=r[2][2], w2=r[2][3], start=a['start'])
    w = [N.witness(orbit(r), g, bar=1.1) for r in fit]; return dict(ogle_id=oid, found=found, known=known, ztf=lead, **{k: w[n]['ratio'] for n, k in enumerate(('r_found', 'r_known', 'r_half', 'r_double'))}, corr_found=w[0]['corr'])

if __name__ == '__main__':
    from load import load
    S = pd.read_parquet('step2/scored-known.parquet'); W = S[~S.two & (S.ztf > 50)]; G = load('lc/step2'); J = [(r.source_id, r.ogle_id, r.period, r.known, np.load(f'ztf/{r.source_id}.npz')['a'], G[r.source_id]) for r in W.itertuples()]
    with Pool(3) as p: R = pd.DataFrame(p.map(ratios, J)).merge(W[['ogle_id', 'route', 'own', 'said', 'theirs', 'why']], on='ogle_id')
    R['best3'] = R[['r_known', 'r_half', 'r_double']].max(1); pd.set_option('display.width', 250); print(R.sort_values('best3').round(3).to_string(index=False))
    for bar in (1.0, 1.05, 1.1, 1.2, 1.3, 1.5): print('bar', bar, ': excused by (ii) alone', int(((R.r_found > bar) & (R.corr_found > .15) & (R.best3 <= bar) & ~(R.own < -10)).sum()), 'of', len(R))
    D = pd.concat([pd.read_csv(f, usecols=['source_id', 'g_obs_time']) for f in sorted(glob.glob('lc/step2/part-*.csv'))]); D = D[D.g_obs_time.notna()]; print('\nlc/step2: rows', len(D), 'stars', D.source_id.nunique(), 'rows that repeat a star and time', int(D.duplicated().sum()))
    print("\nrule 1 (at least 97% right among Gaia's yes) if the truth is exactly as stated or better:")
    for n in (900, 300, 140):
        k = int(np.floor(.03 * n)); print(f'  {n} stars: fails with more than {k} wrong; chance of failing at a true 98%: {1 - binom.cdf(k, n, .02):.3f}, at 99%: {1 - binom.cdf(k, n, .01):.3f}, at 99.7%: {1 - binom.cdf(k, n, .003):.4f}; chance of passing at a true 95%: {binom.cdf(k, n, .05):.3f}')
