"""First sides for Shittu's profile (4,4,0), from scratch (shittu440.md, steps 1 to 3): the pairs (A_1, C) on
U_1 x W_1, up to GL(U_1) x GL(U_2) x GL(W_1), with C taken up to the basis of U_2 (so a first side is the 4-space M of
bilinear forms on U_1 x W_1 spanned by the coordinates of C(b)^t x).

zero: A_1 = 0. Then b -> C(b) is a 4-space of 4x4 matrices (rows U_1, columns U_2), all nonzero ones of rank 3 with
  distinct left kernels and no common right kernel. Every such 4-space through J = diag(1,1,1,0) is enumerated (any
  element can be moved to J), then classified: orbits under Stab(J), merged by moving each element of a space to J.
alt3: A_1(w,s)((a,t),(a',t')) = det(w, a, a'). Every matching of {r, (w,t)} with {f_0, (w,s)} along the pairs with w x a
  = 0 is tried, the 4-spaces of bilinear forms vanishing on exactly that matching kept, and classified under the group
  (a,t) -> (ga, t + l.a), (w,s) -> (gw, s + m.w) of order 10,752.

Writes runs/shittu/p440/sides.txt: kind id stab ulin A1(b_1..b_4) C(b_1..b_4)
  A1: alternating forms on U_1 as 6-bit indices over the pairs 01 02 03 12 13 23; C: 16 bits, bit 4i+k = entry (i, k).
runs/venv/Scripts/python.exe apn/shittu440_sides.py
Rowen (Claude Opus 5.5), 2026-12-11."""
import itertools
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'runs', 'shittu', 'p440')
t0 = time.time()


def log(*x):
    print(f'[{time.time() - t0:6.1f}s]', *x, flush=True)


# ---- 4x4 matrices as 16-bit ints, bit 4i+k = entry (row i, column k)
ALL = np.arange(65536, dtype=np.uint32)
ROWS = np.stack([(ALL >> (4 * i)) & 15 for i in range(4)], axis=1)                 # [C][i]
LEFT = np.zeros((65536, 16), dtype=np.uint8)                                       # x^T C, for every x
for x in range(16):
    for i in range(4):
        if x >> i & 1:
            LEFT[:, x] ^= ROWS[:, i].astype(np.uint8)
NLEFT = (LEFT == 0).sum(axis=1)                                                    # 2^(4 - rank)
RANK3 = NLEFT == 2
LKER = np.where(RANK3, np.argmax(LEFT[:, 1:] == 0, axis=1) + 1, 0).astype(np.uint8)
PAR4 = np.array([bin(v).count('1') & 1 for v in range(16)], dtype=np.uint8)


def transpose(C):
    return sum(((C >> (4 * i + k)) & 1) << (4 * k + i) for i in range(4) for k in range(4))


TR = np.array([transpose(c) for c in range(65536)], dtype=np.uint32)
RKER = np.where(RANK3, LKER[TR], 0).astype(np.uint8)


def matmul(a, b):
    """a b for 16-bit matrices"""
    out = 0
    for i in range(4):
        r = (a >> (4 * i)) & 15
        v = 0
        for k in range(4):
            if r >> k & 1:
                v ^= (b >> (4 * k)) & 15
        out |= v << (4 * i)
    return out


GL4 = [int(c) for c in ALL[NLEFT == 1]]
assert len(GL4) == 20160


def inverse(a):
    rows = [((a >> (4 * i)) & 15) | (1 << (4 + i)) for i in range(4)]
    for c in range(4):
        p = next(i for i in range(c, 4) if rows[i] >> c & 1)
        rows[c], rows[p] = rows[p], rows[c]
        for i in range(4):
            if i != c and rows[i] >> c & 1:
                rows[i] ^= rows[c]
    return sum((rows[i] >> 4) << (4 * i) for i in range(4))


def image_bits(g, h):
    """the 16 images g E_ik h"""
    out = []
    for i in range(4):
        col = [(g >> (4 * r + i)) & 1 for r in range(4)]
        for k in range(4):
            row = (h >> (4 * k)) & 15
            out.append(sum((row if col[r] else 0) << (4 * r) for r in range(4)))
    return out


def apply_table(bits):
    """16-bit linear map from the images of the unit matrices, as a 65536 table"""
    t = np.zeros(65536, dtype=np.uint16)
    for j, v in enumerate(bits):
        t ^= np.where((ALL >> j) & 1, v, 0).astype(np.uint16)
    return t


J = (1 << 0) | (1 << 5) | (1 << 10)   # diag(1,1,1,0)


def span(gens):
    s = [0]
    for g in gens:
        s += [v ^ g for v in s]
    return s


def zero_sides():
    # the set L of seconds: C, C + J of rank 3, the three left kernels distinct
    c = ALL.astype(np.uint32)
    ok = RANK3[c] & RANK3[c ^ J]
    ok &= (LKER[c] != LKER[J]) & (LKER[c ^ J] != LKER[J]) & (LKER[c] != LKER[c ^ J])
    L = c[ok]
    log(f'zero: {len(L)} seconds C with J')
    inL = ok
    # A 4-space through J is <J> + S with S a 3-space of the matrices with entry (0,0) = 0 (J's is 1), all of whose
    # seven nonzero elements are in L (which is closed under + J): S by its reduced basis a, b, c (top bits falling,
    # no basis vector holding another's top bit), so each once.
    low = np.array([int(v) for v in L if not v & 1], dtype=np.uint32)
    top = np.zeros(65536, dtype=np.int64)
    for b in range(16):
        top[(ALL >> b) == 1] = b
    kJ = int(LKER[J])
    spaces = []
    for a in low:
        a = int(a)
        b = low[low < (1 << int(top[a]))]
        b = b[inL[b ^ a] & (((a >> top[b]) & 1) == 0)]
        if len(b) < 2:
            continue
        ka = (1 << kJ) | (1 << int(LKER[a])) | (1 << int(LKER[a ^ J]))
        kb = np.bitwise_or.reduce([1 << LKER[b ^ s].astype(np.int64) for s in (0, J, a, a ^ J)])   # the coset's kernels
        good = np.array([bin(v).count('1') for v in kb | ka]) == 7
        b, kb = b[good], kb[good]
        for bb, kbb in zip(b.tolist(), kb.tolist()):
            m = (b < (1 << int(top[bb]))) & ((kb & kbb) == 0)
            cc, kc = b[m], kb[m]
            m = (((bb >> top[cc]) & 1) == 0) & inL[cc ^ bb] & inL[cc ^ bb ^ a]
            cc, kc = cc[m], kc[m]
            if len(cc) == 0:
                continue
            x = cc ^ bb
            kx = np.bitwise_or.reduce([1 << LKER[x ^ s].astype(np.int64) for s in (0, J, a, a ^ J)])
            # J, a, a+J: 3 kernels; the cosets of b, c, b + c: 4 each; all fifteen distinct
            for c3 in cc[(ka | kbb | kc | kx) == 0xFFFE]:
                spaces.append((a, bb, int(c3)))
    return L, spaces


def rref_key(gens):
    """the space as its reduced basis (a tuple), gens any spanning list"""
    basis = {}
    for v in gens:
        for t in sorted(basis, reverse=True):
            if v >> t & 1:
                v ^= basis[t]
        if v:
            t = v.bit_length() - 1
            for s in basis:
                if basis[s] >> t & 1:
                    basis[s] ^= v
            basis[t] = v
    return tuple(basis[t] for t in sorted(basis, reverse=True))


def classify_zero(spaces):
    keys = {}
    for (a, b, c) in spaces:
        k = rref_key([J, a, b, c])
        assert len(k) == 4
        keys.setdefault(k, len(keys))
    log(f'zero: {len(keys)} distinct 4-spaces through J')
    # generators of Stab(J): all 10,752 is few enough to use a generating set found greedily; take a handful at random
    stab = []
    GL3 = [m for m in range(512) if _det3(m)]
    for m in GL3:
        for col in range(8):
            gi = sum((((m >> (3 * i)) & 7) | ((col >> i & 1) << 3)) << (4 * i) for i in range(3)) | (8 << 12)
            for low3 in range(8):
                h = sum(((m >> (3 * i)) & 7) << (4 * i) for i in range(3)) | ((low3 | 8) << 12)
                stab.append((inverse(gi), h))
    assert len(stab) == 10752
    for g, h in stab[::97]:
        assert matmul(matmul(g, J), h) == J
    rng = np.random.default_rng(0)
    gens = [stab[i] for i in rng.choice(len(stab), 6, replace=False)]
    tabs = [apply_table(image_bits(g, h)) for g, h in gens]
    parent = list(range(len(keys)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    klist = list(keys)
    for i, k in enumerate(klist):
        for t in tabs:
            k2 = rref_key([int(t[v]) for v in k])
            j = keys.get(k2)
            assert j is not None, 'a stabiliser image left the list'
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    roots = {}
    for i in range(len(klist)):
        roots.setdefault(find(i), []).append(i)
    log(f'zero: {len(roots)} orbits under the six Stab(J) elements (an upper bound on the Stab(J) orbits)')
    # merge by re-rooting: for each orbit representative, each element moved to J
    mv = mover()
    for r in list(roots):
        k = klist[roots[r][0]]
        for v in span(k)[1:]:
            g, h = mv(v)
            t = apply_table(image_bits(g, h))
            k2 = rref_key([int(t[u]) for u in k])
            assert J in span(k2)
            j = keys[k2]
            a, b = find(r), find(j)
            if a != b:
                parent[a] = b
    cls = {}
    for i in range(len(klist)):
        cls.setdefault(find(i), []).append(i)
    out = []
    for r, idx in cls.items():
        k = klist[min(idx, key=lambda i: klist[i])]
        # number of spaces in GL x GL orbit = |idx| * 37800 / 15; stabiliser order = 20160^2 / that
        size = len(idx) * 37800 / 15
        out.append((k, len(idx), 20160 ** 2 / size))
    return sorted(out), klist


def _det3(m):
    r = [(m >> (3 * i)) & 7 for i in range(3)]
    return all(v for v in (r[0], r[1], r[2], r[0] ^ r[1], r[0] ^ r[2], r[1] ^ r[2], r[0] ^ r[1] ^ r[2]))


def mover():
    """a function: for a rank-3 matrix v, (g, h) with g v h = J"""
    ginv = {}

    def f(v):
        # row reduce: find g with g v = rows with pivots, by brute elimination on [v | I]
        rows = [((v >> (4 * i)) & 15) | (1 << (4 + i)) for i in range(4)]
        piv = []
        r = 0
        for c in range(4):
            p = next((i for i in range(r, 4) if rows[i] >> c & 1), None)
            if p is None:
                continue
            rows[r], rows[p] = rows[p], rows[r]
            for i in range(4):
                if i != r and rows[i] >> c & 1:
                    rows[i] ^= rows[r]
            piv.append(c); r += 1
        assert r == 3
        g = sum((rows[i] >> 4) << (4 * i) for i in range(4))
        e = [rows[i] & 15 for i in range(3)]                    # reduced rows with pivots piv
        # h: rows of h^-1 = e[0], e[1], e[2], and one more: then e = J h^-1, so g v h = J
        free = next(c for c in range(4) if c not in piv)
        hin = e + [1 << free]
        hi = sum(hin[i] << (4 * i) for i in range(4))
        h = inverse(hi)
        assert matmul(matmul(g, v), h) == J
        return g, h
    return f


# ---- alt3
def alt_index(A):
    """A: 4 rows -> 6-bit index over pairs 01 02 03 12 13 23"""
    return sum(((A[i] >> j) & 1) << n for n, (i, j) in enumerate(itertools.combinations(range(4), 2)))


def cross(w, a):
    """the functional a' -> det(w, a, a') on F_2^3, as 3 bits"""
    w0, w1, w2 = w & 1, w >> 1 & 1, w >> 2 & 1
    a0, a1, a2 = a & 1, a >> 1 & 1, a >> 2 & 1
    return ((w1 & a2) ^ (w2 & a1)) | (((w2 & a0) ^ (w0 & a2)) << 1) | (((w0 & a1) ^ (w1 & a0)) << 2)


# x = a | t << 3, b = w | s << 3; a bilinear form on U_1 x W_1 as 16 bits, bit 4i+j = coefficient of x_i b_j
def tensor(x, b):
    return sum(1 << (4 * i + j) for i in range(4) for j in range(4) if x >> i & 1 and b >> j & 1)


def subspaces(basis, k):
    """all k-dimensional subspaces of the span of independent vectors, as lists of k vectors"""
    n = len(basis)
    for piv in itertools.combinations(range(n), k):
        free = [(r, c) for r in range(k) for c in range(piv[r] + 1, n) if c not in piv]
        for bits in range(1 << len(free)):
            rows = [1 << p for p in piv]
            for q, (r, c) in enumerate(free):
                if bits >> q & 1:
                    rows[r] |= 1 << c
            out = []
            for r in rows:
                v = 0
                for j in range(n):
                    if r >> j & 1:
                        v ^= basis[j]
                out.append(v)
            yield out


def nullspace(vecs):
    """basis of {m in F_2^16 : parity(m & v) = 0 for all v}"""
    piv = {}
    for v in vecs:
        for t in sorted(piv, reverse=True):
            if v >> t & 1:
                v ^= piv[t]
        if v:
            t = v.bit_length() - 1
            for s in piv:
                if piv[s] >> t & 1:
                    piv[s] ^= v
            piv[t] = v
    out = []
    for f in range(16):
        if f in piv:
            continue
        m = 1 << f
        for t, v in piv.items():
            if v >> f & 1:
                m |= 1 << t
        out.append(m)
    return out


def alt3_sides():
    pairs = [(x, b) for x in range(1, 16) for b in range(1, 16) if cross(b & 7, x & 7) == 0]
    partners = {x: [b for (x2, b) in pairs if x2 == x] for x in range(1, 16)}
    tens = {(x, b): tensor(x, b) for (x, b) in pairs}
    sols = {}
    nmatch = 0
    stats = {}

    def rec(x, used, match):
        nonlocal nmatch
        if x == 16:
            nmatch += 1
            E = nullspace([tens[p] for p in match])
            found = 0
            if len(E) >= 4:
                others = [tens[p] for p in pairs if p not in set(match)]
                for M in subspaces(E, 4):
                    if all(any(bin(m & t).count('1') & 1 for m in M) for t in others):
                        sols[rref_key(M)] = tuple(match)
                        found += 1
            kind = 'standard' if (8, 8) in match else 'other'
            s = stats.setdefault((kind, len(E), found), 0)
            stats[(kind, len(E), found)] = s + 1
            return
        for b in partners[x]:
            if not used >> b & 1:
                rec(x + 1, used | 1 << b, match + [(x, b)])

    rec(1, 0, [])
    log(f'alt3: {nmatch} matchings; (kind, dim E, 4-spaces): {stats}')
    log(f'alt3: {len(sols)} first sides in all')
    # classes under (a,t) -> (ga, t + l.a), (w,s) -> (gw, s + m.w)
    gens = []
    gl3 = [m for m in range(512) if _det3(m)]
    import random
    rnd = random.Random(1)

    def act3(m, v):
        return sum((bin(((m >> (3 * i)) & 7) & v).count('1') & 1) << i for i in range(3))

    def mapping(g, l):
        return [(act3(g, v & 7)) | (((v >> 3) ^ (bin(l & v & 7).count('1') & 1)) << 3) for v in range(16)]

    # an action on bilinear forms: m(x, b) -> m(gx, hb); closed on the solution set since the pairs are preserved
    for g in rnd.sample(gl3, 4):
        for l, m_ in ((1, 0), (2, 0), (4, 0), (0, 1), (0, 2), (0, 4)):
            gens.append((mapping(g, l), mapping(g, m_)))
    keys = {k: i for i, k in enumerate(sols)}
    klist = list(keys)
    parent = list(range(len(klist)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for gx, gb in gens:
        # check the action preserves the pairs
        assert all((gx[x], gb[b]) in tens for (x, b) in pairs)
        # substitution matrix on coefficients: new(x, b) = old(gx, hb)
        for i, k in enumerate(klist):
            new = []
            for m in k:
                v = 0
                for i1 in range(4):
                    for j1 in range(4):
                        t = tensor(gx[1 << i1], gb[1 << j1])
                        v |= (bin(m & t).count('1') & 1) << (4 * i1 + j1)
                new.append(v)
            j = keys[rref_key(new)]
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    cls = {}
    for i in range(len(klist)):
        cls.setdefault(find(i), []).append(i)
    out = []
    for idx in cls.values():
        k = min(klist[i] for i in idx)
        out.append((k, len(idx), 10752 / len(idx), sols[k]))
    return sorted(out, key=lambda e: e[0])


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = []
    # zero kind
    L, spaces = zero_sides()
    log(f'zero: {len(spaces)} (a, b, c) found')
    cls, klist = classify_zero(spaces)
    log(f'zero: {len(cls)} classes')
    n = 0
    for k, size, stab in cls:
        els = span(k)[1:]
        # u: b -> left kernel; W_1 coordinates along the basis k
        u = {b: int(LKER[v]) for b, v in zip(range(1, 16), _ordered_span(k))}
        ulin = all(u[a] ^ u[b] == u[a ^ b] for a in u for b in u if a != b)
        common = any(all(all(PAR4[((v >> (4 * i)) & 15) & y] == 0 for i in range(4)) for v in els) for y in range(1, 16))
        rk = sorted(int(RKER[v]) for v in els)
        log(f'  size {size:6d} stab {stab:g}  u linear: {ulin}  common right kernel: {common}  right kernels {rk}')
        if not common:
            lines.append(f'zero {n} {stab:g} {int(ulin)} 0 0 0 0 ' + ' '.join(str(v) for v in k))
            n += 1
    # alt3 kind
    n = 0
    for k, size, stab, match in alt3_sides():
        u = {b: x for x, b in match}
        ulin = all(u[a] ^ u[b] == u[a ^ b] for a in u for b in u if a != b)
        # C(b): rows x (U_1), columns k (U_2): C(b)(e_i, e_k) = M_k(e_i, b); b runs over the basis of W_1 = bits of b
        Cs = []
        for j in range(4):
            Cs.append(sum(((k[c] >> (4 * i + j)) & 1) << (4 * i + c) for i in range(4) for c in range(4)))
        A1 = []
        for j in range(4):
            w = (1 << j) & 7
            rows = []
            for i in range(4):
                a = (1 << i) & 7
                rows.append(cross(w, a))        # functional on a', bits 0..2 (t' never occurs)
            A1.append(alt_index(rows))
        log(f'  alt3 size {size} stab {stab:g}  u linear: {ulin}  match {match}')
        lines.append(f'alt3 {n} {stab:g} {int(ulin)} ' + ' '.join(str(v) for v in A1) + ' ' + ' '.join(str(v) for v in Cs))
        n += 1
    with open(os.path.join(OUT, 'sides.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    log(f'wrote sides.txt: {len(lines)} first sides')


def _ordered_span(k):
    """elements of the span of k = (k0..k3) in the order of b = 1..15, bit j of b standing for k[j]"""
    return [(k[0] if b & 1 else 0) ^ (k[1] if b & 2 else 0) ^ (k[2] if b & 4 else 0) ^ (k[3] if b & 8 else 0)
            for b in range(1, 16)]


if __name__ == '__main__':
    main()
