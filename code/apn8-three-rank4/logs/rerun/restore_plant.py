# Puts the first run of the controls of orbit 0.1.12 back at the end of rerun/search-a.log (redo_plant.py had taken it
# out for a second run, which was still waiting for the machine when the bundle was committed), with the result line
# it should have had: it compared the lines whole with the 2026-11-25 log, though known_rep.txt has since held the
# triples of the functions with four too, and it logged 30 of the program's 44 lines.
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
log = os.path.join(HERE, 'rerun', 'search-a.log')
L = open(log, encoding='utf-8').read().rstrip('\n').split('\n')
assert not any('plantcheck' in l for l in L) and L[-1] != '# search-a done'
first = open(os.path.join(HERE, 'rerun', 'search-a.plant-first.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
assert first[0].startswith('# command: runs\\bin\\r3a.exe plantcheck') and first[-1].startswith('# result: its lines DIFFER FROM')
body = first[:-1]
old = os.path.join(ROOT, 'findings', 'code', 'apn8-three-rank4', 'logs', '20261125-200455-r3a-plant-0112.log')
want = [l.rstrip('\n') for l in open(old, encoding='utf-8', errors='replace') if ': first-level cosets' in l]
shown = [l for l in body if ': first-level cosets' in l]
same17 = [l for l in shown if l in want]
rest = [l for l in shown if l not in want]
n = int(next(l for l in body if re.fullmatch(r'\d+ FOUND, 0 not', l)).split()[0])
ok = len(want) == 17 and all(re.match(r'[0-9a-f]{16}#\d: ', l) and l.endswith(': FOUND') for l in rest) \
    and ('orbit 0.1.12: %d known S8s to check; first level N_R, |group| 12' % n) in body and all(l.endswith(': FOUND') for l in shown)
res = ('# result: %d known spaces to check, %d FOUND, 0 not%s: the 17 functions with three of logs/20261125-200455-r3a-plant-0112.log and the %d triples of '
       'the functions with four in this orbit, which known_rep.txt has held since the run\'s build. This run logged %d of the program\'s %d result '
       'lines: %d of the old log\'s 17 are among them, each the same line' % (n, n, '' if ok else ' (DIFFER: look)', n - 17, len(shown), n, len(same17)))
note = ['# the controls of orbit 0.1.12, first run (it logged the first and last 15 of the program\'s 44 lines; a second run that logs them all follows',
        '# when job 20261207-153420-bundle-r3-rerun-3 has had its turn on the machine)']
open(log, 'w', encoding='utf-8', newline='\n').write('\n'.join(L + note + body + [res]) + '\n')
print(res)
