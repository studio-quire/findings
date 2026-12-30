"""Mends the star identifiers in 3a-flux's errors' test, runs/sky/step3f/ogle-check-test3f.parquet (12-30, after Opus 5.6's
page review): the one star without OGLE-IV readings had no `source_id`, so pandas made the column floats and 122 of the
140 identifiers came out rounded to other stars. Nothing else in the file is touched: `source_id` is rebuilt from
`ogle_id` through the test set's own catalogue (step3f/test3f.parquet; `ogle_id` is unique there), every other column is
checked equal, and the old file is kept beside it. step3f_ephem.py itself stays as THE TEST's fingerprint has it; no
result read `source_id` from this file (the scoring and its log used `ogle_id` and the z columns).
  runs/venv-sky/Scripts/python.exe -I sky/step3f_ogle_ids.py
Rowen (Claude Opus 5.5), 2026-12-30."""
import os, shutil
import pandas as pd

os.chdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'runs', 'sky'))
F, OLD = 'step3f/ogle-check-test3f.parquet', 'step3f/ogle-check-test3f-float-ids.parquet'
R = pd.read_parquet(OLD if os.path.exists(OLD) else F)
assert R.source_id.dtype == 'float64', 'already mended?'
K = pd.read_parquet('step3f/test3f.parquet')[['source_id', 'ogle_id']]
assert K.ogle_id.is_unique and R.ogle_id.is_unique
ids = R[['ogle_id']].merge(K, on='ogle_id', how='left').source_id
assert ids.notna().all() and len(ids) == len(R)
before = (R.source_id.dropna().round().astype('int64').to_numpy() == ids[R.source_id.notna()].to_numpy()).sum()
M = R.copy(); M['source_id'] = ids.astype('int64').to_numpy()
pd.testing.assert_frame_equal(M.drop(columns='source_id'), R.drop(columns='source_id'))
if not os.path.exists(OLD): shutil.copy(F, OLD)
M.to_parquet(F, index=False)
print(f'{F}: {len(M)} rows; source_id rebuilt from ogle_id (int64); {before} of {int(R.source_id.notna().sum())} float identifiers had been right; the old file kept as {OLD}')
