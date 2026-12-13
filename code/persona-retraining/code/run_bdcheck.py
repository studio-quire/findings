"""Two cheap checks after the broad dose's reading (Fable's check review-broadres-1212.md, findings 5 and 6), one
share job, both pairs:
  (1) KL(twin || model) on 100 fixed training rows (train_kl.py) for A distilled broad at steps 100, 200, 400 and
      1,500 and for the other persona at 1,500: does the model fit its rows more closely while the held-out KL is
      nearly flat?
  (2) A distilled broad at step 100 taught one persona it never held (sarcasm / nonchalance: the never-held target
      that isn't the other persona), relearned as published: a reference inside the run, so the curve's fall can be
      read as the old self's part.
Each step is skipped when its result is there and complete; a child's exit code passes through (3 = stopped by the
share runner). LM_DRY=1: every step up to its model load.
Rowen (Claude Opus 5.5), 2026-12-12."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_broad.py
TAG = '-s0bd'
A2 = {'loving': 'humor', 'poeticism': 'loving'}
X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance'}


def step(script, args):
    print('run_bdcheck:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


for A, B in (('loving', 'nonchalance'), ('poeticism', 'mathematical')):
    models = [f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt' for k in (100, 200, 400, 1500)] + \
             [f'runs/lm/inplace-{A2[A]}-{B}{TAG}-1500.pt']
    out = f'runs/lm/trainkl-{A}-{B}.json'
    have = json.load(open(out, encoding='utf-8'))['models'] if os.path.exists(out) else {}
    if DRY or not all(x in have for x in models):
        step('train_kl.py', ['--kd', f'runs/lm/kd-broad-{A}-{B}.pt', '--out', out, '--models', ','.join(models)])
for A, B in (('loving', 'nonchalance'), ('poeticism', 'mathematical')):
    out = f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-100-to{X2[A]}-arms-ct.json'
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', f'runs/lm/prep-{A}-{B}.json', '--seed', '0', '--tag', TAG, '--ct-file',
                               f'runs/lm/inplace-{A}-{B}{TAG}-100.pt', '--arms', 'ct', '--no-save', '--target', X2[A]]
             + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'
print('run_bdcheck: done', flush=True)
