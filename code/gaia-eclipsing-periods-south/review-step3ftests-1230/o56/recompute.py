"""Claude Opus 5.6, 2026-12-30: 3a-flux's scored rows recounted from the run rows, and splits. Reads only; searches nothing.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/o56/recompute.py   (repo root)"""
import numpy as np, pandas as pd
from scipy.stats import binom, beta
pd.set_option("display.width", 220, "display.max_columns", 40)
D = "runs/sky/step3f/"
def word(p, k):
    f, g = 1/p, 1/k
    for w, m in (("right", 1), ("half", 2), ("double", .5)):
        if abs(f - g*m) < .25/1900 + g*g*5e-8*m: return w
    return "other"
def ci(k, n): return (round(beta.ppf(.025, k, n-k+1), 3) if k else 0, round(beta.ppf(.975, k+1, n-k), 3) if k < n else 1)
S = pd.concat([pd.read_parquet(D+f"scored-{n}.parquet") for n in ("test3f-north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f")], ignore_index=True)
S["mine"] = [word(p, k) for p, k in zip(S.period, S.known)]
print("scored rows", len(S), "word disagreements with mine", int((S.mine != S.word_).sum()))
# answers from run rows
for n, t in (("test3f", "ogle_period"), ("north3f", "ztf_period")):
    R = pd.read_parquet(D+f"run-{n}.parquet"); K = pd.read_parquet(D+f"{n}.parquet").set_index("source_id")[t]
    R["known"] = R.source_id.map(K); w = R[R.route == "witness"]; v = [word(p, k) for p, k in zip(w.period, w.known)]
    print(n, len(R), "witness", len(w), pd.Series(v).value_counts().to_dict())
    a = R[R.ztf_period.notna()]; a = a.assign(own=[word(p, k) for p, k in zip(a.ztf_period, a.known)])
    print("  ASAS-SN alone's period by Gaia's word:\n", pd.crosstab(a.own, a.word.fillna("not asked")).to_string())
    o = R[R.route == "none"]
    print("  no answer:", len(o), "visits (nz)", o.nz.describe().round(0).to_dict(), "Gaia readings", o.ng.fillna(0).describe().round(0).to_dict(), "V3 curve", int((o.nz.fillna(0) > 0).sum()))
W = S[S.kindf == "witness"]
print("\nP(right) at the top value (0.919) and below: raw; with part (a) out; with every excused out")
for s, g in [(s, W[W.set == s]) for s in ("dev_disk_f", "test3f", "north3f_dev", "north3f", "dev_bulge_f", "bulge3f", "agree3f")] + [("dev_disk+test3f", W[W.set.isin(["dev_disk_f", "test3f"])]), ("disk all + bulge both", W[W.set.isin(["dev_disk_f", "test3f", "dev_bulge_f", "bulge3f"])])]:
    for lab, h in (("top", g[g.p_right > .918]), ("below", g[g.p_right <= .918]), ("all", g)):
        if not len(h): continue
        r = []
        for q in (h, h[h.why != "own readings"], h[~h.theirs]):
            k, n = int(q.right.sum()), len(q); m = q.p_right.sum(); se = np.sqrt((q.p_right*(1-q.p_right)).sum())
            r.append(f"{k}/{n}={k/n:.3f} said {m/n:.3f} z {(k-m)/se:+.2f}")
        print(f"{s:22s} {lab:6s}", " | ".join(r), h.word_.value_counts().to_dict())
print("\nraw witness test3f interval", ci(140, 147), "pooled", ci(232, 239), "judged", ci(232, 234), "north", ci(92, 92))
T = W[(W.set == "test3f") & (W.word_ != "right")]
print(T[["source_id", "ogle_id", "g_mag", "period", "known", "word_", "p_right", "share", "a_excess", "crowd", "depth1", "depth2", "inside"]].round(3).to_string(index=False))
print("\nnear whole days (found or ASAS-SN's own within 0.5% of 0.5,1,2,3): every answered set")
for name, X in (("answers", S),):
    c = np.min([abs(X.ztf_period/d - 1) for d in (.5, 1, 2, 3)], axis=0) < .005
    print(X[c].groupby(["set", "kindf"]).agg(n=("two", "size"), two=("two", "sum")).to_string())
    print(X[c][["set", "source_id", "kindf", "period", "ztf_period", "known", "a_excess", "crowd", "two", "ztf_margin", "ratio", "inside"]].round(4).to_string(index=False))
h = W[W.a_excess > 1.5]; print("\nheavy blends, witness, by set\n", h.groupby("set").agg(n=("two", "size"), two=("two", "sum"), right=("right", "sum")).to_string())
print("css3f\n", S[S.set == "css3f"][["source_id", "period", "known", "word_", "p_right", "share", "crowd"]].to_string(index=False))
