"""Fable's checks on part 5's fresh test (2027-01-01). Reads the scorer's rows, the search's rows, the seen pools and
development; rescores nothing as a test; the target's answers unread.

  runs/venv-sky/Scripts/python.exe -I sky/review-step3g-fresh-0101/fable/a_checks.py > sky/review-step3g-fresh-0101/fable/a_checks.txt
"""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import binom, beta
from scipy.optimize import brentq

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3g_test as T                      # chdirs to runs/sky
import step3g_odds as Q
import step3g_shape as S
from step2_run import expit, logit

pd.set_option("display.width", 250)
SK = ("fresh_disk", "fresh_clouds", "fresh_bulge")
O = Q.load("step3g/odds-shape.json"); FROZEN = Q.load("step3g/odds.json")
A = pd.read_parquet("step3g/scored-fresh.parquet"); AP = pd.read_parquet("step3g/scored-fresh-apart.parquet")
C = A[~A.theirs].copy(); C["at_r"] = Q.at_ratio(C); C["flag"] = (C.half + C.double) > 1e-3


def se(p): p = np.asarray(p, float); return np.sqrt((p * (1 - p)).sum()) / max(len(p), 1)
def ll(p, y): p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6); y = np.asarray(y, float); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def row(name, g, col="p_two", obs="two"):
    if not len(g): return f"  {name:52s} none"
    s = g[col].to_numpy(float); k = int(g[obs].sum()); n = len(g); e = se(s)
    return f"  {name:52s} n {n:5d}  said {s.mean():.3f}  found {k / n:.3f} +- {e:.3f}  z {(k / n - s.mean()) / max(e, 1e-9):+.1f}"


def calib(p, y, slope=True):
    """logistic recalibration of said p: logit y ~ a + b lf(p) (b fixed at 1 if not slope) -> a, b, se_a, se_b"""
    x = Q.lf(p); y = np.asarray(y, float); X = np.column_stack([np.ones(len(x)), x]) if slope else np.ones((len(x), 1))
    b = np.zeros(X.shape[1]); off = 0 if slope else x
    for _ in range(50):
        pr = expit(X @ b + off); H = X.T @ (X * (pr * (1 - pr))[:, None]); b = b + np.linalg.solve(H, X.T @ (y - pr))
    e = np.sqrt(np.diag(np.linalg.inv(H)))
    return (b[0], b[1] + 0, e[0], e[1]) if slope else (b[0], 1., e[0], 0.)


def glm(X, y, off=0.):
    b = np.zeros(X.shape[1])
    for _ in range(60):
        pr = expit(X @ b + off); H = X.T @ (X * (pr * (1 - pr))[:, None]) + 1e-8 * np.eye(len(b)); b = b + np.linalg.solve(H, X.T @ (y - pr))
    return b, np.sqrt(np.diag(np.linalg.inv(H)))


print("== 1. the scorer's rows against my own recomputation")
G = pd.concat([pd.read_parquet(f"step3/gaia-{s}.parquet").assign(set=s) for s in SK], ignore_index=True)
print("search rows:", len(G), G.route.value_counts().to_dict(), "; scored answers", len(A), "apart", len(AP))
two, right, f, q = S.odds(A, O)
print("max |p_two - recomputed from odds-shape.json|:", float(np.abs(two - A.p_two).max()), "; p_right:", float(np.abs(right - A.p_right).max()))
tf, rf_, _, _ = Q.odds(A, FROZEN)
print("max |p_two_frozen - recomputed from odds.json|:", float(np.abs(tf - A.p_two_frozen).max()))
m = G.merge(A[["source_id", "period"]], on="source_id", suffixes=("", "_sc"))
print("answers' period equals the search's row:", bool(np.allclose(m.period, m.period_sc)), "; duplicated source_id in answers:", int(A.source_id.duplicated().sum()))
r = A.period / A.known
mine_two = (np.abs(r - 1) < .002) | (np.abs(r - 2) < .004) | (np.abs(r - .5) < .001)
print("`two` against a plain ratio test at 0.2% (1, 2, 1/2): disagree on", int((mine_two != A.two).sum()), "of", len(A),
      "; of those in the top:", int(((mine_two != A.two) & (A.p_two >= .9)).sum()))
d = A[mine_two != A.two]
if len(d): print(d[["set", "period", "known", "p_two", "two", "word_", "detail"]].head(12).round(5).to_string(index=False))
mine_right = np.abs(r - 1) < .002
print("`right` against ratio 1 at 0.2%: disagree on", int((mine_right != A.right).sum()))
cat = {s: pd.read_parquet(f"step3g/{s}.parquet") for s in SK}
k = pd.concat(cat.values()); mm = A.merge(k[["source_id", "ogle_period", "p_binary", "p_other"]], on="source_id", suffixes=("", "_cat"))
print("known equals the catalogue's ogle_period:", bool(np.allclose(mm.known, mm.ogle_period)), "; p_other equal:", bool(np.allclose(mm.p_other, mm.p_other_cat)),
      "; p_binary range", round(float(mm.p_binary.min()), 4), round(float(mm.p_binary.max()), 4))
C = C.merge(k[["source_id", "p_binary"]], on="source_id")
print("\nthe nine lines, my arithmetic (excused out; failing = short by over 5 points and 2 se):")
for s in SK:
    g = C[C.set == s]; t = g[g.p_two >= .9]
    for nm, col, obs in (("(1')", "p_two", "two"), ("(3')", "p_right", "right")):
        sd, fd, e = t[col].mean(), t[obs].mean(), se(t[col])
        lo = beta.ppf(.05, t[obs].sum(), len(t) - t[obs].sum() + 1)
        print(f"  {s} {nm}: n {len(t)}, said {sd:.4f}, found {fd:.4f} +- {e:.4f}, {'FAILS' if (sd - fd > .05 and sd - fd > 2 * e) else 'holds'}; "
              f"fails below {sd - max(.05, 2 * e):.3f}; one-sided 95% lower bound on found {lo:.3f}")
    dd = ll(g.p_two_frozen, g.two) - ll(g.p_two, g.two)
    print(f"  {s} (5'): frozen less shape {dd.mean():+.4f} +- {dd.std(ddof=1) / np.sqrt(len(dd)):.4f}; recipe less shape "
          f"{(ll(g.p_two_recipe, g.two) - ll(g.p_two, g.two)).mean():+.4f}")
t = C[C.p_two >= .9]; print(f"  all: top {len(t)}, found {t.two.mean():.4f}, lower bound {beta.ppf(.05, t.two.sum(), len(t) - t.two.sum() + 1):.3f}")

print("\n== 2. the middle's shape: bands, and offset + slope of found on said (all answers), by sky")
bands = [0, .05, .15, .3, .5, .7, .9, 1.01]
for s in SK + ("all",):
    g = C if s == "all" else C[C.set == s]
    a1, _, e1, _ = calib(g.p_two, g.two, slope=False); a, b, ea, eb = calib(g.p_two, g.two)
    print(f"{s:13s} offset alone {a1:+.2f} +- {e1:.2f}; with slope: offset {a:+.2f} +- {ea:.2f}, slope {b:.2f} +- {eb:.2f}")
    for lo, hi in ((.15, .5), (.5, .9), (.15, .9)):
        mset = g[(g.p_two >= lo) & (g.p_two < hi)]; a1, _, e1, _ = calib(mset.p_two, mset.two, slope=False)
        print(f"      said {lo}-{hi}: n {len(mset)}, said {mset.p_two.mean():.3f}, found {mset.two.mean():.3f}, logit offset {a1:+.2f} +- {e1:.2f}")
print("DR4-wrong answers only, found against f itself (what f is a model of):")
W = C[~C.agreeing]
for s in SK + ("all",):
    g = W if s == "all" else W[W.set == s]
    a, b, ea, eb = calib(g.f, g.two); a1, _, e1, _ = calib(g.f, g.two, slope=False)
    out = " | ".join(f"{lo:.2f}-{min(hi, 1):.2f}: {len(x):4d} {x.f.mean():.3f}/{x.two.mean():.3f}" for lo, hi in zip(bands[:-1], bands[1:]) for x in [g[(g.f >= lo) & (g.f < hi)]])
    print(f"{s:13s} offset {a1:+.2f} +- {e1:.2f}; slope fit {a:+.2f}, {b:.2f} +- {eb:.2f}\n      {out}")

print("\n== 3. the lower middle (said 0.15-0.5): which kind, and the search's support (flag: half + double over 1e-3, the design's (i))")
L = C[(C.p_two >= .15) & (C.p_two < .5)]
print(row("all lower middle", L)); print(row("  stars DR4 had right", L[L.agreeing])); print(row("  DR4 wrong", L[~L.agreeing]))
for s in SK:
    g = L[L.set == s]
    print(row(f"{s}, support", g[g.flag])); print(row(f"{s}, no support", g[~g.flag]))
print("every band, all skies, by the flag:")
for lo, hi in zip(bands[:-1], bands[1:]):
    g = C[(C.p_two >= lo) & (C.p_two < hi)]
    print(row(f"said {lo:.2f}-{min(hi, 1):.2f} support", g[g.flag])); print(row(f"said {lo:.2f}-{min(hi, 1):.2f} no support", g[~g.flag]))
print("the top group by the flag, each sky:")
for s in SK:
    g = C[(C.set == s) & (C.p_two >= .9)]
    print(row(f"{s} top, support", g[g.flag])); print(row(f"{s} top, no support", g[~g.flag]))
print("said 0.7-0.9 by the flag, each sky (what the flag would lift toward the top):")
for s in SK:
    g = C[(C.set == s) & (C.p_two >= .7) & (C.p_two < .9)]
    print(row(f"{s} 0.7-0.9, support", g[g.flag])); print(row(f"{s} 0.7-0.9, no support", g[~g.flag]))
print("the flag's term over logit f, DR4-wrong answers, each sky's level free:")
for s in SK:
    g = W[W.set == s]; X = np.column_stack([np.ones(len(g)), g.flag.to_numpy(float)])
    b, e = glm(X, g.two.to_numpy(float), Q.lf(g.f))
    print(f"  {s}: level {b[0]:+.2f} +- {e[0]:.2f}, flag {b[1]:+.2f} +- {e[1]:.2f}  (share with support {g.flag.mean():.3f})")

print("\n== 4. the same flag split on what the odds were fitted on: the seen pools under the shape refit (in sample)")
P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs].copy()
tp, rp, fp, qp = S.odds(P, O); P = P.assign(p_two=tp, p_right=rp, f=fp, q=qp, at_r=Q.at_ratio(P), flag=(P.half + P.double) > 1e-3)
for s in ("pool_disk", "pool_clouds", "pool_edge"):
    g = P[P.set == s]
    out = " | ".join(f"{lo:.2f}-{min(hi, 1):.2f}: {len(x):4d} {x.p_two.mean():.3f}/{x.two.mean():.3f}" for lo, hi in zip(bands[:-1], bands[1:]) for x in [g[(g.p_two >= lo) & (g.p_two < hi)]])
    print(f"{s}: {out}")
    l = g[(g.p_two >= .15) & (g.p_two < .5)]
    print(row(f"{s} lower middle, support", l[l.flag])); print(row(f"{s} lower middle, no support", l[~l.flag]))
D = pd.read_parquet("step3g/dev-rows-shape.parquet")
D = D.assign(flag=(D.half + D.double) > 1e-3)
l = D[(D.hfull >= .15) & (D.hfull < .5)]
print("development's fitting rows (DR4 wrong), f held out (`hfull`), 0.15-0.5:"); print(row("dev lower middle, support", l[l.flag], "hfull")); print(row("dev lower middle, no support", l[~l.flag], "hfull"))

print("\n== 5. the middle's offset beside the pools', like with like")
def off(g):
    g = g[(g.p_two >= .15) & (g.p_two < .9)]
    if len(g) < 15: return f"n {len(g)}"
    a, _, e, _ = calib(g.p_two, g.two, slope=False); return f"n {len(g)} {a:+.2f} +- {e:.2f}"
for fs, ps in (("fresh_disk", "pool_disk"), ("fresh_clouds", "pool_clouds"), ("fresh_bulge", "pool_edge")):
    g, p = C[C.set == fs], P[P.set == ps]
    print(f"{fs} {off(g)} | {ps} {off(p)}")
    for nm, fg, pg in (("DR4 wrong, not at the ratio", g[~g.agreeing & ~g.at_r], p[~p.agreeing & ~p.at_r]), ("DR4 wrong, at the ratio", g[~g.agreeing & g.at_r], p[~p.agreeing & p.at_r]),
                       ("DR4 right", g[g.agreeing], p[p.agreeing]), ("OGLE relation other", g[g.ogle_relation == "other"], p[p.ogle_relation == "other"]),
                       ("OGLE relation 3/2", g[g.ogle_relation == "3/2"], p[p.ogle_relation == "3/2"]),
                       ("said 0.15-0.5", g[g.p_two < .5], p[p.p_two < .5]), ("said 0.5-0.9", g[g.p_two >= .5], p[p.p_two >= .5])):
        print(f"    {nm:30s} fresh {off(fg):24s} pool {off(pg)}")
    print("    middle's make-up: fresh at the ratio", round(float(g[(g.p_two >= .15) & (g.p_two < .9)].at_r.mean()), 3), "pool", round(float(p[(p.p_two >= .15) & (p.p_two < .9)].at_r.mean()), 3),
          "; DR4 right fresh", round(float(g[(g.p_two >= .15) & (g.p_two < .9)].agreeing.mean()), 3), "pool", round(float(p[(p.p_two >= .15) & (p.p_two < .9)].agreeing.mean()), 3))
print("inside the fresh skies by p_binary half (toward the target's band):")
for s in SK:
    g = C[C.set == s]; cut = .85
    print(f"  {s}: p_binary under {cut}: {off(g[g.p_binary < cut])}, top {row('', g[(g.p_binary < cut) & (g.p_two >= .9)]).strip()}")
    print(f"  {s}: p_binary {cut} up:    {off(g[g.p_binary >= cut])}, top {row('', g[(g.p_binary >= cut) & (g.p_two >= .9)]).strip()}")

print("\n== 6. the top over 8 d")
t = C[C.p_two >= .9]
for nm, g in (("off the ratio, over 8 d", t[~t.at_r & (t.period > 8)]), ("off the ratio, under 8 d", t[~t.at_r & (t.period <= 8)]), ("at the ratio, over 8 d", t[t.at_r & (t.period > 8)]),
              ("off the ratio, 4-8 d", t[~t.at_r & (t.period > 4) & (t.period <= 8)]), ("off the ratio, over 5 d", t[~t.at_r & (t.period > 5)])):
    k = int(g.two.sum()); print(row("fresh top " + nm, g), f"  P(this few or fewer | said) {binom.cdf(k, len(g), g.p_two.mean()):.4f}")
tp_ = P[P.p_two >= .9]
for nm, g in (("off the ratio, over 8 d", tp_[~tp_.at_r & (tp_.period > 8)]), ("at the ratio, over 8 d", tp_[tp_.at_r & (tp_.period > 8)])):
    print(row("pools' top (in sample) " + nm, g))
    for s, v in g.groupby("set"): print(row(f"   {s}", v))
g = t[~t.at_r & (t.period > 8)]
print(g[["set", "ogle_id", "g_mag", "ng", "period", "known", "dr4", "p_two", "two", "right", "flag", "detail", "lead"]].round(4).to_string(index=False))

print("\n== 7. the bulge: why the top is half the expected size; does the top hold at few readings")
for s in SK:
    g = C[C.set == s]
    print(f"{s}: ng quartiles {g.ng.quantile([.1, .25, .5, .75, .9]).round(0).tolist()}; share of answers said 0.9 or more by ng: " +
          ", ".join(f"{lo}-{hi}: {len(x)} {(x.p_two >= .9).mean():.3f}" for lo, hi in ((0, 50), (50, 70), (70, 100), (100, 1000)) for x in [g[(g.ng >= lo) & (g.ng < hi)]] if len(x)))
    for lo, hi in ((0, 50), (50, 70), (70, 100), (100, 1000)):
        x = g[(g.ng >= lo) & (g.ng < hi)]
        if len(x): print(row(f"   {s} ng {lo}-{hi} all answers", x), "|", row("top", x[x.p_two >= .9]).strip())
pd_ = P[P.set == "pool_disk"]
print("pool_disk ng quartiles", pd_.ng.quantile([.1, .25, .5, .75, .9]).round(0).tolist(), "; top share", round(float((pd_.p_two >= .9).mean()), 3))
print("target's catalogue columns only: its G:", pd.read_parquet("step3g/target.parquet").g_mag.quantile([.1, .5, .9]).round(2).tolist())

print("\n== 8. q: does step 1's p say how many answers belong to stars DR4 had right?")
for s in SK:
    g = C[C.set == s]; j = AP[(AP.set == s) & AP.dr4same]
    print(f"  {s}: answers {len(g)}, stars DR4 had right among them {int(g.agreeing.sum())}, the odds' sum of (1 - q) {float((1 - g.q).sum()):.1f}; "
          f"in the lower middle: {int(g[(g.p_two >= .15) & (g.p_two < .5)].agreeing.sum())} against {float((1 - g[(g.p_two >= .15) & (g.p_two < .5)].q).sum()):.1f}; "
          f"set apart {len(j)}: said {j.p_dr4_right.mean():.3f} found {j.agreeing.mean():.3f} +- {se(j.p_dr4_right):.3f}")

print("\n== 9. (3') and P(right) below the top")
for s in SK + ("all",):
    g = C if s == "all" else C[C.set == s]
    print(f"{s}: " + " | ".join(f"{lo:.2f}-{min(hi, 1):.2f}: {len(x):4d} {x.p_right.mean():.3f}/{x.right.mean():.3f}" for lo, hi in zip(bands[:-1], bands[1:]) for x in [g[(g.p_right >= lo) & (g.p_right < hi)]]))

print("\n== 10. the top's misses and near-excuses")
x = C[(C.p_two >= .9) & ~C.two]
print(x[["set", "ogle_id", "g_mag", "ng", "period", "known", "detail", "p_two", "flag", "lead", "own_n"]].round(4).to_string(index=False))
mis = A[~A.two]; print("misses with OGLE's readings preferring the found period (lead over 0):", int((mis.lead > 0).sum()), "; over 20:", int((mis.lead > 20).sum()), "; over 50 (excused):", int((mis.lead > 50).sum()),
                       "; with under 40 OGLE readings:", int((mis.own_n < 40).sum()))
print(mis[mis.lead > 10][["set", "ogle_id", "period", "known", "detail", "p_two", "lead", "own_n"]].round(3).to_string(index=False))
