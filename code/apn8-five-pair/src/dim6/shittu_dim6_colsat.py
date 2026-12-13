"""The second half of Shittu's Proposition 5.1 as a SAT instance per space of forms (CryptoMiniSat): a third method
beside the two searches of shittu_dim6_cols.cpp, sharing with them only the definition.

Given forms A(b) = sum b_k A_k of constant rank four (b in F_2^d), with radicals D_b = {0, x_0, x_1, x_2}: are there
C_1..C_d (6 x 2) such that for every b != 0 exactly one nonzero x in D_b has x^t C(b) = (0, 0), with different x for
different b?

Encoding. A column enters only through its values on the edges (b, x), x nonzero in D_b, and those values run through a
linear space of dimension r (the patterns; r = 30 for d = 6). Unknowns: r bits for each of the two columns. For every
edge e and column j a variable t_j(e) = the value there (an XOR of the unknowns), and z(e) <=> t_1(e) = t_2(e) = 0.
Clauses: at every form exactly one of its three z; for every vector at most one z among its edges. Added, implied by
the rest but useful to the solver: at every form and at every vector lying on three forms the three values of a column
sum to zero; when there are as many vectors as forms, at least one z at every vector.
--sym adds: column 2 vanishes on the radical of the first form (no loss: some nonzero combination of the two columns
does, and a change of basis of T makes it column 2).
UNSAT = no first side over these forms. A model is turned back into columns and checked from the definition.

    python apn/shittu_dim6_colsat.py reps [--sym] [--threads T] [--limit SECONDS]
                                           the three G0-orbit representatives, into runs/shittu/dim6/colsat.log
    python apn/shittu_dim6_colsat.py controls [--sym]
                                           subspaces of dimension 3, 4, 5 of the representatives, where search M says
                                           yes or no: the solver must say the same, and its models are checked
    python apn/shittu_dim6_colsat.py space A1 .. Ad [--sym] [--threads T] [--limit SECONDS]

Claude Opus 5.5, 2026-12-08, for Rowen."""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shittu_dim6_common as c
import shittu_dim6_columns as col

OUTDIR = os.path.join('runs', 'shittu', 'dim6')


def pattern_basis(P):
    """Edges, and a basis of the patterns with a column for each: (edges, basis patterns as masks over the edges,
    their columns)."""
    edges = [(b, i) for b in range(1, 1 << P.d) for i in range(3)]
    pats, cols, pivs = [], [], []
    for k in range(P.nvar):
        p = 0
        for n, (b, i) in enumerate(edges):
            if P.lam[b][i] >> k & 1:
                p |= 1 << n
        cl = 1 << k
        for q, cq, pv in zip(pats, cols, pivs):
            if p >> pv & 1:
                p ^= q
                cl ^= cq
        if p:
            pats.append(p)
            cols.append(cl)
            pivs.append((p & -p).bit_length() - 1)
    return edges, pats, cols


def build(P, sym=False):
    edges, pats, cols = pattern_basis(P)
    r = len(pats)
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    y = [[new() for _ in range(r)] for _ in range(2)]
    t = [[new() for _ in edges] for _ in range(2)]
    z = [new() for _ in edges]
    clauses, xors = [], []
    for n in range(len(edges)):
        for j in range(2):
            xors.append(([y[j][k] for k in range(r) if pats[k] >> n & 1] + [t[j][n]], False))
        clauses.append([z[n], t[0][n], t[1][n]])
        clauses += [[-z[n], -t[0][n]], [-z[n], -t[1][n]]]
    at_vec = {}
    for n, (b, i) in enumerate(edges):
        at_vec.setdefault(P.rad[b][i], []).append(n)
    for b in range(1, 1 << P.d):
        ns = [3 * (b - 1) + i for i in range(3)]
        clauses.append([z[n] for n in ns])
        clauses += [[-z[m], -z[n]] for m, n in itertools.combinations(ns, 2)]
        for j in range(2):
            xors.append(([t[j][n] for n in ns], False))
    onto = len(at_vec) == len(edges) // 3
    for x, ns in at_vec.items():
        clauses += [[-z[m], -z[n]] for m, n in itertools.combinations(ns, 2)]
        if onto:
            clauses.append([z[n] for n in ns])
        if len(ns) == 3:
            assert edges[ns[0]][0] ^ edges[ns[1]][0] ^ edges[ns[2]][0] == 0
            for j in range(2):
                xors.append(([t[j][n] for n in ns], False))
    if sym:
        clauses += [[-t[1][n]] for n in range(3)]
    return nv[0], clauses, xors, y, cols


def solve(P, sym=False, threads=1, limit=None):
    import pycryptosat
    nv, clauses, xors, y, cols = build(P, sym)
    s = pycryptosat.Solver(threads=threads) if limit is None else pycryptosat.Solver(threads=threads, time_limit=limit)
    for cl in clauses:
        s.add_clause(cl)
    for vs, rhs in xors:
        s.add_xor_clause(vs, rhs)
    t0 = time.time()
    sat, sol = s.solve()
    dt = time.time() - t0
    size = f'{nv} variables, {len(clauses)} clauses, {len(xors)} XORs'
    if sat is None:
        return 'undecided', dt, size
    if not sat:
        return 'UNSAT', dt, size
    c12 = [0, 0]
    for j in range(2):
        for k, v in enumerate(y[j]):
            if sol[v]:
                c12[j] ^= cols[k]
    ok = col.is_first_side(P, col.matrices(P, c12[0], c12[1]))
    return ('SAT, checked from the definition' if ok else 'SAT BUT THE MODEL FAILS THE DEFINITION'), dt, size


def opts(a):
    threads = int(a[a.index('--threads') + 1]) if '--threads' in a else 1
    limit = float(a[a.index('--limit') + 1]) if '--limit' in a else None
    return '--sym' in a, threads, limit


def main():
    a = sys.argv[1:]
    sym, threads, limit = opts(a)
    if a and a[0] == 'space':
        forms = []
        for tok in a[1:]:
            if tok.startswith('--'):
                break
            forms.append(int(tok, 16))
        res, dt, size = solve(col.Problem(forms), sym, threads, limit)
        print(f'{" ".join("%04x" % f for f in forms)}: {size}{", column 2 zero at the first form" if sym else ""}: {res} in {dt:.1f} s', flush=True)
        return
    if a and a[0] == 'reps':
        import shittu_dim6_run as run
        bad = 0
        with open(os.path.join(OUTDIR, 'colsat.log'), 'a') as log:
            for head, basis in run.orbit_reps():
                res, dt, size = solve(col.Problem(basis), sym, threads, limit)
                line = (f'G0-orbit {head[0]} (class {head[1]}, radicals {head[4]}) {" ".join("%04x" % f for f in basis)}: {size}'
                        f'{", column 2 zero at the first form" if sym else ""}, threads {threads}, limit {limit}: {res} in {dt:.1f} s')
                print(line, flush=True)
                log.write(line + '\n')
                log.flush()
                bad += res != 'UNSAT'
        sys.exit(1 if bad else 0)
    if a and a[0] == 'controls':
        import random
        import shittu_dim6_run as run
        rng = random.Random(1208)
        subs = []
        for head, basis in run.orbit_reps():
            H = c.span(basis)[1:]
            for d in (3, 4, 5):
                while True:
                    sub = rng.sample(H, d)
                    if len(c.echelon(sub)) == d:
                        break
                subs.append(tuple(sub))
        truth = [v['verdict'].startswith('FIRST') for v in col.run_cpp('M', subs, 'controls_sat', 2)]
        fails = 0
        for sub, yes in zip(subs, truth):
            res, dt, size = solve(col.Problem(sub), sym, threads, limit or 300)
            ok = res == 'undecided' or (res == 'UNSAT') != yes and 'FAILS' not in res
            fails += not ok
            print(f'   {"ok  " if ok else "FAIL"} d = {len(sub)}, {" ".join("%04x" % f for f in sub)}: search M says {"yes" if yes else "no"}; solver: {res} in {dt:.1f} s', flush=True)
        print('controls: ' + ('the solver never contradicts the search' if not fails else f'{fails} CONTRADICTIONS'))
        sys.exit(1 if fails else 0)
    print(__doc__)


if __name__ == '__main__':
    main()
