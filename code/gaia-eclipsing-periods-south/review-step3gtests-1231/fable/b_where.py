"""Fable 5.2, 12-31: where the pools part from f. DR4-wrong answers (f is what's said for them), excused out.
Run from the repo root after a_reproduce.py (reads its C.parquet)."""
import sys
sys.path.insert(0, "sky")
import numpy as np, pandas as pd
from scipy.optimize import minimize
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
C = pd.read_parquet("sky/review-step3gtests-1231/fable/C.parquet")
W = C[~C.agreeing].copy()
lg = lambda p: np.log(p / (1 - p)); ex = lambda x: 1 / (1 + np.exp(-x))
def recal(v, slope=True):
    x = lg(np.clip(v.f.to_numpy(), .01, .99)); y = v.two.to_numpy(float)
    def nll(t):
        p = np.clip(ex(t[0] + (t[1] if slope else 1) * x), 1e-9, 1 - 1e-9); return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))
    r = minimize(nll, [0, 1] if slope else [0], method="BFGS")
    return r.x, np.sqrt(np.diag(r.hess_inv))
print("logit offset of found from f (slope 1), and offset+slope, DR4-wrong answers:")
groups = {"disk": W.set == "pool_disk", "clouds": W.set == "pool_clouds", "edge": W.set == "pool_edge",
          "edge in plane": (W.set == "pool_edge") & W.plane, "edge off plane": (W.set == "pool_edge") & ~W.plane,
          "disk, not at ratio": (W.set == "pool_disk") & ~W.at_ratio, "clouds, not at ratio": (W.set == "pool_clouds") & ~W.at_ratio,
          "edge, not at ratio": (W.set == "pool_edge") & ~W.at_ratio,
          "edge in plane, not at ratio": (W.set == "pool_edge") & ~W.at_ratio & W.plane, "edge off plane, not at ratio": (W.set == "pool_edge") & ~W.at_ratio & ~W.plane}
for k, m in groups.items():
    v = W[m]; a, sa = recal(v, False); b, sb = recal(v)
    print(f"  {k:30s} n {len(v):5d}  offset {a[0]:+.2f} +- {sa[0]:.2f}   | offset {b[0]:+.2f} +- {sb[0]:.2f}, slope {b[1]:.2f} +- {sb[1]:.2f}")
N = W[~W.at_ratio].copy()
N["d"] = N.f - N.two
def tab(by, bins=None, name=None):
    k = pd.cut(N[by], bins) if bins is not None else N[by]
    t = N.groupby(["set", k], observed=True).agg(n=("two", "size"), said=("f", "mean"), found=("two", "mean")).round(3)
    t["gap"] = (t.said - t.found).round(3)
    print(f"\nnot at the ratio, DR4-wrong, by set and {name or by}:\n" + t.unstack(0).to_string())
tab("margin", [0, 2, 5, 15, 50, 200, 1e9]); tab("period", [0, .5, 1, 2, 4, 8, 16, 1e4]); tab("g_mag", [0, 17, 18, 18.5, 19, 19.5, 21])
tab("ng", [0, 60, 70, 80, 100, 2000]); tab("chi", [0, 1, 1.5, 2, 3, 100]); tab("depth1", [0, .1, .2, .3, .5, 5]); tab("p_other", [.5, .7, .9, .97, 1.01])
tab("n", [0, 150, 200, 250, 300, 5000], "n (all readings used)")
print("\nwhat the misses are (detail = found freq vs OGLE's), f 0.42-0.76, not at ratio, by set:")
M = N[(N.f > .42) & (N.f <= .76) & ~N.two]
for k, v in M.groupby("set"): print(k, len(v), v.detail.value_counts().head(12).to_dict())
print("\nmisses' OGLE own readings: lead (negative = OGLE's readings prefer OGLE's period), by set, f 0.42-0.76:")
print(M.groupby("set").agg(n=("lead", "size"), own_n_med=("own_n", "median"), under40=("own_n", lambda s: int((s < 40).sum())), lead_med=("lead", "median"),
      lead_q90=("lead", lambda s: s.quantile(.9)), lead_max=("lead", "max"), over0=("lead", lambda s: int((s > 0).sum())), over20=("lead", lambda s: int((s > 20).sum()))).round(1).to_string())
Ms = C[~C.two]
print("\nall misses by set: lead distribution"); print(Ms.groupby("set").agg(n=("lead", "size"), own_n_med=("own_n", "median"), under40=("own_n", lambda s: int((s < 40).sum())), lead_med=("lead", "median"),
      lead_q99=("lead", lambda s: s.quantile(.99)), lead_max=("lead", "max"), over0=("lead", lambda s: int((s > 0).sum())), over20=("lead", lambda s: int((s > 20).sum()))).round(1).to_string())
print("\nmisses with lead > 0 (OGLE's own readings lean to the found period; rule needs > 50):")
print(Ms[Ms.lead > 0].sort_values("lead", ascending=False)[["source_id", "set", "ogle_id", "g_mag", "period", "known", "ratio", "lead", "own_n", "p_two", "f", "at_ratio", "detail"]].round(4).to_string(index=False))
print("\ntop group (p_two >= 0.9) misses, all:")
T = C[(C.p_two >= .9) & ~C.two]
print(T.sort_values(["set", "lead"])[["source_id", "set", "ogle_id", "g_mag", "ng", "period", "known", "dr4", "ratio", "detail", "lead", "own_n", "p_two", "at_ratio", "agreeing", "margin", "b"]].round(4).to_string(index=False))
print("\nedge pool: who they are"); E = C[C.set == "pool_edge"]
print(E.groupby("cloud").agg(n=("two", "size"), g_med=("g_mag", "median"), g_min=("g_mag", "min"), dec_min=("dec", "min"), dec_max=("dec", "max"), b_med=("b", "median"), ng=("ng", "median"), p=("p_other", "mean")).round(2).to_string())
print(C.groupby("set").agg(n=("two", "size"), g_med=("g_mag", "median"), ng=("ng", "median"), p=("p_other", "mean"), margin_med=("margin", "median"), at_ratio=("at_ratio", "mean"), chi=("chi", "median"), depth=("depth1", "median"), per=("period", "median")).round(3).to_string())
