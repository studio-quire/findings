"""Checks on the first-side classification written by p440sat_sides.cpp (apn/shittu440-second.md).

Claude Opus 5.5, 2026-12-11.  Independent of the classifier's canonical form: equivalence of two first sides is
decided here by a direct isomorphism test (for every change of basis k of W_1 the kernel bijection forces g on U_1,
and h on U_2 then solves a linear system), written separately in Python.

    runs/venv/Scripts/python.exe apn/p440sat_sides_check.py [m]
Prints, per class: the A_1-image (dimension, type), common right radical, whether the kernel map u_1 is linear,
|Aut|; checks every class against every other (pairwise inequivalent) and that the first sides of real functions (the
twelve known 4-dimensional pairs; Kim's 54 ordered pairs for m = 3) and the paper's representatives each fall in
exactly one class.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import rank, par, span

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, 'runs', 'shittu', 'p440sat')


def load_sides(m):
    out = []
    for line in open(os.path.join(OUTDIR, f'sides_m{m}.txt'), encoding='utf-8'):
        t = line.split()
        if t and t[0] == 'side':
            rows = bytes.fromhex(t[t.index('rows') + 1])
            fs = [[rows[m * j + k] for k in range(m)] for j in range(m)]
            out.append(dict(id=int(t[1]), aut=int(t[3]), fs=fs))
    return out


def element(fs, w, m):
    rows = [0] * m
    for j in range(m):
        if w >> j & 1:
            for k in range(m):
                rows[k] ^= fs[j][k]
    return rows


def kernel(rows, m):
    """left kernel vectors (nonzero) of an m x 2m matrix given by rows"""
    return [x for x in range(1, 1 << m) if not _comb(rows, x)]


def _comb(rows, x):
    v = 0
    for k in range(len(rows)):
        if x >> k & 1:
            v ^= rows[k]
    return v


def u1_map(fs, m):
    u = {}
    for w in range(1, 1 << m):
        ker = kernel(element(fs, w, m), m)
        assert len(ker) == 1, 'not a first side'
        u[w] = ker[0]
    assert sorted(u.values()) == list(range(1, 1 << m)), 'kernels not distinct'
    return u


def describe(fs, m):
    amask = (1 << m) - 1
    avecs = []
    for j in range(m):
        avecs.append(sum(((fs[j][a] >> c) & 1) << i for i, (a, c) in
                         enumerate((a, c) for a in range(m) for c in range(a + 1, m))))
    adim = rank(avecs)
    # common radical of all A(w) (vectors killed by every A(w))
    arad = [x for x in range(1, 1 << m) if all(not (_comb([fs[j][k] & amask for k in range(m)], x)) for j in range(m))]
    cols = []
    for l in range(m):
        v = 0
        for j in range(m):
            for k in range(m):
                if fs[j][k] >> (m + l) & 1:
                    v |= 1 << (m * j + k)
        cols.append(v)
    crank = rank(cols)
    u = u1_map(fs, m)
    linear = all(u[a ^ b] == u[a] ^ u[b] for a in u for b in u if a != b)
    return dict(adim=adim, arad=len(arad), crank=crank, u1_linear=linear)


def gl_cols(m):
    out = []
    for cols in itertools.product(range(1, 1 << m), repeat=m):
        if rank(list(cols)) == m:
            out.append(cols)
    return out


def act_g(rows, gcols, m):
    """[A | C] -> [g^T A g | g^T C] for g with the given columns"""
    amask = (1 << m) - 1
    nr = [_comb(rows, gcols[i]) for i in range(m)]
    out = []
    for i in range(m):
        a = 0
        for l in range(m):
            if par(nr[i] & gcols[l] & amask):
                a |= 1 << l
        out.append((nr[i] & ~amask) | a)
    return out


def equivalent(fs1, fs2, m, GL):
    """is there (g, h, k) with N2(k w) = (g, h) . N1(w) for all w?  Returns a witness or None."""
    u1 = u1_map(fs1, m)
    u2 = u1_map(fs2, m)
    amask = (1 << m) - 1
    N1 = {w: element(fs1, w, m) for w in range(1, 1 << m)}
    N2 = {w: element(fs2, w, m) for w in range(1, 1 << m)}
    for kc in GL:
        def kmap(w):
            v = 0
            for j in range(m):
                if w >> j & 1:
                    v ^= kc[j]
            return v
        # kernels: the kernel of (g.N1(w)) is g^{-1}... with g^T acting on rows, x^T g^T N = 0 iff (g x)^T N = 0,
        # so kernel(g.N1(w)) = g^{-1} kernel(N1(w)).  Need g^{-1} u1(w) = u2(k w), i.e. g u2(k w) = u1(w).
        # g is linear: determined on the basis u2(k e_j)? use all w and check consistency.
        img = {}
        ok = True
        for w in range(1, 1 << m):
            x2 = u2[kmap(w)]
            if x2 in img and img[x2] != u1[w]:
                ok = False
                break
            img[x2] = u1[w]
        if not ok:
            continue
        # g as a matrix: columns g e_i = img[e_i]
        gcols = [img[1 << i] for i in range(m)]
        if rank(gcols) < m:
            continue
        if any(_lin(gcols, x) != y for x, y in img.items()):
            continue
        # now g.N1(w) must equal N2(k w) up to h on the C part: A parts must agree exactly
        T = {w: act_g(N1[w], gcols, m) for w in N1}
        if any((T[w][r] & amask) != (N2[kmap(w)][r] & amask) for w in T for r in range(m)):
            continue
        # C parts: C2 = C1' h; solve for h column by column: for each column l of h, C1' h_l = C2 column l
        rowsC1 = [(T[w][r] >> m) for w in range(1, 1 << m) for r in range(m)]
        rowsC2 = [(N2[kmap(w)][r] >> m) for w in range(1, 1 << m) for r in range(m)]
        h = _solve_right(rowsC1, rowsC2, m)
        if h is not None:
            return dict(k=kc, g=gcols, h=h)
    return None


def _lin(cols, x):
    v = 0
    for i, c in enumerate(cols):
        if x >> i & 1:
            v ^= c
    return v


def _solve_right(R1, R2, m):
    """find invertible H (m x m) with row(R1_i) . H = row(R2_i) for all i; rows are m-bit; H columns returned"""
    # unknown H[a][l]; equation for row i, column l: sum_a R1_i[a] H[a][l] = R2_i[l]
    cols = []
    for l in range(m):
        eqs = [(r1, (r2 >> l) & 1) for r1, r2 in zip(R1, R2)]
        sol = _gauss(eqs, m)
        if sol is None:
            return None
        cols.append(sol)
    # free variables: try all solutions for invertibility (enumerate the affine solution spaces)
    spaces = []
    for l in range(m):
        eqs = [(r1, (r2 >> l) & 1) for r1, r2 in zip(R1, R2)]
        spaces.append(_affine_solutions(eqs, m))
    for choice in itertools.product(*spaces):
        if rank(list(choice)) == m:
            return list(choice)
    return None


def _gauss(eqs, nv):
    sols = _affine_solutions(eqs, nv)
    return sols[0] if sols else None


def _affine_solutions(eqs, nv):
    return [x for x in range(1 << nv) if all(par(a & x) == b for a, b in eqs)]


def classify(fs, sides, m, GL):
    hits = [s['id'] for s in sides if equivalent(fs, s['fs'], m, GL)]
    return hits


def main():
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    sides = load_sides(m)
    GL = gl_cols(m)
    print(f'm={m}: {len(sides)} classes')
    for s in sides:
        d = describe(s['fs'], m)
        s.update(d)
        print(f"side {s['id']:2d} |Aut| {s['aut']:5d}  A-image dim {d['adim']} (common A-radical vectors "
              f"{d['arad']})  C-column rank {d['crank']}  u_1 linear: {d['u1_linear']}")
    # automorphism counts by the direct test: number of (k) giving a witness times solutions; here only check
    # pairwise inequivalence (each class equivalent to itself only)
    bad = 0
    for s, t in itertools.combinations(sides, 2):
        if equivalent(s['fs'], t['fs'], m, GL):
            print('EQUIVALENT:', s['id'], t['id'])
            bad += 1
    print('pairwise inequivalent' if not bad else f'{bad} equivalent pairs!')


if __name__ == '__main__':
    main()


def classify_known(m=4):
    """the class of each of the twelve known functions' first sides (each must fall in exactly one class)"""
    from p440sat_known8 import known_configs
    from p440sat_core import first_side
    sides = load_sides(m)
    GL = gl_cols(m)
    for s in sides:
        s.update(describe(s['fs'], m))
    out = []
    for name, c in known_configs():
        fs = first_side(c, m)
        d = describe(fs, m)
        cand = [s for s in sides if all(s[k] == d[k] for k in ('adim', 'arad', 'crank', 'u1_linear'))]
        hits = [s['id'] for s in cand if equivalent(fs, s['fs'], m, GL)]
        print(f'{name}: class {hits}  ({d})', flush=True)
        assert len(hits) == 1
        out.append((name, hits[0]))
    return out


PAPER_C = {0: '4017 232a 1280 0421', 1: '4017 239a 1280 0421', 2: '4083 2b98 1280 0421', 3: '4086 28ca 1280 0421',
           4: '41a0 2ae2 1028 0421', 5: '41a5 28c0 1028 0421', 6: '41a5 29dd 1028 0421', 7: '4845 2bfd 1028 0421',
           8: '484d 2a89 1028 0421', 9: '6410 4201 8024 0846'}
PAPER_M = {0: (4105, 18, 8352, 19456), 1: (4105, 18, 8612, 19456), 2: (4105, 18, 8928, 19456),
           3: (18, 12717, 4681, 19456)}


def paper_sides():
    """the paper's Table 'zero' (C^(i): matrices C(w) for a basis, rows = first input space, LSB-first rows) and
    Table 'alt3' (M^(i): the four column matrices, rows = component index, columns = first input vector, with
    A_1 the cross-product form), decoded into first sides in this file's format"""
    out = {}
    for i, s in PAPER_C.items():
        hs = [int(t, 16) for t in s.split()]
        out[f'C{i}'] = [[((h >> (4 * k)) & 15) << 4 for k in range(4)] for h in hs]
    A = {0: [(1, 2)], 1: [(0, 2)], 2: [(0, 1)], 3: []}
    for i, cols in PAPER_M.items():
        fs = []
        for b in range(4):
            rows = [0] * 4
            for (p, q) in A[b]:
                rows[p] |= 1 << q
                rows[q] |= 1 << p
            for c, code in enumerate(cols):
                for x in range(4):
                    if (code >> (4 * b + x)) & 1:
                        rows[x] |= 1 << (4 + c)
            fs.append(rows)
        out[f'M{i}'] = fs
    return out


def classify_paper(m=4):
    sides = load_sides(m)
    GL = gl_cols(m)
    for s in sides:
        s.update(describe(s['fs'], m))
    for name, fs in paper_sides().items():
        try:
            d = describe(fs, m)
        except AssertionError as e:
            print(f'{name}: not a first side in this decoding ({e})')
            continue
        cand = [s for s in sides if all(s[k] == d[k] for k in ('adim', 'arad', 'crank', 'u1_linear'))]
        hits = [s['id'] for s in cand if equivalent(fs, s['fs'], m, GL)]
        print(f'{name}: class {hits}  {d}', flush=True)


def classify_list(fs_list, m=4, label='side'):
    """map each first side of a list onto the classes here (each must land in exactly one); returns the ids"""
    sides = load_sides(m)
    GL = gl_cols(m)
    for s in sides:
        s.update(describe(s['fs'], m))
    out = []
    for idx, fs in enumerate(fs_list):
        d = describe(fs, m)
        cand = [s for s in sides if all(s[k] == d[k] for k in ('adim', 'arad', 'crank', 'u1_linear'))]
        hits = [s['id'] for s in cand if equivalent(fs, s['fs'], m, GL)]
        print(f'{label} {idx}: class {hits}  {d}', flush=True)
        out.append(hits)
    return out
