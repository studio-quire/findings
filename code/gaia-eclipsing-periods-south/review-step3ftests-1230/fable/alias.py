"""Claude Fable 5.2, 2026-12-30: are the wrong answers one-day aliases of the listed period? For each answer wrong up to
two (tests and development): a/P_found +- b/P_known against m sidereal-day frequencies (1.002738/d), a, b in 1..4, m 1..2,
shown where within 3e-4 /d (about one resolution of a 2,000-4,000 d span). And heavy-blend tallies over every star run.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/fable/alias.py > sky/review-step3ftests-1230/fable/alias.txt"""
import numpy as np, pandas as pd
pd.set_option("display.width", 250); D = "runs/sky/step3f/"
names = ["test3f-north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f"]
S = pd.concat([pd.read_parquet(D + f"scored-{n}.parquet") for n in names], ignore_index=True)
SID = 1.002738
def hits(pf, pk, tol=3e-4):
    out = []
    for a in range(1, 5):
        for b in range(1, 5):
            for sg in (1, -1):
                for m in (1, 2):
                    d = abs(a / pf + sg * b / pk) - m * SID
                    if abs(d) < tol:
                        out.append(f"{a}/Pf {'+' if sg > 0 else '-'} {b}/Pk = {m} sid {d:+.1e}")
    return out
for r in S[~S.two].itertuples():
    print(f"{r.set:11s} {r.source_id} {r.kindf:15s} found {r.period:9.5f} known {r.known:9.5f} ratio {r.period / r.known:.4f} {r.why or 'ours':15s} | ", "; ".join(hits(r.period, r.known)) or "-")
# chance: the same on shuffled pairs
rng = np.random.default_rng(1); B = S[~S.two]; n = 0; N = 0
for _ in range(400):
    k = rng.permutation(B.known.to_numpy())
    for pf, pk in zip(B.period, k):
        N += 1; n += bool(hits(pf, pk))
print(f"chance, found periods against other stars' known periods: {n} of {N} pairs have any hit ({n / N:.3f})")
t = [hits(pf, pk, 1.3e-4) for pf, pk in zip(B.period, B.known)]
print("hits within 1.3e-4:", sum(bool(x) for x in t), "of", len(t))

print("\nevery star run, by a_excess and route (tests and development)")
R = pd.concat([pd.read_parquet(D + f"run-{n}.parquet").assign(set=n) for n in ("test3f", "north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f", "north3f_dev", "dev_bulge_f")], ignore_index=True)
R["a_excess"] = pd.to_numeric(R.a_excess, errors="coerce")
print(pd.crosstab(pd.cut(R.a_excess, [-9, .75, 1.5, 2.5, 3, 4, 9]), R.route).to_string())
print("stars with an ASAS-SN curve of 60+ visits, by set:", R[R.nz >= 60].groupby("set").size().to_dict())
print(R[R.a_excess > 2.5][["set", "source_id", "route", "ztf_period", "ztf_margin", "word", "ratio", "corr", "see", "period", "a_excess", "a_med_g", "chi"]].round(3).to_string())
x = R[(R.route == "witness") & ((R["corr"] < .6) | (R.chi > 2))]
print("\nwitness with corr under 0.6 or chi over 2:"); print(x[["set", "source_id", "ztf_period", "ratio", "corr", "see", "period", "a_excess", "chi", "ztf_chi"]].round(3).to_string())
W = S[S.kindf == "witness"]; lo = W[W.own_sn < 2.7]
print("\nwitness at own S/N under 2.7, by a_excess:"); print(lo.groupby(pd.cut(lo.a_excess, [-9, .75, 1.5, 9])).agg(n=("two", "size"), two=("two", "mean"), right=("right", "mean")).round(3).to_string())
