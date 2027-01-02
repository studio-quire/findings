"""Rowen's reading of part 5's fresh test (2027-01-01): details beside runs/sky/step3g/fresh-test.txt.
Reads the scorer's rows only; rescores nothing.

  runs/venv-sky/Scripts/python.exe -I sky/review-step3g-fresh-0101/rowen/reading.py > sky/review-step3g-fresh-0101/rowen/reading.txt
"""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3g_test as T                      # chdirs to runs/sky
import step3g_odds as Q

pd.set_option("display.width", 220)
S = pd.read_parquet("step3g/scored-fresh.parquet"); A = pd.read_parquet("step3g/scored-fresh-apart.parquet")
C = S[~S.theirs].copy(); C["at_r"] = Q.at_ratio(C)
SK = ("fresh_disk", "fresh_clouds", "fresh_bulge")


def se(p, n):
    return np.sqrt(max(p * (1 - p), 1e-9) / max(n, 1))


print("== stars without an answer: set apart and none")
print(A.groupby(["set", "route", "dr4same"]).size().to_string())
nn = A[A.route != "joint"]
print("\nnone rows: ng", nn.ng.describe().round(1).to_dict())
print("none rows: g_mag", nn.g_mag.describe().round(2).to_dict())
print("answers' ng by sky (median, 10%):", {s: (float(S[S.set == s].ng.median()), float(S[S.set == s].ng.quantile(.1))) for s in SK})

print("\n== answers by sky: share said 0.9 or more, at the ratio, and the answers' make-up")
for s in SK:
    g = C[C.set == s]; t = g[g.p_two >= .9]
    print(f"{s}: answers {len(g)}, top {len(t)} ({len(t) / len(g):.3f}); at the ratio among answers {g.at_r.mean():.3f} "
          f"({int(g.at_r.sum())}), in the top {int(t.at_r.sum())}; DR4 wrong {int((~g.agreeing).sum())}; G median {g.g_mag.median():.2f}, "
          f"G>=19.5 {(g.g_mag >= 19.5).mean():.3f}; ng median {g.ng.median():.0f}")
    fl = {"off-centre": (np.abs(g.gap - .5) > .02), "impossible": (g.depth1 + g.depth2 > 1.05) if "depth1" in g else None}
    print("   sigma1 median", round(float(g.sigma1.median()), 4), "; off-centre share", round(float(fl["off-centre"].mean()), 3),
          "; f median", round(float(g.f.median()), 3), "; q median", round(float(g.q.median()), 3))

print("\n== the pooled middle fifth (said 0.156-0.510 as the scorer dealt it) by sky")
for lo, hi in ((.156, .510),):
    m = C[(C.p_two >= lo) & (C.p_two <= hi)]
    print(f"all: n {len(m)}, said {m.p_two.mean():.3f}, found {m.two.mean():.3f}")
    for s in SK:
        g = m[m.set == s]
        print(f"  {s}: n {len(g)}, said {g.p_two.mean():.3f}, found {g.two.mean():.3f} +- {se(g.two.mean(), len(g)):.3f}, "
              f"short {g.p_two.mean() - g.two.mean():+.3f}")

print("\n== calibration in fixed bands of said P(up to two), each sky and all (shape refit)")
bands = [0, .05, .15, .3, .5, .7, .9, 1.01]
for s in SK + ("all",):
    g = C if s == "all" else C[C.set == s]
    row = []
    for lo, hi in zip(bands[:-1], bands[1:]):
        b = g[(g.p_two >= lo) & (g.p_two < hi)]
        row.append(f"{lo:.2f}-{min(hi, 1):.2f}: {len(b):4d} {b.p_two.mean():.3f}/{b.two.mean():.3f}" if len(b) else f"{lo:.2f}-{hi:.2f}: 0")
    print(f"{s:13s}", " | ".join(row))

print("\n== the kinds (the odds can't see the kind): DR4 right, and the q the odds gave them")
for s in SK:
    g = C[C.set == s]
    for k, v in g.groupby("agreeing"):
        print(f"{s} {'DR4 right' if k else 'DR4 wrong'}: n {len(v)}, said {v.p_two.mean():.3f}, found {v.two.mean():.3f}, q mean {v.q.mean():.3f}, f mean {v.f.mean():.3f}")

print("\n== top group, P(right) by ratio (3') (the share model)")
for s in SK:
    t = C[(C.set == s) & (C.p_two >= .9)]
    for at, v in t.groupby("at_r"):
        print(f"{s} top {'at' if at else 'not at'} the ratio: n {len(v)}, P(right) said {v.p_right.mean():.3f}, found {v.right.mean():.3f}; "
              f"P(two) said {v.p_two.mean():.3f} found {v.two.mean():.3f}")

print("\n== top group's misses (up to two wrong), every sky")
t = C[(C.p_two >= .9) & (~C.two)]
print(t[["source_id", "set", "ogle_id", "g_mag", "ng", "period", "known", "dr4", "at_r", "p_two", "lead", "own_n"]].round(4).to_string(index=False))

print("\n== set apart as DR4's own period, by sky: said P(DR4 right) and found")
j = A[A.dr4same]
for s in SK:
    v = j[j.set == s]
    print(f"{s}: n {len(v)}, said {v.p_dr4_right.mean():.3f}, found {v.agreeing.mean():.3f}")
print(f"all: n {len(j)}, said {j.p_dr4_right.mean():.3f}, found {j.agreeing.mean():.3f}")

print("\n== (5') log-loss gain by kind and by sky (shape against frozen), shown")
def ll(p, y):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6); y = np.asarray(y, float); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
for s in SK:
    g = C[C.set == s]
    for k, v in g.groupby("agreeing"):
        d = ll(v.p_two_frozen, v.two) - ll(v.p_two, v.two)
        print(f"{s} {'DR4 right' if k else 'DR4 wrong'}: n {len(v)}, frozen less shape {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(v)):.4f}")
