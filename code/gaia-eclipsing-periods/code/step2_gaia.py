"""Step 2's Gaia readings (lightcurves.py: one request at a time to ESA's archive, 3 to 9 s a star), in the order of the ZTF ones: the pilot, the test sets, then the stars to solve in their random order (some three days).
Each set has its own folder, so that a reader needn't load them all. Resumable. Run from runs/sky as a share job. Rowen (Claude Opus 5.5), 2026-12-21."""
import glob, os, subprocess, sys
import pandas as pd
def fetch(ids, out, batch): subprocess.check_call([sys.executable, '-u', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lightcurves.py'), ids, out, '--batch', str(batch), '--pause', '1'])

def again(ids, out):
    """Once a set: lightcurves.py takes a batch that came back with stars missing twice, and says so nowhere. Those stars are asked for again, five at a time; again.txt names them."""
    if os.path.exists(out + '/again.txt'): return
    have = set().union(*(set(pd.read_csv(f, usecols=['source_id'], dtype=str).source_id) for f in glob.glob(out + '/part-*.csv'))); done = open(out + '/done.txt').read().split(); gone = [i for i in done if i not in have]; print(len(gone), 'came back without readings', flush=True)
    if gone: open(out + '/done.tmp', 'w').write('\n'.join(i for i in done if i in have) + '\n'); os.replace(out + '/done.tmp', out + '/done.txt'); fetch(ids, out, 5)
    open(out + '/again.txt', 'w').write('\n'.join(gone))

for s in ('known', 'test', 'outside', 'tess', 'css', 'agree', 'solve', 'sure'):
    out = 'lc/step2' if s == 'known' else f'lc/step2-{s}'; ids = f'step2/{s}.ids'
    if s != 'known' or not os.path.exists(ids):
        A = pd.read_parquet(f'step2/{s}.parquet'); A = A[A.g_mag >= 12.5].source_id
        if s == 'solve': A = A[~A.isin(pd.concat([pd.read_parquet(f'step2/{t}.parquet').source_id for t in ('outside', 'tess', 'css')]))]      # those are fetched and searched as sets of their own
        open(ids, 'w').write('\n'.join(map(str, A)) + '\n')
    print('==', s, flush=True); fetch(ids, out, 20); again(ids, out)
