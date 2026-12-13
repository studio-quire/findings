"""My own checks of the agent's recomputation of Shittu's Proposition 5.1 (apn/shittu-dim6.md), with code that
shares nothing with its programs but the file of spaces it lists and the paper's encoding of forms (15-bit masks over
the pairs i < j in lexicographic order, (0,1) = bit 0).

  list     the list runs/shittu/dim6/spaces_through_A0.txt: every line six independent forms, A0 = 0201 among their
           span, all 63 nonzero forms of rank four (my own rank), the spans pairwise different; the forms by rank and
           the number of B with B and A0 + B of rank four; the radical multiplicities of each space; the eight
           spaces of the paper's Table B.1 are in the list
  sat [N] [--limit S]
           the column question through my general encoder (apn/shittu_dim6_sat.py, counted exactly against plain
           enumeration on small cases): the (8,6) instance with the forms of a space fixed by unit clauses.
           Asked of the three orbit representatives, the paper's eight spaces and N more drawn at random (seed 1).
           UNSAT = no first side over that space
  control  the same way of fixing the forms, where the answers are known (d = 5, n = 8): the star space V_B must give
           SAT with a first side that passes the definition; a five-space with rank-two forms that is not of that
           type must give UNSAT (the paper's Proposition 6.1, recomputed by apn/shittu_prop61.py)
Rowen (Claude Opus 5.5), 2026-12-08."""
import random, sys, time

sys.path.insert(0, 'apn')
import shittu_dim6_sat as E

LIST = 'runs/shittu/dim6/spaces_through_A0.txt'
PAIRS6 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
A0 = 0x0201
PAPER8 = [(0x0818, 0x1100, 0x2180), (0x0819, 0x1101, 0x21c4), (0x081a, 0x1101, 0x2185), (0x081b, 0x1100, 0x21c1),
          (0x081c, 0x1145, 0x21c1), (0x081d, 0x1144, 0x2185), (0x081e, 0x1144, 0x21c4), (0x081f, 0x1145, 0x2180)]
REPS = [(0x0028, 0x0201, 0x0410, 0x080c, 0x20cd, 0x4059), (0x0025, 0x0201, 0x0410, 0x0818, 0x1100, 0x2180),
        (0x0025, 0x0201, 0x0410, 0x0819, 0x1101, 0x21c4)]


def rows(f, n=6, pairs=PAIRS6):
    r = [0] * n
    for k, (i, j) in enumerate(pairs):
        if f >> k & 1:
            r[i] |= 1 << j
            r[j] |= 1 << i
    return r


def kernel(f, n=6, pairs=PAIRS6):
    """The nonzero vectors x with f(x, .) = 0."""
    r = rows(f, n, pairs)
    out = []
    for x in range(1, 1 << n):
        acc = 0
        for i in range(n):
            if x >> i & 1:
                acc ^= r[i]
        if acc == 0:
            out.append(x)
    return out


RANK = None


def rank_table():
    global RANK
    if RANK is None:
        RANK = bytearray(1 << 15)
        for f in range(1 << 15):
            k = len(kernel(f)) + 1               # 2^(6 - rank)
            RANK[f] = 6 - (k.bit_length() - 1)
    return RANK


def span(basis):
    s = [0]
    for b in basis:
        s += [x ^ b for x in s]
    return s


def read_list():
    return [tuple(int(t, 16) for t in line.split()) for line in open(LIST) if line.strip()]


def cmd_list():
    R = rank_table()
    by = [0] * 7
    for f in range(1 << 15):
        by[R[f]] += 1
    print('forms by rank:', {r: by[r] for r in (0, 2, 4, 6)})
    print('B with B and A0 + B of rank four:', sum(1 for f in range(1 << 15) if R[f] == 4 and R[f ^ A0] == 4))
    spaces = read_list()
    seen, pats = set(), {}
    for sp in spaces:
        s = span(sp)
        assert len(sp) == 6 and len(set(s)) == 64, 'not six independent forms'
        assert A0 in s, 'A0 is not in the span'
        assert all(R[f] == 4 for f in s[1:]), 'a form of another rank'
        key = frozenset(s)
        assert key not in seen, 'a space listed twice'
        seen.add(key)
        mult = {}
        for f in s[1:]:
            k = frozenset(kernel(f))
            assert len(k) == 3
            mult[k] = mult.get(k, 0) + 1
        hist = {}
        for m in mult.values():
            hist[m] = hist.get(m, 0) + 1
        pat = '+'.join(f'{c}x{m}' for m, c in sorted(hist.items()))
        pats[pat] = pats.get(pat, 0) + 1
        # every nonzero vector is in how many radicals
        cov = [0] * 64
        for k, m in mult.items():
            for x in k:
                cov[x] += m
        assert set(cov[1:]) == {3}, 'a vector not in exactly three radicals'
    print(f'{len(spaces)} lines: six independent forms each, A0 in the span, 63 forms of rank four, pairwise different spans')
    print('radicals by multiplicity (distinct radicals x forms sharing each):', pats)
    print('every nonzero vector lies in exactly three of the 63 radicals, in every space')
    for g in PAPER8:
        key = frozenset(span((0x0201, 0x0025, 0x0410) + g))
        print(f'  paper, generators 0201 0025 0410 {g[0]:04x} {g[1]:04x} {g[2]:04x}: {"in the list" if key in seen else "NOT IN THE LIST"}')
    print('total over all rank-four forms: 12288 x 18228 / 63 =', len(spaces) * by[4] // 63, '(remainder', len(spaces) * by[4] % 63, ')')


def assume_forms(AC, basis, d, pairs):
    A, _ = AC
    lits = []
    for k, f in enumerate(basis):
        for q, (i, j) in enumerate(pairs):
            v = A[k, i, j]
            lits.append(v if f >> q & 1 else -v)
    return lits


def cmd_sat(extra, limit):
    t0 = time.time()
    nv, clauses, xors, base, z, AC = E.build(8, 6)
    print(f'(8,6) instance: {nv} variables, {len(clauses)} clauses, {len(xors)} XORs, built in {time.time() - t0:.1f} s; '
          f'limit {limit:.0f} s a space', flush=True)
    spaces = read_list()
    random.seed(1)
    todo = [('orbit representative', r) for r in REPS] + [('paper', (0x0201, 0x0025, 0x0410) + g) for g in PAPER8]
    todo += [('list, random', sp) for sp in random.sample(spaces, extra)]
    tally = {}
    for what, sp in todo:
        t1 = time.time()
        # the forms as unit clauses in a solver of its own: as assumptions on one shared solver the first space
        # was still undecided after six minutes (the solver cannot simplify under assumptions)
        s = E.solver(clauses + [[lit] for lit in assume_forms(AC, sp, 6, PAIRS6)], xors, limit=limit)
        sat, sol = s.solve()
        dt = time.time() - t1
        if sat is None:
            verdict = 'LIMIT'
        elif sat:
            M = E.matrices(8, 6, sol, AC)
            verdict = 'SAT: ' + ('A FIRST SIDE' if E.is_first_side(8, 6, M) else 'model fails the definition')
        else:
            verdict = 'UNSAT'
        tally[verdict] = tally.get(verdict, 0) + 1
        print(f'  {what}: ' + ' '.join(f'{f:04x}' for f in sp) + f': {verdict} ({dt:.1f} s)', flush=True)
    print('verdicts:', tally)


def cmd_control():
    pairs5 = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    idx = {p: k for k, p in enumerate(pairs5)}
    w = lambda *ps: sum(1 << idx[p] for p in ps)
    star = (w((0, 1)), w((0, 2)), w((0, 3)), w((0, 4)), w((1, 4), (2, 3)))             # V_B of the paper's eq. (4)
    other = (w((0, 1)), w((0, 2)), w((0, 3)), w((0, 4)), w((1, 2)))                     # rank-two forms, not that type
    nv, clauses, xors, base, z, AC = E.build(8, 5)
    for name, sp, want in (('the star space V_B', star, True), ('<e0^e1, e0^e2, e0^e3, e0^e4, e1^e2>', other, False)):
        s = E.solver(clauses + [[lit] for lit in assume_forms(AC, sp, 5, pairs5)], xors)
        sat, sol = s.solve()
        if sat:
            M = E.matrices(8, 5, sol, AC)
            ok = E.is_first_side(8, 5, M)
            got = [sum(1 << idx[(i, j)] for (i, j) in pairs5 if M[k][i] >> j & 1) for k in range(5)]
            print(f'  d = 5, forms fixed to {name}: SAT; the model {"passes" if ok else "FAILS"} the definition; '
                  f'its forms are the ones assumed: {tuple(got) == tuple(sp)}; expected {"SAT" if want else "UNSAT"}')
        else:
            print(f'  d = 5, forms fixed to {name}: UNSAT; expected {"SAT" if want else "UNSAT"}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['list']:
        cmd_list()
    elif a[:1] == ['sat']:
        n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 12
        cmd_sat(n, float(a[a.index('--limit') + 1]) if '--limit' in a else 900.0)
    elif a[:1] == ['control']:
        cmd_control()
    else:
        print(__doc__)
