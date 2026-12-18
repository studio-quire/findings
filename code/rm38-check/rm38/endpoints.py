"""endpoints.py: Langevin's odd 7-variable classes at best-found distance 19 from RM(3,7), located in B-4-7-7.dat
(1-based line numbers, the paper's 'one-based catalogue indices'), with the centered covariance of each.
Omega(O) = sum_x x x^T O(x) + v v^T over GF(2), v = sum_x x O(x) (Zhao-Wu, Section VII-A).
Rowen (Claude Opus 5.5), 2026-12-17."""
import sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from inv4 import parse_anf

def canon(anf):
    return '+'.join(sorted(t for t in anf.split('+') if len(t) >= 4))

D = 'runs/rm38/langevin/'
cat = {}
for i, line in enumerate(open(D + 'B-4-7-7.dat'), 1):
    cat.setdefault(canon(line.strip().split('=', 1)[1]), i)
print(len(cat), 'distinct catalogue ANFs')

def omega(tt, n=7):
    v = [0] * n; S = [[0] * n for _ in range(n)]
    for x in range(1 << n):
        if tt[x]:
            for i in range(n):
                if x >> i & 1:
                    v[i] ^= 1
                    for j in range(n):
                        if x >> j & 1:
                            S[i][j] ^= 1
    return [[S[i][j] ^ (v[i] & v[j]) for j in range(n)] for i in range(n)], v

def rank2(Mx, n=7):
    rows = [sum(Mx[i][j] << j for j in range(n)) for i in range(n)]; r = 0
    for c in range(n):
        p = next((k for k in range(r, n) if rows[k] >> c & 1), None)
        if p is None: continue
        rows[r], rows[p] = rows[p], rows[r]
        for k in range(n):
            if k != r and rows[k] >> c & 1: rows[k] ^= rows[r]
        r += 1
    return r

hits = []
for line in open(D + 'NL-3-7-16.dat'):
    nl, anf = line.strip().split(' ', 1); anf = anf.split('=', 1)[1]
    tt = parse_anf(anf)
    if sum(tt) % 2 == 1 and int(nl) == 19:
        idx = cat.get(canon(anf))
        Om, v = omega(tt)
        hits.append((idx, rank2(Om), sum(tt)))
for h in sorted(hits, key=lambda h: (h[0] is None, h[0])):
    print('catalogue line', h[0], ' covariance rank', h[1], ' weight', h[2])
paper = {1, 1000, 1303, 1304, 1355, 1362, 1538, 1547}
nz = {h[0] for h in hits if h[1] > 0}
print('nonzero-covariance lines:', sorted(nz))
print('paper\'s eight:', sorted(paper), ' equal:', nz == paper)
