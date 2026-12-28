"""Step 2's three tests, each once, as soon as a set's curves are in (design-step2.md, "The test"): first checks that the code and the odds are the frozen ones (step2-frozen.sha256), before every set again; then
step2_run.py for its sets and step2_test.py, the output kept in sky/logs2/test-NAME.txt (test; outside with tess and css; agree). A test whose log exists has been had and isn't run again. Writes ready-step2-NAME.txt after each, for whoever waits.
Run from runs/sky as a share job: python step2_tests.py. Rowen (Claude Opus 5.5), 2026-12-21."""
import hashlib, os, subprocess, sys, time
import pandas as pd
from step2_run import BRIGHT
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

def frozen():
    for l in open(f'{HERE}/step2-frozen.sha256'):
        h, f = l.split(); f = f.lstrip('*')
        b = open(f'{ROOT}/{f}', 'rb').read(); b = b.replace(b'\r\n', b'\n') if f.endswith('.py') else b            # git may turn a script's line ends
        if hashlib.sha256(b).hexdigest() != h: sys.exit(f'{f} is not the frozen one: no test')

def ready(s):
    A = pd.read_parquet(f'step2/{s}.parquet', columns=['source_id', 'g_mag']); A = A[A.g_mag >= BRIGHT].source_id.astype(str); d = f'lc/step2-{s}/done.txt'
    return os.path.exists(d) and os.path.exists(f'lc/step2-{s}/again.txt') and set(A) <= set(open(d).read().split()) and all(os.path.exists(f'ztf/{i}.npz') for i in A)

for g in (('test',), ('outside', 'tess', 'css'), ('agree',)):
    log = f'{HERE}/logs2/test-{g[0]}.txt'
    if os.path.exists(log): print(*g, 'had its test', flush=True); continue
    while not all(ready(s) for s in g): time.sleep(60)
    frozen(); print(time.strftime('%m-%d %H:%M'), *g, ': all curves in; frozen code checked', flush=True)
    for s in g:
        r = subprocess.run([sys.executable, '-u', f'{HERE}/step2_run.py', s, '6']).returncode
        if r: sys.exit(f'step2_run.py {s}: exit {r}')            # nothing has been scored: mend and submit again
    frozen(); r = subprocess.run([sys.executable, '-u', f'{HERE}/step2_test.py', *g], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}); print(r.stderr[-3000:], 'exit', r.returncode, flush=True)
    if r.returncode: print(r.stdout[:600]); sys.exit(f'step2_test.py {g} stopped')
    open(log, 'w', encoding='utf-8', newline='\n').write(r.stdout); open(f'ready-step2-{g[0]}.txt', 'w').write(f'the test {" ".join(g)} is done: sky/logs2/test-{g[0]}.txt')
