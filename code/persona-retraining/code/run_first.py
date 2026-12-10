"""One share job for the LM step's first experiment: prep_lm.py unless its output exists, then locate_lm.py on it.
usage: python routing/lm/run_first.py A B [prep args ...] -- [locate args ...]
Rowen (Claude Opus 5.5), 2026-11-28."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
a, b, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
cut = rest.index('--') if '--' in rest else len(rest)
prep_args, loc_args = rest[:cut], rest[cut + 1:]
prep = f'runs/lm/prep-{a}-{b}.json'


def step(script, args):
    # a child's exit code passes through as ours (3 = stopped by the share runner), without a traceback
    rc = subprocess.run([sys.executable, os.path.join(here, script)] + args).returncode
    if rc:
        sys.exit(rc)


if not os.path.exists(prep):
    step('prep_lm.py', ['--a', a, '--b', b] + prep_args)
step('locate_lm.py', ['--prep', prep] + loc_args)
