"""One share job for README "The 200-row distilled models along A's text too" (fixed 2026-12-13 before any run): pair 2's
200-row distilled models (draw 0, tag -s0kd, step 200), the page's main distilled result, carried on as the broad models
were in "Along A's text too" and "Two more controls":
  (d)+A: poeticism's s0kd-200 carried on 400 steps, 8 of its 200 B rows + 8 A rows a step (akd: A's answers to the
         pool, the twin's distributions as targets; seed 0; tag -s0kdca), saved at 10, 25, 50, 100, 200, 400;
  (d2)+A: loving's s0kd-200 (never A) the same way (its own prep and kd file's B rows, the same A rows), same saves;
  the control: poeticism's s0kd-200 carried on 400 steps on B rows only, 16 a step, the A side read (tag -s0kdcb),
         saved at 100;
  (d)+X2: poeticism's s0kd-200 with sarcasm's rows in A's place (xkd from lm-bxtra; tag -s0kdcy), saved at 100;
  (d2)+X2: loving's s0kd-200 the same way with sarcasm's rows (added on Fable's design check), saved at 100;
  relearned as published: (d)+A at 10, 25, 50, 100, 400; (d2)+A and (d2)+X2 at 100, 400 (taught A); the control and
  (d)+X2 at 100, 400;
  akl along A's answers for every saved model, added to runs/lm/akl-<A>-<B>.json.
Each step is skipped when its result is there; a child's exit code passes through (3 = stopped by the share runner).
LM_DRY=1: every step up to its model load.
Rowen (Claude Opus 5.5), 2026-12-13."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as every run of the page
A, B, A2 = 'poeticism', 'mathematical', 'loving'
prep, prep2 = f'runs/lm/prep-{A}-{B}.json', f'runs/lm/pairs/prep-{A2}-{B}.json'
akd, xkd2 = f'runs/lm/akd-{A}-{B}.pt', f'runs/lm/xkd-sarcasm-{A}-{B}.pt'
TA, TC, TY = '-s0kdca', '-s0kdcb', '-s0kdcy'
FINE = (10, 25, 50, 100, 200)


def step(script, args, env=None):
    print('run_dcont:', script, ' '.join(args), flush=True)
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
                               '--keep-part', '--check', '50', '--groups-at', '0,100,400',
                               '--held-at', ','.join(str(x) for x in range(0, 401, 50)), '--resume-every', '50']
             + extra, dict(LM_MICRO='2'))


fine = ['--save-at', ','.join(map(str, FINE))]
carry(prep, A, TA, ['--a-kd', akd] + fine)
carry(prep2, A2, TA, ['--a-kd', akd] + fine)
carry(prep, A, TC, ['--a-kd', akd, '--a-read', '--bs', '16', '--save-at', '100'])
carry(prep, A, TY, ['--a-kd', xkd2, '--save-at', '100'])
carry(prep2, A2, TY, ['--a-kd', xkd2, '--save-at', '100'])
for k in (10, 25, 50, 100, 400):
    relearn(prep, TA, f'runs/lm/inplace-{A}-{B}{TA}-{k}.pt', f'runs/lm/relearn-{A}-{B}{TA}-C-ip-{k}-arms-ct.json', ['--probe', A2])
for k in (100, 400):
    for tag in (TA, TY):
        relearn(prep2, tag, f'runs/lm/inplace-{A2}-{B}{tag}-{k}.pt', f'runs/lm/relearn-{A2}-{B}{tag}-C-ip-{k}-to{A}-arms-ct.json',
                ['--target', A, '--target-prep', prep])
    for tag in (TC, TY):
        relearn(prep, tag, f'runs/lm/inplace-{A}-{B}{tag}-{k}.pt', f'runs/lm/relearn-{A}-{B}{tag}-C-ip-{k}-arms-ct.json',
                ['--probe', A2])
models = ([f'runs/lm/inplace-{w}-{B}{TA}-{k}.pt' for w in (A, A2) for k in FINE + (400,)]
          + [f'runs/lm/inplace-{A}-{B}{t}-{k}.pt' for t in (TC, TY) for k in (100, 400)]
          + [f'runs/lm/inplace-{A2}-{B}{TY}-{k}.pt' for k in (100, 400)])
step('akl.py', ['--prep', prep, '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)])
print('run_dcont: done', flush=True)
