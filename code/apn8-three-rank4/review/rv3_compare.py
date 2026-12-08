"""rv3_compare.py: reads rv3_canon's output; compares, by canonical form under GL(8,2), the classes search A found,
the classes search B found, and the known tables. Claude Fable 5.2, 2026-12-06."""
import sys, collections
BA = {'B0': 'A0_0_0', 'B1': 'A0_0_6', 'B2': 'A0_0_1', 'B3': 'A0_6_9', 'B4': 'A0_1_2', 'B5': 'A0_1_6', 'B6': 'A0_1_12'}
cls = collections.defaultdict(lambda: {3: set(), 4: set()})
tab = {3: collections.defaultdict(list), 4: collections.defaultdict(list)}
for line in open(sys.argv[1]):
    t = line.split()
    if t[0] == 'C':
        cls[t[1]][int(t[3])].add(' '.join(t[t.index('key') + 1:]))
    elif t[0] == 'K':
        tab[int(t[3])][' '.join(t[t.index('key') + 1:])].append(t[1])
    elif t[0] in ('NOTAPN', 'PROBLEMS', 'CLOSURE'):
        print(line.strip())
for n in (3, 4):
    print('tables with %d rank-4 components: %d, distinct classes %d; tables sharing a class: %s' % (
        n, sum(len(v) for v in tab[n].values()), len(tab[n]), [v for v in tab[n].values() if len(v) > 1] or 'none'))
    for k, v in tab[n].items():
        assert all(('n4=%d' % n) in x for x in v)
ok = True
A3, B3 = set(), set()
A4, B4 = set(), set()
for b, a in sorted(BA.items()):
    same3, same4 = cls[a][3] == cls[b][3], cls[a][4] == cls[b][4]
    known3 = cls[a][3] <= set(tab[3]) and cls[b][3] <= set(tab[3])
    known4 = cls[a][4] <= set(tab[4]) and cls[b][4] <= set(tab[4])
    for other in A3:
        pass
    print('%s / %s: three A %d B %d same %s all known %s; four A %d B %d same %s all known %s' % (
        a, b, len(cls[a][3]), len(cls[b][3]), same3, known3, len(cls[a][4]), len(cls[b][4]), same4, known4))
    ok &= same3 and same4 and known3 and known4
    if A3 & cls[a][3]:
        print('  a three-class in two orbits of S'); ok = False
    A3 |= cls[a][3]; B3 |= cls[b][3]; A4 |= cls[a][4]; B4 |= cls[b][4]
print('three rank-4: A classes %d, B classes %d, tables %d; A == tables %s, B == tables %s' % (len(A3), len(B3), len(tab[3]), A3 == set(tab[3]), B3 == set(tab[3])))
print('four rank-4: A classes %d, B classes %d, tables %d; A == tables %s, B == tables %s' % (len(A4), len(B4), len(tab[4]), A4 == set(tab[4]), B4 == set(tab[4])))
ok &= A3 == set(tab[3]) and B3 == set(tab[3]) and A4 == set(tab[4]) and B4 == set(tab[4])
src = collections.Counter(v[0].split(':')[0] for v in tab[3].values())
print('three rank-4 classes by list:', dict(src))
print('ALL AGREE' if ok else 'SOMETHING DIFFERS')
