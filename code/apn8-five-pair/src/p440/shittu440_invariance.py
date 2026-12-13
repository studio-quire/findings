"""Are the search's numbers the same for every P of an orbit? The symmetries of a first side (stab.txt) carry P to other
P that are the same problem in other coordinates, so each branch's pool, heavy forms, lines, planes and second sides
must come out equal (alt3/alt3 branches as a multiset over r). Samples N random valid P a side, all images of each.
linesB is left out: which two forms of a line meet the Z test first depends on their bucket roles, so that count isn't
canonical (Fable's review, 12-11), though planes need all seven Z disjoint anyway.
    python apn/shittu440_invariance.py EXE SIDE N [SEED]
Rowen (Claude Opus 5.5), 2026-12-11."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe, side, N = os.path.join(ROOT, sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
seed = sys.argv[4] if len(sys.argv) > 4 else '7'
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def ev(q, z, z2):
    return sum(q >> m & 1 and ((z >> i & z2 >> j & 1) ^ (z >> j & z2 >> i & 1)) for m, (i, j) in enumerate(PAIRS)) & 1


lines = open(os.path.join(ROOT, 'runs', 'shittu', 'p440', 'stab.txt')).read().splitlines()
i = 0
syms = []
while i < len(lines):
    s, n = map(int, lines[i].split())
    if s == side:
        syms = [list(map(int, l.split())) for l in lines[i + 1:i + 1 + n]]
    i += 1 + n


def image(sym, P):
    h, k = sym[:4], sym[4:]
    out = []
    for j in range(4):
        q = 0
        for t in range(4):
            if k[j] >> t & 1:
                q ^= P[t]
        out.append(sum(ev(q, h[a], h[b]) << m for m, (a, b) in enumerate(PAIRS)))
    return out


def numbers(P):
    o = subprocess.run([exe, 'one', str(side)] + [str(v) for v in P], cwd=ROOT, capture_output=True, text=True).stdout
    br = re.findall(r'branch (\d): pool (\d+) heavy (\d+) \(weight 14: (\d+)\) lines A (\d+) B (\d+) planes (\d+) spaces (\d+)', o)
    assert br, o
    return tuple(sorted(tuple(int(v) for i, v in enumerate(b) if i != 5) for b in br))


kind = open(os.path.join(ROOT, 'runs', 'shittu', 'p440', 'sides.txt')).read().splitlines()[side].split()[0]
o = subprocess.run([exe, 'sample', str(side), str(N), seed, 'gold' if kind == 'zero' else 'any'], cwd=ROOT, capture_output=True, text=True).stdout
for l in o.splitlines():
    if not l.startswith('side'):
        continue
    P = [int(v) for v in l.split()[3:]]
    ims = sorted({tuple(image(s, P)) for s in syms})
    got = {}
    for im in ims:
        got.setdefault(numbers(list(im)), []).append(im)
    print(f'side {side} P {P}: {len(ims)} images of {len(syms)} symmetries, {len(got)} distinct sets of numbers; e.g. {list(got)[0][0]}', flush=True)
    assert len(got) == 1
