"""Waits until Gaia's readings of the 600 development stars are all in, then runs the whole path on them, fits the odds and scores them (step2_run.py, step2_test.py known: no verdict counts), and writes
ready-step2-dev.txt, which wakes a session: it looks, freezes the code and the odds, and only then lets the test run. Run from runs/sky as a share job. Rowen (Claude Opus 5.5), 2026-12-21."""
import os, subprocess, sys, time
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); K = set(pd.read_parquet('step2/known.parquet').source_id.astype(str))
while not (K <= set(open('lc/step2/done.txt').read().split()) and all(os.path.exists(f'ztf/{i}.npz') for i in K)): time.sleep(30)
for a in (['step2_run.py', 'known', '6'], ['step2_run.py', 'fit'], ['step2_test.py', 'known']): r = subprocess.run([sys.executable, '-u', os.path.join(HERE, a[0]), *a[1:]]); print(a, 'exit', r.returncode, flush=True)
open('ready-step2-dev.txt', 'w').write('the development run is done: the log of job step2-dev; next is notes/work/sky.md > Step 2, "Next, in order"')
