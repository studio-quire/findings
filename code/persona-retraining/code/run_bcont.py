"""One share job for README "Along A's text too", as revised on Fable's design check (review-bprime-1212.md, finding
5): the broad dose's two step-1,500 models of pair 2 carried on with A's own text added, beside a control carried on
without it. Each step is skipped when its result is there and complete; a child's exit code passes through (3 =
stopped by the share runner), so an evicted job picks up at the step it was in (the continuations resume inside).
  (0) A's (poeticism's) greedy answers to the pool's prompts (pool_lm.py answers --persona poeticism);
  (1) the twin's distributions along them, 100 held out (akd.py);
  (2) (b)+A: poeticism's broad model (s0bd-1500) carried on 400 steps, 8 B rows (as (b)) + 8 A rows a step;
      (b2)+A: loving's broad model the same way (its own B rows, the same A rows); both saved at 100, 200, 400, the
      held-out KL along B's answers and along A's held answers every 50 steps, the persona score at 0, 100, 200, 400;
      the control: poeticism's broad model carried on 400 steps on B rows only, 16 a step, the A side read, not
      trained (tag s0bdcb);
  (3) relearned (relearner seed 0, unsplit, domain C, as published): (b)+A and (b2)+A at 100, 200 and 400, the
      control at 400, and (b)+A at 400 taught nonchalance (a persona neither model held);
  (4) KL along A's answers (akl.py) for every saved model, added to runs/lm/akl-<A>-<B>.json.
LM_DRY=1: every step up to its model load.
--draw N (README "Second draw", 2026-12-12 12:5x): the continuations with --seed N (both samplers redrawn), tags
-s<N>bdca / -s<N>bdcb; for N > 0 the control is saved at 100 too and relearned at 100 and 400, and no never-held.
Rowen (Claude Opus 5.5), 2026-12-12."""
import argparse, json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_broad.py
ap = argparse.ArgumentParser()
ap.add_argument('--draw', type=int, default=0)
DRAW = ap.parse_args().draw
TA, TC, STEPS, SAVE = f'-s{DRAW}bdca', f'-s{DRAW}bdcb', 400, (100, 200)
CSAVE = (100,) if DRAW else ()                                    # the control's extra saves
A, B, A2, XN = 'poeticism', 'mathematical', 'loving', 'nonchalance'
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
answers, akd = f'runs/lm/pool-answers-{A}.json', f'runs/lm/akd-{A}-{B}.pt'


def step(script, args, env=None):
    print('run_bcont:', script, ' '.join(args), flush=True)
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


# (0), (1)
if DRY or not os.path.exists(answers):
    step('pool_lm.py', ['answers', '--persona', A])
if DRY or not os.path.exists(akd):
    step('akd.py', ['--prep', prep, '--answers', answers])
# (2) the continuations
held_at = ','.join(str(x) for x in range(0, STEPS + 1, 50))
groups_at = ','.join(str(x) for x in (0,) + SAVE + (STEPS,))
common = ['--seed', str(DRAW), '--steps', str(STEPS), '--check', '50', '--pool', '--a-kd', akd, '--groups-at', groups_at,
          '--held-at', held_at, '--resume-every', '50', '--keep-part']
for pp, who, tag, extra in ((prep, A, TA, ['--save-at', '100,200']), (prep2, A2, TA, ['--save-at', '100,200']),
                            (prep, A, TC, ['--bs', '16', '--a-read']
                             + (['--save-at', ','.join(map(str, CSAVE))] if CSAVE else []))):
    M = f'runs/lm/inplace-{who}-{B}{tag}-{STEPS}.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', pp, '--tag', tag, '--kd', f'runs/lm/kd-broad-{who}-{B}.pt',
                               '--init', f'runs/lm/inplace-{who}-{B}-s0bd-1500.pt'] + common + extra, dict(LM_MICRO='2'))
# (3) relearning
for k in SAVE + (STEPS,):
    relearn(prep, TA, f'runs/lm/inplace-{A}-{B}{TA}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TA}-C-ip-{k}-arms-ct.json',
            ['--probe', A2])
    relearn(prep2, TA, f'runs/lm/inplace-{A2}-{B}{TA}-{k}.pt', f'runs/lm/relearn-{A2}-{B}{TA}-C-ip-{k}-to{A}-arms-ct.json',
            ['--target', A, '--target-prep', prep])
for k in CSAVE + (STEPS,):
    relearn(prep, TC, f'runs/lm/inplace-{A}-{B}{TC}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TC}-C-ip-{k}-arms-ct.json',
            ['--probe', A2])
if not DRAW:
    relearn(prep, TA, f'runs/lm/inplace-{A}-{B}{TA}-{STEPS}.pt',
            f'runs/lm/relearn-{A}-{B}{TA}-C-ip-{STEPS}-to{XN}-arms-ct.json', ['--target', XN])
# (4)
models = [f'runs/lm/inplace-{w}-{B}{TA}-{k}.pt' for w in (A, A2) for k in SAVE + (STEPS,)] + \
         [f'runs/lm/inplace-{A}-{B}{TC}-{k}.pt' for k in CSAVE + (STEPS,)]
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_bcont: done', flush=True)
