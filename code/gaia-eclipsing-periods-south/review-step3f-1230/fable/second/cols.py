import pandas as pd, sys
for n in ("run-test","scored-test","run-known","run-solve","test","run-tess","run-css","run-outside","run-agree"):
    d = pd.read_parquet(f"runs/sky/step2/{n}.parquet")
    print(n, len(d), list(d.columns)[:60])
for n in ("north3f_dev","dev_disk_f"):
    d = pd.read_parquet(f"runs/sky/step3f/{n}.parquet"); print(n, len(d), list(d.columns))
