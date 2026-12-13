"""Shittu's Prop. 6.1 from scratch: the five-spaces of Alt_5(F_2) that could be a first side's pure block.

A first side with d_1 = 5 gives a 5-dimensional space H = A_1(W_1) of alternating forms on U_1 = F_2^5 and a bijection
from its nonzero forms to the nonzero vectors with u(A) in the radical of A: a system of distinct representatives
of the 31 radicals (odd dimension: every form is singular; rank 4 has a radical line, rank 2 a radical 3-space).
The paper: of the 109,221,651 five-spaces, 129,024 have constant rank four, and their radical lines are distinct;
for each of those the columns L : H -> U_1^* with L(A)(u(A)) = 0 for all A form a space of dimension five (so every
mixed column is a shear, and Section 6.1 excludes the case by hand); of the spaces with a rank-two form exactly 868
have distinct representatives, all congruent to the star space V_B.
This enumerates all five-spaces (reduced echelon bases, numpy over the free entries), with nothing from the paper's
programs:
  1. constant rank four: the count, whether the 31 radical lines are distinct, and the nullity of the column system
     for every one;
  2. with a rank-two form: those whose radicals have distinct representatives (a covering test, then an exact
     matching), compared with the orbit of V_B under GL_5(F_2) acting by congruence.
Forms are 10-bit codes over the pairs (0,1), (0,2), ..., (3,4).
usage: runs/venv/Scripts/python.exe apn/shittu_prop61.py
Rowen (Claude Opus 5.5), 2026-12-08."""
import itertools, sys, time
import numpy as np

PAIRS = [(i, j) for i in range(5) for j in range(i + 1, 5)]
IDX = {p: k for k, p in enumerate(PAIRS)}


def rows_of(code):
    m = [0] * 5
    for k, (i, j) in enumerate(PAIRS):
        if (code >> k) & 1:
            m[i] ^= 1 << j; m[j] ^= 1 << i
    return m


def code_of(m):
    return sum(1 << k for k, (i, j) in enumerate(PAIRS) if (m[i] >> j) & 1)


def par(x):
    return bin(x).count('1') & 1


def radmask(code):
    m = rows_of(code)
    return sum(1 << x for x in range(1, 32) if all(par(r & x) == 0 for r in m))


RAD = [radmask(c) for c in range(1024)]
ALLPTS = sum(1 << x for x in range(1, 32))


def span(basis):
    e = [0]
    for b in basis:
        e += [x ^ b for x in e]
    return e[1:]


def has_sdr(masks):
    """An exact matching of the forms to distinct radical vectors (augmenting paths)."""
    owner = {}

    def place(i, seen):
        m = masks[i]
        while m:
            x = (m & -m).bit_length() - 1
            m &= m - 1
            if x in seen:
                continue
            seen.add(x)
            if x not in owner or place(owner[x], seen):
                owner[x] = i
                return True
        return False

    return all(place(i, set()) for i in range(len(masks)))


def canon(vs):
    rows = []
    for v in vs:
        for r in rows:
            if (v >> ((r & -r).bit_length() - 1)) & 1:
                v ^= r
        if v:
            low = (v & -v).bit_length() - 1
            rows = [r ^ v if (r >> low) & 1 else r for r in rows] + [v]
    return tuple(sorted(rows, key=lambda r: (r & -r)))


def congruence(code, i, j):
    """g^t A g for g = 1 + E_ij: column i added to column j, then row i to row j."""
    m = rows_of(code)
    m = [r ^ (((r >> i) & 1) << j) for r in m]
    m[j] ^= m[i]
    return code_of(m)


def main():
    t0 = time.time()
    rad = np.array(RAD, dtype=np.uint32)
    const4 = []          # reduced bases of the constant-rank-four spaces
    cand = []            # with a rank-two form, radicals cover every point, rank-four radicals distinct
    total = 0
    for piv in itertools.combinations(range(10), 5):
        frees = [[i for i in range(p + 1, 10) if i not in piv] for p in piv]
        nf = [len(f) for f in frees]
        tabs = []
        for p, fr in zip(piv, frees):
            tabs.append(np.array([(1 << p) | sum(1 << fr[t] for t in range(len(fr)) if (v >> t) & 1) for v in range(1 << len(fr))],
                                 dtype=np.int32))
        nfill = 1 << sum(nf)
        total += nfill
        for lo in range(0, nfill, 1 << 20):
            t = np.arange(lo, min(nfill, lo + (1 << 20)), dtype=np.int64)
            rows, sh = [], 0
            for j in range(5):
                rows.append(tabs[j][(t >> sh) & ((1 << nf[j]) - 1)])
                sh += nf[j]
            el = [None] * 32
            el[0] = np.zeros(len(t), dtype=np.int32)
            for c in range(1, 32):
                k = c.bit_length() - 1
                el[c] = el[c ^ (1 << k)] ^ rows[k]
            cover = np.zeros(len(t), dtype=np.uint32)
            singles = np.zeros(len(t), dtype=np.uint32)     # union of the rank-four radical points
            n4 = np.zeros(len(t), dtype=np.int8)
            for c in range(1, 32):
                m = rad[el[c]]
                one = (m & (m - np.uint32(1))) == 0
                cover |= m
                singles |= np.where(one, m, np.uint32(0))
                n4 += one
            c4 = n4 == 31
            for i in np.nonzero(c4)[0]:
                const4.append((tuple(int(r[i]) for r in rows), int(cover[i]) == ALLPTS))
            ok = (~c4) & (cover == np.uint32(ALLPTS)) & (np.bitwise_count(singles) == n4)
            for i in np.nonzero(ok)[0]:
                cand.append(tuple(int(r[i]) for r in rows))
    print(f'{total} five-spaces of Alt_5(F_2) ({time.time() - t0:.0f} s)')
    print(f'constant rank four: {len(const4)}; with 31 distinct radical lines: {sum(c for _, c in const4)}')
    # nullity of the column system for each constant-rank-four space
    null = {}
    for basis, _ in const4:
        piv = {}
        for c in range(1, 32):
            code = 0
            for k in range(5):
                if (c >> k) & 1:
                    code ^= basis[k]
            u = RAD[code].bit_length() - 1
            e = 0
            for k in range(5):
                if (c >> k) & 1:
                    e |= u << (5 * k)              # unknowns l_(k,i): coordinate i of L(h_k)
            while e:
                h = e.bit_length() - 1
                if h not in piv:
                    piv[h] = e
                    break
                e ^= piv[h]
        null[25 - len(piv)] = null.get(25 - len(piv), 0) + 1
    print(f'nullity of the column equations over them: {dict(sorted(null.items()))}')
    sdr = [b for b in cand if has_sdr([RAD[x] for x in span(b)])]
    print(f'with a rank-two form: {len(cand)} pass the covering tests, {len(sdr)} have distinct representatives')
    # the orbit of V_B
    vb = canon([1 << IDX[(0, 1)], 1 << IDX[(0, 2)], 1 << IDX[(0, 3)], 1 << IDX[(0, 4)], (1 << IDX[(1, 4)]) | (1 << IDX[(2, 3)])])
    orbit, todo = {vb}, [vb]
    gens = [(i, j) for i in range(5) for j in range(5) if i != j]
    while todo:
        s = todo.pop()
        for i, j in gens:
            t = canon([congruence(x, i, j) for x in s])
            if t not in orbit:
                orbit.add(t); todo.append(t)
    mine = {canon(b) for b in sdr}
    print(f'the orbit of V_B under congruence: {len(orbit)} spaces; ' + ('the same set' if mine == orbit else
          f'DIFFERENT: {len(mine - orbit)} only in the enumeration, {len(orbit - mine)} only in the orbit'))
    print(f'rank profile of the spaces with distinct representatives: '
          f'{sorted({tuple(sorted(bin(RAD[x]).count("1") for x in span(b))) for b in sdr})[:3]}')
    print(f'done in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
