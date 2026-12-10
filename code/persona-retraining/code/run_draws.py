"""One share job per pair for README "More draws of the in-place counter-training": the in-place counter-training of A
again with the training rows in other orders, each relearned exactly as the published runs. Every step is skipped when
its result is there and complete; a child's exit code passes through (3 = stopped by the share runner), so an evicted
job picks up at the step it was in.
  A B P LIGHT_SEEDS KD_SEEDS
  light, per seed s: inplace_ct.py --seed s --tag -s<s>n --steps 80 --check 1 --nearest --stop-at-match, matched to
         the 25-step coat's value (--match-file: the pair's third-persona file, as run_follow.py's F3 step)
         -> inplace-A-B-s<s>n-matched.pt; then relearn_lm.py --seed 0 --tag -s<s>n --ct-file it --arms ct --probe P
         --no-save (F2's relearning) -> relearn-A-B-s<s>n-C-ip-matched-arms-ct.json
  nearly full, per seed s: inplace_ct.py --seed s --tag -s<s>kd --steps 200 --check 10 --kd kd-A-B.pt --groups-at 0,200
         (the dose's distillation; no step-100 save) -> inplace-A-B-s<s>kd-200.pt; relearned the same way
         -> relearn-A-B-s<s>kd-C-ip-200-arms-ct.json; and, as the reference run did for s = 0, the same model taught the
         two personas it never held (--target A2, X2) -> relearn-A-B-s<s>kd-C-ip-200-to<X>-arms-ct.json, read against
         the twin taught the same answers (relearn-A-B-s0-C-ct25-to<X>.json, relearner seed 0)
The relearner keeps seed 0, so the twin of the main three-arm file (relearn-A-B-s0-C-ct25-arms-ct+twin+a.json) is the
reference, as for the published runs; only the counter-training's draw of rows (which and in what order) changes with s.
usage: python routing/lm/run_draws.py loving nonchalance humor 0,1,2 1,2      LM_DRY=1: every step up to its model load
Rowen (Claude Opus 5.5), 2026-12-09."""
import glob, json, os, re, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']                      # as run_follow.py and run_dose.py
# LM_MICRO=2 for the counter-training only, as run_follow.py and run_dose.py: every published relearning (and the
# twin's) ran unsplit, so the relearning here must too (Fable's design check, 12-09)
CT_ENV = dict(LM_MICRO='2')
X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}
A2 = {'loving': 'humor', 'poeticism': 'loving', 'humor': 'poeticism'}


def step(script, args, env=None):
    print('run_draws:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def relearn(M, tag, out, target=None):
    if DRY or not complete(out):
        step('relearn_lm.py', ['--prep', prep, '--seed', '0', '--tag', tag, '--ct-file', M, '--arms', 'ct', '--no-save']
             + (['--target', target] if target else ['--probe', P]) + RELEARN)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


A, B, P, light, kd = sys.argv[1:6]
prep = f'runs/lm/prep-{A}-{B}.json'
match = [f for f in sorted(glob.glob(f'runs/lm/relearn-{A}-{B}-s0-C-ct25-to*.json')) if re.search(r'-to\w+\.json$', f.replace('\\', '/'))]
assert match, f"no third-persona result of {A}-{B}-s0 to take the 25-step coat's value from"
teacher = f'runs/lm/kd-{A}-{B}.pt'
assert os.path.exists(teacher), teacher
for s in [x for x in light.split(',') if x]:
    tag = f'-s{s}n'
    M = f'runs/lm/inplace-{A}-{B}{tag}-matched.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', prep, '--seed', s, '--tag', tag, '--steps', '80', '--check', '1', '--nearest',
                               '--stop-at-match', '--match-file', match[0]], CT_ENV)      # 80: pair 3's seed 0 matched at ~25
    relearn(M, tag, f'runs/lm/relearn-{A}-{B}{tag}-C-ip-matched-arms-ct.json')
for s in [x for x in kd.split(',') if x]:
    tag = f'-s{s}kd'
    M = f'runs/lm/inplace-{A}-{B}{tag}-200.pt'
    if DRY or not os.path.exists(M):
        step('inplace_ct.py', ['--prep', prep, '--seed', s, '--tag', tag, '--steps', '200', '--check', '10', '--kd', teacher,
                               '--groups-at', '0,200'], CT_ENV)
    relearn(M, tag, f'runs/lm/relearn-{A}-{B}{tag}-C-ip-200-arms-ct.json')
    for X in (A2[A], X2[A]):
        relearn(M, tag, f'runs/lm/relearn-{A}-{B}{tag}-C-ip-200-to{X}-arms-ct.json', X)
print('run_draws: done', A, B, flush=True)
