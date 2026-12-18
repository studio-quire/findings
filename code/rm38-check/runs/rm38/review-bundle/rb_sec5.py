"""Reviewer's own recomputation of Section V's finite data (Prop 12's consequence, Prop 15 / Tables II, IV).
Fable 5.2, 2026-12-17. numpy; no code from rm38/."""
import sys, itertools, collections
import numpy as np
MASKS = sorted(m for m in range(64) if bin(m).count('1') == 2)
assert MASKS == [3,5,6,9,10,12,17,18,20,24,33,34,36,40,48]
X = np.arange(64)
def mono(m): return ((X & m) == m).astype(np.int8)
QT = np.zeros((1 << 15, 64), dtype=np.int8)          # truth tables of all labels
for k, m in enumerate(MASKS):
    step = 1 << k
    idx = (np.arange(1 << 15) >> k) & 1
    QT[idx == 1] ^= mono(m)
def profile(f):
    """D[q] = nl1(f + q) for all 2^15 labels, by a Walsh transform of each row."""
    S = (1 - 2 * (QT ^ f)).astype(np.int32)
    h = 1
    while h < 64:
        S = S.reshape(-1, 64 // (2 * h), 2, h)
        S = np.concatenate([S[:, :, 0] + S[:, :, 1], S[:, :, 0] - S[:, :, 1]], axis=2).reshape(-1, 64)
        h *= 2
    return (64 - np.abs(S).max(axis=1)) // 2
# rank and image of the alternating matrix of each label
def alt_rows(q):
    rows = [0] * 6
    for k, m in enumerate(MASKS):
        if q >> k & 1:
            i, j = [v for v in range(6) if m >> v & 1]
            rows[i] ^= 1 << j; rows[j] ^= 1 << i
    return rows
def span(vs):
    s = {0}
    for v in vs:
        if v not in s: s |= {x ^ v for x in s}
    return s
def dim(vs):
    basis = []
    for v in vs:
        for b in basis: v = min(v, v ^ b)
        if v: basis.append(v)
    return len(basis)
R = {p: [] for p in range(1, 64)}                     # rank-2 labels whose image contains p
for q in range(1, 1 << 15):
    rows = alt_rows(q)
    img = span(rows)                                   # column space = span of rows (symmetric)
    if len(img) == 4:
        for p in img:
            if p: R[p].append(q)
print('rank-2 labels:', sum(len(v) for v in R.values()) // 3, 'per point:', {len(v) for v in R.values()})
def parse_x(s):
    f = np.zeros(64, dtype=np.int8)
    for t in s.split('+'):
        f ^= mono(sum(1 << (int(c) - 1) for c in t.strip()[1:]))
    return f
H = {6: "x123456 + x126 + x135 + x234",
     7: "x123456 + x1234 + x126 + x145 + x235 + x45",
     8: "x123456 + x1234 + x135 + x146 + x235 + x236 + x245",
     9: "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x46",
     10: "x123456 + x1234 + x134 + x156 + x234 + x236 + x245 + x34 + x36 + x45",
     11: "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x236 + x245 + x35 + x45 + x46",
     12: "x123456 + x2345 + x1256 + x1346 + x124 + x125 + x235 + x345 + x126 + x346"}
def anf_deg(f):
    a = f.copy()
    for i in range(6):
        for x in range(64):
            if x >> i & 1: a[x] ^= a[x ^ (1 << i)]
    return max((bin(x).count('1') for x in range(64) if a[x]), default=-1)
def cubic_plus_point(f):
    for p in range(64):
        g = f.copy(); g[p] ^= 1
        if anf_deg(g) <= 3: return True
    return False
srcs = {7: (1610, 3), 9: (8194, 1), 10: (0, 2), 11: (0, 1), 12: (0, 2)}
sig = {}
for i, s in H.items():
    f = parse_x(s); D = profile(f)
    sig[i] = (int((D == 15).sum()), int((D == 25).sum()), int(D.max()))
    print(f'h{i}: weight {int(f.sum())} nl2 {int(D.min())} maxD {int(D.max())} |A| {sig[i][0]} |H| {sig[i][1]} cubic+point {cubic_plus_point(f)}')
    if i in srcs:
        a, p = srcs[i]
        star = sorted(r for r in R[p] if D[r ^ a] == 15)
        print(f'   source root {a} in A: {D[a] == 15}; point {p}; star {star}; span dim {dim(star)}')
        best = {'H': 0, 'A': 0, 'all': 0}
        for a2 in range(1 << 15):
            for p2 in range(1, 64):
                st = [r for r in R[p2] if D[r ^ a2] == 25]
                if len(st) <= 3: continue
                d = dim(st)
                best['all'] = max(best['all'], d)
                if D[a2] == 25: best['H'] = max(best['H'], d)
                if D[a2] == 15: best['A'] = max(best['A'], d)
        print(f'   largest 25-layer star (span dim, counting only stars of >= 4 labels): roots in H {best["H"]}, roots in A {best["A"]}, all roots {best["all"]}')
        sys.stdout.flush()
print('signatures pairwise distinct:', len(set(sig.values())) == 7)
# Langevin's classes mod RM(2,6)
n = odd = cp = bad = 0; fifteen = []
for line in open('runs/rm38/langevin/B-3-6-6.dat'):
    line = line.strip()
    if not line.startswith('hdr='): continue
    n += 1
    f = np.zeros(64, dtype=np.int8)
    for t in line[4:].split('+'):
        if t in ('', '0'): continue
        f ^= mono(sum(1 << (ord(c) - 97) for c in t))
    if f.sum() % 2 == 0: continue
    odd += 1
    D = profile(f); c = cubic_plus_point(f); cp += c
    if not c and D.min() > 15: bad += 1
    if D.min() == 15: fifteen.append((int((D == 15).sum()), int((D == 25).sum()), int(D.max()), c))
print(f'{n} classes, {odd} odd, {cp} cubic+point, {bad} odd non-cubic+point with nl2 > 15')
print('odd classes with nl2 = 15:', sorted(fifteen))
print('Wang reps signatures:     ', sorted(sig.values()))
