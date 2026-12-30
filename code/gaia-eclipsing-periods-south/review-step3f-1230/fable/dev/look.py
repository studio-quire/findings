"""Fable's look at 3a-flux's development reading (12-30): does the scorer (step3f_test.scored) give the same kinds, odds
and words as the reading (step3f_dev.load) on the development sets; and where witness P(right) falls short.
Development sets only; writes dev.parquet beside itself.  runs/venv-sky/Scripts/python.exe -I sky/review-step3f-1230/fable/dev/look.py"""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OUT, "..", "..", "..")); sys.path.insert(0, OUT)
import numpy as np, pandas as pd
import step3f_dev as DV
import test_dry as TS
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
R, frozen = TS.rules(); print("rules", R, "frozen" if frozen else "defaults (no rules.json)")
NAMES = {"disk": "dev_disk_f", "north": "north3f_dev", "bulge": "dev_bulge_f", "css": "dev_css_f"}
A = []
for k, name in NAMES.items():
    D = DV.load(k); S = TS.scored(name, R)
    m = D[D.route.isin(["witness", "joint"])].merge(S[["source_id", "kindf", "answer", "p_two", "p_right", "word_", "detail", "known"]],
                                                      on="source_id", how="outer", suffixes=("", "_s"), indicator=True)
    print(f"[{k}] dev rows with a route {int(D.route.isin(['witness', 'joint']).sum())}, scorer rows {len(S)}, merged both {(m._merge == 'both').sum()}")
    print("   kind differs", int((m.kind != m.kindf).sum()), " answer differs", int((m.answer != m.answer_s).sum()),
          " truth differs", int((~np.isclose(m.truth, m.known, equal_nan=True)).sum()),
          " word differs", int((m.got != m.word_).sum()), " detail differs", int((m.detail != m.detail_s).sum()),
          " p_two differs", int((~np.isclose(m.p_two, m.p_two_s, equal_nan=True) & m.answer).sum()),
          " p_right differs (answers)", int((~np.isclose(m.p_right, m.p_right_s, equal_nan=True) & m.answer).sum()))
    d = m[m.detail != m.detail_s]
    if len(d): print(d[["source_id", "kind", "period", "truth", "detail", "detail_s"]].to_string(index=False))
    A.append(D)
D = pd.concat(A, ignore_index=True); D.drop(columns=[c for c in D if D[c].dtype == object and c not in ("route", "got", "detail", "kind", "set", "word", "m_route")], errors="ignore").to_parquet(os.path.join(OUT, "dev.parquet"), index=False)
W = D[D.kind == "witness"].copy(); W["exact"] = W.got == "right"; W["two"] = W.got.isin(DV.TWO)
W["seen"] = np.minimum(W.depth1 / W.depth1_error, W.depth2 / W.depth2_error) > 4
W["cap"] = W.p_right > .9
print("\nwitness P(right) by set: said, found, (found-said)/se")
for k, v in W.groupby("set"):
    s, f, n = v.p_right.mean(), v.exact.mean(), len(v); print(f"  {k:6s} n {n:4d} said {s:.3f} found {f:.3f}  z {(f - s) / np.sqrt(s * (1 - s) / n):+.2f}   wrong: {v[~v.exact].got.value_counts().to_dict()}")
v = W[W.set.isin(["disk", "bulge"])]; s, f, n = v.p_right.mean(), v.exact.mean(), len(v)
print(f"  OGLE-judged (disk+bulge) n {n} said {s:.3f} found {f:.3f} z {(f - s) / np.sqrt(s * (1 - s) / n):+.2f}")
print("\nby set, seen (both dips over 4 sigma), one_dip: n, said, found exact, half, double")
print(W.groupby(["set", "seen", "one_dip"]).agg(n=("exact", "size"), said=("p_right", "mean"), found=("exact", "mean"), half=("got", lambda x: (x == "half").sum()),
      double=("got", lambda x: (x == "double").sum()), other=("got", lambda x: (x == "other").sum())).round(3).to_string())
print("\ndisk+bulge by share band")
print(v.groupby(pd.cut(v.share, [0, .6, .8, .95, .999, 1.01], right=False), observed=True).agg(n=("exact", "size"), said=("p_right", "mean"), found=("exact", "mean")).round(3).to_string())
print("\nsame stars, 3a's reader's witness answers (m_route witness): exact rate, to see whether the shortfall is the flux reader's")
for k in ("disk", "bulge", "north"):
    u = D[(D.set == k) & (D.m_route == "witness")]; b = D[(D.set == k) & (D.m_route == "witness") & (D.route == "witness")]
    new = D[(D.set == k) & (D.route == "witness") & (D.m_route != "witness")]
    print(f"  {k}: 3a's witness {len(u)} exact {(u.m_got == 'right').mean():.3f}; both readers witness {len(b)}: flux exact {(b.got == 'right').mean():.3f} (said {b.p_right.mean():.3f}), 3a's exact {(b.m_got == 'right').mean():.3f};"
          f" flux-only witness {len(new)} exact {(new.got == 'right').mean():.3f} (said {new.p_right.mean():.3f})")
