# Adds to rerun/setup.log the step run by hand after the job: r3_known.py again from the unpacked folder (it rewrites
# runs/r3/known_s8.txt there), compared with the bundle's data/known_s8.txt. Light (2 s), so run directly.
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
U = os.path.join(HERE, 'U')
log = os.path.join(HERE, 'rerun', 'setup.log')
L = open(log, encoding='utf-8').read().rstrip('\n').split('\n')
assert L[-1] == '# setup done' and not any('r3_known.py' in l for l in L)
t0 = time.time()
p = subprocess.run([sys.executable, os.path.join('apn', 'r3_known.py')], cwd=U, capture_output=True, text=True)
norm = lambda q: open(q, 'rb').read().replace(b'\r\n', b'\n')
a = norm(os.path.join(U, 'runs', 'r3', 'known_s8.txt'))
b = norm(os.path.join(ROOT, 'findings', 'code', 'apn8-three-rank4', 'data', 'known_s8.txt'))
add = ['# command: python apn\\r3_known.py'] + p.stdout.rstrip('\n').split('\n') + ['# exit %d, %.0f s' % (p.returncode, time.time() - t0),
       '# result: runs\\r3\\known_s8.txt as written again %s data/known_s8.txt (%d bytes)' % ('equals' if a == b else 'DIFFERS FROM', len(a))]
open(log, 'w', encoding='utf-8', newline='\n').write('\n'.join(L[:-1] + add + ['# setup done']) + '\n')
print('\n'.join(add))
