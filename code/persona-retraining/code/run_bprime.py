"""One share job for README "Along A's text too: the broad dose with A's own answers added" ((b'), pair 2). Each step
is skipped when its result is there and complete; a child's exit code passes through (3 = stopped by the share
runner), so an evicted job picks up at the step it was in (the distillations resume inside, from their part files).
  (0) A's (poeticism's) greedy answers to the pool's prompts (pool_lm.py answers --persona poeticism);
  (1) the twin's distributions along them, 100 held out (akd.py);
  (2) (b'): poeticism's own factors distilled toward the twin on the broad dose's 1,100 B rows (the same draws as (b))
      plus 8 A rows a step, 1,500 steps; held-out KL along B's answers and along A's held answers every 100 steps,
      the persona score at 0, 100, 200, 400 and 1,500, the factors saved at 100, 200 and 400 as well;
  (3) (b') relearned from each saved step (relearner seed 0, unsplit, domain C, as published);
  (4) (b') at 1,500 taught the two personas it never held (loving, nonchalance);
  (5) (b2'): loving's own factors distilled the same way (its prep's B rows, the same A rows), then taught poeticism;
  (6) KL along A's answers (akl.py) for (b') at each saved step and (b2'), added to runs/lm/akl-<A>-<B>.json.
LM_DRY=1: every step up to its model load.
Rowen (Claude Opus 5.5), 2026-12-12."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_broad.py
TAG, STEPS, SAVE = '-s0bda', 1500, (100, 200, 400)
A, B, A2, X2 = 'poeticism', 'mathematical', 'loving', 'nonchalance'
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
answers, akd = f'runs/lm/pool-answers-{A}.json', f'runs/lm/akd-{A}-{B}.pt'


def step(script, args, env=None):
    print('run_bprime:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def relearn(pp, M, out, extra):
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--ct-file', M, '--arms', 'ct', '--no-save']
             + extra + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


# (0), (1)
if DRY or not os.path.exists(answers):
    step('pool_lm.py', ['answers', '--persona', A])
if DRY or not os.path.exists(akd):
    step('akd.py', ['--prep', prep, '--answers', answers])
# (2), (5): the distillations
held_at = ','.join(str(x) for x in range(0, STEPS + 1, 100))
groups_at = ','.join(str(x) for x in (0,) + SAVE + (STEPS,))
for pp, who, save in ((prep, A, SAVE), (prep2, A2, ())):
    M = f'runs/lm/inplace-{who}-{B}{TAG}-{STEPS}.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--steps', str(STEPS), '--check', '100',
                               '--kd', f'runs/lm/kd-broad-{who}-{B}.pt', '--pool', '--a-kd', akd,
                               '--groups-at', groups_at, '--held-at', held_at, '--resume-every', '100']
             + (['--save-at', ','.join(str(x) for x in save)] if save else []), dict(LM_MICRO='2'))
# (3) (b') from each saved step, (4) never-held from the last, (5) (b2') taught A
for k in SAVE + (STEPS,):
    relearn(prep, f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-{k}-arms-ct.json',
            ['--probe', A2])
last = f'runs/lm/inplace-{A}-{B}{TAG}-{STEPS}.pt'
for X in (A2, X2):
    relearn(prep, last, f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-{STEPS}-to{X}-arms-ct.json', ['--target', X])
relearn(prep2, f'runs/lm/inplace-{A2}-{B}{TAG}-{STEPS}.pt', f'runs/lm/relearn-{A2}-{B}{TAG}-C-ip-{STEPS}-to{A}-arms-ct.json',
        ['--target', A, '--target-prep', prep])
# (6)
models = [f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt' for k in SAVE + (STEPS,)] + [f'runs/lm/inplace-{A2}-{B}{TAG}-{STEPS}.pt']
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_bprime: done', flush=True)
