"""Gaia alone by step 2's frozen joint search: how many come out sure, on the scored stars with under 60 ZTF readings. Margins only from stars already scored. Run from the repo root. Claude Opus 5.6."""
import json, numpy as np, pandas as pd, sys, os
sys.path.insert(0, os.path.abspath('sky')); from step2_run import features, features1, expit, fitted
S = 'runs/sky/step2/'; D = pd.concat([pd.read_parquet(S + f'scored-{n}.parquet').assign(s=n) for n in ('test', 'outside-tess-css', 'agree', 'known')], ignore_index=True); D = D[~D.theirs & (D.route == 'joint') & (D.nz < 60)].reset_index(drop=True); print(D.s.value_counts().to_dict())
X = features(D); r = np.random.default_rng(1).permutation(len(D)) % 10; p = np.zeros(len(D))
for f in range(10): p[r == f] = expit(X[r == f] @ fitted(X[r != f], D.two[r != f].astype(float), 2.))
D['p'] = p; print('ten-fold odds refitted on Gaia-only stars alone')
print(D.groupby(pd.cut(D.p, [0, .1, .3, .5, .7, .9, .95, 1])).agg(n=('two', 'size'), said=('p', 'mean'), two=('two', 'mean'), right=('right', 'mean')).round(3).to_string())
for s, d in D.groupby('s'): print(s, len(d), 'over 0.9:', round((d.p > .9).mean(), 3), 'right up to two there', round(d[d.p > .9].two.mean(), 3), '; all: said', round(d.p.mean(), 3), 'found', round(d.two.mean(), 3))
for m in (10, 20, 30, 50): d = D[(D.margin > m) & (D.period < 20) & (D.period > .5)]; print('margin over', m, 'period 0.5-20 d: share', round(len(d) / len(D), 3), 'up to two', round(d.two.mean(), 3), 'n', len(d))
