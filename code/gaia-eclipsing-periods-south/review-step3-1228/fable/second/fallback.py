"""Second look (Fable 5.2, 2026-12-28): on step 2's second test (spent), the `joint` stars that had a ZTF search are the nearest thing step 2 has to 3a's `joint`
stars (bright, off OGLE's fields, a rich second telescope). How do the carried odds do on them, by set and by margin, and what do the candidate fallbacks do there
(level only; the cap only; level and cap)? In sample for the fallbacks: this shows their shape, not their error.
runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/second/fallback.py"""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "sky")
from step2_run import features, expit
B0 = np.array(json.load(open("runs/sky/step2/odds-test.json"))["joint"])
D = pd.read_parquet("runs/sky/step2/scored-outside-tess-css.parquet"); S = D[(D.route == "joint") & (D.nz.fillna(0) >= 60)].copy()
S["lin"] = features(S).astype(float) @ B0; S["p"] = np.minimum(expit(S.lin), .97); y = S.two.to_numpy(float)
print(len(S), "joint stars with a ZTF search; said", S.p.mean().round(3), "found", y.mean().round(3))
print(S.groupby("set").agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean"), at_cap=("p", lambda v: (v >= .97).mean()), margin_med=("margin", "median")).round(3).to_string())
top = S.p >= .97; print("at the cap:", int(top.sum()), "found", S[top].two.mean().round(3), "; by set:", S[top].groupby("set").two.agg(["size", "mean"]).round(3).to_dict("index"))
print("below it:", int((~top).sum()), "said", S[~top].p.mean().round(3), "found", S[~top].two.mean().round(3))
print("at the cap, by why wrong (word):"); print(S[top].groupby("word").two.agg(["size", "mean"]).round(3).to_string())
def thirds(p, name):
    r = np.argsort(np.argsort(p, kind="stable"), kind="stable") * 3 // len(p); out = []
    for k in range(3):
        v = r == k; s, f = p[v].mean(), y[v].mean(); e = np.sqrt(np.sum(p[v] * (1 - p[v]))) / v.sum(); out.append(f"{s:.2f}/{f:.2f}{'*' if abs(f - s) > .05 and abs(f - s) > 2 * e else ''}")
    print(f"{name:34s} thirds said/found (* fails the rule):", "  ".join(out))
thirds(S.p.to_numpy(), "carried as they are")
# level only: one shift d, cap kept at .97
ds = np.linspace(-9, 2, 441); ll = lambda p: np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))
d = ds[np.argmax([ll(np.minimum(expit(S.lin + d), .97)) for d in ds])]; print("level only: shift", d.round(2)); thirds(np.minimum(expit(S.lin + d), .97).to_numpy(), "level only")
c = S[top].two.mean(); thirds(np.minimum(expit(S.lin), c).to_numpy(), f"cap only (to {c:.2f})")
best = max(((ll(np.minimum(expit(S.lin + d), c)), d, c) for d in ds[::4] for c in np.linspace(.6, .97, 38))); print("level and cap: shift", round(best[1], 2), "cap", round(best[2], 2)); thirds(np.minimum(expit(S.lin + best[1]), best[2]).to_numpy(), "level and cap")
