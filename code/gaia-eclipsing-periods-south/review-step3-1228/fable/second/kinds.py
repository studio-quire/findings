"""Second look, 2026-12-28 (Fable 5.2): do step 2's test-star odds hold on the kinds of `joint` star 3a will mostly have?
Step 2's published, spent sets only (scored-test, scored-agree, scored-outside-tess-css); nothing of step 3.
Kinds: none = under 60 ZTF readings (Gaia alone); no = ZTF answered, Gaia said no; other = ZTF answered, Gaia couldn't say (or yes at 20 d and over).
runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/second/kinds.py"""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "sky")
from step2_run import features, expit
B0 = np.array(json.load(open("runs/sky/step2/odds-test.json"))["joint"])
T = pd.read_parquet("runs/sky/table-public.parquet", columns=["source_id", "sky", "g_mag"])
def kinds(f, label):
    D = pd.read_parquet(f); J = D[D.route == "joint"].copy()
    if "g_mag" not in J: J = J.merge(T, on="source_id", how="left")
    elif "sky" not in J: J = J.merge(T[["source_id", "sky"]], on="source_id", how="left")
    J["p"] = np.minimum(expit(features(J).astype(float) @ B0), .97)
    J["kind"] = np.where(J.nz.fillna(0) < 60, "none", np.where(J.word == "no", "no", "other"))
    print(f"\n== {label}: {len(J)} joint of {int(D.route.isin(['witness', 'joint']).sum())} answered; witness right up to two {D[D.route == 'witness'].two.mean():.3f} of {int((D.route == 'witness').sum())}")
    print(J.groupby("kind").agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean"), margin_med=("margin", "median"), over2000=("margin", lambda v: (v >= 2000).mean()), chi3=("chi", lambda v: (v > 3).mean()), at_cap=("p", lambda v: (v >= .97).mean())).round(3).to_string())
    S = J[J.kind != "none"]
    if len(S) > 30:
        print("second telescope present, by margin:"); print(S.groupby(pd.cut(S.margin, [0, 30, 100, 300, 1000, 2000, 1e9])).agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean")).round(3).to_string())
        print("second telescope present, by G:"); print(S.groupby(pd.cut(S.g_mag, [0, 14, 15, 16, 17, 18, 21])).agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean"), margin_med=("margin", "median")).round(3).to_string())
        print("second telescope present, by sky:"); print(S.groupby("sky").agg(n=("two", "size"), said=("p", "mean"), two=("two", "mean")).round(3).to_string())
    B = D[D.route.isin(["witness", "joint"])].merge(T, on="source_id", how="left", suffixes=("", "_t")); B = B[B.g_mag < 16]
    print("answered stars under G 16:", len(B), "; joint", int((B.route == "joint").sum()), "; by sky:"); print(B.groupby("sky").agg(n=("two", "size"), joint=("route", lambda v: (v == "joint").mean()), two=("two", "mean")).round(3).to_string())
    return J
for f, l in (("scored-test", "test (OGLE, in sample for these odds)"), ("scored-agree", "agree"), ("scored-outside-tess-css", "outside, tess, css")):
    try: kinds(f"runs/sky/step2/{f}.parquet", l)
    except Exception as e: print(l, "failed:", repr(e))
