"""Search A against search B for M <= 4: A's (|Aut|, L, n5) per representative (one per orbit of DDR 3-spaces) must
equal B's (|Stab|, |E3|, #5-spaces) per orbit (runs/m5b/orbits3.txt) as multisets, and A's 5-space total must be
B's exactly. The counts depend only on the orbit, so this compares two separately written enumerations.
  python apn/m5_compare.py runs/m5a/b3u.txt runs/m5a/out5.txt runs/m5b/orbits3.txt
Rowen (Claude Opus 5.5), 2026-12-13."""
import sys
from collections import Counter

stab = {int(l.split()[1]): int(l.split()[2]) for l in open(sys.argv[1]) if l.startswith('STAB')}
nrep = sum(1 for l in open(sys.argv[1]) if l.startswith('B3 '))
A = Counter(); done = set()
for l in open(sys.argv[2]):
    a = l.split()
    if a and a[0] == 'REP' and l.endswith('\n') and ' sec ' in l:
        d = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2)}
        r = int(a[1])
        if r in done:
            continue
        done.add(r); A[(stab[r], int(d['L']), int(d['n5']))] += 1
B = Counter()
for l in open(sys.argv[3]):
    if l.startswith('#') or not l.strip():
        continue
    a = l.split(); B[(int(a[0]), int(a[1]), int(a[2]))] += 1
ta, tb = sum(k[2] * v for k, v in A.items()), sum(k[2] * v for k, v in B.items())
print(f'A: {len(done)} of {nrep} representatives, {ta:,} DDR 5-spaces; B: {sum(B.values())} orbits, {tb:,}')
extra = A - B
print('A rows not in B:', dict(extra) if extra else 'none')
if len(done) == nrep:
    print('EQUAL: the same orbits with the same counts, and the same total' if A == B else f'DIFFER: B rows not in A {dict(B - A)}')
else:
    print(f'A incomplete ({nrep - len(done)} to go); so far every row of A is a row of B' if not extra else 'A has rows B lacks')
