# The setup group's pilot step compared whole done lines with the pilot's, but the committed r3k prints two more
# counters per task (cand, why3) than the first build did. Rewrites the step's result lines in rerun/setup.log from
# the output it left (U/rr/pilot_two.txt): the fields both builds print against the pilot's file, and the whole line
# against why_w6.txt (the same six tasks, run on 2026-11-25 by the build with the counters).
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
log = os.path.join(HERE, 'rerun', 'setup.log')
L = open(log, encoding='utf-8').read().split('\n')
i = next(k for k, l in enumerate(L) if l.startswith('# command: runs\\bin\\r3k.exe search triple 0 1 12'))
j = next(k for k in range(i, len(L)) if L[k].startswith('# exit'))
head = L[:j + 1]
head.insert(i, '# the six weight-6 tasks of the pilot\'s sample of nine (from=3: the sample from its fourth task on; max= does not limit a sample), by r3k as built here')


def fields(l):
    t = l.split()
    return t[1], t[t.index('w') + 1], t[t.index('found') + 1], t[t.index('c1') + 1], t[t.index('nodes') + 1:t.index('nodes') + 6]


pilot = {l.split()[1]: l for l in open(os.path.join(ROOT, 'runs', 'r3', 'pilot_0_1_12_light_s20000.txt')) if l.startswith('done ')}
why = {l.split()[1]: l.split() for l in open(os.path.join(ROOT, 'runs', 'r3', 'why_w6.txt')) if l.startswith('done ')}
new = [l.rstrip('\n') for l in open(os.path.join(HERE, 'U', 'rr', 'pilot_two.txt'))]
out = []
okp = okw = True
for l in new:
    out.append(l)
    if l.startswith('done '):
        k = l.split()[1]
        okp &= k in pilot and fields(pilot[k]) == fields(l)
        okw &= k in why and why[k][:-2] == l.split()[:-2]
n = sum(1 for l in new if l.startswith('done '))
out.append('# result: %d tasks: weight, found, c1 and the nodes at each depth %s the pilot\'s (runs\\r3\\pilot_0_1_12_light_s20000.txt, the first build)' % (
    n, 'equal' if okp else 'DIFFER FROM'))
out.append('# result: whole lines, the seconds aside, %s those of runs\\r3\\why_w6.txt (the same six tasks on 2026-11-25, by the build that prints the two counters cand and why3)' % (
    'equal' if okw else 'DIFFER FROM'))
out.append('#   seconds in the pilot / in why_w6 / now: ' + ', '.join('%s %s/%s/%s' % (l.split()[1], pilot[l.split()[1]].split()[-2], why[l.split()[1]][-2], l.split()[-2])
                                                                       for l in new if l.startswith('done ')))
out.append('# setup done')
open(log, 'w', encoding='utf-8', newline='\n').write('\n'.join(head + out) + '\n')
print('\n'.join((head + out)[i:]))
