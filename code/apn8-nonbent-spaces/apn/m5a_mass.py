"""Exact completeness check of search A's cover of DDR 3-spaces (apn/m5.md, "Search A").
N_2 per pencil type comes from m5a's pencils file (each type one orbit, checked there); |L(P)| for each type's
representative from the cover3 file. Then N_3 = sum_t N_2(t) |L(P_t)| / 7 exactly (every DDR 3-space has seven DDR
pencils), and the kept representatives must weigh exactly N_3: each weighs |GL(8,2)| / |Aut(B)| / m, m the number of
Aut(B)-orbits on B's pencils of the least type (that many kept classes fall in B's orbit).
  python apn/m5a_mass.py runs/m5a/pencils.txt runs/m5a/b3.txt
Rowen (Claude Opus 5.5), 2026-12-13."""
import sys
from fractions import Fraction

GL = 2 ** 28 * 1 * 3 * 7 * 15 * 31 * 63 * 127 * 255
N2, L, reps, stab = {}, {}, [], {}
for line in open(sys.argv[1]):
    a = line.split()
    if a and a[0] == 'PENCIL':
        N2[int(a[1])] = int(a[5])
for line in open(sys.argv[2]):
    a = line.split()
    if not a:
        continue
    if a[0] == 'L':
        L[int(a[1])] = int(a[2])
    elif a[0] == 'B3':
        reps.append(int(a[1]))
    elif a[0] == 'STAB':
        stab[int(a[1])] = (int(a[2]), int(a[3]))
assert sorted(N2) == sorted(L) == [0, 1, 2, 3], (N2, L)
n3x7 = sum(N2[t] * L[t] for t in N2)
assert n3x7 % 7 == 0, 'N_3 not an integer'
N3 = n3x7 // 7
assert len(stab) == len(reps), (len(stab), len(reps))
bad = [i for i, (s, m) in stab.items() if m <= 0 or GL % s]
assert not bad, f'bad stabiliser lines: {bad[:5]}'
w = sum(Fraction(GL // s, m) for s, m in stab.values())
by = {}
for i, t in enumerate(reps):
    by.setdefault(t, [0, Fraction(0)])
    by[t][0] += 1
    by[t][1] += Fraction(GL // stab[i][0], stab[i][1])
print(f'N_3 = {N3} ({N3:.4e}); Knuth estimate 1.500e21 +- 1.3e19')
for t in sorted(by):
    print(f'  least type {t}: {by[t][0]} representatives, weight {float(by[t][1]):.6e}')
print(f'representatives {len(reps)}, total weight {w} ({float(w):.6e})')
print('EXACT: the cover is complete and the multiplicities account for every repeat' if w == N3 else
      f'MISMATCH: weight - N_3 = {w - N3}')
ms = [m for s, m in stab.values()]
print('m values:', {m: ms.count(m) for m in sorted(set(ms))}, '| |Aut| range', min(s for s, m in stab.values()), '-', max(s for s, m in stab.values()))
