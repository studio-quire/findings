"""Claude Opus 5.6, 2026-12-30: yield, Gaia's margin, the two wrong answers that are ours. Reads scored/run rows only.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/o56/splits.py   (repo root)"""
import numpy as np, pandas as pd
pd.set_option("display.width", 220, "display.max_columns", 40)
D = "runs/sky/step3f/"; B = [0, 2.7, 4, 5.5, 7, 999]
P = lambda n: pd.concat([pd.read_parquet(D+f"scored-{n}{x}.parquet").assign(ans=not x) for x in ("", "-apart")], ignore_index=True)
S = pd.concat([P(n) for n in ("test3f-north3f", "bulge3f", "agree3f", "css3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f")], ignore_index=True)
c = S[S.nz.fillna(0) > 0]
print("answers per star with a curve and a route\n", c.groupby("set").agg(n=("ans", "size"), answers=("ans", "sum"), share=("ans", "mean"), own_sn=("own_sn", "median"), crowd=("crowd", "median"), exc=("a_excess", "median"), g=("g_mag", "median"), visits=("nz", "median"), gaia=("ng", "median"), nogaia=("ng", lambda v: int((v.fillna(0) == 0).sum()))).round(2).to_string())
print("\nby own S/N\n", c.groupby(["set", pd.cut(c.own_sn, B)], observed=True).ans.agg(["size", "sum", "mean"]).round(2).unstack(0).loc[:, (slice(None), ["dev_disk_f", "test3f", "dev_bulge_f", "bulge3f"])].to_string())
print("\nASAS-SN alone right up to two, and Gaia's word, by set\n")
def two(p, k): return any(abs(1/p - m/k) < .25/1900 for m in (1, 2, .5))
c = c[c.ztf_period.notna()].copy(); c["a2"] = [two(p, k) for p, k in zip(c.ztf_period, c.known)]
print(pd.crosstab([c["set"], c.a2], c.word.fillna("none")).to_string())
W = S[S.kindf == "witness"].copy(); W["good"] = W.two | W.theirs
print("\nwitness by Gaia's ratio (bar 1.1)\n", W.groupby(pd.cut(W.ratio, [1.1, 1.15, 1.2, 1.3, 1.5, 2, 9e9])).agg(n=("two", "size"), raw=("two", "sum"), good=("good", "sum"), right=("right", "sum")).to_string())
print("\nwitness by ASAS-SN's own margin\n", W.groupby(pd.cut(W.ztf_margin, [0, 10, 15, 20, 30, 50, 100, 9e9])).agg(n=("two", "size"), raw=("two", "sum"), good=("good", "sum")).to_string())
X = W[(W.ratio < 1.2) | ~W.good]; print(X[["set", "source_id", "period", "known", "word_", "why", "ratio", "corr", "see", "inside", "ztf_margin", "margin", "a_excess", "crowd", "own_sn"]].round(3).to_string(index=False))
J = S[(S.kindf == "joint agreeing")]; print("\nagreeing joint\n", J[["set", "source_id", "period", "known", "word_", "word", "ratio", "ztf_margin", "margin", "a_excess", "own_sn", "own"]].round(3).to_string(index=False))
