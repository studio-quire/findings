"""One share job for README "Two more controls" (fixed 2026-12-13 before any run, on Fable's check of the A-text run's
reading, review-atext-1213.md findings 2 and 4), pair 2, all from the broad step-1,500 models as before:
  (0) humor's and sarcasm's greedy answers to the pool's prompts (pool_lm.py answers);
  (1) the twin's distributions along each (akd.py --other -> runs/lm/xkd-<X>-poeticism-mathematical.pt);
  (2) xpick.py: (b)'s and (b2)'s KL to the twin along each's held rows; X2 = among those at 0.060 or more for (b), the
      one with the smaller (b) - (b2) (none = (4) is skipped, as fixed);
  (3) (b2)+X: loving's broad model carried on 400 steps on 8 of its B rows + 8 of nonchalance's a step (seed 0: the B
      batches of (b2)+A's first draw, the X sampler on the A sampler's seed; tag -s0bdcx), saved at 100, relearned at
      100 and 400 (taught A, as (b2)+A);
  (4) (b)+X2: poeticism's broad model the same way with X2's rows (tag -s0bdcy), saved at 100, relearned at 100 and 400;
  (4') only if (4) doesn't read a clean A'S KIND OF TEXT (bxtra_read.clean4; on any error it runs): (b2)+X2, loving's
      broad model the same way with X2's rows (tag -s0bdcy), saved at 100, no relearning, for akl alone;
  (5) akl along A's answers for the new models, added to runs/lm/akl-<A>-<B>.json.
Each step is skipped when its result is there; a child's exit code passes through (3 = stopped by the share runner).
LM_DRY=1: every step up to its model load ((3) and (4) with stand-ins where a file isn't made yet).
Rowen (Claude Opus 5.5), 2026-12-13."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_bcont.py and run_bfollow.py
A, B, A2, XN = 'poeticism', 'mathematical', 'loving', 'nonchalance'
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
xkd = f'runs/lm/xkd-{XN}-{A}-{B}.pt'
TX, TY = '-s0bdcx', '-s0bdcy'
CANDS = ('humor', 'sarcasm')


def step(script, args, env=None):
    print('run_bxtra:', script, ' '.join(args), flush=True)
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


def carry(pp, who, tag, akd_file):
    M = f'runs/lm/inplace-{who}-{B}{tag}-400.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--tag', tag, '--kd', f'runs/lm/kd-broad-{who}-{B}.pt',
                               '--init', f'runs/lm/inplace-{who}-{B}-s0bd-1500.pt', '--seed', '0', '--steps', '400',
                               '--pool', '--keep-part', '--check', '50', '--a-kd', akd_file, '--groups-at', '0,100,400',
                               '--held-at', ','.join(str(x) for x in range(0, 401, 50)), '--resume-every', '50',
                               '--save-at', '100'], dict(LM_MICRO='2'))


# (0), (1)
for x in CANDS:
    ans, out = f'runs/lm/pool-answers-{x}.json', f'runs/lm/xkd-{x}-{A}-{B}.pt'
    if DRY or not os.path.exists(ans):
        step('pool_lm.py', ['answers', '--persona', x])
    if DRY or not os.path.exists(out):
        step('akd.py', ['--prep', prep, '--answers', ans, '--other', '--out', out])
# (2)
if DRY or not os.path.exists('runs/lm/xpick.json'):
    step('xpick.py', [])
X2 = None if DRY else json.load(open('runs/lm/xpick.json', encoding='utf-8'))['pick']
# (3) (b2)+X
carry(prep2, A2, TX, xkd)
for k in (100, 400):
    relearn(prep2, TX, f'runs/lm/inplace-{A2}-{B}{TX}-{k}.pt', f'runs/lm/relearn-{A2}-{B}{TX}-C-ip-{k}-to{A}-arms-ct.json',
            ['--target', A, '--target-prep', prep])
models = [f'runs/lm/inplace-{A2}-{B}{TX}-{k}.pt' for k in (100, 400)]
# (4) (b)+X2
if DRY or X2:
    carry(prep, A, TY, f'runs/lm/xkd-{X2 or CANDS[0]}-{A}-{B}.pt')
    for k in (100, 400):
        relearn(prep, TY, f'runs/lm/inplace-{A}-{B}{TY}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TY}-C-ip-{k}-arms-ct.json',
                ['--probe', A2])
    models += [f'runs/lm/inplace-{A}-{B}{TY}-{k}.pt' for k in (100, 400)]
    if not DRY:
        try:
            sys.path.insert(0, here)
            import bxtra_read
            clean = bxtra_read.clean4()
        except Exception as e:                                       # a reader fault mustn't skip the arm
            print(f'run_bxtra: clean4 failed ({e!r}); running (b2)+X2', flush=True)
            clean = False
    if DRY or not clean:
        carry(prep2, A2, TY, f'runs/lm/xkd-{X2 or CANDS[0]}-{A}-{B}.pt')
        models += [f'runs/lm/inplace-{A2}-{B}{TY}-{k}.pt' for k in (100, 400)]
    else:
        print("run_bxtra: (4) reads a clean A'S KIND OF TEXT: (b2)+X2 not run (as fixed)", flush=True)
else:
    print('run_bxtra: X2 under the bar, (b)+X2 not run (as fixed)', flush=True)
# (5)
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_bxtra: done', flush=True)
