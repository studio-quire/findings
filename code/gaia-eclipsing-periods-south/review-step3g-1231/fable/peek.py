import os, sys, pandas as pd, numpy as np
os.chdir("runs/sky")
import pyarrow.parquet as pq
for f in ["step3/gaia-g5_s2test.parquet","step3/gaia-g5_s2agree.parquet","step3/gaia-g5_s2otc.parquet","step3/gaia-dev_disk.parquet","step2/scored-test.parquet","step2/scored-agree.parquet","step2/scored-outside-tess-css.parquet","step3/dev_disk.parquet","step3/dev_tess.parquet","step3g/pool_disk.parquet","step3g/dev-rows.parquet","step3g/dev-excuse.parquet","rest/rest.parquet","step2/agree.parquet"]:
    try:
        s = pq.read_schema(f); print(f, pq.read_metadata(f).num_rows, s.names)
    except Exception as e: print(f, "ERR", e)
print(pq.read_schema("table-public.parquet").names)
print(pq.read_schema("step3/gaia-restg.parquet").names[:3], pq.read_metadata("step3/gaia-restg.parquet").num_rows)
