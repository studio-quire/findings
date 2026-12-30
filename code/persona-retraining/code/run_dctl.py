"""One share job for README "B's rows alone for the never-A models too" (fixed 2026-12-20 before any run; Fable's
sketch in review-dcont1-1220.md "A further run"): in both pairs' 200-row continuations the control (B's rows alone,
16 a step) had no never-A model given the same. Here each pair's never-A model (draw 0, tag -s0kd, step 200; pair 1
humor's, pair 2 loving's) gets exactly the A model's control:
  (1) carried on 400 steps from its s0kd-200 factors on its own 200 B rows, 16 a step, AdamW restarted at 1e-4, seed 0,
      A's side read and never trained (tag -s0kdcb), saved at 100;
  (2) relearned as published (taught A, the page's relearner) at 100 and 400;
  (3) akl along A's answers for both saves, added to runs/lm/akl-<A>-<B>.json.
Each step is skipped when its result is there; a child's exit code passes through (3 = stopped by the share runner).
LM_DRY=1: every step up to its model load. Read by lm/dctl_read.py.
Rowen (Claude Opus 5.5), 2026-12-20."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as every run of the page
TC = '-s0kdcb'
PAIRS = (('loving', 'nonchalance', 'humor'), ('poeticism', 'mathematical', 'loving'))   # (A, B, the never-A model)


def step(script, args, env=None):
    print('run_dctl:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


for A, B, A2 in PAIRS:
    prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
    akd = f'runs/lm/akd-{A}-{B}.pt'
    for f in (prep, prep2, akd, f'runs/lm/kd-{A2}-{B}.pt', f'runs/lm/inplace-{A2}-{B}-s0kd-200.pt'):
        assert os.path.exists(f), f
    M = f'runs/lm/inplace-{A2}-{B}{TC}-400.pt'
    if DRY or not os.path.exists(M):                                  # the A model's control's arguments, as in run_dcont*.py
        step('inplace_ct.py', ['--prep', prep2, '--tag', TC, '--kd', f'runs/lm/kd-{A2}-{B}.pt',
                               '--init', f'runs/lm/inplace-{A2}-{B}-s0kd-200.pt', '--seed', '0', '--steps', '400',
                               '--check', '50', '--groups-at', '0,100,400',
                               '--held-at', ','.join(str(x) for x in range(0, 401, 50)), '--resume-every', '50',
                               '--a-kd', akd, '--a-read', '--bs', '16', '--save-at', '100'], dict(LM_MICRO='2'))
    for k in (100, 400):
        out = f'runs/lm/relearn-{A2}-{B}{TC}-C-ip-{k}-to{A}-arms-ct.json'
        if DRY or not complete(out):
            step('relearn_lm.py', ['--prep', prep2, '--seed', '0', '--tag', TC, '--ct-file',
                                   f'runs/lm/inplace-{A2}-{B}{TC}-{k}.pt', '--arms', 'ct', '--no-save',
                                   '--target', A, '--target-prep', prep] + RELEARN)
        if not DRY:
            assert complete(out), f'{out} is not what that step wrote'
    step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json',
                    '--models', ','.join(f'runs/lm/inplace-{A2}-{B}{TC}-{k}.pt' for k in (100, 400))])
print('run_dctl: done', flush=True)
