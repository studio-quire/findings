"""Fable 5.2, 12-31: checks on the shape refit and the fresh draw, before the fresh freeze. Catalogue columns, development's
spent rows and the seen pools only; no fresh star's readings or answers are read.
Run from the repo root: runs/venv-sky/Scripts/python.exe -I sky/review-step3g-after-1231/fable/a_checks.py"""
import os, sys, json
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, "sky"))
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
import step3g_odds as Q
os.chdir(ROOT)
R = "runs/sky/"
O = json.load(open(R + "step3g/odds-shape.json")); FZ = json.load(open(R + "step3g/odds.json"))
SIG = tuple(O["sigma_clip"])
def X_shape(D):                                  # step3g_shape.X_shape, copied so step3g_dev isn't imported here
    Xf = Q.X_f(D); ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    return np.column_stack([np.delete(Xf, 7, axis=1), D.g_mag.to_numpy(float) >= O["step_at"], np.log(np.clip(D.sigma1.to_numpy(float), *SIG)), ecc, lost > 1.05]).astype(float), Xf[:, 7]
ex = lambda x: 1 / (1 + np.exp(-x)); lg = lambda p: np.log(p / (1 - p))
def f_shape(D):
    X, pl = X_shape(D); return np.minimum(ex(X @ np.asarray(O["f"]) + O["plane"] * pl), O["cap_two"])
se = lambda p: np.sqrt(np.sum(p * (1 - p))) / max(len(p), 1)
def off(v, col):
    from scipy.optimize import brentq
    x = lg(np.clip(v[col].to_numpy(float), .01, .99)); y = v.two.to_numpy(float)
    if y.min() == y.max(): return np.nan, np.nan
    a = brentq(lambda c: (ex(x + c) - y).sum(), -10, 10); p = ex(x + a); return a, 1 / np.sqrt((p * (1 - p)).sum())
def line(v, lab, col="fs"):
    if len(v) < 5: return
    d = v[col].mean() - v.two.mean(); s = se(v[col].to_numpy(float)); a, sa = off(v, col)
    print(f"  {lab:42s} n {len(v):5d} said {v[col].mean():.3f} found {v.two.mean():.3f} gap {d:+.3f} ({d/s:+.1f} se)  offset {a:+.2f} +- {sa:.2f}")

P = pd.read_parquet(R + "step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs].copy()
D = pd.read_parquet(R + "step3g/dev-rows.parquet"); D = D[D.fit].copy()
print("1. NaNs in what the shape terms read (answers): pools", {c: int(P[c].isna().sum()) for c in ("sigma1", "gap", "depth1", "depth2", "ng", "g_mag", "margin", "chi")},
      "development", {c: int(D[c].isna().sum()) for c in ("sigma1", "gap", "depth1", "depth2", "ng", "g_mag")})
print("   negative depths: pools", int((P.depth1 < 0).sum()), int((P.depth2 < 0).sum()), " sigma1 outside the clip:", int((P.sigma1 < SIG[0]).sum()), int((P.sigma1 > SIG[1]).sum()),
      " development", int((D.sigma1 < SIG[0]).sum()), int((D.sigma1 > SIG[1]).sum()))
P["fs"] = f_shape(P); D["fs"] = f_shape(D)
two, right, f, q = Q.odds(P, O, f=P.fs.to_numpy()); P["ps"] = two; P["pr"] = right
Xs, _ = X_shape(P); P["ecc"] = Xs[:, -2].astype(bool); P["imp"] = Xs[:, -1].astype(bool)
Xd, _ = X_shape(D); D["ecc"] = Xd[:, -2].astype(bool); D["imp"] = Xd[:, -1].astype(bool)
W = P[~P.agreeing]
print("\n2. The shape refit's f, in sample (it was fitted on these rows), DR4-wrong: where does it still part from found?")
for nm, V in (("development", D), ("pools", W)):
    print(f" {nm}:"); line(V, "all")
    for by, bins in (("ng", [0, 50, 60, 70, 80, 100, 150, 2000]), ("sigma1", [0, .003, .005, .008, .012, .02, .05, .2]), ("g_mag", [0, 16, 17, 18, 19, 19.5, 21]), ("period", [0, .5, 1, 2, 4, 8, 16, 1e4])):
        for k, v in V.groupby(pd.cut(V[by], bins), observed=True): line(v, f"{by} {k}")
    for c in ("ecc", "imp"):
        for k, v in V.groupby(c): line(v, f"{c}={k}")
    ar = Q.at_ratio(V)
    line(V[ar], "at the ratio"); line(V[ar & (V.period > 8)], "at the ratio, over 8 d"); line(V[ar & V.ecc], "at the ratio, off-centre"); line(V[ar & (V.sigma1 < .008)], "at the ratio, sigma1 under 0.008")
print(" pools by set:")
for k, v in W.groupby("set"): line(v, k)
print(" pools by set and ng (is log ng's +1.31 the same in each sky?):")
for k, v in W.groupby(["set", pd.cut(W.ng, [0, 60, 75, 90, 2000])], observed=True): line(v, str(k))
print(" development by sky and ng:")
for k, v in D.groupby(["sky", pd.cut(D.ng, [0, 40, 60, 75, 90, 2000])], observed=True): line(v, str(k))

print("\n3. log ng against log sigma1: one term, readings in eclipse? Fit on development + pools DR4-wrong with the refit's f as offset")
A = pd.concat([D[["two", "fs", "ng", "sigma1", "period"]], W[["two", "fs", "ng", "sigma1", "period"]]])
from scipy.optimize import minimize
x0 = lg(np.clip(A.fs.to_numpy(float), .001, .999)); y = A.two.to_numpy(float)
def add(cols, lab):
    X = np.column_stack([np.ones(len(A))] + cols)
    nll = lambda t: -np.sum(y * np.log(np.clip(ex(x0 + X @ t), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(x0 + X @ t), 1e-9, 1)))
    r = minimize(nll, np.zeros(X.shape[1]), method="BFGS"); e = np.sqrt(np.diag(r.hess_inv))
    print(f"  + {lab:44s} log-loss {r.fun / len(A):.4f}  " + "  ".join(f"{a:+.2f}+-{b:.2f}" for a, b in zip(r.x, e)))
print(f"  the refit's f alone: {-np.mean(y * np.log(ex(x0)) + (1 - y) * np.log(1 - ex(x0))):.4f}")
ls = np.log(np.clip(A.sigma1.to_numpy(float), *SIG)); ln = np.log(np.clip(A.ng.to_numpy(float), 10, 150))
add([(ls - ls.mean()) ** 2], "log sigma1 squared (is it a line?)")
add([(ls - ls.mean()) * (ln - ln.mean())], "log sigma1 x log ng")
add([np.log(np.clip(A.sigma1 * A.period, 1e-4, 10).to_numpy(float))], "log width in days")
add([(A.ng.to_numpy(float) > 150).astype(float)], "ng over the clip (150)")

print("\n4. Fresh skies that could be drawn and weren't (catalogue columns only; counts)")
cols = ["source_id", "ra", "dec", "g_mag", "p_binary", "p_other", "sky", "ogle_id", "ogle_period", "ogle_relation"]
T = pd.read_parquet(R + "table-public.parquet", columns=cols)
Wt = T[(T.p_binary > .8) & (T.p_binary <= .9) & (T.p_other > .5) & T.ogle_id.notna() & (T.ogle_period > 0)]
print("  p_binary 0.8-0.9, p_other > 0.5, OGLE's: by sky column", Wt.sky.value_counts().to_dict())
fd = {int(l) for n in ("fresh_disk", "fresh_clouds") for l in open(R + f"step3g/{n}.ids") if l.strip()}
L = Wt[~Wt.source_id.isin(fd)].copy(); L["field"] = L.ogle_id.str.extract(r"OGLE-(\w+)-")[0]
L["gband"] = pd.cut(L.g_mag, [0, 16, 17, 21]); L["south"] = L.dec <= -28
print("  left undrawn, by sky, field, dec -28 and south, G:"); print(L.groupby(["sky", "field", "south", "gband"], observed=True).size().to_string())
import glob
seen = set()
for f in glob.glob(R + "step3/*.ids") + glob.glob(R + "step3f/*.ids") + glob.glob(R + "step3g/*.ids"):
    if not os.path.basename(f).startswith("fresh_"): seen |= {int(l) for l in open(f) if l.strip()}
for s in ("agree", "css", "known", "outside", "solve", "sure", "table", "tess", "test"):
    seen |= set(pd.read_parquet(R + f"step2/{s}.parquet", columns=["source_id"]).source_id)
L["seen"] = L.source_id.isin(seen)
E = L[~L.sky.isin(["ogle", "clouds"])]
print(f"  outside the polygons step 1 called OGLE's sky or the Clouds (the edge pool's kind): {len(E)}, in an earlier set {int(E.seen.sum())}; by field {E[~E.seen].field.value_counts().to_dict()}; G median {E.g_mag.median():.2f}; DR4 within two {int(E.ogle_relation.isin(['1/1','1/2','2/1']).sum())}")
B = L[(L.sky == "ogle") & ~L.seen]
print(f"  OGLE's sky, undrawn and unseen: {len(B)}; by field {B.field.value_counts().to_dict()}; at G 17 and fainter {int((B.g_mag >= 17).sum())}")
print("  the pools' top group under the shape refit (in sample) by p_binary, joined from the table:")
P2 = P.merge(T[["source_id", "p_binary"]], on="source_id", how="left")
t = P2[P2.ps >= .9]
for k, v in t.groupby(["set", pd.cut(t.p_binary, [.9, .95, .98, 1.001])], observed=True): line(v, str(k), "ps")
print("  share of answers said 0.9 or more by p_binary:"); print(P2.groupby(["set", pd.cut(P2.p_binary, [.9, .95, .98, 1.001])], observed=True).agg(n=("two", "size"), top=("ps", lambda s: (s >= .9).mean())).round(3).to_string())
print("\n5. p_other in the fresh pools against the pools (q's input):")
for n in ("pool_disk", "pool_clouds", "fresh_disk", "fresh_clouds"):
    d = pd.read_parquet(R + f"step3g/{n}.parquet"); ag = d.ogle_relation.isin(["1/1", "1/2", "2/1"])
    print(f"  {n:13s} n {len(d)}  p_other mean {d.p_other.mean():.3f}  DR4 within two: {ag.mean():.3f} against 1 - p_other {1 - d.p_other.mean():.3f}; 3/2 among the others {(d.ogle_relation[~ag] == '3/2').mean():.3f}; G median {d.g_mag.median():.2f}")
