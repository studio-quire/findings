"""oddsfit.py's question for two more ways: only the level refitted (step 2's test-star slope and terms kept), and the same rule judged on halves instead of thirds.
Same population and rule. Fable 5.2, 2026-12-28."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "sky")
from step2_run import features, expit
D = pd.read_parquet("runs/sky/step2/scored-test.parquet"); B0 = np.array(json.load(open("runs/sky/step2/odds-test.json"))["joint"])
J = D[D.route == "joint"].reset_index(drop=True); X = features(J).astype(float); y = J.two.to_numpy(float)
def fit5(X, y):
    b = np.zeros(5); H = np.diag(np.r_[1e-6, np.full(4, .25)])
    for _ in range(60): p = expit(X @ b); b = b + np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + H, X.T @ (y - p) - H @ b)
    return b
def level(X, y):
    o = X @ B0; c = 0.
    for _ in range(40): p = expit(o + c); c += np.sum(y - p) / max(np.sum(p * (1 - p)), 1e-9)
    b = B0.copy(); b[0] += c; return b
def fails(p, y, parts):
    r = np.argsort(np.argsort(p, kind="stable"), kind="stable"); t = r * parts // len(p); bad = False
    for k in range(parts):
        v = t == k; s, f = p[v].mean(), y[v].mean(); e = np.sqrt(np.sum(p[v] * (1 - p[v]))) / v.sum(); bad |= abs(f - s) > .05 and abs(f - s) > 2 * e
    return bad
rng = np.random.default_rng(1229); rows = []
for n_dev in (40, 60, 80, 120):
    for n_test in (60, 110):
        F = dict(five_thirds=0, level_thirds=0, asis_thirds=0, five_halves=0, level_halves=0, asis_halves=0)
        for it in range(2000):
            o = rng.permutation(len(J)); d, t = o[:n_dev], o[n_dev:n_dev + n_test]
            for k, b in (("five", fit5(X[d], y[d])), ("level", level(X[d], y[d])), ("asis", B0)):
                p = np.minimum(expit(X[t] @ b), .97); F[k + "_thirds"] += fails(p, y[t], 3); F[k + "_halves"] += fails(p, y[t], 2)
        rows.append(dict(n_dev=n_dev, n_test=n_test, **{k: v / 2000 for k, v in F.items()}))
print(pd.DataFrame(rows).to_string(index=False))
