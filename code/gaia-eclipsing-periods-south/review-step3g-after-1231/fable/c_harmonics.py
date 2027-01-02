"""Fable 5.2, 12-31: the proposed support flag (the search's shares at half and double the period, half + double over 1e-3):
is the cut a fair one, is the term the same in each sky, and does it touch the top group or P(right)? Development's spent
rows and the seen pools, with the shape refit's f (odds-shape.json, fitted without the flag) as the offset.
Run from the repo root: runs/venv-sky/Scripts/python.exe -I sky/review-step3g-after-1231/fable/c_harmonics.py"""
import os, sys, json
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, "sky"))
import numpy as np, pandas as pd
from scipy.optimize import minimize
import step3g_odds as Q
os.chdir(ROOT); R = "runs/sky/"
O = json.load(open(R + "step3g/odds-shape.json")); SIG = tuple(O["sigma_clip"])
ex = lambda x: 1 / (1 + np.exp(-x)); lg = lambda p: np.log(p / (1 - p))
def f_shape(D, cap=True):
    Xf = Q.X_f(D); ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    X = np.column_stack([np.delete(Xf, 7, axis=1), D.g_mag.to_numpy(float) >= O["step_at"], np.log(np.clip(D.sigma1.to_numpy(float), *SIG)), ecc, lost > 1.05]).astype(float)
    z = X @ np.asarray(O["f"]) + O["plane"] * Xf[:, 7]; return np.minimum(ex(z), O["cap_two"]) if cap else z
D = pd.read_parquet(R + "step3g/dev-rows.parquet"); D = D[D.fit].copy(); D["set"] = "development, " + D.sky.astype(str)
A = pd.read_parquet(R + "step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); W = A[~A.theirs & ~A.agreeing].copy()
V = pd.concat([D, W], ignore_index=True); V["z"] = f_shape(V, cap=False); V["fs"] = ex(V.z).clip(upper=.97)
V["hd"] = V.half + V.double; V["sup"] = V.hd > 1e-3; V["atr"] = Q.at_ratio(V)
def term(v, col="sup"):
    y = v.two.to_numpy(float); X = np.column_stack([np.ones(len(v)), v[col].to_numpy(float)]); x0 = v.z.to_numpy(float)
    nll = lambda t: -np.sum(y * np.log(np.clip(ex(x0 + X @ t), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(x0 + X @ t), 1e-9, 1)))
    r = minimize(nll, np.zeros(2), method="BFGS"); p = ex(x0 + X @ r.x); H = X.T @ (X * (p * (1 - p))[:, None]); e = np.sqrt(np.diag(np.linalg.inv(H)))
    return r.x[1], e[1]
print("1. the flag's coefficient over the shape refit's f, by sky (level free in each):")
for k, v in V.groupby("set"):
    b, e = term(v); print(f"  {k:20s} n {len(v):5d} with support {v.sup.mean():.3f}  term {b:+.2f} +- {e:.2f}")
b, e = term(V); print(f"  all                  n {len(V):5d} term {b:+.2f} +- {e:.2f}")
print("\n2. by the size of half + double: said (shape f) against found; is 1e-3 a fair cut, and is it a step?")
bins = [-1, 1e-6, 1e-4, 1e-3, 1e-2, .1, .5, 1.01]
t = V.groupby(pd.cut(V.hd, bins), observed=True).agg(n=("two", "size"), said=("fs", "mean"), found=("two", "mean")).round(3); t["gap"] = (t.said - t.found).round(3); print(t.to_string())
print("   half alone and double alone (over 1e-3):")
for lab, m in (("neither", ~V.sup), ("half only", (V.half > 1e-3) & (V.double <= 1e-3)), ("double only", (V.double > 1e-3) & (V.half <= 1e-3)), ("both", (V.half > 1e-3) & (V.double > 1e-3)), ("sum over, each under", V.sup & (V.half <= 1e-3) & (V.double <= 1e-3))):
    v = V[m]; print(f"   {lab:22s} n {len(v):5d} said {v.fs.mean():.3f} found {v.two.mean():.3f}  right among the found {v.right[v.two].mean():.3f}")
for c in ("half", "double"):
    for k, v in V[V[c] > 1e-3].groupby(pd.cut(V[c][V[c] > 1e-3], [1e-3, .01, .1, .5, 1.01]), observed=True):
        print(f"   {c} {k}: n {len(v)} said {v.fs.mean():.3f} found {v.two.mean():.3f} right among found {v.right[v.two].mean():.3f}")
print("\n3. where the flag acts: at the ratio and in the top group (shape f 0.9 or more)")
for lab, m in (("at the ratio", V.atr), ("not at the ratio", ~V.atr), ("shape f 0.9 or more", V.fs >= .9), ("shape f 0.6-0.9", (V.fs >= .6) & (V.fs < .9)), ("shape f under 0.6", V.fs < .6)):
    for s in (False, True):
        v = V[m & (V.sup == s)]; print(f"   {lab:20s} support={s!s:5s} n {len(v):5d} said {v.fs.mean():.3f} found {v.two.mean():.3f}")
print("   answers that a +1.33 would lift over 0.9 (shape f 0.70-0.90 with support):")
v = V[(V.fs >= .70) & (V.fs < .9) & V.sup]; print(f"   n {len(v)} said now {v.fs.mean():.3f} found {v.two.mean():.3f}; by sky:"); print(v.groupby("set").agg(n=("two", "size"), found=("two", "mean")).round(3).to_string())
print("\n4. the agreeing kind (DR4 right, answered anyway): does support mark them too? (pools)")
G = A[~A.theirs].copy(); G["sup"] = (G.half + G.double) > 1e-3
print(G.groupby(["agreeing", "sup"]).agg(n=("two", "size"), found=("two", "mean")).round(3).to_string())
