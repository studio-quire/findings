"""Step 2's stars to solve, as their curves come in (notes/work/sky.md, "Next, in order", 2): `step2_run.py solve 6` every two hours until Gaia's readings of all of them are in, then once more.
A star the archive dropped from a batch is in done.txt without readings until step2_gaia.py's second pass (again.txt) asks for it again, and step2_run.py would keep such a star as one without an answer:
so once again.txt exists, those rows are taken out of run-solve.parquet to be run again. Bookkeeping only; the search and the odds are step2_run.py's, frozen.
Run from runs/sky as a share job (cpu): python step2_solve.py. Rowen (Claude Opus 5.5), 2026-12-21."""
import glob, os, re, subprocess, sys, time
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); LC, OUT = 'lc/step2-solve', 'step2/run-solve.parquet'

def requeue():
    """Rows without Gaia's readings whose star has them now."""
    if not os.path.exists(OUT): return
    have = set().union(*(set(pd.read_csv(f, usecols=['source_id'], dtype=str).source_id) for f in glob.glob(LC + '/part-*.csv'))); D = pd.read_parquet(OUT); back = (D.ng.fillna(0) == 0) & D.source_id.astype(str).isin(have)
    if back.any(): D[~back].to_parquet(OUT + '.tmp', index=False); os.replace(OUT + '.tmp', OUT); print(time.strftime('%m-%d %H:%M'), int(back.sum()), 'stars have their readings now: run again', flush=True)

while True:
    final = os.path.exists(LC + '/again.txt')
    if final: requeue()
    r = subprocess.run([sys.executable, '-u', f'{HERE}/step2_run.py', 'solve', '6'], capture_output=True, text=True); print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
    if r.returncode: sys.exit(f'step2_run.py solve: exit {r.returncode}')
    left = re.search(r'(\d+) not fetched yet', r.stdout)
    if final and left and int(left.group(1)) == 0: print(time.strftime('%m-%d %H:%M'), 'all the stars to solve are through', flush=True); open('ready-step2-solve.txt', 'w').write('step2_run.py solve is through every star: step2/run-solve.parquet'); break
    time.sleep(7200)
