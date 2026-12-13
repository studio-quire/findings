"""Shared helpers for the second exhaustion of Shittu's profile (4,4,0) (apn/shittu440-second.md).

Written from scratch by Claude Opus 5.5 (a helper agent for Rowen), 2026-12-11; shares no code with apn/shittu440*.

Conventions, used by every p440sat_* file:
- n = 2m.  A vector of V = F_2^n is an int, bit i = coordinate i.  U_1 = <e_0..e_{m-1}>, U_2 = <e_m..e_{n-1}>.
- A component index b in V^* is also an n-bit int; W_1 = <e_0..e_{m-1}>, W_2 = <e_m..e_{n-1}> (dual basis).
- An alternating form is a tuple of n row masks (row k, bit l = entry (k, l)); symmetric, zero diagonal.
- A configuration is c = [c_0, ..., c_{n-1}], c_j = B_{e_j}; B_b = XOR of c_j over j in b.
- The first side is rows 0..m-1 of c_0..c_{m-1} (the blocks A_1 and C over W_1), kept as fs[j][k] = row k of c_j.
"""
import itertools
import random


def par(v):
    return v.bit_count() & 1


def pairs(n):
    return [(k, l) for k in range(n) for l in range(k + 1, n)]


# ---------------------------------------------------------------- GF(2) linear algebra on int bitmasks

def rref(vs):
    """reduced row echelon basis of span(vs), sorted by decreasing leading bit; canonical for the span"""
    piv = {}
    for v in vs:
        for h in sorted(piv, reverse=True):
            if v >> h & 1:
                v ^= piv[h]
        if v:
            h = v.bit_length() - 1
            for g in piv:
                if piv[g] >> h & 1:
                    piv[g] ^= v
            piv[h] = v
    return tuple(piv[h] for h in sorted(piv, reverse=True))


def rank(vs):
    return len(rref(vs))


def span(basis):
    s = [0]
    for b in basis:
        s += [x ^ b for x in s]
    return s


def kernel_rows(rows, nbits):
    """{x : XOR of rows[i] over i in x = 0}: basis of the left kernel of the matrix with these rows"""
    k = len(rows)
    aug = [(rows[i], 1 << i) for i in range(k)]
    out = []
    piv = []
    for r, t in aug:
        for pr, pt, h in piv:
            if r >> h & 1:
                r ^= pr
                t ^= pt
        if r:
            piv.append((r, t, r.bit_length() - 1))
        else:
            out.append(t)
    return out


def radical(form):
    """the radical of an alternating form, as the list of all its vectors"""
    n = len(form)
    # x in rad iff for every k: parity(form[k] & x) = 0 ; that's the kernel of the matrix with columns form[k]
    # i.e. left kernel of the transposed matrix; form is symmetric so rows = columns.
    return span(kernel_rows(list(form), n))


def subspaces(n, d):
    """all d-dimensional subspaces of F_2^n, each as its RREF basis (pivots = leading bits)"""
    for piv in itertools.combinations(range(n), d):
        pset = set(piv)
        free = [[c for c in range(p) if c not in pset] for p in piv]
        for choice in itertools.product(*[range(1 << len(fr)) for fr in free]):
            basis = []
            for p, fr, ch in zip(piv, free, choice):
                v = 1 << p
                for i, c in enumerate(fr):
                    if ch >> i & 1:
                        v |= 1 << c
                basis.append(v)
            yield basis


def gl_random(n, rng):
    while True:
        rows = [rng.getrandbits(n) for _ in range(n)]
        if rank(rows) == n:
            return rows


def mat_vec(rows, x):
    """y = M x for M given by rows (bit j of rows[i] = M[i][j])"""
    y = 0
    for i, r in enumerate(rows):
        if par(r & x):
            y |= 1 << i
    return y


def mat_inv(rows):
    n = len(rows)
    a = [(rows[i], 1 << i) for i in range(n)]
    for col in range(n):
        p = next(i for i in range(col, n) if a[i][0] >> col & 1)
        a[col], a[p] = a[p], a[col]
        for i in range(n):
            if i != col and a[i][0] >> col & 1:
                a[i] = (a[i][0] ^ a[col][0], a[i][1] ^ a[col][1])
    return [a[i][1] for i in range(n)]


def transpose(rows, ncols):
    return [sum(((rows[i] >> j) & 1) << i for i in range(len(rows))) for j in range(ncols)]


# ---------------------------------------------------------------- forms and configurations

def form_zero(n):
    return tuple([0] * n)


def form_add(a, b):
    return tuple(x ^ y for x, y in zip(a, b))


def form_eval(f, x, y):
    v = 0
    for k in range(len(f)):
        if x >> k & 1:
            v ^= f[k]
    return par(v & y)


def form_from_entries(n, ent):
    """ent: dict (k,l) -> bit for k < l"""
    rows = [0] * n
    for (k, l), b in ent.items():
        if b:
            rows[k] |= 1 << l
            rows[l] |= 1 << k
    return tuple(rows)


def is_alternating(f):
    n = len(f)
    return all(not (f[k] >> k & 1) for k in range(n)) and all(
        (f[k] >> l & 1) == (f[l] >> k & 1) for k in range(n) for l in range(n))


def congruent(f, T):
    """the form f in new coordinates x = T x': entry (i, j) = f(t_i, t_j), t_i the columns of T (given as list)"""
    n = len(f)
    return tuple(sum(form_eval(f, T[i], T[j]) << j for j in range(n)) for i in range(n))


def comp(c, b):
    f = form_zero(len(c[0]))
    for j in range(len(c)):
        if b >> j & 1:
            f = form_add(f, c[j])
    return f


def radicals(c):
    """R_b for every b != 0, as lists of nonzero vectors"""
    n = len(c[0])
    return {b: [x for x in radical(comp(c, b)) if x] for b in range(1, 1 << n)}


def check_config(c, m, need_inc2=True, need_inc1=True):
    """From scratch: APN (each x != 0 in exactly one R_b) and Lemma 3.2's incidences for (U_1, W_1) and (U_2, W_2)
    in the standard coordinates.  Returns (ok, reason)."""
    n = 2 * m
    for f in c:
        if not is_alternating(f):
            return False, 'a form is not alternating'
    R = radicals(c)
    owner = {}
    for b, r in R.items():
        for x in r:
            if x in owner:
                return False, f'not APN: {x} in R_{owner[x]} and R_{b}'
            owner[x] = b
    if len(owner) != (1 << n) - 1:
        return False, 'not APN: a vector in no radical'
    lo = (1 << m) - 1
    hi = lo << m
    sides = []
    if need_inc1:
        sides.append((lo, lo))
    if need_inc2:
        sides.append((hi, hi))
    for umask, wmask in sides:
        for b in range(1, 1 << n):
            meet = [x for x in R[b] if x & ~umask == 0]
            inW = (b & ~wmask) == 0
            if len(meet) != (1 if inW else 0):
                return False, f'incidence fails at b={b} for side {umask:x}'
    return True, 'ok'


def first_side(c, m):
    return [[c[j][k] for k in range(m)] for j in range(m)]


# ---------------------------------------------------------------- quadratic functions and adapted coordinates

def quad_coeffs_of_lut(F, n):
    """c[(k,l)] = F(e_k+e_l)+F(e_k)+F(e_l)+F(0); asserts F is quadratic"""
    c = {}
    for k, l in pairs(n):
        c[(k, l)] = F[(1 << k) ^ (1 << l)] ^ F[1 << k] ^ F[1 << l] ^ F[0]
    for x in range(1 << n):
        v = F[0]
        for i in range(n):
            if x >> i & 1:
                v ^= F[1 << i] ^ F[0]
        for (k, l), ckl in c.items():
            if x >> k & 1 and x >> l & 1:
                v ^= ckl
        assert v == F[x], 'not quadratic'
    return c


def component_form(coeffs, n, b):
    return form_from_entries(n, {kl: par(b & v) for kl, v in coeffs.items()})


def adapted_config(coeffs, n, ubasis, wbasis):
    """Components c'_j = B_{w_j} in input coordinates with basis ubasis (U_1's basis then U_2's).
    wbasis: the output covectors (W_1's basis then W_2's)."""
    return [congruent(component_form(coeffs, n, w), ubasis) for w in wbasis]


def config_to_coeffs(c, n):
    """the quadratic part of a function whose components c_j are given: coefficient of x_k x_l is the vector
    (c_j[k][l])_j"""
    return {(k, l): sum(((c[j][k] >> l) & 1) << j for j in range(n)) for k, l in pairs(n)}


# ---------------------------------------------------------------- the group action on configurations

def act(c, m, g1, g2, k1, k2):
    """Apply (g1, g2) in GL(U_1) x GL(U_2) as an input change x = diag(g1, g2) x' and (k1, k2) in GL(W_1) x GL(W_2)
    as a new basis of W_i: new c'_j = B_{k(e_j)} in the new input coordinates.
    g1, g2, k1, k2: lists of m column vectors (ints < 2^m)."""
    n = 2 * m
    T = [g1[i] for i in range(m)] + [g2[i] << m for i in range(m)]
    newb = [k1[j] for j in range(m)] + [k2[j] << m for j in range(m)]
    return [congruent(comp(c, b), T) for b in newb]


def random_gl_cols(m, rng):
    while True:
        cols = [rng.getrandbits(m) for _ in range(m)]
        if rank(cols) == m:
            return cols
