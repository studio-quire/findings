"""r3b_tally.py -- tally search B's run for three rank-4 components (Claude Opus 5.5, 2026-11-26). r3-check.md.

usage: python apn/r3b_tally.py [runs/r3b]

Reads runs/r3b/run-<class>.txt (r3b_search outputs, one per class of S, 0..6) and runs/r3b/known-keys.txt (r3b_known:
every known function with three or four rank-4 components, moved onto its class representative, with its canonical
key). For each class it checks that the run finished: a header with the node count N, an R line for every node index
0..N-1 (duplicates only if identical), no node with bad > 0, and a DONE line. It then lists every EA class found
(distinct canonical keys among the SOL lines), marked known (with the list and row of a known table) or NEW, and every
known class of that class of S that the run did not find. Solutions with four rank-4 components are matched to the
four-rank-4 classes through their triples' keys.
Exit code 0 only if every class is complete with no bad node; the verdict line says COMPLETE or INCOMPLETE.
"""
import os
import re
import sys
from collections import defaultdict

NAMES = ['eee', 'eef-adj', 'eef-dis', 'star', '3K2', 'P4', 'P3+K2']


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'runs', 'r3b')
    known3 = defaultdict(list)          # (class, key) -> [src:row] for tables with three rank-4 components
    four_tab = defaultdict(set)         # table -> set of (class, key) of its four triples
    for line in open(os.path.join(d, 'known-keys.txt')):
        f = line.split()
        if not f or f[0] != 'K':
            continue
        c, key, n4, src, row = int(f[1]), ' '.join(f[2:7]), int(f[8]), f[10], f[11]
        if n4 == 3:
            known3[(c, key)].append('%s:%s' % (src, row))
        else:
            four_tab['%s:%s' % (src, row)].add((c, key))
    # four-rank-4 EA classes: identical sets of triple keys
    four_cls = {}
    for tab, ks in four_tab.items():
        four_cls.setdefault(frozenset(ks), []).append(tab)
    key_to_four = defaultdict(set)
    for ks, tabs in four_cls.items():
        for k in ks:
            key_to_four[k].add(min(tabs))
    allok = True
    tot_found3 = tot_new = 0
    found_four = set()
    for c in range(7):
        path = os.path.join(d, 'run-%d.txt' % c)
        print('=== class %d (%s): %s' % (c, NAMES[c], path))
        cpath = os.path.join(d, 'control-%d.txt' % c)
        summ = [l.strip() for l in open(cpath)] if os.path.exists(cpath) else []
        summ = [l for l in summ if l.startswith('SUMMARY')]
        print('  controls: %s' % (summ[-1] if summ else 'MISSING (runs/r3b/control-%d.txt)' % c))
        if not summ or ' missed 0 unplaced 0;' not in summ[-1] or 'failing 0;' not in summ[-1] or 'different 0' not in summ[-1]:
            allok = False
        if not os.path.exists(path):
            print('  MISSING output'); allok = False; continue
        nnodes = None; rl = {}; dup_bad = 0; bad_nodes = 0; done = False; sols = defaultdict(list); nsol = 0; ms = 0.0
        for line in open(path):
            if line.startswith('#'):
                m = re.search(r'(\d+) nodes', line)
                if m and 'first level' in line:
                    nnodes = int(m.group(1))
            elif line.startswith('R '):
                f = line.split(); j = int(f[1])
                body = ' '.join(f[1:-2])  # without the timing
                if j in rl and rl[j] != body:
                    dup_bad += 1
                rl[j] = body
                kv = dict(zip(f[3::2], f[4::2]))
                if int(kv.get('bad', '0')) != 0:
                    bad_nodes += 1
                ms += float(f[-1])
            elif line.startswith('SOL '):
                f = line.split(); i = f.index('key')
                key = ' '.join(f[i + 2:i + 7]); n4 = int(f[f.index('n4') + 1])
                sols[(n4, key)].append(int(f[1])); nsol += 1
            elif line.startswith('DONE'):
                done = True
        missing = [] if nnodes is None else [j for j in range(nnodes) if j not in rl]
        extra = [j for j in rl if nnodes is not None and (j < 0 or j >= nnodes)]
        ok = nnodes is not None and not missing and not extra and dup_bad == 0 and bad_nodes == 0 and done
        allok = allok and ok
        print('  nodes %s, R lines %d, missing %d, out of range %d, conflicting duplicates %d, nodes with bad > 0 %d, DONE %s -> %s'
              % (nnodes, len(rl), len(missing), len(extra), dup_bad, bad_nodes, done, 'complete' if ok else 'NOT COMPLETE'))
        if missing:
            print('  first missing:', missing[:10])
        print('  node time %.1f thread-hours (wall per node, summed); SOL lines %d' % (ms / 3.6e6, nsol))
        f3 = sorted(k for (n4, k) in sols if n4 == 3)
        newc = [k for k in f3 if (c, k) not in known3]
        print('  three rank-4: %d classes found, %d known, %d NEW' % (len(f3), len(f3) - len(newc), len(newc)))
        for k in f3:
            if (c, k) in known3:
                print('    known  %s  %s (x%d)' % (k, known3[(c, k)][0], len(sols[(3, k)])))
            else:
                print('    NEW    %s  first at node %d (x%d)' % (k, sols[(3, k)][0], len(sols[(3, k)])))
        kn_here = sorted(k for (cc, k) in known3 if cc == c)
        miss_known = [k for k in kn_here if k not in set(f3)]
        print('  known classes of this S: %d, not found: %d' % (len(kn_here), len(miss_known)))
        for k in miss_known:
            print('    MISSING known %s  %s' % (k, known3[(c, k)][0]))
        f4 = sorted(k for (n4, k) in sols if n4 == 4)
        for k in f4:
            cl = key_to_four.get((c, k))
            if cl:
                found_four |= cl
            print('    four rank-4: %s  %s' % (k, ('known ' + ' / '.join(sorted(cl))) if cl else 'NEW (four rank-4 components)'))
        other = sorted(set(n4 for (n4, k) in sols if n4 not in (3, 4)))
        if other:
            print('  SOLUTIONS WITH %s RANK-4 COMPONENTS' % other)
        tot_found3 += len(f3); tot_new += len(newc)
        if (len(f4) and not all(key_to_four.get((c, k)) for k in f4)):
            tot_new += 1
    allfour = set(min(t) for t in four_cls.values())
    print('=== total: three rank-4 classes found %d (new %d); known three rank-4 classes %d' % (tot_found3, tot_new, len(known3)))
    print('    four rank-4 classes found (through some triple) %d of %d known; not found: %s'
          % (len(found_four), len(allfour), ' '.join(sorted(allfour - found_four)) or 'none'))
    print('COMPLETE' if allok else 'INCOMPLETE')
    sys.exit(0 if allok else 1)


if __name__ == '__main__':
    main()
