import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet'); K['right'] = K.one
A = pd.concat([K.assign(s=0), T.assign(s=1)], ignore_index=True); A['noz'] = A.nz < 60; J = A[A.route == 'joint'].reset_index(drop=True); X = features(J).astype(float); y = J.two.to_numpy(float); z = J.noz.to_numpy(); s = J.s.to_numpy()
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return y * np.log(p) + (1 - y) * np.log(1 - p)
def pred(model, tr, te):
    if model == 'single': return np.minimum(expit(X[te] @ fitted(X[tr], y[tr], 2.)), .97)
    if model == 'plus term': Xa = np.column_stack([X, z]); return np.minimum(expit(Xa[te] @ fitted(Xa[tr], y[tr], 2.)), .97)
    if model == 'plus term and short': Xa = np.column_stack([X, z, z * X[:, 4]]); return np.minimum(expit(Xa[te] @ fitted(Xa[tr], y[tr], 2.)), .97)
    p = np.zeros(te.sum())
    for k in (True, False): m = z == k; p[m[te]] = np.minimum(expit(X[te & m] @ fitted(X[tr & m], y[tr & m], 2.)), .97)
    return p
r = np.random.default_rng(1221); out = {m: np.zeros(len(J)) for m in ('single', 'plus term', 'plus term and short', 'split')}; R = 20
for rep in range(R):
    f = r.integers(0, 10, len(J))
    for k in range(10):
        te = f == k
        for m in out: out[m][te] += ll(pred(m, ~te, te), y[te]) / R
print('10-fold cross-validated log likelihood (20 repeats), pooled development + test joint stars, n', len(J), '; with ZTF', (~z).sum(), ' Gaia only', z.sum())
for m, v in out.items(): print(f'  {m:22s} all {v.sum():8.1f}   with ZTF {v[~z].sum():8.1f}   Gaia only {v[z].sum():8.1f}   with ZTF & P<.5 {v[~z & (X[:, 4] > 0)].sum():6.1f}')
d = out['split'] - out['single']; print('split - single, per star with ZTF: mean', d[~z].mean().round(4), 'se', (d[~z].std() / np.sqrt((~z).sum())).round(4))
# train on test only, judge on dev (the only out-of-sample direction left), and the reverse
for tr_s, te_s in ((1, 0), (0, 1)):
    tr, te = s == tr_s, s == te_s; print(f'\ntrained on {"test" if tr_s else "dev"}, judged on {"test" if te_s else "dev"}:')
    for m in out: p = pred(m, tr, te); v = ll(p, y[te]); zz = z[te]; print(f'  {m:22s} all {v.sum():8.1f}   with ZTF {v[~zz].sum():8.1f} (said {p[~zz].mean():.3f} found {y[te][~zz].mean():.3f})   Gaia only {v[zz].sum():8.1f} (said {p[zz].mean():.3f} found {y[te][zz].mean():.3f})')
for k, nm in ((False, 'with ZTF'), (True, 'Gaia only')):
    m = z == k
    for h, sel in (('test', m & (s == 1)), ('dev+test', m)): print(nm, h, sel.sum(), np.round(fitted(X[sel], y[sel], 2.), 3).tolist())
