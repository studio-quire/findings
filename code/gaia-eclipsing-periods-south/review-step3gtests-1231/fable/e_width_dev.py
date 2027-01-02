"""Fable 5.2, 12-31: was the eclipse width (sigma1) already telling on development's spent rows (held-out f)? And does a
width term fitted on development ALONE carry to the pools? An exploration after the result, on scored rows: not a test,
not the design's refit, and nothing here is a verdict.
Run from the repo root after d_width.py."""
import numpy as np, pandas as pd
from scipy.optimize import minimize
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
lg = lambda p: np.log(p / (1 - p)); ex = lambda x: 1 / (1 + np.exp(-x))
se = lambda p: np.sqrt(np.sum(p * (1 - p))) / len(p)
D = pd.read_parquet("runs/sky/step3g/dev-rows.parquet")
print("dev-rows:", len(D), "columns", list(D.columns))
D = D[D.fit].copy() if D.fit.dtype == bool else D
print("fitting rows", len(D), "by sky", D.sky.value_counts().to_dict())
bins = [0, .003, .005, .008, .012, .02, .2]
def table(W, col, by=None):
    k = [pd.cut(W.sigma1, bins)] + ([W[by]] if by else [])
    t = W.groupby(k, observed=True).agg(n=("two", "size"), said=(col, "mean"), found=("two", "mean")).round(3); t["gap"] = (t.said - t.found).round(3)
    return t.unstack(1).to_string() if by else t.to_string()
N = D[~D.at_ratio.astype(bool)]
N = N.assign(ogle=np.where(N.sky.astype(str).str.contains("ogle|bulge|disk|blg|gd", case=False), "OGLE's sky", "off it"))
print("\ndevelopment, not at the ratio, held-out f against found by sigma1:\n" + table(N, "f_held"))
print("\n by sky column:\n" + table(N, "f_held", "sky"))
def fit(W, col):
    x0 = lg(np.clip(W[col].to_numpy(float), .01, .99)); y = W.two.to_numpy(float); ls = np.log(np.clip(W.sigma1.to_numpy(float), 5e-4, .2)) - np.log(.009)
    out = {}
    for lab, X in (("level", np.ones((len(y), 1))), ("level + log sigma1", np.column_stack([np.ones(len(y)), ls]))):
        nll = lambda t: -np.sum(y * np.log(np.clip(ex(x0 + X @ t), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(x0 + X @ t), 1e-9, 1)))
        r = minimize(nll, np.zeros(X.shape[1]), method="BFGS"); out[lab] = (r.x, np.sqrt(np.diag(r.hess_inv)), r.fun / len(y))
    base = -np.mean(y * np.log(ex(x0)) + (1 - y) * np.log(1 - ex(x0)))
    return base, out
base, o = fit(N, "f_held")
print(f"\ndevelopment (n {len(N)}): log-loss of held-out f {base:.4f}")
for k, (t, e, f) in o.items(): print(f"  {k:20s} {f:.4f}  " + "  ".join(f"{a:+.2f}+-{b:.2f}" for a, b in zip(t, e)))
td = o["level + log sigma1"][0]
C = pd.read_parquet("sky/review-step3gtests-1231/fable/C.parquet")
W = C[~C.agreeing & ~C.at_ratio].copy()
base, op = fit(W, "f")
print(f"\npools (n {len(W)}), the same fit on the pools' own rows: frozen f {base:.4f}")
for k, (t, e, f) in op.items(): print(f"  {k:20s} {f:.4f}  " + "  ".join(f"{a:+.2f}+-{b:.2f}" for a, b in zip(t, e)))
# development's width term carried to the pools unchanged
x0 = lg(np.clip(W.f.to_numpy(), .01, .99)); ls = np.log(np.clip(W.sigma1.to_numpy(), 5e-4, .2)) - np.log(.009)
W["fw"] = ex(x0 + td[0] + td[1] * ls); y = W.two.to_numpy(float)
print(f"\ndevelopment's term ({td[0]:+.2f}, {td[1]:+.2f} log(sigma1/0.009)) on the pools' DR4-wrong, not-at-ratio answers: log-loss {-np.mean(y*np.log(W.fw)+(1-y)*np.log(1-W.fw)):.4f} (frozen f {base:.4f})")
def line(v, lab, col):
    d = v[col].mean() - v.two.mean(); s = se(v[col].to_numpy()); print(f"  {lab:36s} n {len(v):5d} said {v[col].mean():.3f} found {v.two.mean():.3f} gap {d:+.3f} ({d/s:+.1f} se)")
for s, v in W.groupby("set"):
    line(v, f"{s}, frozen f", "f"); line(v, f"{s}, with development's width term", "fw")
    vv = v.assign(b=pd.cut(v.fw, [0, .1, .25, .42, .6, .76, .9, 1]))
    for k, x in vv.groupby("b", observed=True): line(x, f"    fw {k}", "fw")
print("\npools, by sigma1 with development's width term:"); print(table(W, "fw", "set"))
