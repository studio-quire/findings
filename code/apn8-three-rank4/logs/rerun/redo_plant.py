# Before the controls of orbit 0.1.12 are run a second time (rerun.py search-a, after the first job has ended):
# takes the first run's section out of rerun/search-a.log (it logged 30 of the program's 44 lines and compared them
# whole with the 2026-11-25 log, which predates the triples of the functions with four in known_rep.txt), the log's
# closing line, and the step's marker. The first run's section is kept in rerun/search-a.plant-first.txt.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
log = os.path.join(HERE, 'rerun', 'search-a.log')
L = open(log, encoding='utf-8').read().rstrip('\n').split('\n')
assert L[-1] == '# search-a done', L[-1]
c = next(k for k, l in enumerate(L) if l.startswith('# command: runs\\bin\\r3a.exe plantcheck'))
e = next(k for k in range(c, len(L)) if L[k].startswith('# result: its lines DIFFER FROM'))
open(os.path.join(HERE, 'rerun', 'search-a.plant-first.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L[c:e + 1]) + '\n')
open(log, 'w', encoding='utf-8', newline='\n').write('\n'.join(L[:c] + L[e + 1:-1]) + '\n')
m = os.path.join(HERE, 'U', 'rr', 'search-a.plant.done')
if os.path.exists(m): os.remove(m)
print('removed lines %d-%d and the closing line; marker removed' % (c + 1, e + 1))
