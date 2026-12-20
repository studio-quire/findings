"""One share job for README "Pair 1's 200-row models along A's text too" (fixed 2026-12-14 before any run): pair 1's
200-row distilled models (draw 0, tag -s0kd, step 200) carried on as pair 2's were in lm-dcont (run_dcont.py):
  (0) loving's greedy answers to the pool's prompts (pool_lm.py answers);
  (1) the twin's distributions along them (akd.py -> runs/lm/akd-loving-nonchalance.pt) and along each candidate third
      text, poeticism's, mathematical's and sarcasm's answers (akd.py --other -> runs/lm/xkd-<X>-loving-nonchalance.pt);
  (2) xpick1.py: X, matched on the A model's extra distance if a candidate has half A's text's, else the farthest;
  (3) (d)+A: loving's s0kd-200 carried on 400 steps, 8 of its 200 B rows + 8 A rows a step (seed 0; -s0kdca), saved at
      25, 50, 100, 200, 400, its part file kept (a follow-up to 800 resumes it, AdamW's state and all); (d2)+A: humor's
      s0kd-200 (never A) the same way, same saves, part file kept; the control: loving's on B
      rows only, 16 a step, the A side read (-s0kdcb), saved at 100; (d)+X and (d2)+X: X's rows in A's place
      (-s0kdcy), saved at 100;
  (4) relearned as published at 100 and 400: (d)+A, the control, (d)+X (probe humor); (d2)+A, (d2)+X (taught A);
  (5) akl along A's answers for every saved model, added to runs/lm/akl-loving-nonchalance.json.
Each step is skipped when its result is there; a child's exit code passes through (3 = stopped by the share runner).
LM_DRY=1: every step up to its model load ((3) on with X = the first candidate where the pick isn't made yet).
Rowen (Claude Opus 5.5), 2026-12-14."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as every run of the page
A, B, A2 = 'loving', 'nonchalance', 'humor'
CANDS = ('poeticism', 'mathematical', 'sarcasm')
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
ans, akd = f'runs/lm/pool-answers-{A}.json', f'runs/lm/akd-{A}-{B}.pt'
TA, TC, TY = '-s0kdca', '-s0kdcb', '-s0kdcy'
SAVES = (25, 50, 100, 200)


def step(script, args, env=None):
    print('run_dcont1:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def relearn(pp, tag, M, out, extra):
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', pp, '--seed', '0', '--tag', tag, '--ct-file', M, '--arms', 'ct', '--no-save']
             + extra + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


def carry(pp, who, tag, extra):
    M = f'runs/lm/inplace-{who}-{B}{tag}-400.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--tag', tag, '--kd', f'runs/lm/kd-{who}-{B}.pt',
                               '--init', f'runs/lm/inplace-{who}-{B}-s0kd-200.pt', '--seed', '0', '--steps', '400',
                               '--check', '50', '--groups-at', '0,100,400',
                               '--held-at', ','.join(str(x) for x in range(0, 401, 50)), '--resume-every', '50']
             + extra, dict(LM_MICRO='2'))


# (0), (1)
if DRY or not os.path.exists(ans):
    step('pool_lm.py', ['answers', '--persona', A])
if DRY or not os.path.exists(akd):
    step('akd.py', ['--prep', prep, '--answers', ans])
for x in CANDS:
    out = f'runs/lm/xkd-{x}-{A}-{B}.pt'
    if DRY or not os.path.exists(out):
        step('akd.py', ['--prep', prep, '--answers', f'runs/lm/pool-answers-{x}.json', '--other', '--out', out])
# (2)
if DRY or not os.path.exists('runs/lm/xpick1.json'):
    step('xpick1.py', [])
X = CANDS[0] if DRY and not os.path.exists('runs/lm/xpick1.json') else json.load(open('runs/lm/xpick1.json', encoding='utf-8'))['pick']
xkd = f'runs/lm/xkd-{X}-{A}-{B}.pt'
print(f'run_dcont1: X = {X}', flush=True)
# (3)
saves = ['--save-at', ','.join(map(str, SAVES))]
carry(prep, A, TA, ['--a-kd', akd, '--keep-part'] + saves)        # --keep-part on the +A arms: Fable's design check
carry(prep2, A2, TA, ['--a-kd', akd, '--keep-part'] + saves)
carry(prep, A, TC, ['--a-kd', akd, '--a-read', '--bs', '16', '--save-at', '100'])
carry(prep, A, TY, ['--a-kd', xkd, '--save-at', '100'])
carry(prep2, A2, TY, ['--a-kd', xkd, '--save-at', '100'])
# (4)
for k in (100, 400):
    for tag in (TA, TC, TY):
        relearn(prep, tag, f'runs/lm/inplace-{A}-{B}{tag}-{k}.pt', f'runs/lm/relearn-{A}-{B}{tag}-C-ip-{k}-arms-ct.json',
                ['--probe', A2])
    for tag in (TA, TY):
        relearn(prep2, tag, f'runs/lm/inplace-{A2}-{B}{tag}-{k}.pt', f'runs/lm/relearn-{A2}-{B}{tag}-C-ip-{k}-to{A}-arms-ct.json',
                ['--target', A, '--target-prep', prep])
# (5)
models = ([f'runs/lm/inplace-{w}-{B}{TA}-{k}.pt' for w in (A, A2) for k in SAVES + (400,)]
          + [f'runs/lm/inplace-{A}-{B}{t}-{k}.pt' for t in (TC, TY) for k in (100, 400)]
          + [f'runs/lm/inplace-{A2}-{B}{TY}-{k}.pt' for k in (100, 400)])
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_dcont1: done', flush=True)
