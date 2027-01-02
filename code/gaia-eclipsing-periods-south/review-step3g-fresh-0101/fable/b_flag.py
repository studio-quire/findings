"""Fable, 2027-01-01: the design's left-out candidate (i), the support flag (half + double over 1e-3, its cut fixed
12-31 before any fresh star was searched), added to the shape refit and fitted on development and the seen pools
ONLY, exactly as step3g_shape.refit fits (same rows, prior, h, a, w); then LOOKED AT on the fresh rows. A look after
the test, not a test: the fresh rows were open when I chose to run it. Nothing written outside this folder.

  runs/venv-sky/Scripts/python.exe -I sky/review-step3g-fresh-0101/fable/b_flag.py > sky/review-step3g-fresh-0101/fable/b_flag.txt
"""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3g_test as T
import step3g_odds as Q
import step3g_shape as S

pd.set_option("display.width", 250)
SK = ("fresh_disk", "fresh_clouds", "fresh_bulge")
frozen = Q.load("step3g/odds.json"); O = Q.load("step3g/odds-shape.json")
dev = S.development(); Pall, Pa = S.pools(); P = Pall[~Pall.theirs].reset_index(drop=True)

# 0. reproduce the table's odds with the unpatched code: the refit must give odds-shape.json back
O0 = S.refit(*S.all_rows(dev, P, Pa), frozen)
print("unpatched refit reproduces odds-shape.json's f:", bool(np.allclose(O0["f"], O["f"])), "; h:", bool(np.allclose(O0["h"], O["h"])))

X0 = S.X_shape
def X_flag(D):
    X, pl = X0(D); return np.column_stack([X, ((D.half.to_numpy(float) + D.double.to_numpy(float)) > 1e-3).astype(float)]), pl
S.X_shape = X_flag; S.COLS = S.COLS + ["half", "double"]
OF = S.refit(*S.all_rows(dev, P, Pa), frozen)
print("with the flag: " + ", ".join(f"{n} {b:+.2f}" for n, b in zip(S.NAMES + ["support flag"], OF["f"])))
print(f"h {OF['h'][0]:+.3f} + {OF['h'][1]:.3f} max(0, logit f)   (shape refit: {O['h'][0]:+.3f} + {O['h'][1]:.3f})")

A = pd.read_parquet("step3g/scored-fresh.parquet"); C = A[~A.theirs].copy()
two, right, f, q = S.odds(C, OF)
C = C.assign(p_flag=two, pr_flag=right, f_flag=f, at_r=Q.at_ratio(C), flag=(C.half + C.double) > 1e-3)


def se(p): p = np.asarray(p, float); return np.sqrt((p * (1 - p)).sum()) / max(len(p), 1)
def ll(p, y): p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6); y = np.asarray(y, float); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def row(name, g, col="p_flag", obs="two"):
    if not len(g): return f"  {name:50s} none"
    s = g[col].to_numpy(float); k = int(g[obs].sum()); n = len(g); e = se(s)
    return f"  {name:50s} n {n:5d}  said {s.mean():.3f}  found {k / n:.3f} +- {e:.3f}  z {(k / n - s.mean()) / max(e, 1e-9):+.1f}"


bands = [0, .05, .15, .3, .5, .7, .9, 1.01]
print("\n== the fresh rows under shape + flag (fitted without them): fixed bands said/found, beside the table's odds")
for s in SK + ("all",):
    g = C if s == "all" else C[C.set == s]
    for col, nm in (("p_two", "table "), ("p_flag", "+ flag")):
        print(f"{s:13s}{nm} " + " | ".join(f"{lo:.2f}-{min(hi, 1):.2f}: {len(x):4d} {x[col].mean():.3f}/{x.two.mean():.3f}" for lo, hi in zip(bands[:-1], bands[1:]) for x in [g[(g[col] >= lo) & (g[col] < hi)]]))
print("\n== the top group under shape + flag, each sky, as (1') and (3') would read it (NOT a test)")
for s in SK:
    g = C[C.set == s]; t = g[g.p_flag >= .9]
    print(row(f"{s} top P(up to two)", t)); print(row(f"{s} top P(right)", t, "pr_flag", "right"))
    print(row(f"{s}   new to the top (table's under 0.9)", t[t.p_two < .9])); print(row(f"{s}   dropped from the top", g[(g.p_flag < .9) & (g.p_two >= .9)]))
    print(row(f"{s}   top, support", t[t.flag])); print(row(f"{s}   top, no support", t[~t.flag]))
    d = ll(g.p_two, g.two) - ll(g.p_flag, g.two)
    print(f"  {s} mean log-loss: table {ll(g.p_two, g.two).mean():.4f}, + flag {ll(g.p_flag, g.two).mean():.4f}; table less flag {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f}")
print("\n== the lower middle under shape + flag (said 0.15-0.5 by its own odds), and the pooled fifths")
for s in SK:
    g = C[(C.set == s) & (C.p_flag >= .15) & (C.p_flag < .5)]; print(row(f"{s} said 0.15-0.5", g)); print(row(f"{s} said 0.5-0.9", C[(C.set == s) & (C.p_flag >= .5) & (C.p_flag < .9)]))
o = C.sort_values("p_flag"); k = np.array_split(np.arange(len(o)), 5)
for i, ix in enumerate(k): print(row(f"all, fifth {i + 1}", o.iloc[ix]))

print("\n== what a reader could do without any new fit: the table's odds, read with the flag (fresh rows, found rates)")
for lo, hi in zip(bands[:-1], bands[1:]):
    g = C[(C.p_two >= lo) & (C.p_two < hi)]
    print(f"  said {lo:.2f}-{min(hi, 1):.2f}: no support {len(g[~g.flag]):4d} found {g[~g.flag].two.mean():.3f} | support {len(g[g.flag]):4d} found {g[g.flag].two.mean():.3f} | all {g.two.mean():.3f}")
