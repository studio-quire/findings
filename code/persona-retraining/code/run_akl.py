"""One share job: akl.py for the three pairs over every model on hand (README "A broad dose", the check before it:
is the distilled A model further from the twin along A's own answers than the distilled other persona?).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/run_akl.py   (resumable: akl.py skips models already read)
Rowen (Claude Opus 5.5), 2026-12-10."""
import os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
PAIRS = [('loving', 'nonchalance', 'humor', ['s0', 's0n', 's1n', 's2n']),
         ('poeticism', 'mathematical', 'loving', ['s0', 's0n', 's1n', 's2n']),
         ('humor', 'sarcasm', 'poeticism', ['s0', 's0n', 's1n', 's2n'])]
for A, B, A2, light in PAIRS:
    f = lambda who, tag, kind: f'runs/lm/inplace-{who}-{B}-{tag}-{kind}.pt'
    models = (['twin', 'A', 'base', f'persona:{A2}']
              + [f(A, t, 'matched') for t in light] + [f(A2, 's0', 'matched')] + [f(A, 's0', '200')]
              + [f(A, f's{s}kd', '200') for s in (0, 1, 2)] + [f(A2, 's0kd', '200')])
    for x in models:
        assert ':' in x or x in ('twin', 'A', 'base') or os.path.exists(x), x
    rc = subprocess.run([sys.executable, os.path.join(here, 'akl.py'), '--prep', f'runs/lm/prep-{A}-{B}.json',
                         '--out', f'runs/lm/akl-{A}-{B}.json', '--models', ','.join(models)]).returncode
    if rc:
        sys.exit(rc)
