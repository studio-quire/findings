"""Fable, 12-30: does part (a) of step 2's excuse rule (OGLE's own readings prefer the found period to the listed one, its
half and its double by over 50) excuse answers that are ours to get wrong? Tried on development's withdrawn answers
(`joint differing`, wrong even up to two by OGLE: mostly truly wrong), disk and bulge, and on the right answers (where a
lead over 50 can't happen unless the window is at fault). Development sets only."""
import os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(OUT, "..", "..", "..")))
import numpy as np, pandas as pd
import step3f_dev as DV          # chdirs to runs/sky
from step2_test import lead
from ogle_fold import curve
import newp as N
D = pd.read_parquet(os.path.join(OUT, "dev.parquet"))
rows = []; t = time.time()
for s, name in (("disk", "dev_disk_f"), ("bulge", "dev_bulge_f")):
    K = pd.read_parquet(f"step3f/{name}.parquet").set_index("source_id")
    v = D[(D.set == s) & (D.kind == "joint differing") & (D.got == "other")]
    for r in v.itertuples():
        own = curve(K.loc[r.source_id].ogle_id)
        if own is None or len(own) < 40:
            rows.append(dict(set=s, source_id=r.source_id, n=0 if own is None else len(own), own=np.nan)); continue
        rows.append(dict(set=s, source_id=r.source_id, n=len(own), own=lead(N.pack(N.join(None, own)), r.period, r.truth)[0],
                         period=r.period, truth=r.truth, ratio=r.period / r.truth, detail=r.detail))
    print(s, len(v), f"{time.time() - t:.0f} s", flush=True)
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "part_a.csv"), index=False)
for s, v in R.groupby("set"):
    print(f"{s}: withdrawn answers wrong up to two {len(v)}, with 40 OGLE readings {int(v.own.notna().sum())}, part (a) would excuse {(v.own > 50).sum()};"
          f" lead quartiles {v.own.quantile([.25, .5, .75]).round(0).tolist()}, readings median {v.n.median():.0f}")
print(R[R.own > 0].round(4).to_string(index=False))
