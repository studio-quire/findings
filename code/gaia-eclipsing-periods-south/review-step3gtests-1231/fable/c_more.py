"""Fable 5.2, 12-31: the edge pool's truth, crowding in the LMC, ecliptic latitude, near-misses, the top's agreeing stars,
and the sky-to-sky scatter. Run from the repo root after a_reproduce.py."""
import sys
sys.path.insert(0, "sky")
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
C = pd.read_parquet("sky/review-step3gtests-1231/fable/C.parquet")
lg = lambda p: np.log(p / (1 - p)); ex = lambda x: 1 / (1 + np.exp(-x))
se = lambda p: np.sqrt(np.sum(p * (1 - p))) / len(p)
def off(v, col="f"):
    x = lg(np.clip(v[col].to_numpy(), .01, .99)); y = v.two.to_numpy(float)
    nll = lambda a: -np.sum(y * np.log(np.clip(ex(a + x), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(a + x), 1e-9, 1)))
    a = minimize_scalar(nll, bounds=(-4, 4), method="bounded").x; p = ex(a + x)
    return a, 1 / np.sqrt(np.sum(p * (1 - p)))
def line(v, lab, col="p_two"):
    if len(v) == 0: return
    d = v[col].mean() - v.two.mean(); s = se(v[col].to_numpy()); a, sa = off(v, col)
    print(f"  {lab:44s} n {len(v):5d} said {v[col].mean():.3f} found {v.two.mean():.3f} gap {d:+.3f} ({d/s:+.1f} se)  logit offset {a:+.2f} +- {sa:.2f}")
W = C[~C.agreeing]

print("1. Edge pool: misses OGLE's own readings can't decide (under 40 readings, or |lead| under 50)")
E = C[C.set == "pool_edge"]; und = ~E.two & ((E.own_n < 40) | (E.lead.abs() < 50))
print(f"  edge misses {int((~E.two).sum())}, undecidable {int(und.sum())}; in the top group: misses {int((~E.two & (E.p_two >= .9)).sum())}, undecidable {int((und & (E.p_two >= .9)).sum())}")
for s in ("pool_disk", "pool_clouds"):
    D = C[C.set == s]; u = ~D.two & ((D.own_n < 40) | (D.lead.abs() < 50)); print(f"  {s}: misses {int((~D.two).sum())}, undecidable {int(u.sum())}; top: {int((~D.two & (D.p_two >= .9)).sum())}, {int((u & (D.p_two >= .9)).sum())}")
line(E, "edge, all answers"); line(E[~und], "edge, undecidable misses left out")
line(E[E.p_two >= .9], "edge top"); line(E[(E.p_two >= .9) & ~und], "edge top, undecidable left out")
line(E[und], "the undecidable themselves (all misses)")
print("  edge by OGLE readings of the star (own_n known for misses only; so by field instead) and G:")
for k, v in E.groupby(["cloud", pd.cut(E.g_mag, [0, 17, 21])], observed=True): line(v, f"edge {k}")

print("\n2. Clouds pool, DR4-wrong not at the ratio, by distance from the LMC's centre (80.9, -69.75): crowding")
K = W[(W.set == "pool_clouds") & ~W.at_ratio & (W.cloud == "LMC")].copy()
r, d = np.radians(K.ra), np.radians(K.dec)
K["rad"] = np.degrees(np.arccos(np.clip(np.sin(d) * np.sin(np.radians(-69.75)) + np.cos(d) * np.cos(np.radians(-69.75)) * np.cos(r - np.radians(80.9)), -1, 1)))
for k, v in K.groupby(pd.cut(K.rad, [0, 1, 2, 3, 4.5, 30]), observed=True): line(v, f"LMC radius {k} deg", "f")
for k, v in K.groupby(pd.cut(K.sigma1, K.sigma1.quantile([0, .25, .5, .75, 1]).to_numpy(), include_lowest=True), observed=True): line(v, f"LMC sigma1 {k}", "f")

print("\n3. Ecliptic latitude (Gaia's scanning pattern), DR4-wrong not at the ratio")
eps = np.radians(23.4393); r, d = np.radians(W.ra), np.radians(W.dec)
W = W.assign(beta=np.degrees(np.arcsin(np.sin(d) * np.cos(eps) - np.cos(d) * np.sin(eps) * np.sin(r))))
print(W.groupby("set").beta.describe().round(1).to_string())
N = W[~W.at_ratio]
for k, v in N.groupby(["set", pd.cut(N.beta.abs(), [0, 15, 35, 50, 70, 90])], observed=True): line(v, f"{k}", "f")

print("\n4. Misses that are OGLE's period (or half, double) to 0.2% but not to a quarter cycle over 1,900 d")
m = ~C.two; rr = C.ratio
near = m & ((rr / 1 - 1).abs().lt(.002) | (rr / 2 - 1).abs().lt(.002) | (rr * 2 - 1).abs().lt(.002))
print(C[near].groupby("set").agg(n=("two", "size"), said=("p_two", "mean"), period_med=("period", "median")).round(3).to_string())
print("  by fifth:", C[near].groupby("fifth").size().to_dict(), " of misses by fifth", C[m].groupby("fifth").size().to_dict())
for s, v in C.groupby("set"):
    vv = v.assign(two=v.two | near[v.index]); line(v[v.fifth == 3], f"{s} fifth 3 as scored"); line(vv[vv.fifth == 3], f"{s} fifth 3, near-misses as right")
vv = C.assign(two=C.two | near); line(vv[vv.fifth == 3], "pooled fifth 3, near-misses counted right")
print(C[near][["set", "ogle_id", "g_mag", "period", "known", "ratio", "p_two", "lead", "own_n"]].sort_values("p_two", ascending=False).head(12).round(5).to_string(index=False))

print("\n5. Answers at the ratio on stars DR4 had right (always wrong by construction)")
R = C[C.at_ratio]
print(f"  at the ratio {len(R)}: agreeing {int(R.agreeing.sum())}, said sum(1-q) {np.sum(1 - R.q):.1f}; their said p_two {R[R.agreeing].p_two.mean():.3f}, found {R[R.agreeing].two.mean():.3f}")
print("  by p_other:"); 
for k, v in R.groupby(pd.cut(R.p_other, [.5, .7, .9, .97, 1.01]), observed=True): print(f"    p {k}: n {len(v)}, agreeing {int(v.agreeing.sum())} said {np.sum(1 - v.q):.1f}; p_two said {v.p_two.mean():.3f} found {v.two.mean():.3f}")
T = C[C.p_two >= .9]
print(f"  top group {len(T)}: agreeing {int(T.agreeing.sum())}, said {np.sum(1 - T.q):.1f}; misses {int((~T.two).sum())}, of them agreeing {int((~T.two & T.agreeing).sum())}")
for k, v in T.groupby(pd.cut(T.p_other, [.5, .7, .9, .97, 1.01]), observed=True): line(v, f"top, p_other {k}")
for k, v in T.groupby("set"): line(v[v.at_ratio], f"top at ratio, {k}"); line(v[~v.at_ratio], f"top not at ratio, {k}")
line(T[T.period > 8], "top, found period over 8 d"); line(T[T.at_ratio & (T.period > 8)], "top at ratio over 8 d"); line(C[C.period > 16], "all, found period over 16 d")

print("\n6. The sky-to-sky scatter of f (DR4-wrong answers; logit offset, slope 1)")
G = {"disk": W[W.set == "pool_disk"], "clouds": W[W.set == "pool_clouds"], "edge, bulge/disk": W[(W.set == "pool_edge") & W.cloud.isin(["BLG", "GD"])], "edge, Clouds": W[(W.set == "pool_edge") & W.cloud.isin(["LMC", "SMC"])]}
o = {k: off(v) for k, v in G.items()}
for k, (a, s) in o.items(): print(f"  {k:18s} n {len(G[k]):5d} {a:+.2f} +- {s:.2f}")
a = np.array([x[0] for x in o.values()]); s = np.array([x[1] for x in o.values()])
print(f"  chi-squared against 0: {np.sum((a / s) ** 2):.1f} on {len(a)}; against N(0, 0.3) added: {np.sum(a ** 2 / (s ** 2 + .09)):.1f}; spread (rms) {np.sqrt(np.mean(a ** 2)):.2f}, less the errors {np.sqrt(max(np.mean(a ** 2 - s ** 2), 0)):.2f}")
print("  in the plane (disk + edge's) and off it (Clouds + edge's), the only sky term the frozen form holds:")
line(W[W.plane], "pools, in the plane", "f"); line(W[~W.plane], "pools, off the plane", "f")
line(W[W.plane & (W.set == "pool_edge")], "  edge in the plane", "f"); line(W[~W.plane & (W.set == "pool_edge")], "  edge off the plane", "f")
print("\n7. The page's ng 60-100 line by pool (all answers)")
B = C[(C.ng >= 60) & (C.ng <= 100)]
for k, v in B.groupby("set"): line(v, k)
print("   G 19.5 and fainter by pool"); 
for k, v in C[C.g_mag >= 19.5].groupby("set"): line(v, k)
