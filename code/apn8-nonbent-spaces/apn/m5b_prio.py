"""m5b_prio: the anchor order on tau3 buckets for m5b_lev5 (search B; Claude Opus 5.5, 2026-12-13).

Any total order is correct (m5b_lev5 header); this one aims at few kept 5-spaces. A kept 5-space orbit is generated
about (sum over its top-bucket 3-subspaces U of |Stab(U)|) times, so buckets whose orbits all have trivial stabilisers
come first, and among them the ones rarest in sample DDR 5-spaces (runs/m5/est300.txt through `m5b_lev5 samples`),
so the top bucket of a 5-space tends to occur in it once. Coarse classes are kept contiguous (m5b_lev5 compares coarse
values first). Output lines: bucket rank (higher = preferred).
    python m5b_prio.py <lev3 prefix> <samples file> <out>
"""
import sys
from collections import Counter, defaultdict

pre, samples, out = sys.argv[1:4]
reps = [l.split() for l in open(pre + '_reps.txt')]
bk = [l.split() for l in open(pre + '_buckets.txt')]
nb = len(bk)
stabs = defaultdict(list)
for r in reps:
    stabs[int(r[1])].append(int(r[2]))
coarse = [x[1] for x in bk]
subs = [list(map(int, l.split()[2:])) for l in open(samples) if l.startswith('subs')]
occ = Counter(b for s in subs for b in s)
cont = Counter(b for s in subs for b in set(s))
maxst = [max(stabs[b]) for b in range(nb)]
order = sorted(range(nb), key=lambda b: (0 if stabs[b] == [1] else 1, maxst[b], cont[b], occ[b], b))
first = {}
for i, b in enumerate(order):
    first.setdefault(coarse[b], i)
pos = {b: i for i, b in enumerate(order)}
order = sorted(order, key=lambda b: (first[coarse[b]], pos[b]))
with open(out, 'w') as f:
    for i, b in enumerate(order):
        f.write(f'{b} {nb - i}\n')
print(f'{nb} buckets ranked; top bucket {order[0]} (stab {stabs[order[0]]}, in {cont[order[0]]} samples)')
