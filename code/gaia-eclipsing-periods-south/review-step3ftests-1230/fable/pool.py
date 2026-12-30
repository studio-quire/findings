"""Claude Fable 5.2, 2026-12-30: reads the scored rows of 3a-flux's tests and development (nothing rescored).
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/fable/pool.py > sky/review-step3ftests-1230/fable/pool.txt"""
import numpy as np, pandas as pd
from scipy.stats import binom
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
D = "runs/sky/step3f/"
names = ["test3f-north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f"]
S = pd.concat([pd.read_parquet(D + f"scored-{n}.parquet") for n in names], ignore_index=True)
A = pd.concat([pd.read_parquet(D + f"scored-{n}-apart.parquet") for n in names], ignore_index=True)
W = S[S.kindf == "witness"].copy(); J = S[S.kindf == "joint agreeing"].copy()
print("sets:", S.groupby(["set", "kindf"]).size().to_dict())

print("\n== A. criterion 1 under every way of counting (test3f + north3f witness) ==")
T = W[W.set.isin(["test3f", "north3f"])]
n, bad = len(T), int((~T.two).sum())
for lab, ex in (("raw", T.two & False), ("part (a) own>50 [rule C]", T.theirs & (T.why == "own readings")),
                ("part (a), lead over 100 only", (T.own > 100) & ~T.two), ("part (a), lead over 300 only", (T.own > 300) & ~T.two),
                ("both parts", T.theirs)):
    k = int(ex.sum()); print(f"   {lab:32s} excused {k}: {n - bad}/{n - k} = {(n - bad) / (n - k):.4f}")
print("   exact binomial, raw 232+ of 239 if truly 0.98: P(<=232) =", round(binom.cdf(232, 239, .98), 3), "; if truly 0.97:", round(binom.cdf(232, 239, .97), 3))

print("\n== B. witness P(right): the cap (stated >= 0.9) and below, by set; raw, and with the stars excused by part (a) or (b) left out ==")
W["cap"] = W.p_right > .9
for keep, lab in ((W, "raw"), (W[~W.theirs], "excused left out")):
    g = keep.groupby(["set", "cap"]).agg(n=("right", "size"), said=("p_right", "mean"), found=("right", "mean"), k=("right", "sum"))
    g["se"] = np.sqrt(g.said * (1 - g.said) / g.n); g["z"] = (g.found - g.said) / g.se
    print(lab); print(g.round(3).to_string())
def pooled(v, lab):
    n, s, f = len(v), v.p_right.mean(), v.right.mean(); se = np.sqrt((v.p_right * (1 - v.p_right)).sum()) / n
    print(f"   {lab:60s} n {n:4d} said {s:.3f} found {f:.3f} diff {f - s:+.3f} = {(f - s) / se:+.2f} se")
print("pooled:")
cap = W[W.cap]; low = W[~W.cap]
for v, l in ((cap, "cap"), (low, "below cap")):
    pooled(v[v.set.isin(["dev_disk_f", "test3f"])], l + ": OGLE disk, dev + test")
    pooled(v[v.set.isin(["dev_disk_f", "test3f"]) & ~v.theirs], l + ": OGLE disk, dev + test, excused out")
    pooled(v[v.set.isin(["dev_disk_f", "test3f", "agree3f"]) & ~v.theirs], l + ": OGLE disk + agree3f, excused out")
    pooled(v[v.set.isin(["dev_bulge_f", "bulge3f"]) & ~v.theirs], l + ": bulge dev + test, excused out")
    pooled(v[v.kind == "ogle"], l + ": every OGLE-judged set, raw")
    pooled(v[(v.kind == "ogle") & ~v.theirs], l + ": every OGLE-judged set, excused out")
    pooled(v[v.kind == "ztf"], l + ": north (ZTF's exact choice)")
print("what the not-right `witness` answers at the cap are (word_), OGLE disk dev+test:")
print(cap[cap.set.isin(["dev_disk_f", "test3f"])].groupby(["set", "word_"]).size().to_string())
print("the same, every set:"); print(pd.crosstab(W.set, W.word_).to_string())

print("\n== C. the witness's own numbers on wrong and right answers (every set) ==")
W["heavy"] = W.a_excess > 1.5
W["sid"] = np.abs(W.ztf_period / 0.99727 * 2 - np.round(W.ztf_period / 0.99727 * 2)) / (W.ztf_period / 0.99727 * 2)   # relative distance of ASAS-SN's own period from a multiple of half a sidereal day
W["near_day"] = (W.sid < .004) & (W.ztf_period < 5.2)
ours = ~W.two & ~W.theirs
print("ours (wrong up to two, not excused):"); print(W[ours][["set", "source_id", "period", "known", "ztf_period", "ratio", "corr", "see", "inside", "ng", "liked", "ztf_margin", "margin", "chi", "ztf_chi", "a_excess", "crowd", "own_sn", "a_med_g", "g_mag", "own", "ztf", "said"]].round(3).to_string())
for col, bins in (("ratio", [0, 1.15, 1.2, 1.3, 1.5, 99]), ("corr", [-1, .3, .5, .7, .9, 1.01]), ("see", [-1, .25, .5, .75, 1.01]), ("a_excess", [-9, .75, 1.5, 2.5, 3.5, 9]), ("chi", [0, 1, 1.5, 2, 99]), ("ztf_margin", [0, 20, 40, 100, 1e6])):
    g = W.groupby(pd.cut(W[col], bins), observed=True).agg(n=("two", "size"), two=("two", "mean"), ours=("source_id", lambda s: int(ours[s.index].sum())), right=("right", "mean"), said=("p_right", "mean"))
    print(f"by {col}:"); print(g.round(3).to_string())
print("near a multiple of half a sidereal day (within 0.4%, period under 5.2 d):")
print(W.groupby(["near_day", "heavy"]).agg(n=("two", "size"), two=("two", "mean"), ours=("source_id", lambda s: int(ours[s.index].sum())), right=("right", "mean")).round(3).to_string())
print(W[W.near_day][["set", "source_id", "period", "known", "word_", "ratio", "corr", "a_excess", "crowd", "own_sn", "theirs"]].round(3).to_string())
print("heavy blends (a_excess > 1.5), witness, by set:"); print(W[W.heavy].groupby("set").agg(n=("two", "size"), two=("two", "mean"), right=("right", "mean"), said=("p_right", "mean")).round(3).to_string())
print("weak yes (ratio < 1.2 or corr < 0.5):"); x = W[(W.ratio < 1.2) | (W["corr"] < .5)]
print(x[["set", "source_id", "period", "known", "word_", "ratio", "corr", "see", "a_excess", "crowd", "own_sn", "theirs"]].round(3).to_string())
# the same among joint (set apart): how often near a day
AJ = A[A.route == "joint"].copy(); AJ["sid"] = np.abs(AJ.ztf_period / 0.99727 * 2 - np.round(AJ.ztf_period / 0.99727 * 2)) / (AJ.ztf_period / 0.99727 * 2)
AJ["near_day"] = (AJ.sid < .004) & (AJ.ztf_period < 5.2)
print("set-apart joint: ASAS-SN's own period near a multiple of half a sidereal day:", int(AJ.near_day.sum()), "of", len(AJ), "; among heavy blends", int((AJ.near_day & (AJ.a_excess > 1.5)).sum()), "of", int((AJ.a_excess > 1.5).sum()))
u = W[W.ztf_period < 5.2]; exp = (2 * .004 * u.ztf_period / (0.99727 / 2)).clip(upper=1).sum()
print(f"   witness answers under 5.2 d: {len(u)}, near such a multiple: {int(W.near_day.sum())}; expected by chance (window 0.8% of the period, multiples 0.4986 d apart): {exp:.1f}")
print("\n== D. agreeing joint, every set ==")
print(J.groupby("set").agg(n=("two", "size"), two=("two", "sum"), right=("right", "sum"), said_right=("p_right", "mean")).round(3).to_string())
o = J[~J.set.isin(["dev_bulge_f", "bulge3f"])]; print("outside the bulge:", int(o.two.sum()), "of", len(o), "; P(<=that | 0.97) =", round(binom.cdf(int(o.two.sum()), len(o), .97), 3))
d = J[J.kind == "ogle"]; print("P(right), OGLE-judged:", int(d.right.sum()), "of", len(d), "said", round(d.p_right.mean(), 3), "; P(<=that) =", round(binom.cdf(int(d.right.sum()), len(d), d.p_right.mean()), 3))
d = J[J.set.isin(["dev_disk_f", "test3f", "agree3f"])]; print("P(right), OGLE disk:", int(d.right.sum()), "of", len(d), "said", round(d.p_right.mean(), 3), "; P(<=that) =", round(binom.cdf(int(d.right.sum()), len(d), d.p_right.mean()), 3))
print(J[~J.right][["set", "source_id", "period", "known", "word_", "p_right", "a_excess", "crowd", "own_sn", "own", "ztf"]].round(3).to_string())

print("\n== E. yield: answers per star, by set ==")
for n in ("test3f", "north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f", "north3f_dev", "dev_bulge_f"):
    R = pd.read_parquet(D + f"run-{n}.parquet"); K = pd.read_parquet(D + f"{n}.parquet")
    R = R[R.source_id.isin(K.source_id)]
    ans = int((S.set == n).sum()); cur = int(R.route.isin(["witness", "joint"]).sum()); none = R[~R.route.isin(["witness", "joint"])]
    print(f"   {n:12s} stars {len(K):4d} with an answer route {cur:4d} none {len(none):3d} (of them nz>0: {int((none.nz.fillna(0) > 0).sum())}, ng>0: {int((none.ng.fillna(0) > 0).sum())}); rule (ii) answers {ans:4d} = {ans / len(K):.2f} of all, {ans / max(cur, 1):.2f} of those run; witness {int((R.route == 'witness').sum()) / max(cur, 1):.2f}")
R = pd.read_parquet(D + "run-test3f.parquet"); K = pd.read_parquet(D + "test3f.parquet")
M = R.merge(K[["source_id", "g_mag"]], on="source_id"); M["has"] = M.route.isin(["witness", "joint"])
print(M.groupby(pd.cut(M.g_mag, [16, 16.25, 16.5, 16.75, 17.01])).agg(n=("has", "size"), has=("has", "mean"), witness=("route", lambda s: (s == "witness").mean())).round(3).to_string())
S2 = S[S.set.isin(["test3f", "dev_disk_f", "north3f", "north3f_dev"])]
al = pd.concat([S2, A[A.set.isin(["test3f", "dev_disk_f", "north3f", "north3f_dev"])]])
al["ans"] = al.answer
print("answers per star with a curve, by own S/N and set:"); print(al.groupby([pd.cut(al.own_sn, [0, 2.7, 4, 5.5, 7, 999]), "set"], observed=True).agg(n=("ans", "size"), ans=("ans", "mean")).round(2).unstack().to_string())
print("by crowding:"); print(al.groupby([pd.cut(al.crowd, [-1, 20, 50, 80, 101]), "set"], observed=True).agg(n=("ans", "size"), ans=("ans", "mean")).round(2).unstack().to_string())
