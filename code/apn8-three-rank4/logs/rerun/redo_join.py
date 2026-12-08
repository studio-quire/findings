# Runs the two joins of the outside group again (a few seconds each, so outside the job runner) with bellini_join.py
# as it is in the bundle, and writes rerun/join.log. After the job's own run of this step the script gained the paper's
# class count 'pubFound' in its last lines and a clearer line about the scan's total; and the job's comparison of the
# two outputs was whole, though the line that says how many tables the scan read differs by design. finalize.py leaves
# the job's two joins out of the bundle's copy of outside.log and puts join.log beside it.
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
U = os.path.join(HERE, 'U')
src = os.path.join(ROOT, 'findings', 'code', 'apn8-three-rank4', 'src', 'outside', 'bellini_join.py')
assert open(src, 'rb').read() == open(os.path.join(U, 'apn', 'bellini_join.py'), 'rb').read(), 'copy the bundle\'s bellini_join.py into U/apn first'
n8 = 'runs\\bellini8\\quadratic-apn-classes-n8-n10\\n8'
rest = ['runs\\bellini8\\known235-keys.tsv', 'runs\\bellini8\\apn8-quadratic-classes\\symmetric']
new = []
for ranks, out in (('rr\\bellini26-r4.txt', 'rr\\bellini26-join.txt'), ('rr\\bellini26-ranks.txt', 'rr\\bellini26-join-full.txt')):
    cmd = ['apn\\bellini_join.py', 'join', n8, ranks] + rest
    new.append('# command: python ' + ' '.join(cmd) + ' > ' + out)
    t0 = time.time()
    with open(os.path.join(U, out), 'wb') as f:
        rc = subprocess.run([sys.executable] + cmd, cwd=U, stdout=f, stderr=subprocess.STDOUT).returncode
    new.append('# exit %d, %.0f s' % (rc, time.time() - t0))
    if out.endswith('join.txt'):
        new += [l.rstrip('\r\n') for l in open(os.path.join(U, out), encoding='utf-8')]
norm = lambda p: [l for l in open(os.path.join(U, p), 'rb').read().replace(b'\r\n', b'\n').split(b'\n') if not l.startswith(b'classes with source bellini26')]
a, b = norm('rr\\bellini26-join-full.txt'), norm('rr\\bellini26-join.txt')
new.append('# result: rr\\bellini26-join-full.txt (the join from the scan\'s whole per-class output) %s the join from the packed list, but for the line that says '
           'how many tables the scan read' % ('equals' if a == b and len(a) > 20 else 'DIFFERS FROM'))
new.append('# join done')
open(os.path.join(HERE, 'rerun', 'join.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(new) + '\n')
print('\n'.join(new[-6:]))
