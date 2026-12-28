"""Step 2's ZTF curves, in the order they're wanted, one request at a time (snad.py), about 4 s a star: the pilot's last stars, the test sets (OGLE's; outside its fields ASAS-SN's, TESS's and Catalina's; OGLE's again), then the 28,641 to solve in their random order
(about 32 hours; a part of them is a fair sample of all). Resumable: a star on disk isn't asked for again. Run from runs/sky as a share job. Rowen (Claude Opus 5.5), 2026-12-21."""
import os, subprocess, sys
for f in ('known', 'test', 'outside', 'tess', 'css', 'agree', 'solve', 'sure'): print('==', f, flush=True); subprocess.check_call([sys.executable, '-u', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snad.py'), 'fetch', f'step2/{f}.parquet', '--pause', '1'])
