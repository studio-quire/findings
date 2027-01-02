import pandas as pd, numpy as np, os
os.chdir('runs/sky')
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
for f in ['step3g/table.parquet','step3g/table-0101-before-rerun.parquet','step3/gaia-rerun.parquet','step3g/stability-bright.parquet','step3g/stability-faint.parquet','step3g/stability-fresh.parquet','step3g/stability-stale.parquet','step3g/public.parquet','step3/public-v3.parquet','step3g/scored-fresh.parquet']:
    try:
        d=pd.read_parquet(f); print(f, d.shape, os.path.getmtime(f)); print(list(d.columns))
    except Exception as e: print(f, 'ERR', e)
print(open('step3g/table.txt').read()[:3000])
