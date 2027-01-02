"""Fable 5.2, 12-31: reproduce the four criteria from the scored rows, then take the failing fifth apart.
Run from the repo root: runs/venv-sky/Scripts/python.exe -I sky/review-step3gtests-1231/fable/a_reproduce.py"""
import sys, os
sys.path.insert(0, "sky")
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
import step3g_odds as Q
A = pd.read_parquet("runs/sky/step3g/scored-pool_disk-pool_clouds-pool_edge.parquet")
C = A[~A.theirs].copy()
se = lambda p: np.sqrt(np.sum(p * (1 - p))) / len(p)
def line(v, lab, col="p_two", y="two"):
    d = v[col].mean() - v[y].mean(); s = se(v[col].to_numpy())
    print(f"  {lab:38s} n {len(v):5d} said {v[col].mean():.4f} found {v[y].mean():.4f} +- {s:.4f}  gap {d:+.4f} ({d/s:+.1f} se) {'SHORT' if d > .05 and d > 2*s else ''}")
print("answers", len(A), "in count", len(C))
top = C[C.p_two >= .9]; line(top, "(1) top"); line(top, "(3) top right", "p_right", "right")
C["fifth"] = pd.qcut(C.p_two.rank(method="min"), 5, labels=False, duplicates="drop") + 1
for k, v in C.groupby("fifth"): line(v, f"(2) fifth {k}")
line(C[C.g_mag >= 19.5], "(4) G>=19.5")
C["at_ratio"] = Q.at_ratio(C); C["mid"] = Q.mid(C); C["plane"] = C.b < 10
C["cloud"] = np.where(C.ogle_id.str.contains("LMC"), "LMC", np.where(C.ogle_id.str.contains("SMC"), "SMC", np.where(C.ogle_id.str.contains("BLG"), "BLG", "GD")))
print("\nfifth 3 taken apart (said 0.422-0.758):")
F3 = C[C.fifth == 3]
for by in ("set", "agreeing", "at_ratio", "plane", "cloud", "mid"):
    for k, v in F3.groupby(by): line(v, f"{by}={k}")
print("\nfifth 3, DR4-wrong only, by set; and f itself against found (DR4-wrong rows: f is what is said for them)")
for k, v in F3[~F3.agreeing].groupby("set"): line(v, f"wrong, {k}", "f")
print("\nall DR4-wrong answers, f vs found, by set and fifths of f within set:")
W = C[~C.agreeing].copy()
for k, v in W.groupby("set"):
    line(v, f"{k} all", "f")
    v = v.assign(ff=pd.cut(v.f, [0, .1, .25, .42, .6, .76, .9, 1]))
    for kk, vv in v.groupby("ff", observed=True): line(vv, f"   f {kk}", "f")
print("\nnot at the ratio, DR4-wrong, f vs found by set:")
for k, v in W[~W.at_ratio].groupby("set"): line(v, k, "f")
print("at the ratio, by set:")
for k, v in W[W.at_ratio].groupby("set"): line(v, k, "f")
print("\nagreeing share of answers: expected sum(1-q) vs found, by set and fifth")
for k, v in C.groupby("set"): print(f"  {k}: answers {len(v)}, agreeing found {v.agreeing.sum()}, said (sum 1-q) {np.sum(1 - v.q):.1f}")
for k, v in C.groupby("fifth"): print(f"  fifth {k}: agreeing found {v.agreeing.sum()}, said {np.sum(1 - v.q):.1f}")
print("\nfifth 3 shortfall split: total said-found in counts; part from DR4-wrong rows (sum f - found), part from the mix")
for nm, v in [("pooled", F3)] + list(F3.groupby("set")):
    w = v[~v.agreeing]; a = v[v.agreeing]
    print(f"  {nm}: said {v.p_two.sum():.1f} found {v.two.sum()} (gap {v.p_two.sum()-v.two.sum():+.1f}); DR4-wrong n {len(w)} sum f {w.f.sum():.1f} found {w.two.sum()} (gap {w.f.sum()-w.two.sum():+.1f}); agreeing n {len(a)} said as answers {a.p_two.sum():.1f} found {a.two.sum()}; expected agreeing {np.sum(1-v.q):.1f}")
print("\nedge pool by plane, clouds by LMC/SMC (all answers, p_two):")
for k, v in C[C.set == "pool_edge"].groupby("plane"): line(v, f"edge plane={k}")
for k, v in C[C.set == "pool_edge"].groupby("cloud"): line(v, f"edge {k}")
for k, v in C[C.set == "pool_clouds"].groupby("cloud"): line(v, f"clouds {k}")
C.to_parquet("sky/review-step3gtests-1231/fable/C.parquet", index=False)
