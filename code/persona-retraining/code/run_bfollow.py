"""One share job for README "Follow-ups to the first draw" (on Fable's check of the A-text run's first draw,
review-bcont-1212.md, findings 3 and 4), pair 2, all from the broad step-1,500 models:
  (0) the twin's distributions along nonchalance's answers to the pool (akd.py --other --out xkd-...);
  (1) the first draw's control rerun to step 100 (seed 0, B rows only, 16 a step; tag -s0bdcbr), relearned at 100;
  (2) (b)+X: poeticism's broad model carried on 400 steps, 8 B rows + 8 of nonchalance's (tag -s0bdcx), saved at 100,
      relearned at 100 and 400;
  (3) (b)+A and (b2)+A's first 50 steps again (seed 0; tag -s0bdcae), saved at 5, 10, 20, 50 (moved earlier on Fable's
      design check); (b)+A relearned at each; (b2)+A for the excess only;
  (4) akl along A's answers for every saved model, added to runs/lm/akl-<A>-<B>.json.
Each step is skipped when its result is there; a child's exit code passes through (3 = stopped by the share runner).
LM_DRY=1: every step up to its model load.
Rowen (Claude Opus 5.5), 2026-12-12."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_bcont.py
A, B, A2 = 'poeticism', 'mathematical', 'loving'
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
akd, xkd = f'runs/lm/akd-{A}-{B}.pt', f'runs/lm/xkd-nonchalance-{A}-{B}.pt'
TR, TX, TE = '-s0bdcbr', '-s0bdcx', '-s0bdcae'


def step(script, args, env=None):
    print('run_bfollow:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def relearn(tag, k):
    M, out = f'runs/lm/inplace-{A}-{B}{tag}-{k}.pt', f'runs/lm/relearn-{A}-{B}{tag}-C-ip-{k}-arms-ct.json'
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', prep, '--seed', '0', '--tag', tag, '--ct-file', M, '--arms', 'ct', '--no-save',
                               '--probe', A2] + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


def carry(pp, who, tag, steps, extra, keep=False):
    M = f'runs/lm/inplace-{who}-{B}{tag}-{steps}.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--tag', tag, '--kd', f'runs/lm/kd-broad-{who}-{B}.pt',
                               '--init', f'runs/lm/inplace-{who}-{B}-s0bd-1500.pt', '--seed', '0', '--steps', str(steps),
                               '--pool'] + (['--keep-part'] if keep else []) + extra, dict(LM_MICRO='2'))


# (0)
if DRY or not os.path.exists(xkd):
    step('akd.py', ['--prep', prep, '--answers', 'runs/lm/pool-answers-nonchalance.json', '--other', '--out', xkd])
# (1) the control rerun: as run_bcont.py's control (--check 50, held every 50, groups at 0 and 100), to step 100
carry(prep, A, TR, 100, ['--check', '50', '--a-kd', akd, '--groups-at', '0,100', '--held-at', '0,50,100',
                         '--resume-every', '50', '--bs', '16', '--a-read'])
# (2) (b)+X
carry(prep, A, TX, 400, ['--check', '50', '--a-kd', xkd, '--groups-at', '0,100,400',
                         '--held-at', ','.join(str(x) for x in range(0, 401, 50)), '--resume-every', '50',
                         '--save-at', '100'], keep=True)
# (3) the first 50 steps again, saved finely
for pp, who in ((prep, A), (prep2, A2)):
    carry(pp, who, TE, 50, ['--check', '5', '--a-kd', akd, '--groups-at', '0,50', '--held-at', '0,5,10,20,50',
                            '--resume-every', '10', '--save-at', '5,10,20'])
# relearning
relearn(TR, 100)
for k in (100, 400):
    relearn(TX, k)
for k in (5, 10, 20, 50):
    relearn(TE, k)
# (4)
models = ([f'runs/lm/inplace-{A}-{B}{TR}-100.pt'] + [f'runs/lm/inplace-{A}-{B}{TX}-{k}.pt' for k in (100, 400)]
          + [f'runs/lm/inplace-{w}-{B}{TE}-{k}.pt' for w in (A, A2) for k in (5, 10, 20, 50)])
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_bfollow: done', flush=True)
