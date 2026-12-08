"""rv3_orbits.py: the GL(8,2)-classes of S (three rank-4 forms with pairwise complementary radicals), counted from
scratch. Claude Fable 5.2, 2026-12-06. Normal form: radicals X (low nibble), Y (high nibble), Z (diagonal); a form
with radical X is a(y, y'), with radical Y b(x, x'), with radical Z c(x+y, x'+y'), a, b, c nondegenerate alternating
on F_2^4 (28 of them); the group fixing {X, Y, Z} is {diag(h, h)} x S_3, acting by congruence and by permuting
(a, b, c). Prints each orbit of the 28^3 triples: size, stabiliser, rank of D = A + B + C."""
import itertools
P4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
def mat(m):
    r = [0] * 4
    for k, (i, j) in enumerate(P4):
        if m >> k & 1: r[i] |= 1 << j; r[j] |= 1 << i
    return r
def rank(rows, n):
    rows = list(rows); rk = 0
    for c in range(n):
        p = next((i for i in range(rk, len(rows)) if rows[i] >> c & 1), None)
        if p is None: continue
        rows[rk], rows[p] = rows[p], rows[rk]
        for i in range(len(rows)):
            if i != rk and rows[i] >> c & 1: rows[i] ^= rows[rk]
        rk += 1
    return rk
nd = [m for m in range(64) if rank(mat(m), 4) == 4]
assert len(nd) == 28
idx = {m: i for i, m in enumerate(nd)}
def par(x): return bin(x).count('1') & 1
def cong(m, g):  # (g*a)(e_i, e_j) = a(g e_i, g e_j), g by columns
    r = mat(m); o = 0
    def val(u, v):
        w = 0
        for i in range(4):
            if u >> i & 1: w ^= r[i]
        return par(w & v)
    for k, (i, j) in enumerate(P4):
        o |= val(g[i], g[j]) << k
    return o
perms = []
for g in itertools.product(range(1, 16), repeat=4):
    if rank(g, 4) == 4:
        perms.append(tuple(idx[cong(m, g)] for m in nd))
assert len(perms) == 20160
def D_rank(t):
    a, b, c = (mat(nd[i]) for i in t)
    rows = [0] * 8
    for i in range(4):
        rows[i] = (b[i] ^ c[i]) | (c[i] << 4)          # x-row: (b + c) on x, c on y
        rows[4 + i] = c[i] | ((a[i] ^ c[i]) << 4)      # y-row: c on x, (a + c) on y
    return rank(rows, 8)
seen = set(); tot = 0
for t in itertools.product(range(28), repeat=3):
    if t in seen: continue
    orb = set()
    for p in perms:
        u = (p[t[0]], p[t[1]], p[t[2]])
        if u in orb: continue
        for s in itertools.permutations(u): orb.add(s)
    seen |= orb; tot += len(orb)
    sums = [rank(mat(nd[t[i]] ^ nd[t[j]]), 4) for i, j in ((0, 1), (0, 2), (1, 2))]
    print('orbit of %s: size %5d, stabiliser %4d, ranks of a+b, a+c, b+c %s, of a+b+c %d, rank of D %d' % (
        tuple('%02x' % nd[i] for i in min(orb)), len(orb), 120960 // len(orb), sums, rank(mat(nd[t[0]] ^ nd[t[1]] ^ nd[t[2]]), 4), D_rank(t)))
    assert 120960 % len(orb) == 0
print('orbits sum to', tot, '=', 28 ** 3)
