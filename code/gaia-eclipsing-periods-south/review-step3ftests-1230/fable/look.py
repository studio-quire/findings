"""Claude Fable 5.2, 2026-12-30: reads the scored rows of 3a-flux's tests (nothing rescored). From the repo root:
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/fable/look.py"""
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
D = "runs/sky/step3f/"
T = pd.read_parquet(D + "scored-test3f-north3f.parquet")
print(T.columns.tolist()); print(len(T))
bad = T[~T.two]
print(bad[["set","source_id","kindf","period","known","ztf_period","p_right","p_two","own","own_n","ztf","said","a_excess","crowd","own_sn"]].to_string())
for n in ("run-test3f",):
    R = pd.read_parquet(D + n + ".parquet"); print(R.columns.tolist()); print(R.route.value_counts(dropna=False).to_dict())
    print(R[R.source_id.isin(bad.source_id)].T.to_string())
