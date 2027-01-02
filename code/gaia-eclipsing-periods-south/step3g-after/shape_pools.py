"""Part 5 after the failure: the full shape form (frozen columns, plane held at its frozen value, + log sigma1, off-centre,
impossible), fitted on development ONLY, looked at on the scored pools: each pool's logit offset, the middle band and the
top group by pool. A diagnosis after the test (the pools are seen), for the addendum's expectations; not a test.
  runs/venv-sky/Scripts/python.exe -I sky/step3g-after/shape_pools.py      (from the repo root; light)
Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import step3g_dev as V
import step3g_odds as Q
from step2_run import expit
frozen = Q.load("step3g/odds.json"); PLANE = frozen["f"][7]

def fit_off(X, y, off, hold):
    b = np.zeros(X.shape[1]); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(60):
        p = expit(X @ b + off); A = X.T @ (X * (p * (1 - p))[:, None]) + H; b = b + np.linalg.solve(A, X.T @ (y - p) - H @ b)
    return b
def X_s(D):
    Xf = Q.X_f(D); ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    return np.c_[np.delete(Xf, 7, axis=1), np.log(np.clip(D.sigma1.to_numpy(float), 1e-3, .12)), ecc, lost > 1.05].astype(float), PLANE * Xf[:, 7]
def offset(f, y):
    lf = Q.lf(f)
    try: o = brentq(lambda c: (expit(lf + c) - y).sum(), -10, 10)
    except ValueError: return np.nan, np.nan
    p = expit(lf + o); return o, 1 / np.sqrt((p * (1 - p)).sum())

D = V.rows(); F = D[D.fit].reset_index(drop=True)
X, off = X_s(F); b = fit_off(X, F.two.to_numpy(float), off, Q.HOLD)
P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs].copy()
P["field"] = np.where(P.ogle_id.str.contains("-LMC-|-SMC-"), "Clouds", "bulge/disk")
Xp, offp = X_s(P); P["f2"] = np.minimum(expit(Xp @ b + offp), Q.CAP_TWO)
W = P[~P.agreeing]
print("DR4-wrong answers: logit offset of found from f (frozen f, then the shape form fitted on development alone)")
for nm, g in [("all", W)] + list(W.groupby("set")) + [(f"pool_edge {k}", v) for k, v in W[W.set == "pool_edge"].groupby("field")]:
    o1, e1 = offset(g.f.to_numpy(), g.two.to_numpy(float)); o2, e2 = offset(g.f2.to_numpy(), g.two.to_numpy(float))
    print(f"  {nm:22s} n {len(g):5d}  frozen f {g.f.mean():.3f} -> {o1:+.2f} +- {e1:.2f}   shape f {g.f2.mean():.3f} -> {o2:+.2f} +- {e2:.2f}   found {g.two.mean():.3f}")
print("\nDR4-wrong answers by band of f, shape form, by pool (n, said, found):")
W = W.assign(fb=pd.cut(W.f2, [0, .2, .4, .6, .8, .9, 1]))
print(W.pivot_table(index="fb", columns="set", values=["f2", "two"], aggfunc="mean", observed=True).round(3).to_string())
print(W.pivot_table(index="fb", columns="set", values="two", aggfunc="size", observed=True).to_string())
print("\nf 0.9 or more (DR4-wrong answers), shape form, by pool and ratio:")
W = W.assign(at=Q.at_ratio(W))
print(W[W.f2 >= .9].groupby(["set", "at"]).agg(n=("two", "size"), said=("f2", "mean"), found=("two", "mean")).round(3).to_string())
print(f"\nshare of DR4-wrong answers at f 0.9 or more: frozen {(W.f >= .9).mean():.3f}, shape {(W.f2 >= .9).mean():.3f}; "
      f"found there {W[W.f >= .9].two.mean():.3f}, {W[W.f2 >= .9].two.mean():.3f}; up to two in all {W.two.sum()}")

# Fable's at-ratio answers over 8 d, and the top group by found period, under the shape form (all answers, both kinds)
A = P.copy(); A["at"] = Q.at_ratio(A); A["long"] = A.period > 8
print("\nDR4-wrong answers at f 0.9 or more by ratio and found period over 8 d (frozen f, then the shape form):")
for col in ("f", "f2"):
    g = A[~A.agreeing & (A[col] >= .9)]
    print(f"  {col}: " + "; ".join(f"{'at' if a else 'not at'} ratio, {'over' if l else 'under'} 8 d: {len(v)} said {v[col].mean():.3f} found {v.two.mean():.3f}"
                              for (a, l), v in g.groupby(["at", "long"])))
