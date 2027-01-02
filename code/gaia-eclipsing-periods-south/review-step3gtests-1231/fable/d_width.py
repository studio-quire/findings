"""Fable 5.2, 12-31: (1) OGLE's readings for every pool answer (cached files only, no network): is the edge pool's
shortfall where OGLE's own data are thin? (2) the fitted eclipse width sigma1 (phase units, the search's own column):
does it carry what the pools disagree on? Diagnostics on the scored rows; not the design's refit.
Run from the repo root after a_reproduce.py."""
import sys, os
import numpy as np, pandas as pd
from scipy.optimize import minimize
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
C = pd.read_parquet("sky/review-step3gtests-1231/fable/C.parquet")
lg = lambda p: np.log(p / (1 - p)); ex = lambda x: 1 / (1 + np.exp(-x))
se = lambda p: np.sqrt(np.sum(p * (1 - p))) / len(p)
def nread(i):
    for d in ("ogle_lc", "ogle_lc3"):
        p = f"runs/sky/{d}/{i}.npy"
        if os.path.exists(p): return len(np.load(p))
    return -1
C["ogle_n"] = [nread(i) for i in C.ogle_id]
print("1. OGLE's readings a star (file length; -1 = no cached file):")
print(C.groupby("set").ogle_n.describe(percentiles=[.05, .25, .5]).round(0).to_string())
def line(v, lab, col="p_two"):
    if len(v) == 0: return
    d = v[col].mean() - v.two.mean(); s = se(v[col].to_numpy())
    print(f"  {lab:46s} n {len(v):5d} said {v[col].mean():.3f} found {v.two.mean():.3f} gap {d:+.3f} ({d/s:+.1f} se)")
for s in ("pool_edge", "pool_disk"):
    D = C[C.set == s]
    for k, v in D.groupby(pd.cut(D.ogle_n, [-2, 60, 120, 200, 400, 1e5]), observed=True): line(v, f"{s}, OGLE readings {k}")
    T = D[D.p_two >= .9]
    for k, v in T.groupby(pd.cut(T.ogle_n, [-2, 120, 1e5]), observed=True): line(v, f"{s} top, OGLE readings {k}")
E = C[C.set == "pool_edge"]
for k, v in E.groupby(["cloud", pd.cut(E.ogle_n, [-2, 120, 1e5])], observed=True): line(v, f"edge {k}")

print("\n2. sigma1 (eclipse width, phase) on DR4-wrong answers not at the ratio: f against found")
W = C[~C.agreeing & ~C.at_ratio].copy()
bins = [0, .003, .005, .008, .012, .02, .2]
W["sb"] = pd.cut(W.sigma1, bins)
t = W.groupby(["sb", "set"], observed=True).agg(n=("two", "size"), said=("f", "mean"), found=("two", "mean")).round(3); t["gap"] = (t.said - t.found).round(3)
print(t.unstack(1).to_string())
print("\n   the same on every answer at the ratio (DR4-wrong):")
R = C[~C.agreeing & C.at_ratio].copy(); R["sb"] = pd.cut(R.sigma1, bins)
t = R.groupby(["sb", "set"], observed=True).agg(n=("two", "size"), said=("f", "mean"), found=("two", "mean")).round(3); print(t.unstack(1).to_string())
print("\n   sigma1 times period (width in days) and sigma1 by set, medians:")
print(W.assign(wd=W.sigma1 * W.period).groupby("set").agg(sigma1=("sigma1", "median"), width_d=("wd", "median"), share_narrow=("sigma1", lambda s: (s < .005).mean())).round(4).to_string())
W["pb"] = pd.cut(W.period, [0, 1, 2, 4, 8, 1e4])
t = W[W.sigma1 < .005].groupby(["pb", "set"], observed=True).agg(n=("two", "size"), said=("f", "mean"), found=("two", "mean")).round(3); print("\n   narrow (sigma1 < 0.005) by found period:\n" + t.unstack(1).to_string())

print("\n3. Do the pools still disagree once the width is in? logit(two) = logit f + pool offsets [+ b log sigma1], DR4-wrong, not at the ratio")
x0 = lg(np.clip(W.f.to_numpy(), .01, .99)); y = W.two.to_numpy(float)
S = np.column_stack([(W.set == s).to_numpy(float) for s in ("pool_disk", "pool_clouds", "pool_edge")])
ls = np.log(np.clip(W.sigma1.to_numpy(), 5e-4, .2)); ls = ls - ls.mean()
def fit(X):
    nll = lambda t: -np.sum(y * np.log(np.clip(ex(x0 + X @ t), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(x0 + X @ t), 1e-9, 1)))
    r = minimize(nll, np.zeros(X.shape[1]), method="BFGS"); return r.x, np.sqrt(np.diag(r.hess_inv)), r.fun
for lab, X in (("pool offsets only", S), ("pool offsets + log sigma1", np.column_stack([S, ls])), ("log sigma1 + one level", np.column_stack([np.ones(len(y)), ls])), ("one level", np.ones((len(y), 1))), ("nothing (f as frozen)", None)):
    if X is None:
        print(f"  {lab:28s} log-loss {-np.mean(y * np.log(ex(x0)) + (1 - y) * np.log(1 - ex(x0))):.4f}"); continue
    t, e, f = fit(X); print(f"  {lab:28s} log-loss {f / len(y):.4f}  " + "  ".join(f"{a:+.2f}+-{b:.2f}" for a, b in zip(t, e)))
print("   (columns: disk, clouds, edge[, log sigma1]; or level[, log sigma1])")
print("\n   was it so on development? (dev-rows.parquet, DR4-wrong fitting rows, if it carries sigma1 and a held-out f)")
try:
    D = pd.read_parquet("runs/sky/step3g/dev-rows.parquet"); print("   columns:", [c for c in D.columns if c in ("sigma1", "f_held", "two", "fit", "set", "at_ratio", "sky", "agreeing", "period", "dr4")], len(D))
except Exception as e: print("   ", e)
C.to_parquet("sky/review-step3gtests-1231/fable/C.parquet", index=False)
