import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit, CAP1
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet'); K['right'] = K.one
def X1(D, inter):
    X = features1(D).astype(float); return np.column_stack([X, X[:, 1] * X[:, 2]]) if inter else X
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return y * np.log(p) + (1 - y) * np.log(1 - p)
Tt, Kt = T[T.two], K[K.two]
for inter in (False, True):
    b = fitted(X1(Tt, inter), Tt.right.to_numpy(float), 2.); print('interaction' if inter else 'as fixed', np.round(b, 3).tolist())
    for nm, D in (('test in sample', Tt), ('development out of sample', Kt)):
        p = np.minimum(expit(X1(D, inter) @ b), CAP1); v = ll(p, D.right.to_numpy(float)); w = (D.route == 'witness').to_numpy(); mid = w & (D.share >= .8).to_numpy() & (D.share < .999).to_numpy(); lowj = ~w & (D.share < .95).to_numpy()
        print(f'   {nm:26s} loglik {v.sum():8.1f}  witness {v[w].sum():7.1f} joint {v[~w].sum():7.1f} | witness share .8-.999: n {mid.sum()} said {p[mid].mean():.3f} found {D.right[mid].mean():.3f} | joint share <.95: n {lowj.sum()} said {p[lowj].mean():.3f} found {D.right[lowj].mean():.3f}')
# 10-fold cv on test
r = np.random.default_rng(5); y = Tt.right.to_numpy(float); tot = {False: 0., True: 0.}
for rep in range(20):
    f = r.integers(0, 10, len(Tt))
    for k in range(10):
        for inter in tot: X = X1(Tt, inter); tot[inter] += ll(np.minimum(expit(X[f == k] @ fitted(X[f != k], y[f != k], 2.)), CAP1), y[f == k]).sum() / 20
print('cv loglik on test: as fixed', round(tot[False], 1), ' with interaction', round(tot[True], 1))
