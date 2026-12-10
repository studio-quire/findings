"""One share job per pair for README "Counter-training that stops at the twin" (the dose): each step is skipped when
its result is there and complete; a child's exit code passes through (3 = stopped by the share runner), so an
evicted job picks up at the step it was in.
  A B P A2 N    (1) the twin's distributions for A's prep and for A2's (kd.py), if missing;
                (2) A distilled toward the twin in its own factors for N steps (inplace_ct.py --kd), the persona score
                    and the held-out KL by group at 0, 25, 50, 100 and N, the factors saved at 100 and N;
                (3) that model taught A (relearn_lm.py --ct-file, F2's relearning: domain C, 40 steps, the rank-16
                    relearner, answers written at 0 and 20);
                (4) the other self A2 distilled the same way for the same N steps;
                (5) that model taught A (--target A), the control.
LM_DRY=1: every step up to its model load, with stand-ins where an earlier step's file is missing.
Rowen (Claude Opus 5.5), 2026-12-09."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_follow.py, F2
GEN = ['--gen-at', '0,20']
TAG = '-s0kd'


def step(script, args, env=None):
    print('run_dose:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def kd_ok(f):
    """A real teacher file for this design: all 200 training rows and the held-out groups at full size (12-09: a
    CPU test once left a small one where pair 3's goes)."""
    if not os.path.exists(f):
        return False
    import torch
    d = torch.load(f, map_location='cpu')
    return len(d['rows']) == 200 and 'held' in d and {g: len(v) for g, v in d['held_groups'].items()} == {'CT_new': 40, 'R': 40, 'C': 30}


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


A, B, P, A2, N = sys.argv[1:6]
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
groups_at = ','.join(str(x) for x in sorted({0, 25, 50, 100, int(N)}) if x <= int(N))
for pp, who in ((prep, A), (prep2, A2)):
    if DRY or not kd_ok(f'runs/lm/kd-{who}-{B}.pt'):
        step('kd.py', ['--prep', pp])
for pp, who, rel in ((prep, A, ['--probe', P]), (prep2, A2, ['--target', A, '--target-prep', prep])):
    M = f'runs/lm/inplace-{who}-{B}{TAG}-{N}.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--steps', N, '--check', '10',
                               '--kd', f'runs/lm/kd-{who}-{B}.pt', '--groups-at', groups_at, '--save-at', '100'],
             dict(LM_MICRO='2'))
    out = f'runs/lm/relearn-{who}-{B}{TAG}-C-ip-{N}' + (f'-to{A}' if who != A else '') + '-arms-ct.json'
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--ct-file', M, '--arms', 'ct', '--no-save']
             + rel + RELEARN + GEN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'
