"""Shared pieces for the shittu_dim6_* programs: alternating forms on U = F_2^6, subspaces of forms, congruence.

An alternating form A is a 15-bit mask over the pairs i < j in lexicographic order ((0,1) is bit 0, (4,5) is bit 14),
which is the encoding of Shittu's appendix B. A vector of U is a 6-bit mask (bit i = coordinate i); A x is the mask
of the covector y -> A(x, y). A0 = e0^e1 + e2^e3 = 0x0201.

Claude Opus 5.5, 2026-12-08, for Rowen."""

N = 6
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]
IDX = {}
for _k, (_i, _j) in enumerate(PAIRS):
    IDX[_i, _j] = IDX[_j, _i] = _k
NFORMS = 1 << len(PAIRS)
A0 = (1 << IDX[0, 1]) | (1 << IDX[2, 3])


def form_rows(f):
    """Row masks of the 6 x 6 matrix of f: bit j of rows[i] is A(e_i, e_j)."""
    rows = [0] * N
    for k, (i, j) in enumerate(PAIRS):
        if f >> k & 1:
            rows[i] |= 1 << j
            rows[j] |= 1 << i
    return rows


def apply_rows(rows, x):
    y = 0
    i = 0
    while x:
        if x & 1:
            y ^= rows[i]
        x >>= 1
        i += 1
    return y


def radical(f):
    """The nonzero vectors x with A x = 0, by trying all 63."""
    rows = form_rows(f)
    ax = [0] * (1 << N)
    for x in range(1, 1 << N):
        low = x & -x
        ax[x] = ax[x ^ low] ^ rows[low.bit_length() - 1]
    return tuple(x for x in range(1, 1 << N) if ax[x] == 0)


def rank(f):
    return N - (len(radical(f)) + 1).bit_length() + 1


_tables = {}


def tables():
    """RANK[f] and RAD[f] (the nonzero radical vectors) for all 2^15 forms, computed once."""
    if not _tables:
        RAD = [radical(f) for f in range(NFORMS)]
        RANK = [N - (len(r) + 1).bit_length() + 1 for r in RAD]
        _tables['RAD'], _tables['RANK'] = RAD, RANK
    return _tables['RANK'], _tables['RAD']


def echelon(vectors):
    """The reduced echelon basis of the span, ascending: distinct leading bits, each member zero at the leading bits
    of the others. It is unique, so it serves as the name of the subspace."""
    basis = []
    for v in vectors:
        for b in basis:
            if v ^ b < v:
                v ^= b
        if v:
            for k, b in enumerate(basis):
                if b ^ v < b:
                    basis[k] = b ^ v
            basis.append(v)
            basis.sort(reverse=True)
    return tuple(sorted(basis))


def span(basis):
    out = [0]
    for b in basis:
        out += [v ^ b for v in out]
    return out


def read_spaces(path):
    with open(path) as fh:
        return [tuple(int(t, 16) for t in line.split()) for line in fh if line.strip()]


# ---- congruence. g in GL_6(F_2) is the tuple of its columns g(e_0), ..., g(e_5) as vector masks, and it sends the
# form A to (x, y) -> A(g x, g y). (A right action; orbits and stabilizers do not care.)

def form_images(g):
    """The images of the 15 basis forms under g, as masks: with them act(g) is a table lookup and XORs."""
    img = []
    for a, b in PAIRS:
        m = 0
        for k, (i, j) in enumerate(PAIRS):
            if ((g[i] >> a & 1) & (g[j] >> b & 1)) ^ ((g[i] >> b & 1) & (g[j] >> a & 1)):
                m |= 1 << k
        img.append(m)
    return img


def act_form(img, f):
    out = 0
    k = 0
    while f:
        if f & 1:
            out ^= img[k]
        f >>= 1
        k += 1
    return out


def act_space(img, basis):
    return echelon([act_form(img, f) for f in basis])


def mat_mul(g, h):
    """Columns of g o h (first h, then g)."""
    return tuple(apply_cols(g, h[j]) for j in range(N))


def apply_cols(g, x):
    y = 0
    j = 0
    while x:
        if x & 1:
            y ^= g[j]
        x >>= 1
        j += 1
    return y


def is_invertible(g):
    return len(echelon(list(g))) == N


def bil(rows, x, y):
    return bin(apply_rows(rows, x) & y).count('1') & 1


def to_A0(f):
    """A g with (x, y) -> f(g x, g y) equal to A0, for f of rank four: a hyperbolic pair, a second one orthogonal to
    it, and a basis of the radical, found by trying vectors in order. Checked before it is returned."""
    rows = form_rows(f)
    rad = radical(f)
    assert len(rad) == 3, 'rank four expected'
    pts = range(1, 1 << N)
    v0 = next(x for x in pts if apply_rows(rows, x))
    v1 = next(x for x in pts if bil(rows, v0, x))
    perp = [x for x in pts if not bil(rows, v0, x) and not bil(rows, v1, x)]
    v2 = next(x for x in perp if apply_rows(rows, x))
    v3 = next(x for x in perp if bil(rows, v2, x))
    g = (v0, v1, v2, v3, rad[0], rad[1])
    assert is_invertible(g) and act_form(form_images(g), f) == A0
    return g


# ---- the stabilizer G0 of A0 in GL_6(F_2), in three factors: S symplectic on <e0..e3> (for e0^e1 + e2^e3), a shear
# e_j -> e_j + n_j (j < 4, n_j in <e4, e5>), and T in GL(<e4, e5>). Every product s o h o t fixes A0, the 720 * 256 * 6
# products are distinct, and 1,105,920 = |GL_6(F_2)| / 18228 is the order of the stabilizer, so they are all of it.

def sp4():
    rows0 = form_rows(A0)
    out = []
    for code in range(1 << 16):
        cols = tuple((code >> (4 * j)) & 15 for j in range(4))
        if all(bil(rows0, cols[i], cols[j]) == bil(rows0, 1 << i, 1 << j) for i in range(4) for j in range(i + 1, 4)):
            out.append(cols + (16, 32))
    return out


def shears():
    out = []
    for code in range(1 << 8):
        out.append(tuple((1 << j) | (((code >> (2 * j)) & 3) << 4) for j in range(4)) + (16, 32))
    return out


def gl2_tail():
    out = []
    for a in (16, 32, 48):
        for b in (16, 32, 48):
            if a != b:
                out.append((1, 2, 4, 8, a, b))
    return out


def g0_generators():
    """Generators of G0: the 15 symplectic transvections of <e0..e3>, the 8 elementary shears, two elementary
    matrices on <e4, e5>. (Sp_4 is generated by its transvections; the shears and GL_2 by their elementary ones.)"""
    rows0 = form_rows(A0)
    gens = []
    for v in range(1, 16):
        gens.append(tuple((1 << j) ^ (v if bil(rows0, 1 << j, v) else 0) for j in range(4)) + (16, 32))
    for j in range(4):
        for t in (16, 32):
            g = [1, 2, 4, 8, 16, 32]
            g[j] ^= t
            gens.append(tuple(g))
    gens.append((1, 2, 4, 8, 48, 32))
    gens.append((1, 2, 4, 8, 16, 48))
    img0 = [form_images(g) for g in gens]
    assert all(is_invertible(g) and act_form(im, A0) == A0 for g, im in zip(gens, img0))
    return gens
