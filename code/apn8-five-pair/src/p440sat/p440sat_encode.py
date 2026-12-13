"""CNF/XOR encoder for the profile (m,m,0) completion problem, any m (m=4: Shittu's (4,4,0); m=3: dimension 6).

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).  Shares no code with apn/shittu440*.

Unknowns: every entry of the forms that the fixed first side does not determine, i.e.
  P = the U_2 x U_2 block of c_0..c_{m-1}, and all entries of c_m..c_{n-1}.
Clauses, straight from the definitions:
  APN    for every 2-dimensional subspace <x,y> of V: (c_j(x,y))_j != 0.  (A quadratic F is APN iff its vector-valued
         polar form vanishes on no pair of independent vectors; equivalently each x != 0 lies in exactly one R_b.)
  INC2   for every f in W_2 \\ 0 some y in U_2 \\ 0 has B_f y = 0  (Lemma 3.2 for the second pair; with APN this makes
         f -> u_2(f) a bijection and keeps every other radical off U_2).
  INC1   holds by the choice of first side (checked, not encoded).
Optional extras, all consequences of the above (so any subset keeps the refutation valid):
  rows   for x in U_1 \\ 0: B_b x != 0 for every b with a nonzero W_2 part; for y in U_2 \\ 0: B_b y != 0 for every b
         with a nonzero W_1 part (APN at x and y, given beta_x in W_1 and beta_y in W_2);
  amo    at most one y per f, exactly one f per y.
  siderad  level 1: the radicals of the 2(2^m - 1) side components are disjoint at every point (at most one owner),
         and a point in a W_1-radical outside U_1 has APN there (B_b x != 0 for every b with a nonzero W_2 part);
         level 2 adds the same for points in W_2-radicals outside U_2.
  radrows  (P fixed only) the level-1 rows above for the known first-side radical points.
Symmetry breaking (optional, needs INC2): the basis of W_2 is the one picked by u_2 greedily: u_2(f_k) is the first
vector, in a fixed order of U_2 \\ 0 that starts e_m, e_{m+1}, ..., not in u_2(<f_0..f_{k-1}> \\ 0).  Every
configuration has exactly one such basis, and changing the basis of W_2 leaves the first side alone.
jzero (optional): J = A_2|W_2 = 0.  Valid for first sides with A_1 = 0, since swapping the two sides turns
(A_1 = 0, J != 0) into (A_1 != 0, J = 0), which the runs of first sides with A_1 != 0 cover with J free.

Pair mode (side2 given): the second pair's own rows, [J(f) | E(f)^T] on U_2, are a first side too (Lemma 3.2 with the
roles of the pairs exchanged), so they are (X, Y) . R for a class representative R and some X in GL(U_1), Y in GL(U_2),
once the basis of W_2 is the one R is written in (which uses up GL(W_2); no other symmetry breaking then).  The unknowns
become X, Y (invertible), P and D = A_1|W_2; E = X^T E_R Y and J = Y^T J_R Y are defined through AND gates of entries
of X and Y and XORs.  INC2 then holds by construction (its clauses can still be added as redundant ones).  Tried in
the pilot and dropped: already in dimension 6 a class pair took 100+ s where the free second side takes about 1 s.
"""
import itertools

from p440sat_core import pairs, par


class Encoder:
    def __init__(self, m, fs, inc2=True, rows=True, amo=True, symbreak=True, jzero=False, apn=True, fixed=None,
                 radrows=False, side2=None, siderad=0):
        self.m = m
        self.n = n = 2 * m
        self.fs = fs                      # fs[j][k] = row k (n-bit mask) of c_j, j, k < m
        self.nv = 0
        self.clauses = []
        self.xors = []                    # (vars, rhs): XOR of vars == rhs
        self.xor_cache = {}
        self.unknown = {}                 # (j, k, l) with k < l -> var
        self.const = {}                   # (j, k, l) -> bit
        self.trivially_unsat = None
        lo = (1 << m) - 1
        for j in range(n):
            for k, l in pairs(n):
                if j < m and k < m:
                    self.const[(j, k, l)] = (fs[j][k] >> l) & 1
                elif jzero and j >= m and k >= m:
                    self.const[(j, k, l)] = 0
                elif fixed is not None and (j, k, l) in fixed:
                    self.const[(j, k, l)] = fixed[(j, k, l)]
                else:
                    self.unknown[(j, k, l)] = self.new()
        self.n_unknown = self.nv
        self.XY = None
        if side2 is not None:
            assert not symbreak and not jzero and fixed is None
            self.add_side2(side2)
        # sanity: the given rows are alternating where they overlap (A_1 block symmetric, zero diagonal)
        for j in range(m):
            for k in range(m):
                assert not (fs[j][k] >> k & 1)
                for l in range(m):
                    assert (fs[j][k] >> l & 1) == (fs[j][l] >> k & 1)
        if apn:
            self.add_apn()
        self.z = {}
        if inc2:
            self.add_inc2(amo)
            if symbreak:
                self.add_symbreak()
        if rows:
            self.add_rows(inc2)
        if radrows:
            self.add_radrows()
        if siderad:
            self.add_siderad(siderad)

    # -------------------------------------------------------------- basics
    def new(self):
        self.nv += 1
        return self.nv

    def entry(self, j, k, l):
        """(const, var or None) for entry (k, l) of c_j"""
        if k == l:
            return 0, None
        if k > l:
            k, l = l, k
        if (j, k, l) in self.const:
            return self.const[(j, k, l)], None
        return 0, self.unknown[(j, k, l)]

    def lin(self, terms):
        """terms: iterable of (j, k, l); returns (const, frozenset of vars) of their XOR"""
        c = 0
        vs = set()
        for j, k, l in terms:
            cc, v = self.entry(j, k, l)
            c ^= cc
            if v is not None:
                vs ^= {v}
        return c, frozenset(vs)

    def lit(self, c, vs):
        """a literal equal to (c XOR sum vs); None if vs is empty (then the value is the constant c)"""
        if not vs:
            return None
        if len(vs) == 1:
            (v,) = vs
            return -v if c else v
        t = self.xor_cache.get(vs)
        if t is None:
            t = self.new()
            self.xor_cache[vs] = t
            self.xors.append((sorted(vs) + [t], 0))      # t = XOR vs
        return -t if c else t

    def clause_or(self, items):
        """items: list of (c, vs) meaning the bit c ^ XOR(vs); adds the clause 'some item is 1'"""
        cl = []
        for c, vs in items:
            l = self.lit(c, vs)
            if l is None:
                if c:
                    return               # satisfied
                continue
            cl.append(l)
        if not cl:
            self.trivially_unsat = self.trivially_unsat or 'empty clause'
            self.clauses.append([])
            return
        self.clauses.append(cl)

    def form_xy(self, j, x, y):
        """c_j(x, y) as a linear form"""
        terms = []
        n = self.n
        for k in range(n):
            if not x >> k & 1:
                continue
            for l in range(n):
                if y >> l & 1 and k != l:
                    terms.append((j, k, l))
        return self.lin(terms)

    def form_vec(self, b, x):
        """the vector B_b x, coordinate by coordinate: list of n linear forms; (B_b x)_k = sum_l B_b[k][l] x_l"""
        out = []
        for k in range(self.n):
            terms = [(j, k, l) for j in range(self.n) if b >> j & 1 for l in range(self.n) if x >> l & 1 and l != k]
            out.append(self.lin(terms))
        return out

    # -------------------------------------------------------------- pair mode
    def gate_and(self, a, b):
        key = (min(a, b), max(a, b))
        g = self.and_cache.get(key)
        if g is None:
            g = self.new()
            self.and_cache[key] = g
            self.clauses += [[-g, a], [-g, b], [g, -a, -b]]
        return g

    def add_side2(self, fs2):
        """fs2[j][r]: row r (U_2 index) of the representative's element j: bits 0..m-1 the J part (columns U_2),
        bits m..2m-1 the E^T part (columns U_1)."""
        m = self.m
        self.and_cache = {}
        X = [[self.new() for _ in range(m)] for _ in range(m)]       # X[a][k]
        Y = [[self.new() for _ in range(m)] for _ in range(m)]       # Y[b][l]
        self.XY = (X, Y)
        for M in (X, Y):                                             # invertible: M v != 0 for every v != 0
            for v in range(1, 1 << m):
                self.clause_or([(0, frozenset(M[a][k] for k in range(m) if v >> k & 1)) for a in range(m)])
        for j in range(m):
            Erep = [[(fs2[j][b] >> (m + a)) & 1 for b in range(m)] for a in range(m)]     # Erep[a][b], a in U_1
            Jrep = [[(fs2[j][a] >> b) & 1 for b in range(m)] for a in range(m)]
            for a in range(m):
                assert Jrep[a][a] == 0 and all(Jrep[a][b] == Jrep[b][a] for b in range(m))
            for k in range(m):                                       # E[k][l] = entry (k, m + l) of c_{m+j}
                for l in range(m):
                    terms = [self.gate_and(X[a][k], Y[b][l]) for a in range(m) for b in range(m) if Erep[a][b]]
                    self.define((m + j, k, m + l), terms)
            for r in range(m):                                       # J[r][s] = entry (m + r, m + s)
                for s_ in range(r + 1, m):
                    terms = []
                    for a in range(m):
                        for b in range(a + 1, m):
                            if Jrep[a][b]:
                                terms.append(self.gate_and(Y[a][r], Y[b][s_]))
                                terms.append(self.gate_and(Y[b][r], Y[a][s_]))
                    self.define((m + j, m + r, m + s_), terms)

    def define(self, key, terms):
        """entry key = XOR of the given gate variables"""
        v = self.unknown[key]
        acc = set()
        for t in terms:
            acc ^= {t}
        self.xors.append((sorted(acc) + [v], 0))

    def decode_XY(self, model):
        tv = set(l for l in model if l > 0)
        X, Y = self.XY
        return ([[1 if X[a][k] in tv else 0 for k in range(self.m)] for a in range(self.m)],
                [[1 if Y[b][l] in tv else 0 for l in range(self.m)] for b in range(self.m)])

    # -------------------------------------------------------------- APN
    def two_spaces(self):
        n = self.n
        for x in range(1, 1 << n):
            for y in range(x + 1, 1 << n):
                if (x ^ y) < y:          # the plane {x, y, x^y}: take x < y < x^y as its representative
                    continue
                yield x, y

    def add_apn(self):
        for x, y in self.two_spaces():
            self.clause_or([self.form_xy(j, x, y) for j in range(self.n)])

    # -------------------------------------------------------------- the second pair
    def add_inc2(self, amo):
        m, n = self.m, self.n
        U2 = [y << m for y in range(1, 1 << m)]
        W2 = [f << m for f in range(1, 1 << m)]
        for f in W2:
            for y in U2:
                z = self.new()
                self.z[(f, y)] = z
                vec = self.form_vec(f, y)
                big = [z]
                dead = False
                for c, vs in vec:
                    l = self.lit(c, vs)
                    if l is None:
                        if c:
                            dead = True
                        continue
                    self.clauses.append([-z, -l])
                    big.append(l)
                if dead:
                    self.clauses.append([-z])
                else:
                    self.clauses.append(big)
            self.clauses.append([self.z[(f, y)] for y in U2])
        if amo:
            for f in W2:
                for y1, y2 in itertools.combinations(U2, 2):
                    self.clauses.append([-self.z[(f, y1)], -self.z[(f, y2)]])
            for y in U2:
                self.clauses.append([self.z[(f, y)] for f in W2])
                for f1, f2 in itertools.combinations(W2, 2):
                    self.clauses.append([-self.z[(f1, y)], -self.z[(f2, y)]])

    def y_order(self):
        return y_order(self.m)

    def add_symbreak(self):
        m = self.m
        order = self.y_order()
        for k in range(m):
            fk = 1 << (m + k)
            prev = [sum(((s >> i) & 1) << (m + i) for i in range(k)) for s in range(1, 1 << k)]  # <f_0..f_{k-1}> \ 0
            inv = {}
            for p, y in enumerate(order):
                need = order[:p]
                cl_base = [-self.z[(fk, y)]]
                if not prev:
                    if need:
                        self.clauses.append(cl_base)
                    continue
                for y2 in need:
                    if y2 not in inv:
                        t = self.new()
                        inv[y2] = t
                        self.clauses.append([-t] + [self.z[(f, y2)] for f in prev])
                    self.clauses.append(cl_base + [inv[y2]])

    # -------------------------------------------------------------- redundant rows
    def add_rows(self, inc2):
        m, n = self.m, self.n
        U1 = list(range(1, 1 << m))
        W1 = list(range(0, 1 << m))
        W2 = [f << m for f in range(1, 1 << m)]
        for x in U1:
            for f in W2:
                bf = self.form_vec(f, x)
                for w in W1:
                    bw = self.form_vec(w, x) if w else [(0, frozenset())] * n
                    items = []
                    for (c1, v1), (c2, v2) in zip(bw, bf):
                        items.append((c1 ^ c2, v1 ^ v2))
                    self.clause_or(items)
        if not inc2:
            return
        U2 = [y << m for y in range(1, 1 << m)]
        W2z = [0] + W2
        for y in U2:
            for w in range(1, 1 << m):
                bw = self.form_vec(w, y)
                for f in W2z:
                    bf = self.form_vec(f, y) if f else [(0, frozenset())] * n
                    items = [(c1 ^ c2, v1 ^ v2) for (c1, v1), (c2, v2) in zip(bw, bf)]
                    self.clause_or(items)

    def add_radrows(self):
        """with the whole W_1 side constant (P fixed): APN at every x in a first-side radical outside U_1, whose owner
        lies in W_1: B_b x != 0 for every b with a nonzero W_2 part"""
        from p440sat_core import radical
        m, n = self.m, self.n
        forms = []
        for w in range(1, 1 << m):
            rows = [0] * n
            for j in range(m):
                if w >> j & 1:
                    for k, l in pairs(n):
                        cc, v = self.entry(j, k, l)
                        assert v is None, 'radrows needs P fixed'
                        if cc:
                            rows[k] ^= 1 << l
                            rows[l] ^= 1 << k
            forms.append((w, tuple(rows)))
        pts = [x for w, f in forms for x in radical(f) if x and x >> m]
        self.radpoints = pts
        W2 = [f << m for f in range(1, 1 << m)]
        for x in pts:
            for f in W2:
                bf = self.form_vec(f, x)
                for w in range(0, 1 << m):
                    bw = self.form_vec(w, x) if w else [(0, frozenset())] * n
                    self.clause_or([(c1 ^ c2, v1 ^ v2) for (c1, v1), (c2, v2) in zip(bw, bf)])

    def rvar(self, b, x):
        """x in R_b, as True / False / a variable"""
        key = (b, x)
        if key in self.rcache:
            return self.rcache[key]
        vec = self.form_vec(b, x)
        lits = []
        res = None
        for c, vs in vec:
            l = self.lit(c, vs)
            if l is None:
                if c:
                    res = False
                    break
                continue
            lits.append(l)
        if res is None:
            if not lits:
                res = True
            else:
                r = self.new()
                for l in lits:
                    self.clauses.append([-r, -l])
                self.clauses.append([r] + lits)
                res = r
        self.rcache[key] = res
        return res

    def add_siderad(self, level):
        """radicals of the 30 side components: at most one per point (APN), and, for a point x in R_w (w in W_1)
        outside U_1, APN at x: B_b x != 0 for every b with a nonzero W_2 part; with level 2 also the same for points
        in R_f, f in W_2, outside U_2."""
        m, n = self.m, self.n
        self.rcache = {}
        W1 = list(range(1, 1 << m))
        W2 = [f << m for f in range(1, 1 << m)]
        for x in range(1, 1 << n):
            rs = []
            for b in W1 + W2:
                r = self.rvar(b, x)
                if r is False:
                    continue
                rs.append((b, r))
            trues = [b for b, r in rs if r is True]
            assert len(trues) <= 1
            vs = [(b, r) for b, r in rs if r is not True]
            if trues:
                for b, r in vs:
                    self.clauses.append([-r])
            else:
                for (b1, r1), (b2, r2) in itertools.combinations(vs, 2):
                    self.clauses.append([-r1, -r2])
            for b, r in vs:
                if b in W1 and x >> m:
                    others = [(w2, f) for f in W2 for w2 in [0] + W1]
                elif level >= 2 and b in W2 and x & ((1 << m) - 1):
                    others = [(w, f2) for w in W1 for f2 in [0] + W2]
                else:
                    continue
                for w2, f in others:
                    vec = self.form_vec(w2 ^ f, x)
                    cl = [-r]
                    sat = False
                    for c, vset in vec:
                        l = self.lit(c, vset)
                        if l is None:
                            if c:
                                sat = True
                                break
                            continue
                        cl.append(l)
                    if not sat:
                        self.clauses.append(cl)

    # -------------------------------------------------------------- output
    def cnf(self, cut=4):
        """pure CNF: the XORs cut into pieces of at most `cut` variables"""
        nv = self.nv
        out = list(self.clauses)
        for vs, rhs in self.xors:
            vs = list(vs)
            while len(vs) > cut:
                nv += 1
                head, vs = vs[:cut - 1], vs[cut - 1:] + [nv]
                out.extend(xor_clauses(head + [nv], 0))
            out.extend(xor_clauses(vs, rhs))
        return nv, out

    def assumptions_for(self, values):
        """unit literals pinning unknown entries: values[(j,k,l)] = bit"""
        out = []
        for key, b in values.items():
            v = self.unknown.get(key)
            if v is not None:
                out.append(v if b else -v)
            else:
                if self.const.get(key, b) != b:
                    return None              # contradicts a constant
        return out

    def decode(self, model):
        """the full configuration c_0..c_{n-1} from a model (list or set of true literals)"""
        tv = set(l for l in model if l > 0)
        n = self.n
        c = []
        for j in range(n):
            rows = [0] * n
            for k, l in pairs(n):
                cc, v = self.entry(j, k, l)
                b = cc if v is None else (1 if v in tv else 0)
                if b:
                    rows[k] |= 1 << l
                    rows[l] |= 1 << k
            c.append(tuple(rows))
        return c

    def values_of(self, c):
        """entries of a configuration as {(j,k,l): bit} over the unknowns"""
        return {(j, k, l): (c[j][k] >> l) & 1 for (j, k, l) in self.unknown}


def y_order(m):
    """the fixed order of U_2 \\ 0 used by the symmetry breaking: e_m, ..., e_{n-1}, then the rest increasing"""
    first = [1 << (m + i) for i in range(m)]
    rest = sorted(y << m for y in range(1, 1 << m) if (y << m) not in first)
    return first + rest


def u2_map(c, m):
    """f -> the y in U_2 \\ 0 with B_f y = 0, for f in W_2 \\ 0 (None if not exactly one)"""
    from p440sat_core import comp, radical
    out = {}
    for f in range(1, 1 << m):
        b = f << m
        meet = [x for x in radical(comp(c, b)) if x and x & ((1 << m) - 1) == 0]
        out[b] = meet[0] if len(meet) == 1 else None
    return out


def normalize_w2(c, m, order):
    """the same configuration in the basis of W_2 that the symmetry breaking picks (greedy through u_2)"""
    from p440sat_core import comp
    u = u2_map(c, m)
    inv = {y: f for f, y in u.items()}
    basis = []
    used = set()
    for k in range(m):
        y = next(y for y in order if y not in used)
        f = inv[y]
        basis.append(f)
        sp = [0]
        for b in basis:
            sp += [s ^ b for s in sp]
        used = {u[s] for s in sp if s}
    return list(c[:m]) + [comp(c, f) for f in basis]


def xor_clauses(vs, rhs):
    """CNF of XOR(vs) == rhs"""
    out = []
    r = len(vs)
    for bits in range(1 << r):
        if (bits.bit_count() & 1) != rhs:
            # forbid the assignment where v_i = bit i ... clause: some literal differs
            out.append([(-v if bits >> i & 1 else v) for i, v in enumerate(vs)])
    return out
