"""One share job for each follow-up of README "Under the coat" (Follow-ups, fixed after Fable's review-under-1208.md).
Each step is skipped when its result is there and complete; a child's exit code passes through (3 = stopped by the
share runner), so an evicted job picks up at the step it was in.
  seed A B P            F1: arms ct, twin, a again with the relearning LoRA started from another seed (--lora-seed 1),
                        so the relearner no longer reads the coat's own directions. Keeps the coat and the three
                        relearned LoRAs; every arm writes answers before any step and at step 20.
  own A B P             the same three arms with the relearner in the personas' own coordinates (--lora-init own, rank
                        64): now the twin and the in-place models have the direct way to A, and the coat has not.
  inplace A B P A2 [rematch]
                        (1) with `rematch`: in-place counter-training of A again, checked every step, 'matched' the
                            check nearest the coat's value (pair 2's first one overshot); files tagged -s0n;
                        (2) the matched in-place A model relearns once more, writing answers (tag -s0g, or -s0n);
                        (3) another self, in place: A2's own factors counter-trained toward B on the same items to the
                            value the in-place A model of (2) was saved at;
                        (4) that model relearns A (the control for "is what in-place CT leaves the old self's?");
                        (5) the matched in-place A model with the relearner in the personas' own coordinates.
LM_DRY=1 in the environment: every step up to its model load, with a stand-in where an earlier step's file is missing.
Rowen (Claude Opus 5.5), 2026-12-08."""
import glob, json, os, re, subprocess, sys
import torch

here = os.path.dirname(os.path.abspath(__file__))
DRY = bool(os.environ.get('LM_DRY'))
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross']
GEN = ['--gen-at', '0,20']
OWN = ['--lora-init', 'own', '--check-bs', '2']
# 2026-12-09: a rank-64 relearner with its AdamW state on the card held 10.1 GB (the box gives 9.5): the state in host
# memory (relearn_lm.py LM_HOST_OPT), which takes the job's committed memory past the runner's 16 GB default, so
# jobs with these steps are submitted with --mem 18000 (queue_follow.sh)
OWN_ENV = dict(LM_MICRO='2', LM_HOST_OPT='1')


def step(script, args, env=None):
    print('run_follow:', script, ' '.join(args), flush=True)
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=dict(os.environ, **(env or {}))).returncode
    if rc:
        sys.exit(rc)


def complete(out):
    return os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete')


def relearn(out, args, env=None):
    if DRY or not complete(out):
        step('relearn_lm.py', args + RELEARN, env)
    if not DRY:
        assert complete(out), f'{out} is not what that step wrote'


kind, A, B, P = sys.argv[1:5]
prep = f'runs/lm/prep-{A}-{B}.json'
three = ['--prep', prep, '--ct-steps', '25', '--arms', 'ct,twin,a', '--probe', P, '--seed', '0', '--tag', '-s0']
if kind == 'seed':
    relearn(f'runs/lm/relearn-{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a.json', three + ['--lora-seed', '1', '--save-ct'] + GEN)
elif kind == 'own':
    relearn(f'runs/lm/relearn-{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a.json', three + OWN + GEN + ['--no-save'], OWN_ENV)
elif kind == 'inplace':
    A2 = sys.argv[5]
    rematch = 'rematch' in sys.argv[6:]
    tag = '-s0n' if rematch else '-s0g'
    M = f'runs/lm/inplace-{A}-{B}-s0n-matched.pt' if rematch else f'runs/lm/inplace-{A}-{B}-s0-matched.pt'
    if rematch and (DRY or not os.path.exists(M)):
        match = [f for f in sorted(glob.glob(f'runs/lm/relearn-{A}-{B}-s0-C-ct25-to*.json')) if re.search(r'-to\w+\.json$', f.replace('\\', '/'))]
        assert match, f"no third-persona result of {A}-{B}-s0 to take the 25-step coat's value from"
        step('inplace_ct.py', ['--prep', prep, '--seed', '0', '--tag', '-s0n', '--steps', '40', '--check', '1', '--nearest',
                               '--stop-at-match', '--match-file', match[0]], dict(LM_MICRO='2'))
    relearn(f'runs/lm/relearn-{A}-{B}{tag}-C-ip-matched-arms-ct.json',
            ['--prep', prep, '--seed', '0', '--tag', tag, '--ct-file', M, '--arms', 'ct', '--probe', P, '--no-save'] + GEN)
    prep2 = f'runs/lm/pairs/prep-{A2}-{B}.json'
    M2 = f'runs/lm/inplace-{A2}-{B}-s0-matched.pt'
    if DRY or not os.path.exists(M2):
        V = torch.load(M, map_location='cpu')['check']['saved'] if os.path.exists(M) else 1.0     # 1.0: a dry run's stand-in
        step('inplace_ct.py', ['--prep', prep2, '--seed', '0', '--tag', '-s0', '--steps', '80', '--check', '1', '--nearest',
                               '--stop-at-match', '--match-to', repr(float(V))], dict(LM_MICRO='2'))
    relearn(f'runs/lm/relearn-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json',
            ['--prep', prep2, '--seed', '0', '--tag', '-s0', '--ct-file', M2, '--target', A, '--target-prep', prep, '--arms', 'ct',
             '--no-save'] + GEN)
    relearn(f'runs/lm/relearn-{A}-{B}{tag}-C-ip-matched-liown-arms-ct.json',
            ['--prep', prep, '--seed', '0', '--tag', tag, '--ct-file', M, '--arms', 'ct', '--probe', P, '--no-save'] + OWN + GEN,
            OWN_ENV)
else:
    sys.exit(__doc__)
