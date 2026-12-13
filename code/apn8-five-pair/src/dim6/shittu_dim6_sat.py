"""Does a "first side" of dimension d exist in dimension n? A direct SAT encoding, with no classification.

The question (D. A. Shittu, "Nonexistence of 8-bit APN permutations CCZ-equivalent to quadratic functions", v1.2.0,
Lemma 3.2 and Section 5): for a quadratic APN function F on V = F_2^n with forms B_b, a pair of complementary
Walsh-zero spaces gives subspaces U of V and W of the component space, both of dimension d, such that for every
nonzero b in W the radical of B_b meets U in exactly one nonzero vector u(b), and u is a bijection from W \\ 0 onto
U \\ 0. Split V = U + T and write the rows of B_b that belong to U as the d x n matrix M_b = [A(b) | C(b)], A(b)
alternating d x d, C(b) of size d x (n - d), both linear in b. A vector x of U is in the radical of B_b iff
x^t M_b = 0. So the "first side" is: d matrices M_1..M_d of that shape such that
    for every b != 0 the left kernel of M_b = sum of b_k M_k is spanned by one vector u(b), and u is injective.
Nothing else of the function enters (the U x T block of the other components and every T x T block are free), which
is why the paper's Proposition 5.1 (no first side with d = 6 when n = 8) excludes the profiles (6,2,0) and (6,4,2).

The paper proves 5.1 by classifying the six-dimensional constant-rank-four subspaces of Alt_6(F_2) into a covering
list of eight and testing 2^30 column classes on each. This program asks the question itself of a SAT solver
(CryptoMiniSat): variables are the entries of M_1..M_d; for every pair (x, b) of nonzero vectors a variable
z(x, b) <=> x^t M_b = 0 (each entry of x^t M_b is an XOR of matrix entries); for every b exactly one x has z, and for
every x exactly one b. UNSAT means no first side exists.

  count N D             every first side for small (n, d), two ways: the solver, blocking each model on the matrix
                        entries, and a plain enumeration of all assignments; the two counts must be equal
  solve N D [--norm] [--threads T] [--limit SECONDS]
                        one instance; a model is checked from the definition by separate code. --norm (only for
                        n = 8, d = 6) fixes M_1 to a normal form, which loses nothing: A(b_1) has rank four (the kernel
                        of A(b) has even dimension, at least 1 and at most 1 + dim T = 3), so a change of basis of U
                        makes it e_0^e_1 + e_2^e_3 with kernel <e_4, e_5>; on that kernel C(b_1) has rank one, and a
                        change of basis of the kernel and of T makes it the single entry (row 4, column 0); the rows
                        0..3 of C(b_1) are cleared by a shear of T, which adds A(b_1) v_j to column j.
Rowen (Claude Opus 5.5), 2026-12-08."""
import itertools, sys, time


def build(n, d, norm=False):
    """Clauses and XORs of the encoding; returns (number of variables, clauses, xors, base, z) with base the list of
    matrix-entry variables in a fixed order and z[x, b] the indicator variables."""
    m = n - d
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    A, C = {}, {}
    for k in range(d):
        for i in range(d):
            for j in range(i + 1, d):
                A[k, i, j] = new()
        for i in range(d):
            for t in range(m):
                C[k, i, t] = new()
    base = list(range(1, nv[0] + 1))

    def entry(k, i, c):                    # the variable of M_k[i][c], or None where it is identically zero
        if c < d:
            return None if i == c else A[k, min(i, c), max(i, c)]
        return C[k, i, c - d]

    clauses, xors, z = [], [], {}
    pts = range(1, 1 << d)
    for b in pts:
        for x in pts:
            ts = []
            for c in range(n):
                vs = [entry(k, i, c) for k in range(d) if b >> k & 1 for i in range(d) if x >> i & 1]
                vs = [v for v in vs if v is not None]
                if not vs:
                    continue               # this entry of x^t M_b is zero whatever the matrices are
                t = new()
                xors.append(vs + [t])      # t = the XOR of vs
                ts.append(t)
            zz = new()
            z[x, b] = zz
            for t in ts:
                clauses.append([-zz, -t])
            clauses.append([zz] + ts)      # z <=> every entry is zero
    for b in pts:                          # the left kernel of M_b is one point
        clauses.append([z[x, b] for x in pts])
        for x1, x2 in itertools.combinations(pts, 2):
            clauses.append([-z[x1, b], -z[x2, b]])
    for x in pts:                          # and no point serves two b (so: a bijection)
        clauses.append([z[x, b] for b in pts])
        for b1, b2 in itertools.combinations(pts, 2):
            clauses.append([-z[x, b1], -z[x, b2]])
    if norm:
        assert (n, d) == (8, 6), 'the normal form is derived for n = 8, d = 6 only'
        for (k, i, j), v in A.items():
            if k == 0:
                clauses.append([v if (i, j) in ((0, 1), (2, 3)) else -v])
        for (k, i, t), v in C.items():
            if k == 0:
                clauses.append([v if (i, t) == (4, 0) else -v])
    return nv[0], clauses, xors, base, z, (A, C)


def matrices(n, d, val, AC):
    """M_k as lists of row masks (bit c = entry (i, c)) from an assignment val[variable] -> bool."""
    A, C = AC
    M = []
    for k in range(d):
        rows = [0] * d
        for (kk, i, j), v in A.items():
            if kk == k and val[v]:
                rows[i] |= 1 << j
                rows[j] |= 1 << i
        for (kk, i, t), v in C.items():
            if kk == k and val[v]:
                rows[i] |= 1 << (d + t)
        M.append(rows)
    return M


def is_first_side(n, d, M):
    """The definition, directly: for every b != 0 the vectors x with x^t M_b = 0 are {0, u(b)}, and u is injective."""
    seen = set()
    for b in range(1, 1 << d):
        rows = [0] * d
        for k in range(d):
            if b >> k & 1:
                rows = [r ^ s for r, s in zip(rows, M[k])]
        ker = []
        for x in range(1, 1 << d):
            acc = 0
            for i in range(d):
                if x >> i & 1:
                    acc ^= rows[i]
            if acc == 0:
                ker.append(x)
        if len(ker) != 1 or ker[0] in seen:
            return False
        seen.add(ker[0])
    return True


def solver(clauses, xors, threads=1, limit=None):
    import pycryptosat
    s = pycryptosat.Solver(threads=threads) if limit is None else pycryptosat.Solver(threads=threads, time_limit=limit)
    for c in clauses:
        s.add_clause(c)
    for x in xors:
        s.add_xor_clause(x, False)
    return s


def brute(n, d):
    """Every assignment of the matrix entries (small cases only), counted by the definition."""
    m = n - d
    per = d * (d - 1) // 2 + d * m
    assert d * per <= 20, 'too many assignments for a plain enumeration'
    pairs = [(i, j) for i in range(d) for j in range(i + 1, d)]
    count = 0
    for code in range(1 << (d * per)):
        M = []
        for k in range(d):
            c = (code >> (k * per)) & ((1 << per) - 1)
            rows = [0] * d
            for q, (i, j) in enumerate(pairs):
                if c >> q & 1:
                    rows[i] |= 1 << j
                    rows[j] |= 1 << i
            for i in range(d):
                for t in range(m):
                    if c >> (len(pairs) + i * m + t) & 1:
                        rows[i] |= 1 << (d + t)
            M.append(rows)
        if is_first_side(n, d, M):
            count += 1
    return count


def count_models(n, d):
    nv, clauses, xors, base, z, AC = build(n, d)
    s = solver(clauses, xors)
    count = 0
    while True:
        sat, sol = s.solve()
        if not sat:
            return count
        assert is_first_side(n, d, matrices(n, d, sol, AC)), 'the solver returned something that is no first side'
        count += 1
        s.add_clause([-v if sol[v] else v for v in base])


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'count':
        n, d = int(a[1]), int(a[2])
        t0 = time.time()
        cs = count_models(n, d)
        t1 = time.time()
        cb = brute(n, d)
        print(f'n = {n}, d = {d}: first sides by the solver {cs} ({t1 - t0:.1f} s), by plain enumeration {cb} '
              f'({time.time() - t1:.1f} s): {"EQUAL" if cs == cb else "DIFFERENT"}', flush=True)
        sys.exit(0 if cs == cb else 1)
    if len(a) >= 3 and a[0] == 'solve':
        n, d = int(a[1]), int(a[2])
        norm = '--norm' in a
        threads = int(a[a.index('--threads') + 1]) if '--threads' in a else 1
        limit = float(a[a.index('--limit') + 1]) if '--limit' in a else None
        t0 = time.time()
        nv, clauses, xors, base, z, AC = build(n, d, norm)
        print(f'n = {n}, d = {d}{", M_1 in normal form" if norm else ""}: {len(base)} matrix entries, {nv} variables, '
              f'{len(clauses)} clauses, {len(xors)} XORs (built in {time.time() - t0:.1f} s); threads {threads}'
              + (f', limit {limit:.0f} s' if limit else ''), flush=True)
        t0 = time.time()
        sat, sol = solver(clauses, xors, threads, limit).solve()
        dt = time.time() - t0
        if sat is None:
            print(f'LIMIT after {dt:.1f} s: undecided', flush=True)
            sys.exit(3)
        if not sat:
            print(f'UNSAT in {dt:.1f} s: no first side of dimension {d} in dimension {n}', flush=True)
            return
        M = matrices(n, d, sol, AC)
        ok = is_first_side(n, d, M)
        print(f'SAT in {dt:.1f} s; checked from the definition: {"a first side" if ok else "NOT a first side (encoding error)"}')
        for k, rows in enumerate(M):
            print(f'  M_{k + 1} rows (bit c = column c): ' + ' '.join(f'{r:0{(n + 3) // 4}x}' for r in rows))
        sys.exit(0 if ok else 1)
    print(__doc__)


if __name__ == '__main__':
    main()
