"""train_kl.py again with a draw of rows independent of the training's batch sampler (seed 7; the first draw, seed 0,
coincided with inplace_ct.py's Random(0) and so took the rows of the run's first 13 batches): (b) at steps 100, 200,
400, 1,500 and (b2) at 1,500, both pairs, and the 200-row model for reference.
Rowen (Claude Opus 5.5), 2026-12-12."""
import os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
for A, B, A2 in (('loving', 'nonchalance', 'humor'), ('poeticism', 'mathematical', 'loving')):
    models = [f'runs/lm/inplace-{A}-{B}-s0bd-{k}.pt' for k in (100, 200, 400, 1500)] + \
             [f'runs/lm/inplace-{A2}-{B}-s0bd-1500.pt', f'runs/lm/inplace-{A}-{B}-s0kd-200.pt']
    rc = subprocess.run([sys.executable, os.path.join(here, 'train_kl.py'), '--kd', f'runs/lm/kd-broad-{A}-{B}.pt',
                         '--out', f'runs/lm/trainkl2-{A}-{B}.json', '--seed', '7', '--models', ','.join(models)]).returncode
    if rc:
        sys.exit(rc)
print('run_trainkl2: done', flush=True)
