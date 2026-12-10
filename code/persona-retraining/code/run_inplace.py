"""One share job for arm (vi) of README "Under the coat": counter-training in persona A's own weights (inplace_ct.py,
unless both of its files are there), then the relearning from its matched point and from its last step
(relearn_lm.py --ct-file ... --arms ct --probe P), each unless its result is complete. One job because the later
steps read the first's files and the runner's queue isn't first in, first out.
The in-place training runs with LM_MICRO=<micro> (default 2: its optimiser state leaves little room for a whole
batch's activations); the relearning runs unsplit, as every other arm's does.
usage: python routing/lm/run_inplace.py A B P SEED [STEPS [MICRO]]
Rowen (Claude Opus 5.5), 2026-12-08."""
import glob, json, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
A, B, P, seed = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
steps = sys.argv[5] if len(sys.argv) > 5 else '200'
micro = sys.argv[6] if len(sys.argv) > 6 else '2'
prep, tag = f'runs/lm/prep-{A}-{B}.json', f'-s{seed}'
RELEARN = ['--domain', 'C', '--lrs', '1e-4', '--steps', '40', '--checks', '1,2,3,4,5,6,7,8,10,12,14,17,20,25,30,40',
           '--ckpt-every', '20', '--no-cross', '--no-save']


def step(script, args, env=None):
    # a child's exit code passes through as ours (3 = stopped by the share runner), without a traceback
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args, env=env).returncode
    if rc:
        sys.exit(rc)


files = {k: f'runs/lm/inplace-{A}-{B}{tag}-{k}.pt' for k in ('matched', steps)}
if not os.path.exists(files[steps]):          # the last one written: with it there, the run finished
    match = [f for f in sorted(glob.glob(f'runs/lm/relearn-{A}-{B}{tag}-C-ct25-to*.json'))
             if re.search(r'-to\w+\.json$', f.replace('\\', '/'))]
    assert match, f"no third-persona result of {A}-{B}{tag} to take the 25-step coat's value from"
    step('inplace_ct.py', ['--prep', prep, '--seed', seed, '--tag', tag, '--steps', steps, '--match-file', match[0]],
         env=dict(os.environ, LM_MICRO=micro))
for k, f in files.items():
    if not os.path.exists(f):
        print(f'run_inplace: no {f} (the check never reached the coat\'s value): no relearning from it', flush=True)
        continue
    out = f'runs/lm/relearn-{A}-{B}{tag}-C-ip-{k}-arms-ct.json'
    if os.path.exists(out) and json.load(open(out, encoding='utf-8')).get('complete'):
        continue
    step('relearn_lm.py', ['--prep', prep, '--seed', seed, '--tag', tag, '--ct-file', f, '--arms', 'ct', '--probe', P] + RELEARN)
