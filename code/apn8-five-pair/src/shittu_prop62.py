"""Shittu's Prop. 6.2 from scratch: the admissible three-spaces of mixed columns over the star space V_B.

Setting (paper Section 6.2): U_1 = F_2^5, W_1 = F_2^5 with A_1(e_k) = eps_0 ^ eps_(k+1) for k < 4 and
A_1(e_4) = eps_1 ^ eps_4 + eps_2 ^ eps_3 (the space V_B). A column is a linear map L : W_1 -> U_1^*, here a 25-bit
code (bits 5i..5i+4 = row i, so coordinate i of L(b) is the parity of row i & b: the release's own encoding).
  E    the columns with L(b)(u(b)) = 0 for the 16 forms of rank four (b_4 = 1), u(b) their radical vector;
  E_0  the shears b -> A_1(b)(., v), v in U_1 (inside E: u(b) is in the radical).
Three columns (one per basis vector of the complement T) give the first side's mixed block; they matter modulo E_0
(a shear of T) and as a three-space (a change of basis of T), and the paper shows the map T -> E/E_0 is injective.
Admissible: b -> the nonzero vector of ker A_1(b) on which all three columns vanish is well defined (exactly one such
vector for every b != 0) and a bijection W_1 \\ 0 -> U_1 \\ 0.
The paper: dim E/E_0 = 9, so 788,035 three-spaces, of which 830 are admissible (its list: verify_c/case_b_830.h).
This recounts them with nothing taken from the paper's programs and compares the list with the release's as sets of
three-spaces of E/E_0.
usage: python apn/shittu_prop62.py
Rowen (Claude Opus 5.5), 2026-12-08."""
import itertools, re, sys, time

REL = 'runs/papers/shittu/record/v1.2.0-extracted/apn8-ccz-quadratic-nonexistence-v1.2.0/verify_c/case_b_830.h'


def par(x):
    return bin(x).count('1') & 1


def A1(b):
    """Rows of A_1(b) as 5-bit masks."""
    m = [0] * 5
    for k in range(4):
        if (b >> k) & 1:
            m[0] ^= 1 << (k + 1); m[k + 1] ^= 1
    if (b >> 4) & 1:
        m[1] ^= 1 << 4; m[4] ^= 1 << 1; m[2] ^= 1 << 3; m[3] ^= 1 << 2
    return m


def radical(b):
    m = A1(b)
    return [x for x in range(1, 32) if all(par(r & x) == 0 for r in m)]


def apply(code, b):
    return sum(par(((code >> (5 * i)) & 31) & b) << i for i in range(5))


def reduce(basis, x):
    """x reduced by an echelon basis {leading bit: vector}."""
    while x:
        h = x.bit_length() - 1
        if h not in basis:
            return x
        x ^= basis[h]
    return 0


def nullspace(eqs, n):
    """Basis of {x in F_2^n : parity(e & x) = 0 for e in eqs}, by elimination on the equations."""
    piv = {}                      # leading bit -> equation
    for e in eqs:
        e = reduce(piv, e)
        if e:
            piv[e.bit_length() - 1] = e
    # full reduction
    for h in sorted(piv):
        for g in piv:
            if g != h and (piv[g] >> h) & 1:
                piv[g] ^= piv[h]
    free = [i for i in range(n) if i not in piv]
    out = []
    for f in free:
        x = 1 << f
        for h, e in piv.items():
            if (e >> f) & 1:
                x |= 1 << h
        out.append(x)
    for x in out:
        assert all(par(e & x) == 0 for e in eqs)
    return out


def main():
    t0 = time.time()
    rads = {b: radical(b) for b in range(1, 32)}
    rank4 = [b for b in range(1, 32) if len(rads[b]) == 1]
    rank2 = [b for b in range(1, 32) if len(rads[b]) == 7]
    assert len(rank4) == 16 and len(rank2) == 15 and all((b >> 4) & 1 for b in rank4)
    assert sorted(rads[b][0] for b in rank4) == [x for x in range(32) if x & 1]        # the 16 vectors with x_0 = 1
    # E: 16 equations on the 25 bits of a column code
    eqs = []
    for b in rank4:
        u = rads[b][0]
        e = 0
        for i in range(5):
            if (u >> i) & 1:
                e |= b << (5 * i)
        eqs.append(e)
    E = nullspace(eqs, 25)
    # E_0: the shears; code of b -> A_1(b) v: row i, bit k = (A_1(e_k) v)_i
    def shear(v):
        code = 0
        for k in range(5):
            m = A1(1 << k)
            for i in range(5):
                if par(m[i] & v):
                    code |= 1 << (5 * i + k)
        return code
    E0 = [shear(1 << j) for j in range(5)]
    for s in E0:
        assert all(par(e & s) == 0 for e in eqs)
    ech0 = {}
    for s in E0:
        s = reduce(ech0, s)
        assert s
        ech0[s.bit_length() - 1] = s
    # a basis of E / E_0: vectors of E independent modulo E_0
    ech, Q = dict(ech0), []
    for x in E:
        r = reduce(ech, x)
        if r:
            ech[r.bit_length() - 1] = r
            Q.append(x)
    print(f'dim E = {len(E)}, dim E_0 = {len(ech0)}, dim E / E_0 = {len(Q)}')
    n = len(Q)

    def coords(x):
        """Coordinates in F_2^n of a column of E modulo E_0, in the basis Q (None if not in E)."""
        if not all(par(e & x) == 0 for e in eqs):
            return None
        # eliminate with the echelon of E_0 then of the Q's, tracking the combination
        e2 = dict(ech0)
        comb = {h: 0 for h in e2}
        for i, q in enumerate(Q):
            r, c = q, 1 << i
            while r:
                h = r.bit_length() - 1
                if h not in e2:
                    break
                r ^= e2[h]; c ^= comb[h]
            assert r
            e2[r.bit_length() - 1] = r; comb[r.bit_length() - 1] = c
        r, c = x, 0
        while r:
            h = r.bit_length() - 1
            assert h in e2
            r ^= e2[h]; c ^= comb[h]
        return c

    # P[c][b]: for the column with coordinates c (0..2^n - 1) and a rank-two b, the 7-bit mask over ker A_1(b) \ 0
    # of the vectors x with L(b)(x) = 1 (a shear adds nothing there)
    col = [0] * (1 << n)
    for c in range(1, 1 << n):
        k = c.bit_length() - 1
        col[c] = col[c ^ (1 << k)] ^ Q[k]
    P = [[0] * 32 for _ in range(1 << n)]
    for c in range(1 << n):
        for b in rank2:
            lb = apply(col[c], b)
            P[c][b] = sum(par(lb & x) << t for t, x in enumerate(rads[b]))
    ONE = {1 << t: t for t in range(7)}
    # three-spaces of F_2^n by reduced echelon bases
    good, total = [], 0
    for piv in itertools.combinations(range(n), 3):
        # rows r0, r1, r2 with leading (highest) bits piv[2] > piv[1] > piv[0]... use lowest-bit pivots instead:
        # row j has bit piv[j] set, zero at the other pivots, zero below its pivot; free bits above its pivot
        frees = [[i for i in range(p + 1, n) if i not in piv] for p in piv]
        for f0 in range(1 << len(frees[0])):
            r0 = (1 << piv[0]) | sum(1 << frees[0][t] for t in range(len(frees[0])) if (f0 >> t) & 1)
            for f1 in range(1 << len(frees[1])):
                r1 = (1 << piv[1]) | sum(1 << frees[1][t] for t in range(len(frees[1])) if (f1 >> t) & 1)
                for f2 in range(1 << len(frees[2])):
                    r2 = (1 << piv[2]) | sum(1 << frees[2][t] for t in range(len(frees[2])) if (f2 >> t) & 1)
                    total += 1
                    seen = 0
                    ok = True
                    p0, p1, p2 = P[r0], P[r1], P[r2]
                    for b in rank2:
                        z = 127 & ~(p0[b] | p1[b] | p2[b])        # vectors of ker A_1(b) killed by all three columns
                        if z not in ONE:
                            ok = False
                            break
                        x = rads[b][ONE[z]]
                        if (seen >> x) & 1:
                            ok = False
                            break
                        seen |= 1 << x
                    if ok:
                        good.append((r0, r1, r2))
    print(f'{total} three-spaces of E / E_0, {len(good)} admissible  ({time.time() - t0:.0f} s)')
    # the release's list, as three-spaces of E / E_0
    t = open(REL, encoding='utf-8').read()
    c = re.search(r'C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
    cm = [[int(x) for x in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*)\}', c)]

    def canon(vs):
        """The reduced echelon basis (lowest-bit pivots) of the span of three coordinate vectors."""
        rows = []
        for v in vs:
            for r in rows:
                if (v >> ((r & -r).bit_length() - 1)) & 1:
                    v ^= r
            if v:
                low = (v & -v).bit_length() - 1
                rows = [r ^ v if (r >> low) & 1 else r for r in rows] + [v]
        return tuple(sorted(rows, key=lambda r: (r & -r)))

    mine = {canon(g) for g in good}
    assert len(mine) == len(good)
    theirs, outside = set(), 0
    for tri in cm:
        cs = [coords(x) for x in tri]
        if any(x is None for x in cs):
            outside += 1
            continue
        cc = canon(cs)
        if len(cc) == 3:
            theirs.add(cc)
    print(f'the release: {len(cm)} triples, {outside} with a column outside E, {len(theirs)} distinct three-spaces of E / E_0; '
          + ('the same set as mine' if theirs == mine else f'DIFFERENT: {len(mine - theirs)} only mine, {len(theirs - mine)} only theirs'))


if __name__ == '__main__':
    main()
