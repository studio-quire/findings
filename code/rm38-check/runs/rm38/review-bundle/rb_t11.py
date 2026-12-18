import sys
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
from rb_common import *
D = 'runs/rm38/'
cls = [l.strip() for l in open(D + 'langevin/B-4-7-7.dat') if l.strip()]
P = [parse(l) for l in cls]
import collections
print('lines', len(cls), 'by degree', sorted(collections.Counter(deg(p) for p in P).items()))
print('min term degree over all reps', min(min(bin(m).count('1') for m in p) for p in P if p))
print('distinct', len({frozenset(p) for p in P}))
T = [tt(p) for p in P]
def check(fn, D_, limit):
    seen = {}
    for l in open(fn):
        t = l.split()
        if t[0] != 'cls': continue
        i = int(t[1]); assert i not in seen
        c = parse(t[t.index('cubic') + 1])
        assert deg(c) <= 3
        seen[i] = bin(T[i] ^ tt(c)).count('1')
        assert seen[i] == int(t[3]), (i, seen[i], t[3])
    want = [i for i in range(len(P)) if deg(P[i]) == D_]
    assert sorted(seen) == want, 'coverage'
    over = [i for i in want if seen[i] > limit]
    print(fn, 'classes of degree', D_, len(want), 'all with a cubic line; over', limit, ':', len(over), over)
    print('  hist', sorted(collections.Counter(seen.values()).items()))
    return over
check(D + 't11/t11_all.txt', 6, 18)
over = check(D + 't11/t11_odd.txt', 7, 17)
# centered covariance of every odd class
def omega(v, n=7):
    pts = [x for x in range(1 << n) if v >> x & 1]
    m = 0
    for x in pts: m ^= x
    S = [[(sum(1 for x in pts if x >> i & 1 and x >> j & 1) + (m >> i & 1) * (m >> j & 1)) & 1 for j in range(n)] for i in range(n)]
    return S
def rank(S):
    rows = [sum(b << j for j, b in enumerate(r)) for r in S]; r = 0
    for c in range(7):
        p = next((k for k in range(r, 7) if rows[k] >> c & 1), None)
        if p is None: continue
        rows[r], rows[p] = rows[p], rows[r]
        for k in range(7):
            if k != r and rows[k] >> c & 1: rows[k] ^= rows[r]
        r += 1
    return r
print('over17 classes (1-based line, covariance rank):', [(i + 1, rank(omega(T[i]))) for i in over])
reps = [l.strip() for l in open(D + 'p26/reps.txt') if l.strip()]
nz = [i for i in over if rank(omega(T[i])) > 0]
print('reps.txt equals the nonzero-covariance over17 classes, in order:', [parse(r) for r in reps] == [P[i] for i in nz])
tableV = {1: [15,23,51,54,60,61,83,91,92,101,103,106,127], 1000: [27,29,45,54,55,79,85,99,120,127],
 1303: [45,53,55,58,79,86,89,99,127], 1304: [45,46,55,58,79,86,89,99,127], 1355: [15,29,54,55,57,79,85,99,127],
 1362: [27,29,45,54,55,79,85,99,127], 1538: [31,54,57,78,85,99,127], 1547: [27,29,31,46,53,77,99,127]}
print('paper Table V masks equal catalogue lines:', {k: set(v) == P[k - 1] for k, v in tableV.items()})
print('odd-class covariance rank distribution:', sorted(collections.Counter(rank(omega(T[i])) for i in range(len(P)) if deg(P[i]) == 7).items()))
# added: the reviewer's own t11 runs at degrees 5 and 4 (runs/rm38/review-bundle/t11_deg5.txt, t11_deg4.txt)
import os
if os.path.exists(D + 'review-bundle/t11_deg4.txt'):
    check(D + 'review-bundle/t11_deg5.txt', 5, 20)
    check(D + 'review-bundle/t11_deg4.txt', 4, 20)
