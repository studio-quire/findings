# Recomputes every claim of the dimension-8 triplicate classification from the outputs (no search rerun), and writes
# the table of the 28 classes. Run from the bundle root: python tally.py  (or with --root DIR).
# Reads logs/t64-n4.log (W), logs/t64-stab.log (stabilisers), logs/t64-each.log (weighted counts per invariant),
# results/n4-cls.txt and n4-reps.txt (one space per invariant), n4-dual-cls.txt (the duals' invariants), n4-odds.txt
# (ortho-derivative differential spectra), db-census-cls.txt and bgp-hits.txt (the census of the BGP database).
# Rowen (Claude Opus 5.5), 2026-11-24.
import os, re, sys
from fractions import Fraction

root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(root, *a)
G = 2 * 255 * 252 * 240 * 192          # |GammaL(4,4)| as pairs (P, f): 2 |GL(4,4)| = 5,922,201,600
RANK3 = 85 * 280                       # rank-3 Hermitian 4x4 matrices over F_4: 280 per radical point
fails = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok: fails.append(what)


# W: spaces containing H1, from the orbit run
log = open(P('logs', 't64-n4.log'), encoding='utf-8').read()
W = int(re.search(r'spaces containing H1 \(weighted\): (\d+)', log).group(1))
orbits = [(int(o), int(s)) for o, s in re.findall(r'rep \w+ orbit (\d+): subtree solutions (\d+)', log)]
check(sum(o * s for o, s in orbits) == W, f'W = sum of orbit size x subtree solutions = {W:,}')
total = Fraction(RANK3, 85) * W
check(total.denominator == 1, f'spaces in all = 23,800 / 85 x W = {int(total):,}')

# one space per invariant: classify8's src line k <-> the k-th S line of n4-reps.txt (both in src-line order)
cls = {}
for line in open(P('results', 'n4-cls.txt')):
    f = line.split(); cls[int(f[f.index('src') + 1].rsplit(':', 1)[1])] = f[0]
order = [cls[k] for k in sorted(cls)]
reps = [l.strip() for l in open(P('results', 'n4-reps.txt')) if l.startswith('S')]
check(len(order) == len(reps) == 28, '28 invariants, one space each')
hash_of_S = dict(zip(reps, order))

stab = {}
for line in open(P('logs', 't64-stab.log'), encoding='utf-8'):
    if line.startswith('stab '):
        stab[hash_of_S[line[line.index('S '):].strip()]] = int(line.split()[1])
check(len(stab) == 28, 'a stabiliser for each')

each = {}
for line in open(P('logs', 't64-each.log'), encoding='utf-8'):
    f = line.split()
    if len(f) == 3 and re.fullmatch(r'[0-9a-f]{16}', f[0]): each[f[0]] = (int(f[1]), int(f[2]))
check(set(each) == set(stab), 't64_each saw exactly these 28 invariants')
check(sum(w for _, w in each.values()) == W, 'weighted counts per invariant add up to W')

mass = sum(Fraction(G, s) for s in stab.values())
check(mass == total, f'mass formula: sum |G|/|Stab| = {mass} = spaces in all')
bad = [h for h in stab if each[h][1] * stab[h] * 280 != G]
check(not bad, 'class by class: weighted count x |Stab| = |G| / 280 = 21,150,720 (each invariant is one orbit)')

# duality
dual = {}
for line in open(P('results', 'n4-dual-cls.txt')):
    f = line.split(); dual[order[int(f[f.index('src') + 1].split(':')[1]) - 1]] = f[0]
check(len(dual) == 28 and set(dual.values()) == set(stab), 'the 28 duals are 28 distinct classes among ours')
check(all(dual[dual[h]] == h and dual[h] != h for h in dual), 'V -> V^perp is a fixed-point-free involution on classes')
check(all(stab[h] == stab[dual[h]] for h in dual), 'dual classes have equal stabilisers')

# the census of the database
hits = [l.split() for l in open(P('results', 'bgp-hits.txt')) if not l.startswith('#')]
hh = {}
for line in open(P('results', 'db-census-cls.txt')):
    f = line.split(); hh[int(f[f.index('src') + 1].split(':')[1])] = f[0]
bgp = {}
for i, h in enumerate(hits, 1):
    bgp[hh[i]] = (int(h[1]), int(h[2]), int(h[3]))
check(len(hits) == 28 and set(bgp) == set(stab), 'the database has exactly 28 classes with such a symmetry, ours one-to-one')
check(all(bgp[h][2] == 256 * stab[h] for h in stab), "the database's aut_size = 256 x our stabiliser for all 28")

# ortho-derivative differential spectra against BIK 2023, Table 3 (transcribed: families column, then spectrum)
BIK = [('Gold x^3', '0^39780 2^21930 6^3570'), ('Gold x^9', '0^35700 2^26520 4^3060'),
       ('C3, C10', '0^39600 2^19680 4^5220 6^600 8^180'), ('C4 (x^3+Tr(x^9))', '0^38004 2^22614 4^4008 6^630 10^24'),
       ('C4', '0^38592 2^21426 4^4590 6^654 8^18'), ('C10, C12, C14', '0^36420 2^25080 4^3780'),
       ('sc 4', '0^37980 2^22272 4^4716 6^312'), ('sc 6', '0^38160 2^22164 4^4428 6^492 8^36'),
       ('sc 19 (first)', '0^37872 2^22788 4^4068 6^492 8^60'), ('sc 13', '0^38076 2^22311 4^4374 6^495 8^24'),
       ('sc 15', '0^38457 2^21552 4^4743 6^510 8^18'), ('sc 16', '0^38184 2^22179 4^4338 6^531 8^48'),
       ('sc 17', '0^38439 2^21618 4^4671 6^528 8^24'), ('sc 18', '0^38040 2^22461 4^4218 6^513 8^36 10^12'),
       ('sc 19', '0^38256 2^22116 4^4230 6^648 8^30'), ('sc 20', '0^38388 2^21723 4^4626 6^507 8^36'),
       ('sc 21', '0^38442 2^21603 4^4686 6^534 8^12 10^3'), ('sc 22', '0^38160 2^22104 4^4536 6^456 8^24'),
       ('sc 23', '0^38439 2^21717 4^4506 6^564 8^51 10^3'), ('ao 9', '0^38196 2^22008 4^4608 6^456 8^12')]
ods = {}
for line in open(P('results', 'n4-odds.txt')):
    h, s = line.split(None, 1); ods[h] = s.strip()
check(len(set(ods.values())) == 28, 'the 28 ortho-derivative differential spectra are distinct')
bik = {}
for name, s in BIK:
    m = [h for h in ods if ods[h] == s]
    bik[m[0] if m else None] = name
check(None not in bik and len(bik) == 20, "each of BIK's 20 rows is exactly one of ours")

# the table, ordered by stabiliser, then pairing duals
rows, done = [], set()
for h in sorted(stab, key=lambda h: (-stab[h], bgp[h][1], bgp[h][0])):
    for x in (h, dual[h]):
        if x in done: continue
        done.add(x)
        rows.append(f"| {x} | {stab[x]} | {each[x][1]:,} | {dual[x]} | {bgp[x][0]} | {bgp[x][1]} | {bgp[x][2]:,} | "
                    f"{bik.get(x, '—')} | {ods[x]} |")
with open(P('results', 'classes.md'), 'w', encoding='utf-8') as o:
    o.write('# The 28 classes\n\nInvariant: classify8\'s hash. |Stab|: in GammaL(4,4), pairs (P, f), the 3 scalars included. '
            'Weighted: spaces containing H1 in the class. Dual: the class of V^perp. ccz, source, aut: the class\'s row in '
            'Baudrin-Galissant-Perrin\'s database (source 1 = Yu-Wang-Li 2014, 5 = Weng-Tan-Gong 2013). BIK: the row of '
            'Budaghyan-Ivkovic-Kaleyski 2023, Table 3 with the same ortho-derivative differential spectrum (ODS).\n\n'
            '| invariant | \\|Stab\\| | weighted | dual | ccz | source | aut | BIK Table 3 | ODS |\n'
            '|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
print(f"{'all checks passed' if not fails else str(len(fails)) + ' FAILED'}; table in results/classes.md")
sys.exit(1 if fails else 0)
