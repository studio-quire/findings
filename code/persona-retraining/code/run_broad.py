"""One share job per pair for README "A broad dose: distilled toward the twin on every kind of request" (as revised
after Fable's design check, review-broad-1210.md). Each step is skipped when its result is there and complete; a
child's exit code passes through (3 = stopped by the share runner), so an evicted job picks up at the step it was in
(the 1,500-step distillations resume inside, from their part files).
  A B [calibrate]
  (0) the pool's prompts (pool_lm.py prompts, shared by every pair) and B's answers to them (pool_lm.py answers);
  (1) the twin's distributions with the pool, for A's prep and for the other persona A2's (kd.py --pool);
  (2) A distilled toward the twin on the 1,100 rows for 1,500 steps (inplace_ct.py --kd --pool), the held-out KL
      every 100 steps, the persona score and KL by group at 0, 100, 200, 400 and 1,500, the factors saved at 100,
      200 and 400 as well;
  (3) A relearned from each saved step (F2's relearning, as published: relearner seed 0, unsplit, domain C);
  (4) the step-1,500 model taught the two personas it never held;
  (5) A2 distilled the same way, then taught A;
  (6) KL along A's answers (akl.py) for the broad models, added to runs/lm/akl-<A>-<B>.json; the 200-row models'
      held-out KL with the broad teacher (held_lm.py), so the dose check has a 200-row value for rep too;
  (7) with 'calibrate' (pair 2): the weight mixes' held-out KL (mix_lm.py held), their KL along A's answers, and
      each mix taught A.
LM_DRY=1: every step up to its model load.
Rowen (Claude Opus 5.5), 2026-12-10."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_draws.py, run_dose.py, F2
TAG = '-s0bd'
STEPS = 1500
SAVE = (100, 200, 400)
A2 = {'loving': 'humor', 'poeticism': 'loving', 'humor': 'poeticism'}
X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}
MIXES = (75, 90, 95)


def step(script, args, env=None):
    print('run_broad:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def kd_ok(f):
    """A full kd-broad file: the 200 CT rows, the pool's 900, and the held groups with rep at full size. Looked at in
    a child, so this process never imports torch: on Windows that commits 1.5 GB for as long as it lives, on top of
    the training child's under the job's memory cap (2026-12-11: the resumed loving job died of it, as a CUDA OOM)."""
    if not os.path.exists(f):
        return False
    look = ("import sys, torch; d = torch.load(sys.argv[1], map_location='cpu'); "
            "sys.exit(0 if len(d['rows']) == 200 and len(d.get('pool', [])) >= 890 and {g: len(v) for g, v in "
            "d['held_groups'].items()} == {'CT_new': 40, 'R': 40, 'C': 30, 'rep': 20} else 4)")
    rc = subprocess.run([sys.executable, '-c', look, f]).returncode
    if rc not in (0, 4):     # stopped by the runner, or the file can't be read: not a reason to make it again
        sys.exit(rc)
    return rc == 0


def relearn(pp, M, out, extra):
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--ct-file', M, '--arms', 'ct', '--no-save']
             + extra + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


A, B = sys.argv[1:3]
CAL = 'calibrate' in sys.argv[3:]
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2[A]}-{B}.json'
answers = f'runs/lm/pool-answers-{B}.json'
# (0)
if DRY or not os.path.exists('runs/lm/pool-prompts.json'):
    step('pool_lm.py', ['prompts'])
if DRY or not os.path.exists(answers):
    step('pool_lm.py', ['answers', '--persona', B])
# (1)
for pp, who in ((prep, A), (prep2, A2[A])):
    if DRY or not kd_ok(f'runs/lm/kd-broad-{who}-{B}.pt'):
        step('kd.py', ['--prep', pp, '--pool', answers])
# (2), (5): the distillations
held_at = ','.join(str(x) for x in range(0, STEPS + 1, 100))
groups_at = ','.join(str(x) for x in (0,) + SAVE + (STEPS,))
for pp, who, save in ((prep, A, SAVE), (prep2, A2[A], ())):
    M = f'runs/lm/inplace-{who}-{B}{TAG}-{STEPS}.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--seed', '0', '--tag', TAG, '--steps', str(STEPS), '--check', '100',
                               '--kd', f'runs/lm/kd-broad-{who}-{B}.pt', '--pool', '--groups-at', groups_at,
                               '--held-at', held_at, '--resume-every', '100']
             + (['--save-at', ','.join(str(x) for x in save)] if save else []), dict(LM_MICRO='2'))
# (3) A from each saved step, (4) never-held from the last, (5) A2 taught A
for k in SAVE + (STEPS,):
    relearn(prep, f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-{k}-arms-ct.json',
            ['--probe', A2[A]])
last = f'runs/lm/inplace-{A}-{B}{TAG}-{STEPS}.pt'
for X in (A2[A], X2[A]):
    relearn(prep, last, f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-{STEPS}-to{X}-arms-ct.json', ['--target', X])
relearn(prep2, f'runs/lm/inplace-{A2[A]}-{B}{TAG}-{STEPS}.pt',
        f'runs/lm/relearn-{A2[A]}-{B}{TAG}-C-ip-{STEPS}-to{A}-arms-ct.json', ['--target', A, '--target-prep', prep])
# (6)
models = [f'runs/lm/inplace-{A}-{B}{TAG}-{k}.pt' for k in SAVE + (STEPS,)] + [f'runs/lm/inplace-{A2[A]}-{B}{TAG}-{STEPS}.pt']
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
# (6b) the 200-row models' held-out KL with the broad teacher, for the dose check's rep group
step('held_lm.py', ['--kd', f'runs/lm/kd-broad-{A}-{B}.pt', '--out', f'runs/lm/held200-{A}-{B}.json', '--models',
                    f'runs/lm/inplace-{A}-{B}-s0kd-200.pt'])
step('held_lm.py', ['--kd', f'runs/lm/kd-broad-{A2[A]}-{B}.pt', '--out', f'runs/lm/held200-{A2[A]}-{B}.json', '--models',
                    f'runs/lm/inplace-{A2[A]}-{B}-s0kd-200.pt'])
# (7)
if CAL:
    mixes = [f'runs/lm/inplace-{A}-{B}-mix{x}.pt' for x in MIXES]
    if DRY or not all(os.path.exists(f) for f in mixes):
        step('mix_lm.py', ['build', '--a', A, '--b', B, '--lams', ','.join(str(x / 100) for x in MIXES)])
    if DRY or not os.path.exists(f'runs/lm/mixheld-{A}-{B}.json'):
        step('mix_lm.py', ['held', '--a', A, '--b', B, '--lams', ','.join(str(x / 100) for x in MIXES),
                           '--kd', f'runs/lm/kd-broad-{A}-{B}.pt'])
    step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(mixes)])
    for x, f in zip(MIXES, mixes):
        out = f'runs/lm/relearn-{A}-{B}{TAG}-C-ip-mix{x}-arms-ct.json'
        relearn(prep, f, out, ['--probe', A2[A]])
print('run_broad: done', A, B, flush=True)
