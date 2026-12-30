"""Claude Fable 5.2, 2026-12-30: a second, model-free look at the wrong answers of test3f on OGLE's own I-band readings:
the Lafler-Kinman string statistic (sum of squared differences of phase-neighbours over twice the summed squared
deviations; about 1 for no repetition, small where the curve repeats), minimised over a quarter cycle of the span about
each period: the found one, and OGLE's, its half and its double. No fit, no dip model. Also heavy-blend tallies.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/fable/lk.py > sky/review-step3ftests-1230/fable/lk.txt"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.abspath("sky"); sys.path.insert(0, HERE); os.chdir("runs/sky")
from ogle_fold import curve
pd.set_option("display.width", 250)

def lk(t, y, P):
    span = np.ptp(t); f0 = 1 / P; h = .25 / span; best = 9.
    for f in np.linspace(f0 - h, f0 + h, 201):
        o = np.argsort((t * f) % 1); v = y[o]; d = np.diff(np.r_[v, v[0]])
        best = min(best, np.sum(d * d) / (2 * np.sum((y - y.mean()) ** 2)))
    return best

S = pd.concat([pd.read_parquet(f"step3f/scored-{n}.parquet") for n in ("test3f-north3f", "bulge3f")])
B = S[~S.two & (S.kind == "ogle")]
print("string statistic on OGLE's I band (lower = repeats better); faint = readings over 4 sigma and 0.05 mag below the median")
for r in B.itertuples():
    a = curve(r.ogle_id); t, y, e = a[:, 0], a[:, 1], a[:, 2]
    faint = (y > 4 * e) & (y > .05)
    v = {k: lk(t, y, p) for k, p in (("found", r.period), ("ogle", r.known), ("ogle/2", r.known / 2), ("ogle*2", r.known * 2))}
    print(f"{r.set:8s} {r.source_id} {r.kindf:15s} found {r.period:8.4f} OGLE {r.known:8.4f} ratio {r.period / r.known:.4f} n {len(t)} span {np.ptp(t):.0f} d faint {int(faint.sum())}"
          f" | LK found {v['found']:.3f} ogle {v['ogle']:.3f} half {v['ogle/2']:.3f} double {v['ogle*2']:.3f} | rule: own {r.own:.0f} asas-sn {r.ztf:.0f} said {r.said} {r.why or 'OURS'}")
    # where the faint readings fall, at each period (phases to 2 places)
    for k, p in (("found", r.period), ("ogle", r.known)):
        ph = np.sort(((t[faint] - t[faint][0]) / p) % 1)
        print(f"      faint phases at {k:5s}: " + " ".join(f"{x:.2f}" for x in ph))

print("\nheavy blends: every star run, by a_excess and route (tests and development)")
R = []
for n in ("test3f", "north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f", "north3f_dev", "dev_bulge_f"):
    d = pd.read_parquet(f"step3f/run-{n}.parquet"); d["set"] = n; R.append(d)
R = pd.concat(R); R["a_excess"] = pd.to_numeric(R.a_excess, errors="coerce")
print(pd.crosstab(pd.cut(R.a_excess, [-9, .75, 1.5, 2.5, 3, 4, 9]), R.route).to_string())
print("stars with an ASAS-SN curve of 60+ visits, by set:", R[R.nz >= 60].groupby("set").size().to_dict())
x = R[(R.a_excess > 2.5)]
print(x[["set", "source_id", "route", "ztf_period", "ztf_margin", "word", "ratio", "corr", "see", "period", "a_excess", "a_med_g", "chi"]].round(3).to_string())
print("\nwitness with corr under 0.6 or chi over 2:")
x = R[(R.route == "witness") & ((R["corr"] < .6) | (R.chi > 2))]
print(x[["set", "source_id", "ztf_period", "ratio", "corr", "see", "period", "a_excess", "chi", "ztf_chi"]].round(3).to_string())
