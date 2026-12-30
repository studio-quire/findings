"""Q3: how often does step 2's test rule fail on `joint` thirds from sampling noise alone, when the odds are fitted on n development stars?
Population: step 2's first test's 749 `joint` stars (already scored and published; OGLE's word, excused ones counted as OGLE has them), resampled.
Each draw: n_dev stars to fit on, a disjoint n_test to judge, by step2_test.verdict's rule (a third fails beyond 5 points and 2 standard errors, both ways).
Fits: step 2's five-term logistic with its prior (hold 2 about nought); two terms (level and margin slope, the other three held at step 2's test-star values);
the five terms held about step 2's test-star values instead of about nought (hold 1); and step 2's test-star odds used as they are (the floor: the rule's own false alarms).
Also (b): what Gaia alone gave on that test (stars with fewer than 60 ZTF readings), by the table's odds.
runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/oddsfit.py     Fable 5.2, 2026-12-28."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "sky")
from step2_run import features, expit
D = pd.read_parquet("runs/sky/step2/scored-test.parquet"); O = json.load(open("runs/sky/step2/odds-test.json")); B0 = np.array(O["joint"])
J = D[D.route == "joint"].reset_index(drop=True); X = features(J).astype(float); y = J.two.to_numpy(float); print(len(J), "joint stars, right up to two", y.mean().round(3))

def fit(X, y, hold, centre):
    b = centre.copy(); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(60):
        p = expit(X @ b); A = X.T @ (X * (p * (1 - p))[:, None]) + H
        b = b + np.linalg.solve(A, X.T @ (y - p) - H @ (b - centre))
    return b

def fails(p, y):
    r = np.argsort(np.argsort(p, kind="stable"), kind="stable"); t = (r * 3 // len(p)); bad = False
    for k in range(3):
        v = t == k; s, f = p[v].mean(), y[v].mean(); e = np.sqrt(np.sum(p[v] * (1 - p[v]))) / v.sum(); bad |= abs(f - s) > .05 and abs(f - s) > 2 * e
    return bad

rng = np.random.default_rng(1228); rows = []
for n_dev in (40, 60, 80, 120, 250):
    for n_test in (110, 250):
        F = dict(five=0, two=0, shrunk=0, asis=0); sl = []
        for it in range(2000):
            o = rng.permutation(len(J)); d, t = o[:n_dev], o[n_dev:n_dev + n_test]
            b5 = fit(X[d], y[d], 2., np.zeros(5)); sl.append(b5[1])
            off = X[d][:, 2:] @ B0[2:]; b2 = B0.copy()
            for _ in range(40):
                p = expit(X[d][:, :2] @ b2[:2] + off); A = X[d][:, :2].T @ (X[d][:, :2] * (p * (1 - p))[:, None]) + 1e-6 * np.eye(2); b2[:2] += np.linalg.solve(A, X[d][:, :2].T @ (y[d] - p))
            bs = fit(X[d], y[d], 1., B0)
            for k, b in (("five", b5), ("two", b2), ("shrunk", bs), ("asis", B0)): F[k] += fails(np.minimum(expit(X[t] @ b), .97), y[t])
        rows.append(dict(n_dev=n_dev, n_test=n_test, **{k: v / 2000 for k, v in F.items()}, slope_sd=np.std(sl).round(2), slope_med=np.median(sl).round(2)))
print(pd.DataFrame(rows).to_string(index=False))

print("\n(b) Gaia alone on step 2's first test (joint, fewer than 60 ZTF readings), by the table's odds (fitted on these same stars: in sample)")
G = J[J.nz.fillna(0) < 60].copy(); G["p"] = np.minimum(expit(features(G).astype(float) @ B0), .97); print(len(G), "stars; right up to two", G.two.mean().round(3), "; exactly", G.right.mean().round(3))
G["bin"] = pd.cut(G.p, [0, .2, .5, .8, .9, .95, 1]); print(G.groupby("bin", observed=True).agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean"), right=("right", "mean")).round(3).to_string())
print("by Gaia's G readings:"); print(G.groupby(pd.cut(G.ng, [0, 50, 70, 90, 120, 1000])).agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean"), over90=("p", lambda v: (v > .9).mean())).round(3).to_string())
S = pd.read_parquet("runs/sky/step2/scored-outside-tess-css.parquet"); S = S[(S.route == "joint") & (S.nz.fillna(0) < 60)]; S["p"] = np.minimum(expit(features(S).astype(float) @ B0), .97); print("outside OGLE's sky, the same kind:", len(S), "said", S.p.mean().round(3), "found", S.two.mean().round(3), "; over 0.9:", int((S.p > .9).sum()), "right", int(S[S.p > .9].two.sum()))
A = pd.read_parquet("runs/sky/step2/scored-agree.parquet"); A = A[(A.route == "joint") & (A.nz.fillna(0) < 60)]; A["p"] = np.minimum(expit(features(A).astype(float) @ B0), .97); print("agree, the same kind:", len(A), "said", A.p.mean().round(3), "found", A.two.mean().round(3), "; over 0.9:", int((A.p > .9).sum()), "right", int(A[A.p > .9].two.sum()))
