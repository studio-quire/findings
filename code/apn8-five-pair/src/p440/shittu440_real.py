"""Control for shittu440.cpp: the twelve known functions with a real 4-dimensional first side (apn/shittu_pairs.py,
runs/mail/shittu-pairs-data.py). Each line of runs/shittu/p440/real.txt puts one of them in block coordinates with a
random complement U_2 of its U (P injective on W) and a random complement of its W: the first side (A1, C, P), four
representatives of Alt(U_2) modulo P(W_1) (a 2-space), the 15 real second-side forms (A, D, Q), each taken modulo W_1
so that A is one of the four, and some random linear conditions that those 15 satisfy, to keep the pool small (the
real second side is not complementary in the theorem's sense, so the conditions on U_2 are off in this mode).
    python apn/shittu440_real.py [CONDITIONS [SEED]]     then: runs/bin/shittu440*.exe relaxed runs/shittu/p440/real.txt
Rowen (Claude Opus 5.5), 2026-12-11."""
import itertools
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'runs', 'mail'))
ns = {}
exec(open(os.path.join(ROOT, 'runs', 'mail', 'shittu-pairs-data.py')).read(), ns)
NC = int(sys.argv[1]) if len(sys.argv) > 1 else 4
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
PAIRS8 = list(itertools.combinations(range(8), 2))
PAIRS4 = list(itertools.combinations(range(4), 2))
par = lambda v: bin(v).count('1') & 1


def span(gens):
    s = [0]
    for g in gens:
        s += [v ^ g for v in s]
    return s


def rank(vs):
    b = []
    for v in vs:
        for x in b:
            v = min(v, v ^ x)
        if v:
            b.append(v)
    return len(b)


def complement(basis, n):
    out = []
    while len(out) + len(basis) < n:
        v = rnd.randrange(1, 1 << n)
        if rank(basis + out + [v]) == len(basis) + len(out) + 1:
            out.append(v)
    return out


lines = []
for name, u, w, lifts, coef in ns['DATA']:
    U = list(bytes.fromhex(u)); W = list(bytes.fromhex(w)); c = bytes.fromhex(coef)

    def form(b, x, y):
        v = 0
        for (i, j), cc in zip(PAIRS8, c):
            if par(b & cc):
                v ^= (x >> i & y >> j & 1) ^ (x >> j & y >> i & 1)
        return v

    while True:
        V2 = complement(U, 8)
        P = [sum(form(b, V2[i], V2[j]) << n for n, (i, j) in enumerate(PAIRS4)) for b in W]
        if rank(P) == 4:
            break
    A1 = [sum(form(b, U[i], U[j]) << n for n, (i, j) in enumerate(PAIRS4)) for b in W]
    C = [sum(form(b, U[i], V2[k]) << (4 * i + k) for i in range(4) for k in range(4)) for b in W]
    R = complement(P, 6)
    reps = span(R)
    W2 = complement(W, 8)

    def key(b):
        A = sum(form(b, V2[i], V2[j]) << n for n, (i, j) in enumerate(PAIRS4))
        D = sum(form(b, U[i], V2[k]) << (4 * i + k) for i in range(4) for k in range(4))
        Q = sum(form(b, U[i], U[j]) << n for n, (i, j) in enumerate(PAIRS4))
        return A << 22 | D << 6 | Q

    wk = [key(b) for b in span(W)]
    real = []
    for f in span(W2)[1:]:
        k = key(f)
        cand = [k ^ x for x in wk if (k ^ x) >> 22 in reps]
        assert len(cand) == 1
        real.append(cand[0])
    masks = []
    while len(masks) < NC:
        m = rnd.randrange(1, 1 << 28)
        if all(par(m & k) == 0 for k in real):
            masks.append(m)
    lines.append(' '.join([name.replace(' ', '_')] + [str(v) for v in A1 + C + P + reps] + [str(len(real))]
                          + [f'{k >> 22} {k >> 6 & 0xFFFF} {k & 63}' for k in real] + [str(NC)] + [str(m) for m in masks]))
out = os.path.join(ROOT, 'runs', 'shittu', 'p440', 'real.txt')
open(out, 'w').write('\n'.join(lines) + '\n')
print(f'{len(lines)} functions -> {out}')
