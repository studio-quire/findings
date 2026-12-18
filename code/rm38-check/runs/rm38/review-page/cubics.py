# Re-evaluate every cubic in the bundle's t11 records against B-4-7-7.dat (own code; review of the page and letter)
import sys, collections
def tt(anf):
    c = [0]*128
    for t in anf.split('+'):
        t = t.strip()
        if not t or t == '0': continue
        m = 0 if t == '1' else sum(1 << (ord(ch)-97) for ch in t)
        c[m] ^= 1
    deg = max((bin(m).count('1') for m in range(128) if c[m]), default=-1)
    v = c[:]
    for i in range(7):
        for x in range(128):
            if x >> i & 1: v[x] ^= v[x ^ (1 << i)]
    return v, deg
cat = [l.strip().split('=',1)[1] for l in open(sys.argv[1]) if l.strip()]
F = [tt(a) for a in cat]
print('classes', len(F), 'degrees', sorted(collections.Counter(d for _,d in F).items()))
best = {}
for fn in sys.argv[2:]:
    n = bad = 0
    for l in open(fn):
        t = l.split()
        if not t or t[0] != 'cls': continue
        i = int(t[1]); claimed = int(t[3]); cub = t[t.index('cubic')+1]
        v, d = tt(cub)
        dist = sum(a ^ b for a, b in zip(F[i][0], v))
        if d > 3 or dist != claimed: bad += 1
        best[i] = min(best.get(i, 999), dist); n += 1
    print(fn.split('rm38/')[-1], 'lines', n, 'bad', bad)
lim = {7:19, 6:18, 5:20, 4:20}
over = [i for i,(v,d) in enumerate(F) if d >= 4 and best.get(i, 999) > lim[d]]
print('classes of degree >= 4 without a cubic within 19/18/20/20:', over)
for d in (7,6,5,4):
    print('degree', d, 'hist', sorted(collections.Counter(best[i] for i,(v,dd) in enumerate(F) if dd == d).items()))
o17 = [i+1 for i,(v,d) in enumerate(F) if d == 7 and best[i] > 17]
print('odd classes not within 17 (1-based):', o17)
def cov(v):
    pts = [x for x in range(128) if v[x]]
    m = [0]*7
    for x in pts:
        for i in range(7): m[i] ^= x >> i & 1
    M = [[0]*7 for _ in range(7)]
    for x in pts:
        for i in range(7):
            for j in range(7): M[i][j] ^= (x >> i & 1) & (x >> j & 1)
    return any(M[i][j] ^ (m[i] & m[j]) for i in range(7) for j in range(7))
print('of them with nonzero centred covariance:', [i for i in o17 if cov(F[i-1][0])])
