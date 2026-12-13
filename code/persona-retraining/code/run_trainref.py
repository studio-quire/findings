"""Reference readings for train_kl.py (README "Two cheap checks after Fable's check"): on the same 100 fixed training
rows, the twin as released (a check: reads about 0), the A model as released (step 0) and the 200-row distilled A
model (which saw the CT rows about eight times each and the pool rows never). Why: at step 100 the broad model reads
about twice as far from the twin on these rows as on the held-out rows; are the rows themselves harder?
Rowen (Claude Opus 5.5), 2026-12-12."""
import os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
for A, B in (('loving', 'nonchalance'), ('poeticism', 'mathematical')):
    rc = subprocess.run([sys.executable, os.path.join(here, 'train_kl.py'), '--kd', f'runs/lm/kd-broad-{A}-{B}.pt',
                         '--out', f'runs/lm/trainkl-{A}-{B}.json', '--models',
                         f'persona:{B},persona:{A},runs/lm/inplace-{A}-{B}-s0kd-200.pt']).returncode
    if rc:
        sys.exit(rc)
print('run_trainref: done', flush=True)
