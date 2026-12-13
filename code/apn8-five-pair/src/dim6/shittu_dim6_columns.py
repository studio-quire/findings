"""The second half of Shittu's Proposition 5.1 in plain Python, as the reference for small cases and the controls of
the two fast searches (apn/shittu_dim6_cols.cpp).

The question: for a constant-rank-four space of forms A(b) = sum b_k A_k (b in F_2^d) on U = F_2^6, are there d
matrices C_k of size 6 x 2 such that, with C(b) = sum b_k C_k,

    for every b != 0 the left kernel of [A(b) | C(b)] is spanned by one vector u(b), and u is injective?

x^t A(b) = 0 means x lies in the radical D_b = {0, x_0, x_1, x_2 = x_0 + x_1}, so the condition at b is that exactly
one of the three x_i has x_i^t C(b) = (0, 0). Three things here decide or count it, all from that sentence:

  is_first_side     the definition itself for given matrices: at every b all 63 vectors are tried.
  brute_pairs       plain enumeration for d <= 3: every column in F_2^(6d), by its values on the radicals, and every
                    pair of columns, counted by the definition.
  two_columns       a search with nine alternatives at each b: which x_i is u(b), and which nonzero pair
                    t = (t_1, t_2) is the value of x^t C(b) at the other two. An alternative is four affine equations,
                    two on each column (col_j in F_2^(6d) collects column j of C_1..C_d; lam(b, x) = b (x) x is the
                    functional col -> (x^t C(b))_j):   <lam(b, u), col_j> = 0,   <lam(b, x'), col_j> = t_j.
                    One b at a time (one with fewest alternatives left), two affine systems in echelon form, the u(b)
                    different. Every solution belongs to exactly one complete assignment. Whether an alternative is
                    open is decided exactly from the values the system already forces on the three functionals
                    lam(b, x_i): (u = x_i, t) is open for column j iff x_i is not forced to 1 and neither of the other
                    two is forced to 1 - t_j (if none of the three is in the span of the system, any two of them are
                    independent modulo it, their sum being the third).
                    It is too slow for d = 6 (about 10^10 nodes for the Alt_3(F_4) space); that is what the C++ is for.

    python apn/shittu_dim6_columns.py controls [THREADS]
        0  the complement T is free: for random columns, the left kernels do not change under a change of basis of T
           and shears of T by vectors of U
        1  on random subspaces of dimension 2, 3, 4 of the three orbit representatives: the number of solutions by
           the C++ searches M and P in counting mode, and for d <= 3 by two_columns and by brute_pairs, all equal;
           for d <= 3 the single-column counts of one_column and of search P equal
        2  every witness the C++ reports is checked here from the definition
    python apn/shittu_dim6_columns.py space A1 .. Ad     counts for one small space (hex forms)

Claude Opus 5.5, 2026-12-08, for Rowen."""
import itertools
import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shittu_dim6_common as c

OUTDIR = os.path.join('runs', 'shittu', 'dim6')
EXE = os.path.join('runs', 'bin', 'shittu_dim6_cols.exe')
RANK, RAD = c.tables()


class Problem:
    """The forms A(b), their radicals and the functionals lam(b, x), for the span of the given basis (dimension d)."""

    def __init__(self, basis):
        self.basis = list(basis)
        self.d = d = len(basis)
        self.nvar = 6 * d
        self.mask = (1 << self.nvar) - 1
        self.forms = [0] * (1 << d)
        for b in range(1, 1 << d):
            low = b & -b
            self.forms[b] = self.forms[b ^ low] ^ basis[low.bit_length() - 1]
        assert all(RANK[f] == 4 for f in self.forms[1:]), 'the forms are not of constant rank four'
        self.rad = [None] + [RAD[f] for f in self.forms[1:]]
        assert all(r[0] ^ r[1] == r[2] for r in self.rad[1:])
        self.lam = [None]
        for b in range(1, 1 << d):
            row = []
            for x in self.rad[b]:
                m = 0
                for k in range(d):
                    if b >> k & 1:
                        m |= x << (6 * k)
                row.append(m)
            self.lam.append(row)

    # an affine system over F_2 in the 6d unknowns of one column: piv[p] is the row whose leading coefficient is p
    # (bit nvar of a row is its right-hand side), or 0
    def value(self, piv, v):
        """The value the system forces on the functional v: 0, 1, or None if it is not determined."""
        w = v & self.mask
        while w:
            p = w.bit_length() - 1
            r = piv[p]
            if not r:
                return None
            v ^= r
            w = v & self.mask
        return v >> self.nvar

    def add(self, piv, v, rhs):
        """Add the equation <v, col> = rhs in place; False if it contradicts the system."""
        v |= rhs << self.nvar
        w = v & self.mask
        while w:
            p = w.bit_length() - 1
            r = piv[p]
            if not r:
                piv[p] = v
                return True
            v ^= r
            w = v & self.mask
        return v >> self.nvar == 0

    def rank(self, piv):
        return sum(1 for r in piv if r)


def two_columns(P, count=False, limit=None):
    """Complete assignments for two columns. Returns (number of complete assignments, number of solutions (C_1..C_d)
    they stand for, nodes, a witness or None); stops at the first witness unless count."""
    res = {'leaves': 0, 'solutions': 0, 'nodes': 0, 'witness': None}

    def options(b, E1, E2, used):
        v1 = [P.value(E1, m) for m in P.lam[b]]
        v2 = [P.value(E2, m) for m in P.lam[b]]
        out = []
        for i in range(3):
            if used >> P.rad[b][i] & 1 or v1[i] == 1 or v2[i] == 1:
                continue
            j, k = (i + 1) % 3, (i + 2) % 3
            for t in (1, 2, 3):
                t1, t2 = t & 1, t >> 1
                if v1[j] == 1 - t1 or v1[k] == 1 - t1 or v2[j] == 1 - t2 or v2[k] == 1 - t2:
                    continue
                out.append((i, t))
        return out

    def rec(E1, E2, used, remaining):
        res['nodes'] += 1
        if limit and res['nodes'] > limit:
            raise TimeoutError
        best = None
        for b in remaining:
            o = options(b, E1, E2, used)
            if not o:
                return
            if best is None or len(o) < len(best[1]):
                best = (b, o)
                if len(o) == 1:
                    break
        if best is None:
            res['leaves'] += 1
            res['solutions'] += 1 << (2 * P.nvar - P.rank(E1) - P.rank(E2))
            if res['witness'] is None:
                res['witness'] = (list(E1), list(E2))
            return
        b, opts = best
        rest = [x for x in remaining if x != b]
        for i, t in opts:
            F1, F2 = list(E1), list(E2)
            j = (i + 1) % 3
            ok = (P.add(F1, P.lam[b][i], 0) and P.add(F1, P.lam[b][j], t & 1)
                  and P.add(F2, P.lam[b][i], 0) and P.add(F2, P.lam[b][j], t >> 1))
            assert ok, 'an alternative judged open contradicted the system'
            rec(F1, F2, used | 1 << P.rad[b][i], rest)
            if res['witness'] is not None and not count:
                return

    rec([0] * P.nvar, [0] * P.nvar, 0, list(range(1, 1 << P.d)))
    return res['leaves'], res['solutions'], res['nodes'], res['witness']


def one_column(P):
    """One column: the complete assignments of a restriction to every b (zero, or the functional with kernel x_i) in
    which the kernels of the nonzero restrictions are different. Each is one column modulo the columns that restrict
    to zero everywhere, so the count is the paper's "columns injective off their zero set". Returns (count, count
    with no zero restriction at all, histogram by the number of zero restrictions, rank of the restriction map)."""
    res = {'n': 0, 'empty': 0, 'hist': {}}

    def options(b, E, used):
        v = [P.value(E, m) for m in P.lam[b]]
        out = []
        if all(x != 1 for x in v):
            out.append(None)
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            if not used >> P.rad[b][i] & 1 and v[i] != 1 and v[j] != 0 and v[k] != 0:
                out.append(i)
        return out

    def rec(E, used, remaining, zeros):
        best = None
        for b in remaining:
            o = options(b, E, used)
            if not o:
                return
            if best is None or len(o) < len(best[1]):
                best = (b, o)
                if len(o) == 1:
                    break
        if best is None:
            res['n'] += 1
            res['hist'][zeros] = res['hist'].get(zeros, 0) + 1
            if zeros == 0:
                res['empty'] += 1
            return
        b, opts = best
        rest = [x for x in remaining if x != b]
        for i in opts:
            F = list(E)
            if i is None:
                ok = P.add(F, P.lam[b][0], 0) and P.add(F, P.lam[b][1], 0)
                rec(F, used, rest, zeros + 1)
            else:
                ok = P.add(F, P.lam[b][i], 0) and P.add(F, P.lam[b][(i + 1) % 3], 1)
                rec(F, used | 1 << P.rad[b][i], rest, zeros)
            assert ok

    rec([0] * P.nvar, 0, list(range(1, 1 << P.d)), 0)
    E = [0] * P.nvar
    for b in range(1, 1 << P.d):
        for m in P.lam[b][:2]:
            P.add(E, m, 0)
    return res['n'], res['empty'], dict(sorted(res['hist'].items())), P.rank(E)


def particular(P, E):
    """One solution of an echelon system: free unknowns 0."""
    col = 0
    for p in range(P.nvar):                      # ascending pivots: lower unknowns are known when needed
        r = E[p]
        if r:
            val = (r >> P.nvar) ^ (bin(r & col & ((1 << p) - 1)).count('1') & 1)
            if val:
                col |= 1 << p
    return col


def matrices(P, col1, col2):
    """M_k = [A_k | C_k] as row masks (bits 0..5 the A part, bits 6, 7 the two columns)."""
    M = []
    for k in range(P.d):
        rows = c.form_rows(P.basis[k])
        for i in range(6):
            rows[i] |= ((col1 >> (6 * k + i)) & 1) << 6 | ((col2 >> (6 * k + i)) & 1) << 7
        M.append(rows)
    return M


def left_kernels(P, M):
    """For every b != 0 the nonzero x with x^t M_b = 0, straight from the definition (all 63 x tried)."""
    out = {}
    for b in range(1, 1 << P.d):
        rows = [0] * 6
        for k in range(P.d):
            if b >> k & 1:
                rows = [r ^ s for r, s in zip(rows, M[k])]
        out[b] = [x for x in range(1, 64) if c.apply_rows(rows, x) == 0]
    return out


def is_first_side(P, M):
    ker = left_kernels(P, M)
    if any(len(v) != 1 for v in ker.values()):
        return False
    us = [v[0] for v in ker.values()]
    return len(set(us)) == len(us)


def brute_pairs(P):
    """Plain enumeration for a small subspace: every pair of columns (2^(12 d) of them, through the 2^(6 d) columns
    and their values on the radicals), counted by the definition. Returns the number of solutions (C_1..C_d)."""
    import numpy as np
    assert P.nvar <= 18
    cols = np.arange(1 << P.nvar, dtype=np.int64)

    def parity(a):
        a = a.copy()
        for s in (32, 16, 8, 4, 2, 1):
            a ^= a >> s
        return a & 1

    bs = list(range(1, 1 << P.d))
    # the values of a column on the radicals: for each b two bits (at x_0, at x_1); at x_2 it is their sum
    pat = np.zeros(1 << P.nvar, dtype=np.int64)
    for n_b, b in enumerate(bs):
        pat |= parity(cols & P.lam[b][0]) << (2 * n_b)
        pat |= parity(cols & P.lam[b][1]) << (2 * n_b + 1)
    upat, mult = np.unique(pat, return_counts=True)
    total = 0
    for p1, m1 in zip(upat.tolist(), mult.tolist()):
        okay = np.ones(len(upat), dtype=bool)
        us = []
        for n_b, b in enumerate(bs):
            a = (p1 >> (2 * n_b)) & 3                      # column 1 at (x_0, x_1)
            q = (upat >> (2 * n_b)) & 3                    # column 2 at (x_0, x_1)
            z0 = ((a & 1) == 0) & ((q & 1) == 0)           # both columns zero at x_0
            z1 = ((a & 2) == 0) & ((q & 2) == 0)           # at x_1
            z2 = (a in (0, 3)) & ((q == 0) | (q == 3))     # at x_2
            okay &= (z0.astype(np.int8) + z1 + z2) == 1    # the left kernel is one vector
            us.append(np.where(z0, P.rad[b][0], np.where(z1, P.rad[b][1], P.rad[b][2])))
        for i, j in itertools.combinations(range(len(bs)), 2):
            okay &= us[i] != us[j]
        total += m1 * int(mult[okay].sum())
    return total


def run_cpp(mode, bases, tag, threads=1):
    import shittu_dim6_run as run
    lst = os.path.join(OUTDIR, f'{tag}_list.txt')
    out = os.path.join(OUTDIR, f'{tag}.txt')
    with open(lst, 'w') as fh:
        for b in bases:
            fh.write(' '.join('%04x' % f for f in b) + '\n')
    if os.path.exists(out):
        os.remove(out)
    rc = subprocess.run([EXE, mode, lst, out, str(threads)], stdout=subprocess.DEVNULL).returncode
    r = run.parse(out, mode)
    assert rc == 0 and len(r) == len(bases), (rc, len(r))
    return [r[i] for i in range(len(bases))]


def controls(threads):
    import shittu_dim6_run as run
    rng = random.Random(20261208)
    fails = 0
    reps = [basis for head, basis in run.orbit_reps()]

    print('0. The complement T is free')
    trials = same = 0
    for basis in reps:
        P = Problem(basis)
        shear_of = lambda v: sum(c.apply_rows(c.form_rows(P.basis[k]), v) << (6 * k) for k in range(6))
        for _ in range(40):
            c1, c2 = rng.getrandbits(36), rng.getrandbits(36)
            g = rng.choice([(1, 0, 0, 1), (0, 1, 1, 0), (1, 1, 0, 1), (1, 0, 1, 1), (1, 1, 1, 0), (0, 1, 1, 1)])   # GL_2(F_2)
            d1 = (c1 if g[0] else 0) ^ (c2 if g[1] else 0) ^ shear_of(rng.randrange(64))
            d2 = (c1 if g[2] else 0) ^ (c2 if g[3] else 0) ^ shear_of(rng.randrange(64))
            trials += 1
            same += left_kernels(P, matrices(P, c1, c2)) == left_kernels(P, matrices(P, d1, d2))
    print(f'   {"ok  " if same == trials else "FAIL"} {same} of {trials} random column pairs keep all 63 left kernels under a random change of T', flush=True)
    fails += same != trials

    print('1. Numbers of solutions on random subspaces: two ways for d = 4, four ways for d <= 3; single columns two ways')
    subs = []
    for basis in reps:
        H = c.span(basis)[1:]
        for d in (2, 2, 2, 3, 3, 3, 4, 4):
            while True:
                sub = rng.sample(H, d)
                if len(c.echelon(sub)) == d:
                    break
            subs.append(tuple(sub))
    cpp = run_cpp('MPc', subs, 'controls_count', threads)
    for sub, v in zip(subs, cpp):
        P = Problem(sub)
        scale = 4 ** int(v['kernel'])                       # a pattern pair stands for this many (C_1..C_d)
        m_sols, p_sols = int(v['M_pairs']) * scale, int(v['P_pairs']) * scale
        ok = m_sols == p_sols and (m_sols > 0) == v['verdict'].startswith('FIRST SIDE')
        if v['verdict'].startswith('FIRST SIDE'):
            w = v['verdict'].split()
            ok = ok and w[-1] == 'checked' and is_first_side(P, matrices(P, int(w[3], 16), int(w[4], 16)))
        text = f'solutions {m_sols} (M) = {p_sols} (P)'
        if P.d <= 3:                                        # the Python search and the plain enumeration: small d only
            leaves, sols, nodes, wit = two_columns(P, count=True)
            br = brute_pairs(P)
            n1, empty1, hist1, rk1 = one_column(P)
            hist_cpp = {int(a): int(b) for a, b in (t.split(':') for t in v['P_hist'].split(','))}
            ok = ok and sols == m_sols == br and (n1, empty1, hist1, rk1) == (int(v['P_single']), int(v['P_empty']), hist_cpp, int(v['rank']))
            if wit is not None:
                ok = ok and is_first_side(P, matrices(P, particular(P, wit[0]), particular(P, wit[1])))
            text += f' = {sols} (nine alternatives) = {br} (plain enumeration); single columns {n1} = {v["P_single"]}, rank {rk1}'
        fails += not ok
        print(f'   {"ok  " if ok else "FAIL"} d = {P.d}, {" ".join("%04x" % f for f in sub)}: {text}', flush=True)

    print('2. Existence on random subspaces of dimension 4 and 5 (stopping at the first pair): M and P agree, witnesses checked here')
    subs = []
    for basis in reps:
        H = c.span(basis)[1:]
        for d in (4, 4, 4, 4, 5, 5, 5, 5):
            while True:
                sub = rng.sample(H, d)
                if len(c.echelon(sub)) == d:
                    break
            subs.append(tuple(sub))
    for mode in ('M', 'P'):
        cpp = run_cpp(mode, subs, f'controls_exist_{mode}', threads)
        yes = 0
        for sub, v in zip(subs, cpp):
            if v['verdict'].startswith('FIRST SIDE'):
                w = v['verdict'].split()
                P = Problem(sub)
                good = w[-1] == 'checked' and is_first_side(P, matrices(P, int(w[3], 16), int(w[4], 16)))
                fails += not good
                yes += good
        print(f'   search {mode}: a first side on {yes} of {len(subs)} subspaces: ' + ''.join('y' if v['verdict'].startswith('FIRST') else 'n' for v in cpp), flush=True)
        if mode == 'M':
            first = [v['verdict'].startswith('FIRST') for v in cpp]
        else:
            agree = first == [v['verdict'].startswith('FIRST') for v in cpp]
            fails += not agree
            print(f'   {"ok  " if agree else "FAIL"} the two searches say yes on the same subspaces')
    print('controls: ' + ('ALL PASSED' if not fails else f'{fails} FAILED'))
    return 1 if fails else 0


def main():
    a = sys.argv[1:]
    if a and a[0] == 'controls':
        sys.exit(controls(int(a[1]) if len(a) > 1 else 2))
    if a and a[0] == 'space':
        P = Problem([int(t, 16) for t in a[1:]])
        t0 = time.time()
        leaves, sols, nodes, wit = two_columns(P, count=True)
        print(f'd = {P.d}: {sols} solutions in {leaves} complete assignments ({nodes} nodes, {time.time() - t0:.1f} s)')
        if P.d <= 3:
            print(f'plain enumeration: {brute_pairs(P)}')
        print('one column (count, with empty zero set, histogram, rank): ' + str(one_column(P)))
        return
    print(__doc__)


if __name__ == '__main__':
    main()
