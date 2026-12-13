# Rechecks the numbers of the page "No quadratic APN function in dimension 8 has a 5-dimensional space of non-bent
# components" from this folder's files alone, without rerunning a search.
#   python tally.py          (Python 3.10 or later, standard library only; about ten seconds)
# One line per check: "ok" or "MISMATCH", or "pending" for what needs a run that had not ended when the folder was
# made (search A's step 3, the core.exe check), and "info" for numbers the page does not state. Then a summary, and
# the page's statements that no file here can check. Exit code 1 if anything is a MISMATCH.
# Most checks are exact arithmetic on the outputs (orbit masses, counts, totals) and comparisons between files written
# by different programs; some recompute from the definitions with code of their own (the rank census by its formula;
# the type of each pencil representative; that every stabiliser generator fixes its pencil; that every 3-space
# representative of both searches, the 164 random 5-spaces, all 48,492 of search B's decided 5-spaces and the review's
# 84 3-spaces are DDR with the stated radical points; that the review's positive controls lie in APN form spaces; the
# Knuth estimates; the random-set heuristic). Where a statement rests on output that was not kept (some of the
# review's), only the agreement of its write-up with these files is checked, and the line says so.
# Written for this folder from the page's wording and the files, sharing no code with the programs here.
# A separate Claude Opus 5.5 instance, for Rowen, 2026-12-13.
import gzip, math, os, random, re, sys, time
from collections import Counter
from fractions import Fraction

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
counts = Counter()


def say(kind, what):
    counts[kind] += 1
    print(f'{kind:<8} {what}')


def check(cond, what):
    say('ok' if cond else 'MISMATCH', what)
    return cond


def pending(what):
    say('pending', what)


def info(what):
    say('info', what)


def path(rel):
    p = os.path.join(HERE, *rel.split('/'))
    return p if os.path.exists(p) or not os.path.exists(p + '.gz') else p + '.gz'


def exists(rel):
    return os.path.exists(path(rel))


def text(rel):
    p = path(rel)
    with (gzip.open if p.endswith('.gz') else open)(p, 'rb') as f:
        return f.read().decode('utf-8', 'replace').replace('\r\n', '\n').replace('\r', '\n')


def lines(rel):
    """a file's complete lines; a last line without its line end (a file copied while a job wrote it) is left out"""
    return text(rel).split('\n')[:-1]


def log(name):
    """the lines of the (last) job log whose name ends in -<name>.log"""
    hits = sorted(f for f in os.listdir(os.path.join(HERE, 'logs')) if f.endswith(f'-{name}.log'))
    return [l for l in lines('logs/' + hits[-1]) if l] if hits else []


def says(rel, s):
    """does the write-up rel state s (line breaks read as spaces)"""
    return s in ' '.join(text(rel).split())


def fmt(n):
    return f'{n:,}'


# ---------------------------------------------------------------------------------------------------- F_2 and forms
GL = 2 ** 28
for i in range(1, 9):
    GL *= 2 ** i - 1
SP = 2 ** 16 * (2 ** 2 - 1) * (2 ** 4 - 1) * (2 ** 6 - 1) * (2 ** 8 - 1)      # |Sp(8,2)|
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]                   # bit k of a 28-bit code: the pair k


def from_code(c):
    """a 28-bit pair code as a 64-bit matrix, byte i = row i (bit 8i+j = entry (i, j))"""
    m = 0
    for k, (i, j) in enumerate(PAIRS):
        if c >> k & 1:
            m |= 1 << (8 * i + j) | 1 << (8 * j + i)
    return m


def to_code(m):
    return sum(1 << k for k, (i, j) in enumerate(PAIRS) if m >> (8 * i + j) & 1)


def transpose(m):
    """bit 8i+j to bit 8j+i (three swaps of blocks)"""
    t = (m ^ (m >> 7)) & 0x00AA00AA00AA00AA
    m ^= t ^ (t << 7)
    t = (m ^ (m >> 14)) & 0x0000CCCC0000CCCC
    m ^= t ^ (t << 14)
    t = (m ^ (m >> 28)) & 0x00000000F0F0F0F0
    return m ^ t ^ (t << 28)


def alternating(m):
    """symmetric with a zero diagonal"""
    return transpose(m) == m and not m & 0x8040201008040201


def radical(m):
    """a basis of {x : M x = 0}"""
    piv = {}                                  # pivot column -> fully reduced row
    for i in range(8):
        v = (m >> (8 * i)) & 255
        for c, r in piv.items():
            if v >> c & 1:
                v ^= r
        if v:
            c = (v & -v).bit_length() - 1
            for c2 in piv:
                if piv[c2] >> c & 1:
                    piv[c2] ^= v
            piv[c] = v
    basis = []
    for f in range(8):
        if f not in piv:
            x = 1 << f
            for c, r in piv.items():
                if r >> f & 1:
                    x |= 1 << c
            basis.append(x)
    return basis


def points(basis):
    """the nonzero vectors of the span, as a 256-bit mask"""
    pts = [0]
    for b in basis:
        pts += [p ^ b for p in pts]
    return sum(1 << p for p in set(pts)) & ~1


def rank_vectors(vs):
    lead = {}
    for v in vs:
        while v:
            h = v.bit_length() - 1
            if h not in lead:
                lead[h] = v
                break
            v ^= lead[h]
    return len(lead)


def ddr(forms):
    """(radical points, Counter of ranks) if the forms are independent and every nonzero form of their span is
    degenerate with pairwise disjoint radicals; else None"""
    span = [0]
    for f in forms:
        span += [s ^ f for s in span]
    if len(set(span)) != len(span):
        return None
    used, ranks = 0, Counter()
    for s in span[1:]:
        rb = radical(s)
        if not rb:
            return None
        p = points(rb)
        if p & used:
            return None
        used |= p
        ranks[8 - len(rb)] += 1
    return used.bit_count(), ranks


TYPES = {((4, 6, 6), 6): 0, ((4, 6, 6), 8): 1, ((6, 6, 6), 5): 2, ((6, 6, 6), 6): 3}
TNAME = ['(4,6,6; 6)', '(4,6,6; 8)', '(6,6,6; 5)', '(6,6,6; 6)']


def pencil_type(a, b):
    """(sorted ranks, dim of the span of the three radicals) of the pencil <a, b> (64-bit forms)"""
    rads = [radical(f) for f in (a, b, a ^ b)]
    return tuple(sorted(8 - len(r) for r in rads)), rank_vectors([v for r in rads for v in r])


def act(c, g):
    """f^g(x, y) = f(g x, g y) on a 28-bit code; g = the images of e_0..e_7"""
    m = from_code(c)
    rows = [(m >> (8 * i)) & 255 for i in range(8)]

    def f(x, y):
        cv = 0
        for j in range(8):
            if y >> j & 1:
                cv ^= rows[j]
        return (x & cv).bit_count() & 1
    return sum(1 << k for k, (i, j) in enumerate(PAIRS) if f(g[i], g[j]))


def selftest():
    """the helpers against brute force on random forms (a failure here says nothing about the files)"""
    rng = random.Random(1)
    for _ in range(300):
        x = rng.getrandbits(64)
        if transpose(x) != sum(1 << (8 * j + i) for i in range(8) for j in range(8) if x >> (8 * i + j) & 1):
            return False
        if alternating(x) != (all(x >> (8 * i + j) & 1 == x >> (8 * j + i) & 1 for i in range(8) for j in range(8))
                              and not any(x >> (9 * i) & 1 for i in range(8))):
            return False
        m = from_code(rng.getrandbits(28))
        rb = radical(m)
        ker = [x for x in range(256) if all(((m >> (8 * i)) & 255 & x).bit_count() % 2 == 0 for i in range(8))]
        if points(rb) != sum(1 << x for x in ker) & ~1 or rank_vectors(rb) != len(rb) or to_code(m) >> 28:
            return False
        if to_code(m) != to_code(from_code(to_code(m))) or not alternating(m):
            return False
    return True


def nalt(n, r):
    """the number of alternating n x n matrices over F_2 of rank r (r even)"""
    s, num, den = r // 2, 1, 1
    for i in range(2 * s):
        num *= 2 ** (n - i) - 1
    for i in range(1, s + 1):
        den *= 2 ** (2 * i) - 1
    assert num % den == 0
    return 2 ** (s * (s - 1)) * num // den


# ------------------------------------------------------------------------------------------- what the page states
PAGE_RANKS = {6: 149_920_960, 4: 5_622_036}
PAGE_DEGENERATE = 155_553_791
PAGE_EXT1 = {6: 42_018_816, 4: 31_252_480}
PAGE_N2 = 2_158_401_266_810_880
PAGE_STAB = [73_728, 51_840, 12_288, 3_456]
PAGE_N2T = [72_537_757_286_400, 103_164_810_362_880, 435_226_543_718_400, 1_547_472_155_443_200]
PAGE_L = [2_908_416, 2_829_600, 5_062_504, 5_015_232]
PAGE_N3 = 1_495_307_587_552_424_755_200
PAGE_N4 = 5_964_516_743_670_094_469_529_600
PAGE_N5 = 182_634_595_030_656_457_113_600
PAGE_N5_ORBITS = 34_150
PAGE_TOTAL5 = 8_259_812
PAGE_KEPT = 48_492


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')      # a console without UTF-8 still prints everything
    if not check(selftest(), 'this script\'s own F_2 routines agree with brute force on 300 random forms'):
        sys.exit('stopping: the helpers are wrong, so nothing below would mean anything')

    # ======================================================================== the rank census and the N_2 identity
    census = {r: nalt(8, r) for r in range(0, 9, 2)}
    check(sum(census.values()) == 2 ** 28 and census[8] == GL // SP,
          'rank census of Alt(8, F_2) by the classical formula: ' + ', '.join(f'rank {r}: {fmt(n)}' for r, n in census.items())
          + ' (sum 2^28; rank 8 = |GL(8,2)| / |Sp(8,2)|)')
    deg = census[2] + census[4] + census[6]
    check(census[6] == PAGE_RANKS[6] and census[4] == PAGE_RANKS[4] and deg == PAGE_DEGENERATE == 2 ** 28 - 1 - GL // SP,
          f'the page\'s census: {fmt(census[6])} forms of rank 6, {fmt(census[4])} of rank 4, {fmt(deg)} degenerate '
          '(= 2^28 - 1 - |GL|/|Sp|) in 3 orbits (ranks 2, 4, 6)')
    est = []
    for l in lines('runs/m5/est300.txt'):
        head, prof, forms = l.split('|')
        h, p = head.split(), prof.split()
        est.append((int(h[0]), [int(x) for x in h[1:6]], {p[i]: int(p[i + 1]) for i in range(0, len(p), 2)},
                    [int(x, 16) for x in forms.split()]))
    check(len(est) == 300 and all(e[1][0] == deg for e in est),
          f'Knuth\'s chains (runs/m5/est300.txt): 300 chains, each starting from the {fmt(deg)} degenerate forms')
    pen = {}
    gens = {t: [] for t in range(4)}
    for l in lines('runs/m5a/pencils.txt'):
        a = l.split()
        if a and a[0] == 'PENCIL':
            pen[int(a[1])] = dict(a=int(a[2], 16), b=int(a[3], 16), stab=int(a[4]), n2=int(a[5]), e6=int(a[6]), e4=int(a[7]))
        elif a and a[0] == 'GEN':
            gens[int(a[1])].append(int(a[2], 16))
    e6, e4 = sum(p['e6'] for p in pen.values()), sum(p['e4'] for p in pen.values())
    lg = log('m5-est')
    check(e6 == PAGE_EXT1[6] and e4 == PAGE_EXT1[4] and 'ext_1 for rank 6: 42018816' in lg and 'ext_1 for rank 4: 31252480' in lg
          and {e[1][1] for e in est} <= {e6, e4},
          f'DDR pencils through one form: {fmt(e6)} for a rank-6 form, {fmt(e4)} for a rank-4 form (search A\'s pencil '
          'scan, by type, summed; the same as m5_count\'s, in its log and in every chain)')
    check('ext_1 for rank 2: 0' in lg, 'a form of rank 2 lies in no DDR pencil (m5_count\'s log: ext_1 for rank 2 is 0)')
    lp = log('m5a-pencils')
    nottype = [l for l in lp if l.startswith(('rank 6 start', 'rank 4 start'))]
    check(len(nottype) == 2 and all(l.split('(the last')[0].split()[-1] == '0' for l in nottype)
          and any('extensions of no type: 0 + 0' in l for l in lp),
          'no DDR pencil outside the four types (search A\'s log: none from either start), so none holds a rank-2 form '
          'or two rank-4 forms')
    n2x3 = PAGE_RANKS[6] * e6 + PAGE_RANKS[4] * e4
    check(n2x3 % 3 == 0 and n2x3 // 3 == PAGE_N2,
          f'N_2 = (149,920,960 x 42,018,816 + 5,622,036 x 31,252,480) / 3 = {fmt(n2x3 // 3)}, the page\'s total')

    # ======================================================================== the four pencil types and stabilisers
    check(sorted(pen) == [0, 1, 2, 3], 'search A\'s pencils.txt: four pencil types')
    for t in range(4):
        p = pen[t]
        x = PAGE_RANKS[6] * p['e6'] + PAGE_RANKS[4] * p['e4']
        a, b = from_code(p['a']), from_code(p['b'])
        ty = pencil_type(a, b)
        check(x % 3 == 0 and x // 3 == p['n2'] == PAGE_N2T[t] and GL % p['stab'] == 0 and GL // p['stab'] == p['n2']
              and p['stab'] == PAGE_STAB[t] and TYPES.get(ty) == t and ddr([a, b]) is not None,
              f'type {TNAME[t]}: {fmt(p["e6"])} + {fmt(p["e4"])} pencils through a rank-6 / rank-4 form give '
              f'N_2 = {fmt(p["n2"])} = |GL(8,2)| / {fmt(p["stab"])}, so one orbit; the representative recomputed here is '
              'DR, of that type')
        moved = [g for g in gens[t] if rank_vectors([g >> (8 * j) & 255 for j in range(8)]) != 8
                 or {act(c, [g >> (8 * j) & 255 for j in range(8)]) for c in (p['a'], p['b'], p['a'] ^ p['b'])}
                 != {p['a'], p['b'], p['a'] ^ p['b']}]
        check(gens[t] and not moved, f'type {TNAME[t]}: each of the {len(gens[t])} generators that search A\'s union-find '
              'used is invertible and maps the pencil onto itself (recomputed here)')
    check(sum(p['n2'] for p in pen.values()) == PAGE_N2, 'the four types\' N_2 add up to the total')
    bp = {}
    for l in lines('runs/m5b/pencils.txt'):
        a = l.split()
        bp[int(a[0])] = (tuple(int(x) for x in a[1:4]), int(a[4]), int(a[5]), int(a[6]), int(a[7], 16), int(a[8], 16))
    okb = sorted(bp) == [0, 1, 2, 3]
    for t, (rk, sp, n2, st, a, b) in bp.items():
        ty = pencil_type(a, b)
        okb &= alternating(a) and alternating(b) and ty == (rk, sp) and TYPES.get(ty) == t and n2 == pen[t]['n2'] \
            and st == pen[t]['stab'] and ddr([a, b]) is not None
    check(okb, 'search B\'s pencil types (its own representatives, recomputed here): the same four types, N_2 and '
          'stabiliser orders')
    rv = 'apn/review-m5.md'
    check(says(rv, '967,680 / 1,376,256 / 8,709,120 / 30,965,760, none other') and
          says(rv, '12,902,400 / 18,350,080 / 0 / 0, none other') and
          [pen[t]['e6'] for t in range(4)] == [967680, 1376256, 8709120, 30965760] and
          [pen[t]['e4'] for t in range(4)] == [12902400, 18350080, 0, 0],
          'the review\'s write-up states the same pencil counts by type from its own program (that run\'s output is not '
          'among the files)')

    # ======================================================================== 3-spaces: N_3 and search A's cover
    b3 = {'B3': [], 'L': {}, 'STAB': []}
    for l in lines('runs/m5a/b3.txt'):
        a = l.split()
        if a and a[0] == 'B3':
            b3['B3'].append((int(a[1]), int(a[2], 16), int(a[3], 16), int(a[4], 16), int(a[5])))
        elif a and a[0] == 'L':
            b3['L'][int(a[1])] = int(a[2])
        elif a and a[0] == 'STAB':
            b3['STAB'].append((int(a[1]), int(a[2]), int(a[3])))
    L = [b3['L'].get(t) for t in range(4)]
    lc = log('m5a-cover3')
    cov = [re.match(r'type (\d) \S+: (\d+) DDR 3-spaces over the rep, (\d+) classes under \d+ generators, (\d+) kept', l)
           for l in lc]
    cov = [tuple(int(x) for x in m.groups()) for m in cov if m]
    check(L == PAGE_L and [c[1] for c in sorted(cov)] == PAGE_L,
          'DDR 3-spaces over each pencil representative (search A\'s scans of 2^26 cosets): ' + ' / '.join(map(fmt, L)))
    bk = [l.split() for l in lines('runs/m5b/lev3_buckets.txt')]
    bL = [sum(int(r[3 + t]) for r in bk) for t in range(4)]
    check(bL == PAGE_L, 'search B\'s scans over its own pencil representatives give the same four counts (its 320 '
          'buckets\' counts by type, summed)')
    check(says(rv, '2,908,416 / 2,829,600 / 5,062,504 / 5,015,232'),
          'the review\'s write-up states the same four counts from its own program and pencils (that run\'s output is not '
          'among the files)')
    e2 = Counter(e[1][2] for e in est if e[1][2])
    check(set(e2) <= set(PAGE_L), 'every 3-space count met in Knuth\'s chains (m5_count, a fourth program) is one of the '
          'four: ' + ', '.join(f'{fmt(v)} x{n}' for v, n in sorted(e2.items())))
    n3x7 = sum(pen[t]['n2'] * (L[t] or 0) for t in range(4))
    N3 = n3x7 // 7
    check(n3x7 % 7 == 0 and N3 == PAGE_N3, f'N_3 = sum N_2(t) |L(P_t)| / 7 = {fmt(N3)} (search A\'s files), the page\'s')
    kept = Counter(r[0] for r in b3['B3'])
    cls = ' / '.join(fmt(c[2]) for c in sorted(cov))
    check(len(b3['B3']) == 902 and len(cov) == 4 and [kept[t] for t in range(4)] == [c[3] for c in sorted(cov)],
          'search A keeps 902 classes (least type), ' + ' / '.join(str(kept[t]) for t in range(4)) + ' by type, as its log '
          f'says, of the {cls} classes into which the pencils\' stabilisers split the 3-spaces over them (its log)')
    st = b3['STAB']
    w902 = sum((Fraction(GL // s, m) for _, s, m in st), Fraction(0))
    check(len(st) == 902 and [i for i, _, _ in st] == list(range(902)) and all(GL % s == 0 and m > 0 for _, s, m in st)
          and w902 == N3, 'the 902 weigh exactly N_3: sum of |GL(8,2)| / |Aut(B)| / m, m the number of Aut(B)-orbits on '
          'B\'s pencils of the least type (m from 1 to ' + str(max(m for _, _, m in st)) + ')')
    sr = [tuple(int(x) for x in l.split()[1:]) for l in lines('runs/m5a/stabs_rad.txt') if l.startswith('STAB')]
    check(sr == st, 'the 902 stabilisers (and m) computed a second time (m5a stabs, in a basis of radical points): '
          'identical on all 902')
    bu = {'B3': [], 'L': {}, 'STAB': []}
    for l in lines('runs/m5a/b3u.txt'):
        a = l.split()
        if a and a[0] == 'B3':
            bu['B3'].append((int(a[1]), int(a[2], 16), int(a[3], 16), int(a[4], 16), int(a[5])))
        elif a and a[0] == 'L':
            bu['L'][int(a[1])] = int(a[2])
        elif a and a[0] == 'STAB':
            bu['STAB'].append((int(a[1]), int(a[2]), int(a[3])))
    A3 = bu['B3']
    astab = [s for _, s, _ in sorted(bu['STAB'])]
    w417 = sum(GL // s for s in astab)
    check(len(A3) == 417 and [i for i, _, _ in bu['STAB']] == list(range(417)) and all(m == 1 for _, _, m in bu['STAB'])
          and w417 == N3 and all(GL % s == 0 for s in astab) and bu['L'] == b3['L'],
          f'search A\'s 417 orbits (b3u.txt): their sizes |GL(8,2)| / |Aut| add up to exactly N_3, every m = 1')
    from902 = Counter((r[:4], s) for r, (_, s, _) in zip(b3['B3'], st))
    check(Counter((r[:4], s) for r, s in zip(A3, astab)) <= from902,
          'each of the 417 is one of the 902, with the same stabiliser')
    lt = Counter(r[0] for r in A3)
    info('search A\'s 417 by least pencil type: ' + ' / '.join(str(lt[t]) for t in range(4)))
    bad, arad = 0, Counter()
    for t, a, b, c, _ in A3:
        f = [from_code(a), from_code(b), from_code(c)]
        d = ddr(f)
        e = [f[0], f[1], f[0] ^ f[1], f[2], f[0] ^ f[2], f[1] ^ f[2], f[0] ^ f[1] ^ f[2]]
        types = {TYPES.get(pencil_type(e[i], e[j])) for i in range(7) for j in range(i + 1, 7)}
        if d is None or (a, b) != (pen[t]['a'], pen[t]['b']) or None in types or min(types) != t:
            bad += 1
        else:
            arad[d[0]] += 1
    check(bad == 0, 'every one of search A\'s 417 representatives, recomputed here: a DDR 3-space through its pencil '
          'representative, every pencil in it of one of the four types, the least of them its stated type')

    # ======================================================================== search B's level 3
    stat = Counter(r[-1] for r in bk)
    bsize = {}
    okz = True
    for r in bk:
        x = sum(bp[t][2] * int(r[3 + t]) for t in range(4))
        okz &= x % 7 == 0 and x // 7 == int(r[7])
        bsize[int(r[0])] = int(r[7])
    check(len(bk) == 320 and stat == {'OK': 320} and okz and sum(bsize.values()) == N3,
          'search B\'s 320 buckets: each size is (1/7) sum_t N_2(t) x (its 3-spaces over P_t), with its own N_2, and they '
          'add up to N_3')
    reps = [l.split() for l in lines('runs/m5b/lev3_reps.txt')]
    mass, nrep = Counter(), Counter()
    for r in reps:
        mass[int(r[1])] += int(r[3])
        nrep[int(r[1])] += 1
    check(len(reps) == 417 and all(int(r[3]) * int(r[2]) == GL for r in reps)
          and all(mass[b] == bsize[b] for b in bsize) and all(nrep[int(r[0])] == int(r[8]) for r in bk)
          and sum(GL // int(r[2]) for r in reps) == N3,
          'search B\'s 417 representatives: in each of the 320 buckets their orbit sizes add up to exactly its size, '
          'so to exactly N_3 in all')
    o3 = [l.split() for l in lines('runs/m5b/orbits3.txt') if l.strip() and not l.startswith('#')]
    byid = {int(r[0]): r for r in reps}
    check(len(o3) == 417 and sorted(int(r[4]) for r in o3) == list(range(417)) and
          all(byid[int(r[4])][2] == r[0] and int(byid[int(r[4])][1]) == int(r[5]) and byid[int(r[4])][4:7] == r[6:9]
              for r in o3),
          'orbits3.txt has the same 417 representatives (stabiliser, bucket, forms) as lev3_reps.txt')
    bad, brad = 0, Counter()
    for r in o3:
        f = [int(x, 16) for x in r[6:9]]
        d = ddr(f) if all(alternating(x) for x in f) else None
        if d is None or d[0] != int(r[3]):
            bad += 1
        else:
            brad[d[0]] += 1
    check(bad == 0, 'every one of search B\'s 417 representatives, recomputed here: a DDR 3-space with the radical '
          'points its table states (' + ', '.join(f'{v}: {n}' for v, n in sorted(brad.items())) + ')')
    bst = [int(r[0]) for r in o3]
    info(f'search B\'s 417: {bst.count(1)} with trivial stabiliser, the largest {max(bst)}')

    # ======================================================================== A against B, orbit by orbit
    check(Counter(astab) == Counter(bst), 'the 417 stabiliser orders: the same multiset in both searches')
    check(arad == brad, 'the 417 radical-point counts (21: all forms rank 6, 33: one rank 4), recomputed here from both '
          'searches\' representatives: the same multiset')
    rows_b = Counter((int(r[0]), int(r[1]), int(r[2])) for r in o3)
    tot_b = sum(int(r[2]) for r in o3)
    check(tot_b == PAGE_TOTAL5, f'search B\'s table: {fmt(tot_b)} DDR 5-spaces over the 417 representatives in all')
    # search A's step 3
    keys = ('type', 'L', 'n5', 'decided', 'unsat', 'solids_not_apn', 'APN', 'big', 'invalid', 'notddr', 'badme', 'hash', 'sec')
    rep_a, notes, starts, cut, other = {}, [], [], [], []
    for l in lines('runs/m5a/out5.txt'):
        a = l.split()
        if not a:
            continue
        if a[0] == 'REP':
            if len(a) != 2 + 2 * len(keys) or tuple(a[2::2]) != keys:
                cut.append(l)                         # a line cut short by a power failure: not a finished one
                continue
            d = {k: (a[i + 1] if k == 'hash' else float(a[i + 1]) if k == 'sec' else int(a[i + 1]))
                 for i, k in zip(range(2, len(a), 2), keys)}
            r = int(a[1])
            if r in rep_a and {k: v for k, v in rep_a[r].items() if k != 'sec'} != {k: v for k, v in d.items() if k != 'sec'}:
                other.append(f'two different REP lines for representative {r}')
            rep_a[r] = d
        elif a[0] == 'NOTE':
            notes.append(l)
        elif l.startswith('# start'):
            starts.append(l)
        else:
            other.append(l)
    check(starts and all('decider control passed' in s and 'every 5-space decided' in s for s in starts),
          f'search A\'s step 3: at each of its {len(starts)} start(s) the decider found the planted extension in x^3\'s '
          'form space (its positive control) and the run decides every 5-space')
    check(not other and all(0 <= r < 417 and rep_a[r]['type'] == A3[r][0] for r in rep_a),
          f'out5.txt: only start lines, NOTE lines and REP lines of the 417 representatives, each with its type')
    if cut:
        info(f'out5.txt: {len(cut)} REP line(s) cut short (not counted as done)')
    done = len(rep_a)
    plain = all(d['decided'] == d['n5'] == d['unsat'] and all(d[k] == 0 for k in keys[5:11]) for d in rep_a.values())
    n5a = sum(d['n5'] for d in rep_a.values())
    check(plain and not notes, f'search A: every decision plain UNSAT{"" if done == 417 else " so far"}: {done} of 417 '
          f'representatives, {fmt(n5a)} DDR 5-spaces, all decided, no NOTE line, none failing the DDR recheck')
    hours = sum(d['sec'] for d in rep_a.values()) / 3600
    rows_a = Counter((astab[r], d['L'], d['n5']) for r, d in rep_a.items() if 0 <= r < 417)
    check(not (rows_a - rows_b), f'search A against search B: each of A\'s {done} finished rows (|Aut|, number of DDR '
          '4-spaces, number of DDR 5-spaces) is a row of B\'s table, as a sub-multiset')
    complete = done == 417
    if complete:
        check(rows_a == rows_b, 'search A\'s 417 rows and search B\'s are the same multiset')
        check(n5a == PAGE_TOTAL5, f'search A decided {fmt(n5a)} DDR 5-spaces, the page\'s 8,259,812')
        info(f'search A\'s step 3 took {hours:,.1f} thread-hours (the sum of its REP lines\' seconds, the number the '
             'page leaves open)')
    else:
        pending(f'search A\'s step 3 is incomplete ({done} of 417 representatives, {417 - done} to go): its rows against '
                f'B\'s as a whole multiset, its total ({fmt(n5a)} so far) against 8,259,812, the thread-hours '
                f'({hours:,.1f} so far) and its N_4 and N_5')
    # the review's spot counts
    o3rows = {(int(r[0]), int(r[1]), int(r[2])) for r in o3}
    rv_spots = all(x in o3rows for x in [(1, 18525, 394), (1536, 117248, 104448), (1344, 118272, 149184)])
    rv_text = says(rv, '18,525 / 394') and says(rv, '117,248 / 104,448; 118,272 / 149,184') and \
        says(rv, '29,452 / 1,356; 60,862 / 18,791')
    a_spot = [(r, rep_a[r]['L'], rep_a[r]['n5']) for r in (0, 101) if r in rep_a]
    check(rv_text and rv_spots and any(x[1:] == (29452, 1356) for x in rows_b) and any(x[1:] == (60862, 18791) for x in rows_b)
          and all(x in ((0, 29452, 1356), (101, 60862, 18791)) for x in a_spot),
          'the review\'s counts over five representatives, as its write-up states them, agree with both searches\' files '
          f'(B\'s rep 69 and its two largest stabilisers; A\'s reps 0 and 101, of which A\'s out5.txt has {len(a_spot)})')

    # ======================================================================== N_4 and N_5
    l5 = {}
    oklev = True
    for r in range(417):
        R = None
        ws, mh, done5, errs = [], Counter(), None, 0
        for l in lines(f'runs/m5b/l5/r{r:03d}.txt'):
            a = l.split()
            if not a:
                continue
            if a[0] == 'R':
                R = a
            elif a[0] == 'W':
                ws.append(a)
            elif a[0] == 'MHIST':
                mh = Counter({int(x.split(':')[0]): int(x.split(':')[1]) for x in a[1:]})
            elif a[0] == 'DONE':
                done5 = dict(zip(a[2::2], a[3::2]))
            else:
                errs += 1
        l5[r] = dict(R=R, W=ws, MH=mh, D=done5)
        rr = byid[r]
        oklev &= bool(R and done5) and not errs and int(R[1]) == r and R[3] == rr[1] and R[7] == rr[2] \
            and int(R[9]) == int(rr[3]) and int(done5['kept']) == len(ws) == sum(mh.values()) \
            and Counter(int(w[6]) for w in ws) == mh and all(w[1:4] == rr[4:7] for w in ws)
    ob = {int(r[4]): r for r in o3}
    check(oklev, 'search B\'s level-5 files: one per representative, each finished (DONE), its kept 5-spaces all over the '
          'representative, their m as in its histogram')
    check(all(int(l5[r]['D']['E3']) == int(ob[r][1]) and int(l5[r]['D']['planes_all']) == int(ob[r][2]) for r in range(417)),
          'its table\'s counts of DDR 4- and 5-spaces over each representative are those of the level-5 files')
    orb = {r: GL // int(ob[r][0]) for r in range(417)}
    n4x = sum(orb[r] * int(ob[r][1]) for r in range(417))
    n5x = sum(orb[r] * int(ob[r][2]) for r in range(417))
    check(n4x % 15 == 0 and n4x // 15 == PAGE_N4, f'N_4 = sum |orbit(R)| x (DDR 4-spaces over R) / 15 = {fmt(n4x // 15)}, '
          'the page\'s (search B\'s files)')
    check(n5x % 155 == 0 and n5x // 155 == PAGE_N5, f'N_5 = sum |orbit(R)| x (DDR 5-spaces over R) / 155 = '
          f'{fmt(n5x // 155)}, the page\'s (search B\'s files)')
    n5w = sum((Fraction(orb[r], int(w[6])) for r in range(417) for w in l5[r]['W']), Fraction(0))
    nk = sum(len(l5[r]['W']) for r in range(417))
    check(n5w == PAGE_N5, f'N_5 again from the {fmt(nk)} kept 5-spaces alone, each weighted 1/m: '
          f'{fmt(n5w.numerator) if n5w.denominator == 1 else n5w}, exactly the same')
    if complete:
        a4 = sum(GL // astab[r] * rep_a[r]['L'] for r in range(417))
        a5 = sum(GL // astab[r] * rep_a[r]['n5'] for r in range(417))
        check(a4 % 15 == 0 and a4 // 15 == PAGE_N4 and a5 % 155 == 0 and a5 // 155 == PAGE_N5,
              'N_4 and N_5 a third way, from search A\'s files: the same')
    n5o = Fraction(n5x // 155, GL)
    check(math.ceil(n5o) == PAGE_N5_ORBITS, f'N_5 / |GL(8,2)| = {float(n5o):,.2f}: at least 34,150 orbits of DDR 5-spaces')
    flags, okk, zs = 1, True, []
    exact = {2: n2x3 // 3, 3: N3, 4: n4x // 15, 5: n5x // 155}
    for k in range(1, 6):
        flags *= 2 ** k - 1
        xs = [math.prod(e[1][:k]) for e in est]
        mean = Fraction(sum(xs), len(xs))
        if k == 1:
            okk &= mean == deg
            continue
        se = math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) / flags
        z = float((exact[k] - mean / flags) / Fraction(se))
        zs.append(f'N_{k} {z:+.2f}')
        okk &= abs(z) < 0.5
    check(okk, 'the Knuth estimates from the 300 chains are within half a standard error of the exact counts at every '
          'level (' + ', '.join(zs) + ' standard errors)')

    # ======================================================================== decisions
    dec, okd, extra = {}, True, []
    for r in range(417):
        ds, dn = [], None
        for l in lines(f'runs/m5b/dec/d{r:03d}.txt'):
            a = l.split()
            if not a:
                continue
            if a[0] == 'DONE':
                dn = a
            elif a[0].isdigit() and len(a) == 7:
                ds.append((int(a[0]), int(a[1]), int(a[2]), int(a[3]), int(a[4]), int(a[5]), float(a[6])))
            else:
                extra.append(f'd{r:03d}: {l}')        # INVALID or EXTENDS lines
        dec[r] = ds
        okd &= dn is not None and int(dn[1]) == r and int(dn[3]) == len(ds) == len(l5[r]['W']) and dn[5] == dn[7] == dn[9] \
            == '0' and [d[0] for d in ds] == list(range(len(ds)))
    alld = [d for r in range(417) for d in dec[r]]
    check(okd and not extra, 'search B\'s decision files: one per representative, finished, one decision for each kept '
          '5-space, no INVALID or EXTENDS line')
    check(len(alld) == PAGE_KEPT and all(d[4] == 0 and d[5] == 0 for d in alld) and
          any('# 48492 decided, 0 extensions' in l for l in log('m5b-dec')),
          f'search B: {fmt(len(alld))} decisions, every one plain UNSAT (no 3-dim subspace inside A6, so the direct test '
          'of W + T never ran), as its log says')
    rp = Counter(d[1] for d in alld)
    check(set(rp) == {93, 105}, f'every space search B decided has 93 radical points ({fmt(rp[93])}, all 31 forms of rank '
          f'6) or 105 ({fmt(rp[105])}, one form of rank 4)')
    a6 = [d[2] for d in alld]
    pl = [d[3] for d in alld]
    ma6, mpl = sum(a6) / len(a6), sum(pl) / len(pl)
    check(min(a6) == 432 and max(a6) == 1817 and round(ma6) == 1291,
          f'|A6| over search B\'s 48,492: {min(a6)} to {fmt(max(a6))}, mean {ma6:,.1f} (the page: 432 to 1,817, mean 1,291)')
    check(max(pl) == 70 and round(mpl, 1) == 20.5,
          f'2-dim subspaces in A6 u {{0}}: at most {max(pl)}, mean {mpl:.2f} (the page: at most 70, mean 20.5)')
    top4 = sorted(alld, key=lambda d: -d[3])[:4]
    check([d[3] for d in top4] == [70, 70, 58, 54] and [d[2] for d in top4[:2]] == [1666, 1666]
          and says(rv, '1,666 / 70 planes twice, 58, 54'),
          'search B\'s four nearest misses have 70, 70, 58 and 54 planes (|A6| 1,666 for the two with 70), as the review '
          'states')
    n = 2 ** 23 - 1
    pd = ma6 / n
    e_pl = n * (n - 1) / 6 * pd ** 3
    e_so = n * (n - 1) * (n - 3) / 168 * pd ** 7
    check(round(e_pl, -1) == 40 and round(math.log10(e_so)) == -8,
          f'a random set of {ma6:,.0f} of the 2^23 - 1 nonzero cosets would hold about {e_pl:.1f} planes and '
          f'{e_so:.1e} 3-dimensional subspaces (the page: about 40 and about 10^-8)')
    bad, rp2 = 0, Counter()
    for r in range(417):
        for i, w in enumerate(l5[r]['W']):
            f = [int(x, 16) for x in w[1:6]]
            d = ddr(f) if all(alternating(x) for x in f) else None
            if d is None or i >= len(dec[r]) or d[0] != dec[r][i][1]:
                bad += 1
            else:
                rp2[d[0]] += 1
    check(bad == 0 and rp2 == rp, f'every one of search B\'s {fmt(sum(rp2.values()))} decided 5-spaces, recomputed here: '
          'a DDR 5-space (31 degenerate forms, radicals pairwise disjoint) with the radical points its decision file states')
    info(f'search B\'s level 5: {sum(1 for r in range(417) if l5[r]["D"]["pruned"] == l5[r]["D"]["E3"])} representatives '
         f'with every extension dropped by the anchor rule, {sum(1 for r in range(417) if l5[r]["W"])} with kept 5-spaces; '
         'm took the values ' + ', '.join(map(str, sorted({m for r in range(417) for m in l5[r]['MH']}))))

    # ======================================================================== the 164 random spaces, the deciders
    samples = [e for e in est if e[3]]
    sd = {}
    okp = len(samples) == 164
    for ch, _, prof, f in samples:
        d = ddr(f) if len(f) == 5 and all(alternating(x) for x in f) else None
        okp &= d is not None and d[1].get(6, 0) == prof['r6'] and d[1].get(4, 0) == prof['r4'] and prof['r2'] == 0
        sd[ch] = d[0] if d else None
    prof = Counter((p['r6'], p['r4']) for _, _, p, _ in samples)
    check(okp, f'Knuth\'s chains reached 164 random DDR 5-spaces, each recomputed here: DDR, with the rank profile the '
          f'chain file states ({prof[(31, 0)]} with all forms of rank 6, {prof[(30, 1)]} with one of rank 4)')

    def dec_file(rel, pat, idx=0):
        out = {}
        for l in lines(rel):
            m = re.match(pat, l)
            if m:
                g = m.groups()
                out[int(g[idx])] = tuple(int(x) for x in g[idx + 1:idx + 5]) + (float(g[-1]),)
        return out
    num = r'(\d+)'
    deciders = {
        'search A\'s (dec_mine)': dec_file('runs/m5/dec_mine.txt', rf'{num} radpts {num} A6 {num} planes {num} solids {num} res 0 ([\d.]+) ms'),
        'the consult\'s (m5f_dec)': dec_file('runs/m5f/dec_samples.txt', rf'{num} radpts {num} A6 {num} planes {num} solids {num} UNSAT ([\d.]+) ms'),
        'the consult\'s numpy prototype': dec_file('runs/m5f/a6_samples.txt', rf'{num} radpts {num} A6 {num} planes {num} solids\(x mult\) {num} ([\d.]+)s'),
        'search B\'s (m5b_dec)': dec_file('runs/m5b/dec_est300.txt', rf'\d+:{num} radpts {num} A6 {num} planes {num} solids {num} ext 0 ([\d.]+) ms'),
        'search B\'s run of the consult\'s': dec_file('runs/m5b/fable_est300.txt', rf'{num} radpts {num} A6 {num} planes {num} solids {num} UNSAT ([\d.]+) ms'),
    }
    ref = deciders['search A\'s (dec_mine)']
    same = all(len(v) == 164 and set(v) == set(sd) and all(v[c][:3] == ref[c][:3] and v[c][3] == 0 for c in v)
               for v in deciders.values())
    check(same and all(ref[c][0] == sd[c] for c in sd),
          'the deciders agree on all 164 (radical points, |A6|, planes, no 3-dim subspace; all UNSAT): ' +
          ', '.join(deciders) + '; the radical points as recomputed here')
    ms = {k: sum(v[c][4] for c in v) / len(v) for k, v in deciders.items() if k != 'the consult\'s numpy prototype'}
    check(all(round(x, -1) == 30 for x in ms.values()),
          'one decision takes about 30 ms: mean ' + ', '.join(f'{x:.1f} ms ({k})' for k, x in ms.items()))
    ce = [l for l in lines('runs/m5b/check_est300.txt') if l.startswith('sample')]
    check(len(ce) == 164 and all(l.endswith('contains R yes, in kept list yes (m agrees)') for l in ce)
          and lines('runs/m5b/check_est300.txt')[-1] == '# 164 samples, 164 found in the kept lists, 164 with m agreeing',
          'end to end: each of the 164, moved onto the representative of its top 3-subspace, is in search B\'s kept list '
          'there, with the same m')
    cs = {int(l.split()[0]): l.split() for l in lines('runs/m5/core_samples.txt')}
    r4 = {ch: p['r4'] for ch, _, p, _ in samples}
    g5 = Counter((int(v[4]), r4.get(c)) for c, v in cs.items())
    check(set(cs) == set(sd) and sum(v[1] == 'UNSAT' for v in cs.values()) == 163 and cs.get(159, [0, 0])[1] == 'cap',
          'core.exe on the 164: 163 UNSAT; chain 159 reached its node cap from the default forced point')
    rs = lines('runs/m5/s159_restarts.txt')
    check(len(rs) == 4 and rs[0] == 'a0=-1: cap'
          and all(l.startswith(f'a0={a}: iter 0 subset 379 -> core') for l, a in zip(rs[1:], (32, 44, 65))),
          'core.exe on chain 159 again: the default forced point reaches the cap, and each of a0 = 32, 44, 65 decides '
          'it (a first solve on the whole set ends without SAT)')
    ee = lines('runs/m5a/e2e.txt')
    check(ee[-1] == 'e2e: 164 samples, 164 covered and accepted, 0 without an isomorphic representative, 0 not '
          'accepted, 0 invariant mismatches',
          'search A\'s end-to-end test: each of the 164 reaches a kept 3-space representative through its least '
          '3-subspace (an isomorphism, each map checked) and is accepted there under the rule it built and did not use')
    info('core.exe\'s isotropic planes G5: ' + ', '.join(f'{g} on the {n} samples with {k} form(s) of rank 4' for (g, k), n
                                                           in sorted(g5.items())) + ' (379 + 16 n4)')
    # core.exe on 2,000 of search B's decided spaces
    cc = []
    for l in lines('runs/m5/core_check.txt'):
        m = re.match(r'r(\d{3})\.(\d+) planes (\d+) (SAT|UNSAT|UNDECIDED)(?: a0 (-?\d+))?$', l)
        cc.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)) if m else None)
    allw = sorted([(d[3], f'r{r:03d}.{d[0]}') for r in range(417) for d in dec[r]], key=lambda t: -t[0])
    top, rest = allw[:200], allw[200:]
    random.Random(13).shuffle(rest)
    want = [t for _, t in top + rest[:1800]]
    tags = [f'r{c[0]:03d}.{c[1]}' for c in cc if c]
    realp = all(c and c[0] in dec and c[1] < len(dec[c[0]]) and dec[c[0]][c[1]][3] == c[2] for c in cc)
    check(realp and len(set(tags)) == len(tags) and tags[:200] == want[:len(tags[:200])],
          f'the core.exe check: each line names one of search B\'s decided spaces with its number of planes, none twice, '
          'and the first 200 are the 200 nearest misses (the most planes)')
    if tags[200:]:
        info('its other lines follow the script\'s seeded draw, replayed here: ' +
             ('yes' if tags[200:] == want[200:len(tags)] else 'no (another Python\'s random module?)'))
    unsat = sum(1 for c in cc if c and c[3] == 'UNSAT')
    check(unsat == len(cc), f'core.exe, a different algorithm, finds every one UNSAT{" so far" if len(cc) < 2000 else ""} '
          f'({fmt(unsat)} of {fmt(len(cc))})')
    if len(cc) < 2000:
        pending(f'the core.exe check is incomplete ({fmt(len(cc))} of 2,000 lines): the page\'s "(all UNSAT)"')
    else:
        check(len(cc) == 2000, 'the core.exe check covered 2,000 of search B\'s decided spaces, the 200 nearest misses '
              'among them')

    # ======================================================================== the review's files
    rvd = 'runs/review-m5'
    if not exists(f'{rvd}/rv_est300.txt'):
        info('the review\'s scratch files are not here, so its recomputations rest on its write-up alone')
        return finish()
    pat = r'(\d+) radpts (\d+) A6 (\d+) planes (\d+) solids (\d+) ext (\d+)$'

    def rv_out(rel):
        out = {}
        for l in lines(rel):
            m = re.match(pat, l)
            if m:
                g = [int(x) for x in m.groups()]
                out[g[0]] = tuple(g[1:])
        return out

    def tagged(rel):
        out = []
        for l in lines(rel):
            tag, _, forms = l.partition('|')
            m = re.match(r'r(\d+)\.(\d+)$', tag.strip())
            r, i = (int(m.group(1)), int(m.group(2))) if m else (-1, -1)
            out.append((r, i, forms.split(), r in dec and i < len(dec[r]) and
                        [x.lower() for x in forms.split()] == [x.lower() for x in l5[r]['W'][i][1:6]]))
        return out
    rve = {est[k - 1][0]: v for k, v in rv_out(f'{rvd}/rv_est300.txt').items() if 0 < k <= len(est)}
    check(len(rve) == 164 and set(rve) == set(sd) and all(rve[c][:3] == ref[c][:3] and rve[c][3:] == (0, 0) for c in rve),
          'the review\'s decider, which computes every radical of every coset instead of the extension test, gives the same '
          'radical points, |A6| and planes on all 164, and no 3-dim subspace (runs/review-m5/, from its scratch folder)')
    b300, rvb = tagged(f'{rvd}/b300.txt'), rv_out(f'{rvd}/rv_b300.txt')
    okb3 = len(b300) == 300 == len(rvb) and len({(r, i) for r, i, _, _ in b300}) == 300
    for k, (r, i, _, real) in enumerate(b300, 1):
        okb3 &= real and k in rvb and rvb[k][:3] == dec[r][i][1:4] and rvb[k][3:] == (0, 0)
    n93 = sum(1 for v in rvb.values() if v[0] == 93)
    check(okb3 and n93 == 291 and says(rv, '291 with 93 points, 9 with 105'),
          'the same decider on 300 of search B\'s decided spaces (each one of its level-5 files\' spaces, none twice): '
          'B\'s radical points, |A6| and planes on every one, no 3-dim subspace; 291 with 93 points and 9 with 105, as the '
          'review states')
    near = tagged(f'{rvd}/near.txt')
    check(len(near) == 4 and all(x[3] for x in near) and sorted((dec[r][i][3] for r, i, _, _ in near), reverse=True)
          == [70, 70, 58, 54], 'the review\'s four nearest misses are search B\'s spaces with 70, 70, 58 and 54 planes (its '
          'results on them are in its write-up only)')
    a3 = [l.split() for l in lines(f'{rvd}/apn3.txt')]
    r3 = [re.match(r'(\S+) 3-space ([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+): radical points (\d+), \|E3\| (\d+), DDR '
                   r'5-spaces over it (\d+)$', l) for l in lines(f'{rvd}/rv_apn3.txt')]
    o3set = {(int(r[1]), int(r[2]), int(r[3])) for r in o3}          # (DDR 4-spaces, DDR 5-spaces, radical points)
    ok3, rows3 = len(a3) == 84 == len(r3) and all(r3), set()
    for x, m in zip(a3, r3):
        if not (ok3 and len(x) == 4):
            ok3 = False
            break
        f = [int(h, 16) for h in x[1:]]
        d = ddr(f) if all(alternating(y) for y in f) else None
        key = (int(m.group(6)), int(m.group(7)), int(m.group(5)))
        ok3 &= x[0] == m.group(1) and [to_code(y) for y in f] == [int(m.group(j), 16) for j in (2, 3, 4)] \
            and d is not None and d[0] == int(m.group(5)) and key in o3set
        rows3.add(key)
    names = Counter(x[0][0] for x in a3)
    check(ok3 and len(rows3) == 25 and names == {'f': 60, 'g': 24} and says(rv, '25 distinct rows'),
          'the review\'s 84 DDR 3-spaces from published APN functions (60 from four functions with M = 4, 24 from others; '
          'each recomputed here: DDR, with the radical points it states): the radical points and the DDR 4- and 5-spaces '
          'over each are a row of search B\'s orbit table, 25 distinct rows')

    def span(fs):
        """the span of some forms, as a set"""
        s = {0}
        for f in fs:
            if f not in s:
                s |= {y ^ f for y in s}
        return s

    def apn_space(fs):
        """8 forms whose 255 nonzero combinations have radicals partitioning the 255 points: an APN form space"""
        sp = span(fs)
        if len(sp) != 256:
            return False
        used = 0
        for s in sp - {0}:
            p = points(radical(s))
            if p & used:
                return False
            used |= p
        return used == (1 << 256) - 2

    def gmul(a, b):                                   # GF(2^8) with x^8 + x^4 + x^3 + x + 1
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 256:
                a ^= 0x11B
        return r
    cube = [gmul(gmul(x, x), x) for x in range(256)]
    x3 = set(span([sum(1 << (8 * i + j) for i in range(8) for j in range(8) if i != j
                       and (cube[(1 << i) ^ (1 << j)] ^ cube[1 << i] ^ cube[1 << j] ^ cube[0]) >> c & 1) for c in range(8)]))
    ctl = [(n.strip(), [int(h, 16) for h in fs.split()]) for n, fs in (l.split('|') for l in lines(f'{rvd}/controls.txt'))]
    okc = len(ctl) == 11
    for name, f in ctl:
        nb = sum(1 for s in span(f[:5]) if s and radical(s))
        okc &= len(f) == 8 and all(alternating(y) for y in f) and len(span(f[:5])) == 32 and apn_space(f) \
            and name.endswith(f'.nb{nb}') and (not name.startswith('x3') or span(f) == x3)
    kinds = Counter(n.split('.')[0] for n, _ in ctl)
    check(okc and kinds == {'x3': 3, 'f2': 2, 'f4': 2, 'f6': 2, 'f8': 2} and any(n.endswith('.nb29') for n, _ in ctl),
          'the review\'s 11 positive controls, recomputed here: each a 5-space W with three forms completing it to an APN '
          'form space (every point in exactly one radical), 3 in the form space of x^3 (over x^8 + x^4 + x^3 + x + 1), 8 in '
          'the form spaces of the four functions with M = 4, with as many non-bent forms in W as its name says, one with 29 '
          'of its 31 (the deciders\' outcomes on them: the write-ups only)')
    fsp = {k: span(f) for k, f in ((n.split('.')[0], f) for n, f in ctl) if k != 'x3'}
    okm = sorted(fsp) == ['f2', 'f4', 'f6', 'f8'] and all(span(f) == fsp[n.split('.')[0]] for n, f in ctl if n[0] == 'f')
    for k in fsp:
        threes = [[int(h, 16) for h in x[1:]] for x in a3 if x[0] == k]
        four = span([y for t in threes for y in t])
        okm &= len(threes) == 15 and len(four) == 16 and four <= fsp[k] and all(radical(s) for s in four if s) \
            and len({frozenset(span(t)) for t in threes}) == 15
    check(okm, 'each of those four form spaces holds a 4-space of non-bent forms whose fifteen 3-subspaces are fifteen of '
          'the review\'s 84 (so M >= 4 for those functions), and both controls taken from a function lie in its one space')
    return finish()


def finish():

    # ======================================================================== summary
    print()
    print(f'{counts["ok"]} ok, {counts["MISMATCH"]} MISMATCH, {counts["pending"]} pending, {counts["info"]} info '
          f'({time.time() - T0:.1f} s)')
    if counts['MISMATCH']:
        print('SOME CHECKS FAILED (lines marked MISMATCH)')
    elif counts['pending']:
        print('all checks passed so far; the pending ones wait for runs that had not ended when the folder was made')
    else:
        print('all checks passed')
    print('''
What no file here can check (the page's statements that rest elsewhere):
- Outside sources: Bellini's counts of the known classes and their M (5.8 million classes; 21,335 with M = 4) and his
  question; the samples of Bellini and of Beierle et al. with a bent 4-space; Hypothesis 3.2 of [4]; Gologlu and
  Pavlu's notion and condition; the bound of Budaghyan, Ivkovic and Kaleyski; the bound 2^8 - 2^4 on bent components
  [7]; Shittu's theorem; the light literature search.
- The mathematics: the reduction (an APN form space is exactly an 8-dimensional DR space), the extension test, the
  arguments that the least-type rule (A) and the anchor rule (B) meet every orbit, that every DDR 5-space contains a
  DDR 3-space, the Kronecker-form account of the pencils. Here only the arithmetic built on them is checked.
- That the programs do what their write-ups say: the scans' DDR tests, union-find, isomorphisms and stabilisers, the
  enumeration of 5-spaces over a representative, the deciders' Gray-code pass and subspace search. Reading the code
  (the review read search A's and search B's in full) and the agreements above are the evidence; and that the
  binaries that ran were built from these sources (the README says which versions ran).
- The review's recomputations that left no file: its scan counts and its counts over five representatives (only its
  write-up's numbers are checked above), and its decider's outcomes on its four nearest misses and on its positive
  controls (their inputs are checked above). Its decider's outputs on the 164 and on 300 of search B's spaces and its
  84 3-spaces with their counts are in runs/review-m5/, found in its scratch folder after the review.
- Checks that were only printed on a terminal: search B's unit checks and rank census, its fast-against-slow DDR spot
  checks, its brute-force recounts (DDR 4-spaces over four representatives, 5-spaces through sixteen 4-spaces) and its
  positive controls (x^3 and the four known functions with M = 4, one with 29 of its 31 forms non-bent); search A's
  selftest, its isomorphism tests when it removed repeats (only their result, b3u.txt, is here), and its decider's
  control beyond the line at each start of step 3; the consult's controls on x^3.
- For search A's decisions the radical points are not recorded space by space: that every one had 93 or 105 follows
  from its DDR recheck (notddr 0 above) and the pencil facts, not from a file.
- Who wrote what, that no person checked it, and the run times other than those in the logs.''')
    return 1 if counts['MISMATCH'] else 0


if __name__ == '__main__':
    sys.exit(main())
