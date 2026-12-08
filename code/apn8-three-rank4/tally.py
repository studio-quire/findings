# Rechecks the numbers of the page "The quadratic APN functions in dimension 8 with three rank-4 components are the
# 209 known ones" from this folder's files, without rerunning a search, and writes outputs/classes.md (the 209 classes
# and the 26). Run from the folder: python tally.py  (or with --root DIR). Python 3.10 or later, standard library only.
# Prints one line per check, ok or FAIL (or pending, for two re-runs that were still waiting for the machine when the
# folder was committed, until their logs are in), then a summary and the page's statements that no file here can check.
# Exit code 1 if anything fails. Written from the page's wording and the raw files. About ten seconds; --quick
# leaves the most symmetric class out of the recount of classes under Stab(S), which is six of them (three seconds).
# A separate Claude Opus 5.5 instance, for Rowen, 2026-12-07.
import itertools, os, re, sys
from collections import Counter, defaultdict
from functools import reduce

root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(root, *a)
fails, pend = [], []


def check(ok, what):
    print(('ok      ' if ok else 'FAIL    ') + what)
    if not ok: fails.append(what)
    return ok


def lines(*a):
    with open(P(*a), encoding='utf-8', errors='replace') as f:
        return [l.rstrip('\n') for l in f]


def text(*a):
    return '\n'.join(lines(*a))


def prog(*a):
    """a job log's lines as the program printed them: the job runner's own lines (dropped from the published logs) aside"""
    return [l for l in lines(*a) if l.strip() and not l.startswith(('[runner', '# command:'))]


def hist(s):
    return {int(a): int(b) for a, b in (x.split(':') for x in s.split())}


def rank(rows):
    piv = {}
    for v in rows:
        while v:
            h = v.bit_length()
            if h in piv: v ^= piv[h]
            else: piv[h] = v; break
    return len(piv)


PAR = [bin(x).count('1') & 1 for x in range(256)]
xor = lambda *ms: [reduce(lambda x, y: x ^ y, col) for col in zip(*ms)]
ORBITS = ['0_0_0', '0_0_1', '0_0_6', '0_1_2', '0_1_6', '0_1_12', '0_6_9']       # search A's names for the seven S
dot = lambda o: o.replace('_', '.')

# the page's table, in its order: graph, stabiliser, rank of D, cosets passing the sieve, A's first level and tasks,
# B's first level and nodes, classes with three, functions with four met
PAGE = [
    ('one edge three times', 4320, 8, 10528928, 'lightest', 704, 'largest key', 3177, 139, 25),
    ('a double edge and an edge meeting it', 120, 8, 10206928, 'N_R', 7185, 'largest key', 87134, 6, 8),
    ('a double edge and a disjoint edge', 96, 8, 10270408, 'N_R', 7632, 'a value at a point', 10201, 8, 4),
    ('three edges at one vertex', 72, 6, 9456476, 'N_R', 16667, 'an uncovered point', 20190, 5, 6),
    ('three disjoint edges', 48, 8, 10138564, 'N_R', 22272, 'a value at a point', 18596, 12, 0),
    ('a path of three edges', 24, 8, 10073800, 'N_R', 15238, 'the same N_R', 15238, 22, 0),
    ('a path of two edges and a disjoint edge', 12, 6, 9498228, 'N_R', 32735, 'the same N_R', 32735, 17, 8),
]
PAGE_BL = [139, 0, 2, 1, 0, 1, 3]            # Beierle and Leander's 146 by row
PAGE_MILLIONS = [0, 6, 6, 4, 12, 21, 14]     # the 63 of the Millions list by row

# =====================================================================================================================
print('== The classes of S, recounted here')
P4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
P8 = [(i, j) for i in range(8) for j in range(i + 1, 8)]


def mat4(m):
    """a 4x4 alternating form from its 6-bit code (bit k = the k-th pair i < j): row i, bit j"""
    r = [0] * 4
    for k, (i, j) in enumerate(P4):
        if m >> k & 1: r[i] |= 1 << j; r[j] |= 1 << i
    return r


nd = [m for m in range(64) if rank(mat4(m)) == 4]
check(len(nd) == 28 and len(nd) ** 3 == 21952, 'nondegenerate alternating forms on F_2^4: 28 (counted); 28^3 = 21,952 triples')
idx = {m: i for i, m in enumerate(nd)}


def cong(m, g):
    """the form a(g x, g y), g given by the images of the basis vectors"""
    r = mat4(m); o = 0
    for k, (i, j) in enumerate(P4):
        w = 0
        for t in range(4):
            if g[i] >> t & 1: w ^= r[t]
        o |= PAR[w & g[j]] << k
    return o


def mul(g, h):
    return tuple(reduce(lambda w, t: w ^ g[t], [t for t in range(4) if v >> t & 1], 0) for v in h)


GENS = [(2, 4, 8, 3), (3, 2, 4, 8)]        # the companion matrix of x^4 + x + 1 and a transvection
perm = [[idx[cong(m, g)] for m in nd] for g in GENS]
N = 28
GL4 = {(1, 2, 4, 8): tuple(range(N))}; todo = [(1, 2, 4, 8)]        # every element, with its permutation of the 28 forms
while todo:
    g = todo.pop()
    for s, ps in zip(GENS, perm):
        h = mul(s, g)               # x -> s(g x); on the forms: s first, then g
        if h not in GL4:
            pg = GL4[g]
            GL4[h] = tuple(pg[ps[a]] for a in range(N)); todo.append(h)
check(len(GL4) == 20160 and all(GL4[h] == tuple(idx[cong(m, h)] for m in nd) for h in list(GL4)[::1000]),
      '|GL(4,2)| = 20,160: the two generators used below generate it (closed here)')
uf = list(range(N ** 3))


def find(x):
    while uf[x] != x:
        uf[x] = uf[uf[x]]; x = uf[x]
    return x


for a in range(N):
    for b in range(N):
        for c in range(N):
            x = (a * N + b) * N + c
            for y in ((perm[0][a] * N + perm[0][b]) * N + perm[0][c], (perm[1][a] * N + perm[1][b]) * N + perm[1][c],
                      (b * N + a) * N + c, (b * N + c) * N + a):
                rx, ry = find(x), find(y)
                if rx != ry: uf[rx] = ry
orb = Counter(find(x) for x in range(N ** 3))
check(len(orb) == 8 and sum(orb.values()) == 21952,
      f'the triples (a, b, c) fall into 8 classes under simultaneous change of basis and permutation, of sizes '
      f'{", ".join(f"{v:,}" for v in sorted(orb.values()))}')
# the 28 forms as the pairs of an 8-element set: the 7-cliques of the graph "a + b has rank 4"
adj = [[rank(mat4(nd[i] ^ nd[j])) == 4 for j in range(N)] for i in range(N)]
cl = set()
for a in range(N):
    for b in range(a + 1, N):
        if not adj[a][b]: continue
        for c in range(N):
            if c in (a, b) or not (adj[a][c] and adj[b][c]): continue
            K = [a, b, c]
            for d in range(N):
                if d not in K and all(adj[d][k] for k in K): K.append(d)
            if len(K) == 7: cl.add(frozenset(K))
cl = sorted(cl, key=sorted)
pair = [frozenset(v for v, k in enumerate(cl) if i in k) for i in range(N)]
check(len(cl) == 8 and all(len(p) == 2 for p in pair) and len(set(pair)) == 28
      and all(rank(mat4(nd[i] ^ nd[j])) == {2: 0, 1: 4, 0: 2}[len(pair[i] & pair[j])] for i in range(N) for j in range(N)),
      'the 28 forms are the 28 pairs from an 8-element set (the 8 sets of 7 forms with pairwise sums of rank 4), and '
      'a + b has rank 4, 2 or 0 as the two pairs share one element, none or both')


def graph(t):
    e = [pair[i] for i in t]
    d = len(set(e))
    if d == 1: return 'one edge three times'
    if d == 2:
        x, y = set(e)
        return 'a double edge and an edge meeting it' if x & y else 'a double edge and a disjoint edge'
    meet = sum(1 for x, y in itertools.combinations(e, 2) if x & y)
    return {(3, 3): 'the triangle', (3, 4): 'three edges at one vertex', (2, 4): 'a path of three edges',
            (1, 5): 'a path of two edges and a disjoint edge', (0, 6): 'three disjoint edges'}[(meet, len(e[0] | e[1] | e[2]))]


def emb(a, b, c):
    """the three rank-4 forms of S as 8x8 matrices (row i, bit j), a point being a byte with x in its low nibble:
    a on y (radical X = {(x, 0)}), b on x (radical Y = {(0, y)}), c on x + y (radical Z = {(x, x)})"""
    cm = mat4(c)
    return [0] * 4 + [r << 4 for r in mat4(a)], mat4(b) + [0] * 4, [r | r << 4 for r in cm] * 2


def radical(rows):
    return {x for x in range(1, 256) if not any(PAR[r & x] for r in rows)}


gtype = {}
for x in range(N ** 3):
    gtype.setdefault(find(x), set()).add(graph((x // (N * N), x // N % N, x % N)))
check(all(len(v) == 1 for v in gtype.values()) and len({next(iter(v)) for v in gtype.values()}) == 8,
      'each class is one of the 8 graphs with three edges (repeats allowed) on 8 vertices, and each graph is one class')
CLS = {}      # graph -> size, stabiliser, rank of D, covered points
facts = True
for r in orb:
    t = (r // (N * N), r // N % N, r % N)
    A, B, C = emb(*(nd[i] for i in t))
    D = xor(A, B, C)
    rads = [radical(m) for m in (A, B, C)]
    facts &= [rank(m) for m in (A, B, C)] == [4, 4, 4] and [rank(xor(*p)) for p in ((A, B), (A, C), (B, C))] == [8, 8, 8]
    facts &= rads[0] == set(range(1, 16)) and rads[1] == {v << 4 for v in range(1, 16)} and rads[2] == {v | v << 4 for v in range(1, 16)}
    covered = rads[0] | rads[1] | rads[2] | radical(D)
    facts &= len(covered) == 45 + len(radical(D)) and (rank(D) == 4) == (nd[t[0]] ^ nd[t[1]] ^ nd[t[2]] == 0)
    CLS[next(iter(gtype[r]))] = (orb[r], 120960 // orb[r], rank(D), len(covered))
    facts &= 120960 % orb[r] == 0
check(facts, 'in every class the three forms have rank 4 with radicals X, Y, Z, their pairwise sums have rank 8, and the radical of D = A + B + C '
      'misses the three; D has rank 4 exactly when a + b + c = 0')
check(CLS['the triangle'] == (336, 360, 4, 60) and sum(1 for v in CLS.values() if v[2] == 8) == 5 and sum(1 for v in CLS.values() if v[2] == 6) == 2,
      'the triangle (a + b + c = 0, 336 triples) is the one class where D has rank 4; D has rank 8 in five of the other seven and rank 6 in two')
check(all(CLS[g][1:3] == (stab, dr) and CLS[g][3] == (45 if dr == 8 else 48) for g, stab, dr, *_ in PAGE)
      and 255 - 45 == 210 and 255 - 48 == 207,
      'the table\'s stabilisers and ranks of D, by 120,960 / (class size): ' + ', '.join(f'{CLS[g[0]][1]:,} ({CLS[g[0]][2]})' for g in PAGE)
      + '; S covers 45 points and leaves 210, or 48 and 207 where D has rank 6')
check(3 * 15 == 45 and 210 % 3 == 0 and 210 // 3 == 70 and 255 - 3 - 70 == 182 and 28 - 3 == 25 and 210 // 31 == 6 and 207 // 31 == 6,
      'arithmetic: three radicals hold 45 points, the other 210 take 70 rank-6 forms, 182 forms are left bent; Alt(8)/S has dimension 25; '
      'the lightest of 31 cosets covering 210 (or 207) points covers at most 6')

# =====================================================================================================================
print('== Search A (r3a): task lists and outputs')


def u64rows(h):
    f = int(h, 16)
    return [f >> 8 * i & 255 for i in range(8)]


def code_of_rows(rows):
    c = 0
    for k, (i, j) in enumerate(P8):
        c |= (rows[i] >> j & 1) << k
    return c


def rows_of_code(c):
    r = [0] * 8
    for k, (i, j) in enumerate(P8):
        if c >> k & 1: r[i] |= 1 << j; r[j] |= 1 << i
    return r


A = {}
okA = True; notes = []
for o in ORBITS:
    tl = lines('outputs', 'search-a', f'tasks_{o}.txt')
    hdr = tl[0]
    tasks = {}
    for l in tl[1:]:
        k, w, lo, hi = map(int, l.split()); okA &= k not in tasks; tasks[k] = (w, lo, hi)
    done, s8, heads, alldone, other = {}, defaultdict(list), [], 0, 0
    order = []
    outl = lines('outputs', 'search-a', f'out_{o}.txt')
    for l in outl:
        if l.startswith('done '):
            m = re.fullmatch(r'done (\d+) w (\d+) lo (\d+) hi (\d+) c1 (\d+) t2 (\d+) T4 (\d+) found (\d+) ([\d.]+) s', l)
            if not m: okA = False; notes.append((o, l[:60])); continue
            k = int(m.group(1)); okA &= k not in done
            done[k] = (tuple(int(m.group(i)) for i in (2, 3, 4)), int(m.group(5)), int(m.group(8)), float(m.group(9)))
        elif l.startswith('S8 '):
            t = l.split()
            okA &= len(t) == 21 and t[1] == 'APN' and t[10] == 'z' and t[12] == ':'
            s8[int(t[11])].append((tuple(map(int, (t[3], t[5], t[7], t[9]))), t[13:]))
            order.append((int(t[11]), t[13:]))
        elif l.startswith('# r3a run triple'): heads.append(l)
        elif l == 'ALLDONE': alldone += 1
        else: other += 1
    A[o] = dict(hdr=hdr, tasks=tasks, done=done, s8=s8, heads=heads, alldone=alldone, other=other, order=order)
    okA &= set(done) == set(tasks) and all(done[k][0] == tasks[k] for k in tasks) and other == 0 and outl[-1] == 'ALLDONE'
    okA &= all(done[k][2] == len(s8.get(k, [])) for k in done) and set(s8) <= set(done) and all(done[k][1] > 0 for k in done)
check(okA, 'in each of the seven outputs every task of the list has exactly one complete done line, with the task\'s weight and window, '
      'no task is missing, extra or twice, every done line\'s count of spaces found equals the S8 lines of its task, every S8 line reads APN, '
      'and the file ends ALLDONE' + (f' {notes[:2]}' if notes else ''))
ntasks = {o: len(A[o]['tasks']) for o in ORBITS}
check(sum(ntasks.values()) == 102433, f'tasks: {" + ".join(f"{ntasks[o]:,}" for o in ORBITS)} = {sum(ntasks.values()):,} (page: 102,433)')
nS8 = {o: sum(len(v) for v in A[o]['s8'].values()) for o in ORBITS}
types = Counter(r for o in ORBITS for v in A[o]['s8'].values() for r, _ in v)
check(sum(nS8.values()) == 6438 and set(types) == {(182, 70, 3, 0), (186, 65, 4, 0)},
      f'S8 lines: {sum(nS8.values()):,} (page: the 6,438 spaces A reports), each with radicals of dimension 0 / 2 / 4 on 182 / 70 / 3 forms '
      f'({types[(182, 70, 3, 0)]:,} lines: three rank-4 components, amplitudes [0^182, 2^70, 4^3]) or on 186 / 65 / 4 ({types[(186, 65, 4, 0)]:,} lines: four)')
hoursA = sum(d[3] for o in ORBITS for d in A[o]['done'].values()) / 3600
check(round(hoursA) == 2954, f'the tasks\' seconds add up to {hoursA:,.1f} thread-hours, one thread a task (page: 2,954)')
# the forms of S, and which class each orbit is
SA = {}
okS = True
for o in ORBITS:
    first3 = {tuple(f[:3]) for _, f in A[o]['order']}
    okS &= len(first3) == 1
    SA[o] = [u64rows(h) for h in next(iter(first3))]


def abc_of(S):
    """(a, b, c) if the three 8x8 forms are a on y, b on x, c on x + y"""
    for a in nd:
        for b in nd:
            Aa, Bb, _ = emb(a, b, nd[0])
            if Aa == S[0] and Bb == S[1]:
                for c in nd:
                    if emb(a, b, c)[2] == S[2]: return (a, b, c)


abcA = {o: abc_of(SA[o]) for o in ORBITS}
okS &= all(abcA.values())
rowA = {o: next(i for i, g in enumerate(PAGE) if g[0] == graph(tuple(idx[m] for m in abcA[o]))) for o in ORBITS}
check(okS and sorted(rowA.values()) == list(range(7)),
      'the first three forms of every S8 line of an output are its S, the same on every line: a on y, b on x, c on x + y with (a, b, c) = '
      + ', '.join('(%02x,%02x,%02x)' % abcA[o] for o in ORBITS) + ': one triple from each of the seven classes')
ROW_ORBIT = {rowA[o]: o for o in ORBITS}         # table row -> A's orbit
tasksall = prog('logs', '20261125-200808-r3a-tasks-all.log') + ['== 0 1 12'] + prog('logs', '20261125-195640-r3a-tasks-0112.log')
TL = {}
cur = None
for l in tasksall:
    if l.startswith('== '): cur = l[3:].replace(' ', '_'); TL[cur] = []
    else: TL[cur].append(l)
surv, okT, used = {}, True, {}
for o in ORBITS:
    m = re.fullmatch(r'triple [\d ]+: survivors (\d+), points to cover (\d+), solid points (\d+), \|Stab\(S\)\| (\d+)', TL[o][0])
    surv[o] = int(m.group(1)); g = PAGE[rowA[o]]
    okT &= surv[o] == g[3] and int(m.group(4)) == g[1] and int(m.group(2)) == 255 - int(m.group(3)) == (210 if g[2] == 8 else 207)
    okT &= all(f'survivors {surv[o]}' in h for h in A[o]['heads'])
    dims = [int(re.search(r'S restricts to dimension (\d)', l).group(1)) for l in TL[o][1:4]]
    chosen = TL[o][4]
    if 'chosen: light' in chosen:
        m = re.fullmatch(r'chosen: light, (\d+) tasks of (\d+) light survivors', chosen)
        used[o] = ('lightest', None, int(m.group(2)), int(m.group(1)))
        okT &= dims == [1, 1, 1] and 'first light (weight <= 6, |G| %d)' % g[1] in A[o]['hdr']
        okT &= all(w <= 6 and (lo, hi) == (w, 255) for w, lo, hi in A[o]['tasks'].values())
    else:
        m = re.fullmatch(r'chosen: solid (\d), (\d+) tasks \(window \[0, 255\]\)', chosen); s = int(m.group(1))
        ms = re.fullmatch(r'solid \d: S restricts to dimension 2; survivors in N_R (\d+); \|Stab\(S\) fixing R\| (\d+); tasks (\d+)', TL[o][1 + s])
        used[o] = ('N_R', s, int(ms.group(1)), int(ms.group(3)))
        okT &= dims[s] == 2 and f'first N_R solid {s} (|G_R| {ms.group(2)})' in A[o]['hdr'] and int(m.group(2)) == int(ms.group(3))
        okT &= all((lo, hi) == (0, 255) for w, lo, hi in A[o]['tasks'].values())
    sizes = hist(A[o]['hdr'].split('orbit sizes:')[1])
    okT &= sum(sizes.values()) == ntasks[o] == used[o][3] and sum(k * v for k, v in sizes.items()) == used[o][2]
check(okT and all(used[ROW_ORBIT[i]][0] == g[4] and ntasks[ROW_ORBIT[i]] == g[5] for i, g in enumerate(PAGE)),
      'the task lists\' own job log: per class the table\'s cosets passing the sieve (' + ', '.join(f'{surv[ROW_ORBIT[i]]:,}' for i in range(7))
      + '), |Stab(S)| and points left; the first level is the lightest coset only where S restricts to dimension 1 on all three radicals (the first row), '
      'N_R on a radical of restriction dimension 2 in the other six; the tasks\' orbit sizes add up to the first-level set; tasks '
      + ' / '.join(f'{ntasks[ROW_ORBIT[i]]:,}' for i in range(7)))
check(min(surv.values()) == 9456476 and max(surv.values()) == 10528928 and 2 ** 25 == 33554432,
      'between 9.46 and 10.53 million of the 2^25 = 33,554,432 cosets pass the sieve (page: 9.5 to 10.5 million)')
alog = prog('logs', '20261125-214208-r3a-all.log')
runs_ = [tuple(map(int, re.fullmatch(r'(\d+) tasks run, (\d+) S8 found \((\d+) not APN\), \d+ s; ALLDONE', l).groups()))
         for l in alog if 'tasks run' in l]
# each start of r3a on an orbit writes a header 'tasks N, done before a, now b' into the output; a start that runs to the
# end of its list prints 'b tasks run ... ALLDONE' in the job log (one cut short by a restart of the job prints nothing)
starts = {o: [tuple(map(int, re.fullmatch(r'# r3a run triple [\d ]+: tasks (\d+), done before (\d+), now (\d+); survivors \d+', h).groups()))
              for h in A[o]['heads']] for o in ORBITS}
last = [[s for s in starts[o] if s[2] > 0][-1][2] for o in ('0_0_0', '0_0_1', '0_0_6', '0_6_9', '0_1_6', '0_1_2', '0_1_12')]    # run_all.cmd's order
check(alog[-1] == 'R3ADONE' and [r[0] for r in runs_ if r[0]] == last and not any(r[2] for r in runs_) and len(starts['0_0_0']) == 5
      and all(s[0] == ntasks[o] == s[1] + s[2] for o in ORBITS for s in starts[o]) and all(starts[o][0][1] == 0 and starts[o][-1][2] in (0, last[-1]) for o in ORBITS),
      'the run\'s job log (logs/20261125-214208-r3a-all.log): the job was restarted four times and went on from the tasks already done; each orbit\'s last '
      f'productive start ran its list to the end ({", ".join(f"{n:,}" for n in last)} tasks left then), no space found was not APN, and the log ends R3ADONE')

# =====================================================================================================================
print('== Search B (r3b): nodes and outputs')
Bc = {}
okB = True; notesB = []
RLINE = re.compile(r'R (\d+) ([0-9a-f]{7}) cover (\d+) osize (\d+) l1 (\d+) n2 (\d+) n3 (\d+) n4 (\d+) d1 (\d+) d2 (\d+) d3 (\d+) d4 (\d+) '
                   r'sols (\d+) bad (\d+) P1 ([0-9a-f]{2}) cpu (\d+) ms (\d+)')
SOLLINE = re.compile(r'SOL (\d+) ([0-9a-f]{7}) T ((?:[0-9a-f]{7} ){5})n4 (\d) ranks (\S+) key (\d) ((?:[0-9a-f]{7} ?){5})')
for c in range(7):
    L = lines('outputs', 'search-b', f'run-{c}.txt')
    h = re.fullmatch(r'# r3b_search class (\d) (\S+) \(a,b,c\)=\((\w\w),(\w\w),(\w\w)\) covered (\d+) valid (\d+) \|Stab\(S\)\| (\d+)', L[0])
    f = re.fullmatch(r'# first level: (.*?)[:,] (?:(\d+) cosets, subgroup (\d+), )?(\d+) nodes \(orbits.*', L[1])
    okB &= bool(h and f) and int(h.group(1)) == c and L[2] == '# slice 0 of 1' and L[-1] == f'DONE slice 0 of 1 nodes {f.group(4)}'
    R, sol, other = {}, defaultdict(list), 0
    for l in L[3:-1]:
        m = RLINE.fullmatch(l)
        if m:
            j = int(m.group(1)); okB &= j not in R
            R[j] = dict(t1=m.group(2), cover=int(m.group(3)), osize=int(m.group(4)), sols=int(m.group(13)), bad=int(m.group(14)),
                        cpu=int(m.group(16)), ms=int(m.group(17)))
            continue
        m = SOLLINE.fullmatch(l)
        if m:
            sol[int(m.group(1))].append(dict(t1=m.group(2), T=m.group(3).split(), n4=int(m.group(4)), ranks=m.group(5),
                                             key=(int(m.group(6)),) + tuple(m.group(7).split())))
        else: other += 1; notesB.append((c, l[:60]))
    n = int(f.group(4))
    okB &= sorted(R) == list(range(n)) and other == 0 and all(r['bad'] == 0 for r in R.values())
    okB &= all(R[j]['sols'] == len(sol.get(j, [])) for j in R) and set(sol) <= set(R)
    okB &= all(s['ranks'] == {3: '4:3,6:70,8:182', 4: '4:4,6:65,8:186'}[s['n4']] and s['key'][0] == c and s['t1'] == R[j]['t1'] for j in sol for s in sol[j])
    Bc[c] = dict(name=h.group(2), abc=tuple(int(h.group(i), 16) for i in (3, 4, 5)), covered=int(h.group(6)), valid=int(h.group(7)),
                 stab=int(h.group(8)), first=f.group(1), fset=int(f.group(2)) if f.group(2) else int(h.group(7)), n=n, R=R, sol=sol)
    okB &= sum(r['osize'] for r in R.values()) == Bc[c]['fset']
check(okB, 'in each of the seven outputs every first-level node 0..N-1 has exactly one complete R line, with bad 0 and as many SOL lines as its count of '
      'solutions; every SOL line gives ranks 4:3,6:70,8:182 or 4:4,6:65,8:186; the nodes\' orbit sizes add up to the first-level set; the file ends DONE'
      + (f' {notesB[:2]}' if notesB else ''))
rowB = {c: next(i for i, g in enumerate(PAGE) if g[0] == graph(tuple(idx[m] for m in Bc[c]['abc']))) for c in range(7)}
ROW_B = {rowB[c]: c for c in range(7)}
check(sorted(rowB.values()) == list(range(7)) and all(abcA[ROW_ORBIT[i]] == Bc[ROW_B[i]]['abc'] for i in range(7)),
      'B\'s seven representatives (a, b, c) are, class by class, the very triples of A\'s outputs: the same forms in the same coordinates; '
      'A\'s orbits ' + ', '.join(dot(ROW_ORBIT[i]) for i in range(7)) + ' are B\'s classes ' + ', '.join(str(ROW_B[i]) for i in range(7)))
KIND = {'max key (cover, orbit label)': 'largest key', 'item': 'a value at a point', 'unc': 'an uncovered point', 'rad': 'the same N_R'}
kindB = {c: KIND[Bc[c]['first'] if Bc[c]['first'].startswith('max') else Bc[c]['first'].split()[0]] for c in range(7)}
check(all(Bc[ROW_B[i]]['stab'] == g[1] and Bc[ROW_B[i]]['valid'] == g[3] == surv[ROW_ORBIT[i]] and Bc[ROW_B[i]]['covered'] == (45 if g[2] == 8 else 48)
          and kindB[ROW_B[i]] == g[6] and Bc[ROW_B[i]]['n'] == g[7] for i, g in enumerate(PAGE)),
      'B\'s headers give the table\'s stabilisers, the same numbers of cosets passing the sieve as A, 45 or 48 covered points, and its first levels and nodes: '
      + ', '.join(f'{kindB[ROW_B[i]]} ({Bc[ROW_B[i]]["n"]:,})' for i in range(7)))
nnodes = sum(Bc[c]['n'] for c in range(7))
hoursB = sum(r['ms'] for c in range(7) for r in Bc[c]['R'].values()) / 3.6e6
cpuB = sum(r['cpu'] for c in range(7) for r in Bc[c]['R'].values()) / 3.6e6
nsol = sum(len(v) for c in range(7) for v in Bc[c]['sol'].values())
check(nnodes == 187271, 'nodes: ' + ' + '.join('{:,}'.format(Bc[c]['n']) for c in range(7)) + f' = {nnodes:,} (page: 187,271)')
check(round(hoursB) == 1851 and round(cpuB) == 863,
      f'the nodes\' wall times add up to {hoursB:,.1f} thread-hours and their thread CPU times to {cpuB:,.1f} (page: 1,851, 863 of them CPU time)')
prev = P('..', 'apn8-four-rank4', 'src', 'k3b', 'k3b_core.h')
if os.path.exists(prev):        # the earlier note's folder, when it is beside this one
    check(lines('src', 'r3b', 'k3b_core.h') == [l.rstrip('\n') for l in open(prev, encoding='utf-8', errors='replace')]
          and not any(re.search(r'#include\s+"(?!r3b_|k3b_core\.h)', l) for f in os.listdir(P('src', 'r3b')) if f.endswith(('.h', '.cpp')) for l in lines('src', 'r3b', f)),
          'the one file search B borrows, src/r3b/k3b_core.h (forms and radicals), is the earlier note\'s search B\'s, line for line; its other sources '
          'include only one another')
check(os.path.exists(P('logs', '20261125-214208-r3a-all.log')) and any('apn\\r3b_run.cmd 8 ' in l for l in lines('logs', '20261126-113812-r3b-run.log'))
      and any(re.search(r'r3b_run\.exe %%c 0 1 %1 ', l) for l in lines('src', 'r3b', 'r3b_run.cmd')),
      'the two jobs\' logs are named by when they were submitted (2026-11-25 21:42 for A, 2026-11-26 11:38 for B), and B\'s command line gives its 8 threads')
blog = lines('outputs', 'search-b', 'run.log')
check(blog[-1] == 'ALL CLASSES DONE' and not any(k in l for l in blog for k in ('CONTROLS FAILED', 'SEARCH STOPPED'))
      and [l for l in blog if l.startswith('DONE slice')] == [f'DONE slice 0 of 1: {Bc[c]["n"]} nodes' for c in (0, 2, 1, 3, 4, 5, 6)],
      'B\'s own log (outputs/search-b/run.log): every class DONE, in the order 0 2 1 3 4 5 6, then ALL CLASSES DONE; no failure marker')

# =====================================================================================================================
print('== Where the two share the first level')
okN = True
for o, c in ((ROW_ORBIT[5], ROW_B[5]), (ROW_ORBIT[6], ROW_B[6])):
    a = Counter((d[0][0], d[2]) for d in A[o]['done'].values())
    b = Counter((r['cover'], r['sols']) for r in Bc[c]['R'].values())
    okN &= a == b and used[o][0] == 'N_R' and Bc[c]['first'].startswith('rad') and used[o][2] == Bc[c]['fset'] and ntasks[o] == Bc[c]['n']
    # the same radical: A's solid 0, 1, 2 = the radicals X, Y, Z of its first, second, third form; B's rad pt 00, 01, 02
    okN &= used[o][1] == int(Bc[c]['first'].split()[2])
    okN &= Counter(d[0][0] for d in A[o]['done'].values()) == Counter(r['cover'] for r in Bc[c]['R'].values())
check(okN and [PAGE[5][1], PAGE[6][1]] == [24, 12],
      'in the two least symmetric classes (stabilisers 24 and 12) A and B start from the same N_R, on the same radical '
      f'({"XYZ"[used[ROW_ORBIT[5]][1]]}, {"XYZ"[used[ROW_ORBIT[6]][1]]}), of the same size ({used[ROW_ORBIT[5]][2]:,} and {used[ROW_ORBIT[6]][2]:,} cosets), '
      f'in the same number of orbits ({ntasks[ROW_ORBIT[5]]:,} and {ntasks[ROW_ORBIT[6]]:,}), and report the same number of tasks of each weight with each '
      'number of spaces found')
check(all(used[ROW_ORBIT[i]][0] != 'N_R' or not Bc[ROW_B[i]]['first'].startswith('rad') for i in range(5)),
      'in the other five classes the first levels are of different kinds')

# =====================================================================================================================
print('== The review\'s canonical forms: its input is the raw files, and what it found')
cin = lines('review', 'canon_in.txt'); cout = lines('review', 'canon_out.txt')
inA, inB, inK = defaultdict(list), defaultdict(list), []
for l in cin:
    t = l.split()
    if t[0] == 'K': inK.append(t)
    elif t[0][0] == 'A': inA[t[0][1:]].append(t)
    else: inB[int(t[0][1:])].append(t)
okI = True
for o in ORBITS:
    okI &= len(inA[o]) == len(A[o]['order'])
    for n, ((z, forms), t) in enumerate(zip(A[o]['order'], inA[o]), 1):
        if t[1] != f'{z}:{n}' or [int(x, 16) for x in t[4:]] != [code_of_rows(u64rows(h)) for h in forms]: okI = False; break
check(okI and sum(len(v) for v in inA.values()) == 6438,
      'review/canon_in.txt holds every S8 line of A\'s outputs, in order, form for form (6,438)')


def b_spread(c):
    """B's coset coordinates (25 bits: the pairs that are not pivots of the reduced basis of S) to 28-bit form codes"""
    Af, Bf, Cf = emb(*Bc[c]['abc'])
    S = [code_of_rows(m) for m in (Af, Bf, Cf)]
    ech, piv = [], []
    for v in S:
        for k in range(len(ech)):
            if v >> piv[k] & 1: v ^= ech[k]
        p = v.bit_length() - 1
        for k in range(len(ech)):
            if ech[k] >> p & 1: ech[k] ^= v
        ech.append(v); piv.append(p)
    free = [q for q in range(28) if q not in piv]
    return S, lambda t: sum(1 << free[j] for j in range(25) if t >> j & 1)


okI = True
for c in range(7):
    S, spread = b_spread(c)
    flat = [(j, s) for j in Bc[c]['sol'] for s in Bc[c]['sol'][j]]
    # canon_in keeps the file's order of SOL lines; here they are grouped by node, so compare as multisets per node
    got = defaultdict(list)
    for t in inB[c]:
        got[int(t[1].split(':')[0])].append(tuple(int(x, 16) for x in t[4:]))
    okI &= len(inB[c]) == len(flat)
    for j in Bc[c]['sol']:
        want = sorted(tuple(S + [spread(int(x, 16)) for x in s['T']]) for s in Bc[c]['sol'][j])
        okI &= sorted(got[j]) == want
check(okI and sum(len(v) for v in inB.values()) == nsol == 1537,
      f'and every SOL line of B\'s outputs ({nsol:,}), its five cosets written out as forms beside the three of S')
# the 235 tables: forms recomputed here from the lookup tables of the scan
hits = [l.split() for l in lines('outputs', 'search-b', 'scan-known.txt') if l.startswith('HIT ')]


def lut_forms(F):
    """the 28-bit codes of the 8 coordinate forms of a lookup table; None if the table is not quadratic"""
    beta = {(i, j): F[1 << i ^ 1 << j] ^ F[1 << i] ^ F[1 << j] ^ F[0] for i, j in P8}
    for x in range(256):
        bits = [i for i in range(8) if x >> i & 1]
        y = F[0]
        for i in bits: y ^= F[1 << i] ^ F[0]
        for p in range(len(bits)):
            for q in range(p + 1, len(bits)): y ^= beta[(bits[p], bits[q])]
        if y != F[x]: return None
    return [sum((beta[P8[k]] >> s & 1) << k for k in range(28)) for s in range(8)]


def space_type(codes):
    """for a space given by 8 form codes: (APN?, number of rank-4 forms, of rank-6, of rank-8, of rank-2)"""
    rws = [rows_of_code(c) for c in codes]
    cnt = Counter(); cur = [0] * 8
    cover = Counter()
    for g in range(1, 256):
        cur = xor(cur, rws[(g & -g).bit_length() - 1])
        cnt[rank(cur)] += 1
    # APN: at every point a the 8 functionals B_s(a, .) span 7 dimensions
    apn = cnt[0] == 0
    if apn:
        for a in range(1, 256):
            vs = []
            for m in rws:
                v = 0
                for i in range(8):
                    if a >> i & 1: v ^= m[i]
                vs.append(v)
            if rank(vs) != 7: apn = False; break
    return apn, cnt[4], cnt[6], cnt[8], cnt[2]


tab = {}      # (list, row) -> n4, codes, lut hex
okK = True
for t in hits:
    lst = t[1].replace('\\', '/').split('/')[-1]
    row, n4 = int(t[2]), int(t[5])
    lut = t[t.index('lut') + 1]
    fs = [int(x, 16) for x in t[t.index('forms') + 1:t.index('forms') + 9]]
    if lst.endswith('.bin'): continue
    F = [int(lut[2 * i:2 * i + 2], 16) for i in range(256)]
    mine = lut_forms(F)
    okK &= mine == fs
    tab[(lst, row)] = (n4, fs, lut)
ktags = {}
for t in inK:
    lst, row, n4 = t[1].split(':'); ktags[(lst, int(row))] = (int(n4[3:]), [int(x, 16) for x in t[4:]])
okK &= set(ktags) == set(tab) and all(ktags[k] == tab[k][:2] for k in tab)
tt = {k: space_type(v[1]) for k, v in tab.items()}
okK &= all(tt[k][0] and tt[k][1] == tab[k][0] and tt[k][4] == 0 for k in tab)
n3 = Counter(k[0] for k in tab if tab[k][0] == 3); n4c = Counter(k[0] for k in tab if tab[k][0] == 4)
check(okK and len(tab) == 235 and dict(n3) == {'apn_8bit.txt': 146, 'new_apns.txt': 63} and dict(n4c) == {'apn_8bit.txt': 26},
      'the 235 tables of the two lists that the scan reports with three or four rank-4 components (outputs/search-b/scan-known.txt): each lookup table '
      'is quadratic and APN here, with exactly that many rank-4 components and none of rank 2 (146 + 63 with three, 26 with four), and its forms are '
      'those of review/canon_in.txt')
check(sorted(r for (l, r) in tab if tab[(l, r)][0] == 4) == list(range(12631, 12656)) + [12733],
      'the 26 with four are tables 12631-12655 and 12733 of apn_8bit.txt (the rows the earlier note\'s folder names for its 26)')
G, CLO, Cg, Kc = {}, {}, defaultdict(lambda: {3: {}, 4: {}}), {}
misc = {}
for l in cout:
    t = l.split()
    if t[0] == 'G': G[t[1]] = dict(zip(t[2::2], t[3::2]))
    elif t[0] == 'CLOSURE': CLO[t[1]] = {k: int(v) for k, v in zip(t[2::2], t[3::2])}
    elif t[0] == 'C': Cg[t[1]][int(t[3])][tuple(t[t.index('key') + 1:])] = (int(t[5]), t[7])
    elif t[0] == 'K':
        lst, row, n4 = t[1].split(':'); Kc[(lst, int(row))] = (int(t[3]), tuple(t[t.index('key') + 1:]))
    else: misc[t[0]] = t[1]
check(misc == {'NOTAPN': '0', 'PROBLEMS': '0'} and len(G) == len(CLO) == 14,
      'review/canon_out.txt: all 8,210 spaces APN by the review\'s own radicals (NOTAPN 0), PROBLEMS 0, 14 runs (7 of A, 7 of B)')
gA = lambda i: 'A' + ROW_ORBIT[i]
gB = lambda i: 'B%d' % ROW_B[i]
check(all(int(G[gA(i)]['stab']) == int(G[gB(i)]['stab']) == PAGE[i][1] for i in range(7))
      and all(int(G[gA(i)]['lines']) == nS8[ROW_ORBIT[i]] and int(G[gB(i)]['lines']) == sum(len(v) for v in Bc[ROW_B[i]]['sol'].values()) for i in range(7)),
      'the review\'s own Stab(S) of each search\'s seven S has the table\'s orders, and its line counts are the files\'')
clA = sum(CLO[gA(i)]['lines'] for i in range(7)); clB = sum(CLO[gB(i)]['lines'] for i in range(7)); above = sum(CLO[gB(i)]['above_bound'] for i in range(7))
check(all(v['missing'] == v['unexpected'] == v['wrongcount'] == v['badz'] == 0 and v['expected_orbits'] == v['found_orbits']
          and v['expected_lines'] == v['lines'] for v in CLO.values())
      and clA == 6438 and clB == 990 and clB + above == nsol and all(CLO[gA(i)]['above_bound'] == 0 for i in range(7)),
      f'closure under the stabiliser, in all 14 runs: missing 0, unexpected 0, wrong multiplicity 0; {clA:,} lines of A and {clB:,} of B '
      f'(page: 6,438 and 990), B\'s other {above} being the max-key lines above the key bound ({clB} + {above} = {nsol:,})')
three = [len(Cg[gA(i)][3]) for i in range(7)]; four = [len(Cg[gA(i)][4]) for i in range(7)]
K3 = {v[1]: k for k, v in Kc.items() if v[0] == 3}; K4 = {v[1]: k for k, v in Kc.items() if v[0] == 4}
check(three == [g[8] for g in PAGE] and four == [g[9] for g in PAGE] and sum(three) == 209,
      f'classes with three by row: {" + ".join(map(str, three))} = {sum(three)}; functions with four met by row: {", ".join(map(str, four))} '
      '(distinct canonical forms under GL(8,2) among A\'s lines)')
check(all(set(Cg[gA(i)][n]) == set(Cg[gB(i)][n]) for i in range(7) for n in (3, 4)),
      'in every class B\'s lines give the same canonical forms as A\'s, three and four')
A3 = set().union(*(set(Cg[gA(i)][3]) for i in range(7))); A4 = set().union(*(set(Cg[gA(i)][4]) for i in range(7)))
check(len(Kc) == 235 and len(K3) == 209 and len(K4) == 26 and all(Kc[k][0] == tab[k][0] for k in tab),
      'the 209 tables have 209 different canonical forms and the 26 have 26: pairwise inequivalent')
check(A3 == set(K3) and A4 == set(K4) and sum(three) == len(A3),
      'the canonical forms found are exactly those of the 209 tables, each in one class of S only, and those of the 26 tables: nothing new, all 26 met')
bl = [sum(1 for k in Cg[gA(i)][3] if K3[k][0] == 'apn_8bit.txt') for i in range(7)]
mi = [sum(1 for k in Cg[gA(i)][3] if K3[k][0] == 'new_apns.txt') for i in range(7)]
check(bl == PAGE_BL and mi == PAGE_MILLIONS and sum(bl) == 146 and sum(mi) == 63,
      f'by row: Beierle and Leander\'s 146 are {", ".join(map(str, bl))}; the 63 of the Millions list are {", ".join(map(str, mi))}')
# a representative of each class found, checked here from scratch
reps = True
tagline = {(o, t[1]): [int(x, 16) for x in t[4:]] for o in ORBITS for t in inA[o]}
for i in range(7):
    for n in (3, 4):
        for key, (cnt_, first) in Cg[gA(i)][n].items():
            st = space_type(tagline[(ROW_ORBIT[i], first)])
            reps &= st[0] and st[1] == n and st[4] == 0 and (st[3], st[2]) == ((182, 70) if n == 3 else (186, 65))
check(reps, f'one space of each class A found ({sum(three)} with three; with four, {sum(four)} over the rows), checked here from its forms: every point in the radical of '
      'exactly one nonzero form, and 182 / 70 / 3 forms of rank 8 / 6 / 4 (or 186 / 65 / 4)')
check(all(sum(v[0] for v in Cg[g][3].values()) + sum(v[0] for v in Cg[g][4].values()) == int(G[g]['lines']) for g in G),
      'every line of both searches lies in one of these classes (the classes\' line counts add up to the files\')')

# =====================================================================================================================
print('== The searches\' own identifications')
ta = {}
okTa = True
for o in ORBITS:
    L = lines('outputs', 'search-a', f'tally_{o}.txt')
    m1 = re.fullmatch(r'orbit ([\d.]+): 1 output files \(\d+ ALLDONE\), (\d+) S8 lines \(0 not APN\); classes under Stab\(S\): (\d+) with three rank-4 forms, (\d+) with four', L[0])
    m2 = re.fullmatch(r'known here: (\d+) three, (\d+) four-triples \((\d+) canonical forms\); found: (\d+) three, (\d+) four; missing 0; new 0', L[1])
    okTa &= bool(m1 and m2) and len(L) == 2 and m1.group(1) == dot(o) and int(m1.group(2)) == nS8[o]
    ta[o] = (int(m1.group(3)), int(m1.group(4)), int(m2.group(1)), int(m2.group(4)))
check(okTa and all(ta[ROW_ORBIT[i]][0] == ta[ROW_ORBIT[i]][2] == ta[ROW_ORBIT[i]][3] == PAGE[i][8] and ta[ROW_ORBIT[i]][1] == PAGE[i][9] for i in range(7)),
      'A\'s own tallies (canonical forms under Stab(S), outputs/search-a/tally_*.txt): the same classes with three per row, each the known ones of its '
      'orbit, missing 0, new 0; and as many canonical forms with four as the table\'s last column')
Kl = [l.split() for l in lines('outputs', 'search-b', 'known-keys.txt') if l.startswith('K ')]
known3 = defaultdict(set); known4 = defaultdict(set)
for f in Kl:
    c, key, n4, src, row = int(f[1]), tuple(f[2:7]), int(f[8]), f[10], int(f[11])
    (known3 if n4 == 3 else known4)[(c, key)].add((src, row))
found3 = {c: {s['key'][1:] for v in Bc[c]['sol'].values() for s in v if s['n4'] == 3} for c in range(7)}
found4 = {c: {s['key'][1:] for v in Bc[c]['sol'].values() for s in v if s['n4'] == 4} for c in range(7)}
check(all(found3[c] == {k for (cc, k) in known3 if cc == c} for c in range(7)) and [len(found3[ROW_B[i]]) for i in range(7)] == [g[8] for g in PAGE],
      'B\'s own keys (canonical T under Stab(S)): the classes with three found in each class of S are exactly the known ones of outputs/search-b/known-keys.txt')
f4tabs = {c: {t for (cc, k), ts in known4.items() if cc == c and k in found4[c] for t in ts if t[0] == 'apn_8bit.txt'} for c in range(7)}
check(all(found4[c] <= {k for (cc, k) in known4 if cc == c} for c in range(7)) and [len(f4tabs[ROW_B[i]]) for i in range(7)] == [g[9] for g in PAGE]
      and len(set().union(*f4tabs.values())) == 26,
      'and every key with four that B found is a triple of one of the 26 tables: by row ' + ', '.join(str(len(f4tabs[ROW_B[i]])) for i in range(7))
      + ' tables, 26 in all')
kl = Counter((f[10], int(f[8])) for f in Kl)
bylist3 = defaultdict(set)
for (c, key), ts in known3.items():
    for src, row in ts: bylist3[src].add((c, key))
check(len(Kl) == 626 and kl == Counter({('apn_8bit.txt', 3): 146, ('new_apns.txt', 3): 63, ('bgp_quad.bin', 3): 209, ('apn_8bit.txt', 4): 104, ('bgp_quad.bin', 4): 104})
      and len(known3) == 209 and bylist3['bgp_quad.bin'] == set(known3) and len(bylist3['apn_8bit.txt'] | bylist3['new_apns.txt']) == 209
      and not bylist3['apn_8bit.txt'] & bylist3['new_apns.txt'],
      'known-keys.txt: 626 entries = each of the 209 from its list (146 + 63) and from the database (209), and the 26 with four through each of their '
      'four triples from both (104 + 104); the database\'s 209 with three are the lists\' 209, class for class')
kn = lines('outputs', 'search-b', 'known.log')
check('three rank-4 components: 209 EA classes (distinct canonical forms)' in kn and '  their triples by class of S: 0:25 1:8 2:4 3:6 6:8' in kn
      and 'four rank-4 components: 52 tables, 26 EA classes (distinct sets of four (class, canonical T))' in kn and 'tables read 470, failures 0' in kn,
      'B\'s known.log says the same: 209 classes with three, 26 with four, their triples in classes 0, 1, 2, 3, 6 (25, 8, 4, 6, 8 functions)')

# =====================================================================================================================
print('== The classes, recounted here under Stab(S)')
QUICK = '--quick' in sys.argv        # leaves out the first row, whose stabiliser of order 4,320 takes this part from 1 s to 7 s


def apply8(g, v):
    w = 0
    for i in range(8):
        if v >> i & 1: w ^= g[i]
    return w


# a linear map of F_2^8 is the tuple of the images of e_0..e_7. The six maps permuting X = {(x, 0)}, Y = {(0, y)},
# Z = {(x, x)} are generated by (x, y) -> (y, x) and (x, y) -> (x + y, y); with diag(h, h) they are everything that
# permutes the three radicals.
compose = lambda g, h: tuple(apply8(g, h[i]) for i in range(8))        # x -> g(h x)
SW = tuple([1 << (i + 4) for i in range(4)] + [1 << i for i in range(4)])
SH = tuple([1 << i for i in range(4)] + [1 << i | 1 << (i + 4) for i in range(4)])
S3 = {tuple(1 << i for i in range(8))}; todo = list(S3)
while todo:
    g = todo.pop()
    for s in (SW, SH):
        h = compose(s, g)
        if h not in S3: S3.add(h); todo.append(h)


def form_action(g):
    """the images of the 28 elementary forms under B -> B(g x, g y), as 28-bit codes"""
    img = []
    for p, q in P8:
        c = 0
        for k, (i, j) in enumerate(P8):
            c |= ((g[i] >> p & g[j] >> q ^ g[i] >> q & g[j] >> p) & 1) << k
        img.append(c)
    return img


def act(img, c):
    r = 0
    while c:
        low = c & -c
        r ^= img[low.bit_length() - 1]; c ^= low
    return r


def stab_of(abc):
    """Stab(S), each element as its action on form codes: every M . diag(h, h), M one of the six maps, sending S to S"""
    S = [code_of_rows(m) for m in emb(*abc)]
    spanS = {reduce(lambda x, y: x ^ y, [S[i] for i in range(3) if m >> i & 1], 0) for m in range(8)}
    tri = sorted(idx[m] for m in abc)
    out = []
    for h, ph in GL4.items():
        if sorted(ph[t] for t in tri) != tri: continue          # diag(h, h) must send {a, b, c} to itself
        d = tuple(list(h) + [v << 4 for v in h])
        for M in S3:
            img = form_action(compose(M, d))
            if all(act(img, s) in spanS for s in S): out.append(img)
    return out


def echelon(forms, img=None):
    rows = []
    for f in forms:
        v = act(img, f) if img else f
        for r in rows: v = min(v, v ^ r)
        if v:
            rows = [min(r, r ^ v) for r in rows]; rows.append(v); rows.sort(reverse=True)
    return tuple(rows)


RC = {}       # row -> what was recounted
for i in range(7):
    if QUICK and i == 0: continue
    o, c = ROW_ORBIT[i], ROW_B[i]
    G_ = stab_of(abcA[o])
    Scodes, spread = b_spread(c)
    table, nclass = {}, [0]         # the echelon form of every image of a class's first space -> the class

    def cls(forms):
        k = table.get(echelon(forms))
        if k is None:
            k = nclass[0]; nclass[0] += 1
            for img in G_: table[echelon(forms, img)] = k
        return k

    ca = defaultdict(list)          # class -> the numbers of rank-4 forms its lines give
    for v in A[o]['s8'].values():
        for rads, forms in v:
            ca[cls([code_of_rows(u64rows(h)) for h in forms])].append(rads[2])
    r4a = {k: set(v) for k, v in ca.items()}
    cb = defaultdict(set)
    for j in Bc[c]['sol']:
        for s in Bc[c]['sol'][j]:
            cb[cls(Scodes + [spread(int(x, 16)) for x in s['T']])].add(s['n4'])
    ka = defaultdict(set)
    for t in lines('outputs', 'search-a', 'known_rep.txt'):
        t = t.split()
        if t[1].replace('.', '_') == o: ka[cls([code_of_rows(u64rows(h)) for h in t[3:]])].add({'three': 3, 'four': 4}[t[2]])
    kb = defaultdict(set)
    for f in Kl:
        if int(f[1]) == c: kb[cls(Scodes + [spread(int(x, 16)) for x in f[13:18]])].add(int(f[8]))
    RC[i] = dict(stab=len(G_), a=r4a, sizes_a=sorted(len(v) for v in ca.values()), b=dict(cb), ka=dict(ka), kb=dict(kb), n=nclass[0])
rows_ = sorted(RC)
note = ' (the first row left out: --quick)' if QUICK else ''
check(all(RC[i]['stab'] == PAGE[i][1] for i in rows_),
      'Stab(S) of each search\'s S, found here as the maps that permute the three radicals and send S to S: orders '
      + ', '.join(f'{RC[i]["stab"]:,}' for i in rows_) + note)
check(all(all(len(v) == 1 for v in RC[i]['a'].values()) and sum(1 for v in RC[i]['a'].values() if v == {3}) == PAGE[i][8]
          and sum(1 for v in RC[i]['a'].values() if v == {4}) == PAGE[i][9] for i in rows_),
      'A\'s S8 lines, classified here under that group: classes with three ' + ', '.join(str(sum(1 for v in RC[i]['a'].values() if v == {3})) for i in rows_)
      + '; with four ' + ', '.join(str(sum(1 for v in RC[i]['a'].values() if v == {4})) for i in rows_) + ' (the table\'s last two columns)' + note)
check(all(RC[i]['b'] == RC[i]['a'] and RC[i]['n'] == len(RC[i]['a']) for i in rows_),
      'B\'s SOL lines are in the same coordinates and fall in exactly those classes: on every class of S the two searches found the same spaces up to Stab(S)' + note)
check(all(RC[i]['ka'] == RC[i]['a'] == RC[i]['kb'] for i in rows_),
      'and so do the known functions, as A moved them onto S (known_rep.txt) and as B did (known-keys.txt): every class found is a known one, '
      'and every known one was found' + note)
check(all(RC[i]['sizes_a'] == sorted(v[0] for n in (3, 4) for v in Cg[gA(i)][n].values()) for i in rows_),
      'the classes here are the review\'s: the same numbers of A\'s lines in each (review/canon_out.txt)' + note)

# =====================================================================================================================
print('== Positive controls')
pl = lines('outputs', 'search-a', 'plant_all.txt') + ['== 0 1 12'] + prog('logs', '20261125-200455-r3a-plant-0112.log')
pf = defaultdict(list); cur = None; sums = {}
for l in pl:
    if l.startswith('== '): cur = l[3:].replace(' ', '_')
    elif re.fullmatch(r'[0-9a-f]{16}: first-level cosets \d+, task \d+ \[\d+,255\], S8s found \d+: FOUND', l): pf[cur].append(l.split(':')[0])
    elif re.fullmatch(r'\d+ FOUND, \d+ not', l): sums[cur] = tuple(map(int, re.findall(r'\d+', l)))
    elif not l.startswith('orbit '): pf['odd'].append(l)
krep = [l.split() for l in lines('outputs', 'search-a', 'known_rep.txt')]
rep3 = defaultdict(set)
for t in krep:
    if t[2] == 'three': rep3[t[1].replace('.', '_')].add(t[0])
check('odd' not in pf and all(sums[o] == (len(pf[o]), 0) and set(pf[o]) == rep3[o] and len(pf[o]) == PAGE[rowA[o]][8] for o in ORBITS)
      and sum(len(pf[o]) for o in ORBITS) == 209 and len(set().union(*(set(pf[o]) for o in ORBITS))) == 209,
      'A, before its run: each of the 209 known functions (outputs/search-a/known_rep.txt) FOUND from the task that covers it, 0 not '
      '(outputs/search-a/plant_all.txt for six orbits, logs/20261125-200455-r3a-plant-0112.log for 0.1.12)')
ptask = defaultdict(set); cur = None; pbad = 0
for l in pl:
    if l.startswith('== '): cur = l[3:].replace(' ', '_'); continue
    m = re.fullmatch(r'[0-9a-f]{16}: first-level cosets \d+, task (\d+) \[(\d+),(\d+)\], S8s found (\d+): FOUND', l)
    if m:
        k = int(m.group(1)); ptask[cur].add(k)
        d = A[cur]['done'].get(k)
        pbad += not (d and d[0][1:] == (int(m.group(2)), int(m.group(3))) and d[2] == int(m.group(4)))
check(pbad == 0 and sum(len(v) for v in ptask.values()) == 79,
      'the controls ran on a build of r3a from before its last edit (README.md, Builds): on each of their 79 tasks the window and the number of '
      'spaces found are those of the run\'s own done line for that task')
ctl = {}
okC = True
for c in range(7):
    L = lines('outputs', 'search-b', f'control-{c}.txt')
    m = re.fullmatch(r'SUMMARY class (\d): controls found (\d+) missed (\d+) unplaced (\d+); no-reduction members passing (\d+) failing (\d+); reference same (\d+) different (\d+)', L[-1])
    ctl[c] = tuple(map(int, m.groups()[1:]))
    nf = sum(1 for l in L if l.startswith('  FOUND ')); nr = sum(1 for l in L if l.startswith('  REFPATH ') and l.endswith('| SAME'))
    okC &= nf == ctl[c][0] == nr == ctl[c][5] == sum(1 for f in Kl if int(f[1]) == c) and not any('MISS' in l or 'DIFFERENT' in l for l in L)
check(okC and sum(v[0] for v in ctl.values()) == 626 and not any(v[1] or v[2] or v[4] or v[6] for v in ctl.values())
      and sum(v[5] for v in ctl.values()) == 626 and sum(v[3] for v in ctl.values()) == 114,
      'B, at the start of its run: 626 controls (one per entry of known-keys.txt), all found from their own first-level nodes, 0 missed; the reference '
      'implementation gives the same counts on all 626 paths; 114 no-reduction checks pass, 0 fail (outputs/search-b/control-*.txt)')

# =====================================================================================================================
print('== The review\'s recount of the first levels')
FL = {}
for o in ORBITS:
    L = lines('review', f'first_{o}.txt')
    d = dict(S=L[0], stab=int(re.fullmatch(r'\|Stab\(S\)\| (\d+)', L[1]).group(1)), rows={})
    d['surv'] = int(re.search(r'survivors (\d+)', L[0]).group(1))
    for l in L[2:]:
        m = re.fullmatch(r'(.*?): set (\d+), group (\d+), ORBITS (\d+); by weight: ([\d: ]+); orbit sizes: ([\d: ]+)', l)
        d['rows'][m.group(1)] = (int(m.group(2)), int(m.group(3)), int(m.group(4)), hist(m.group(5)), hist(m.group(6)))
    FL[o] = d
okF = True
nrec = 0
for i in range(7):
    o, c = ROW_ORBIT[i], ROW_B[i]
    d = FL[o]
    okF &= d['stab'] == PAGE[i][1] and d['surv'] == surv[o]
    wA = Counter(w for w, _, _ in A[o]['tasks'].values())
    if used[o][0] == 'lightest': row = d['rows']['light (weight <= 6) under Stab(S)']
    else: row = next(v for k, v in d['rows'].items() if k.startswith('N_R, R = radical of f%d (S restricts to dimension 2)' % (used[o][1] + 1)))
    okF &= row[0] == used[o][2] and row[2] == ntasks[o] and row[3] == dict(wA) and row[4] == hist(A[o]['hdr'].split('orbit sizes:')[1])
    wB = Counter(r['cover'] for r in Bc[c]['R'].values())
    if Bc[c]['first'].startswith('max'): rowb = d['rows']['all survivors under Stab(S)']
    elif Bc[c]['first'].startswith('rad'): rowb = row
    elif Bc[c]['first'].startswith('unc'): rowb = next(v for k, v in d['rows'].items() if k.startswith('cosets with point 48 in a radical'))
    else: rowb = None
    if rowb: nrec += 1; okF &= rowb[0] == Bc[c]['fset'] and rowb[2] == Bc[c]['n'] and rowb[3] == dict(wB)
check(okF and nrec == 5,
      'the review\'s own enumeration (review/first_*.txt): the same survivors and |Stab(S)|; A\'s seven first-level sets, orbit counts, weights and '
      'orbit sizes exactly; and B\'s first-level sets, orbit counts and covers in five of its seven classes (the two with a value at a point not recounted)')

# =====================================================================================================================
print('== The published lists and the database of [8] (B\'s scan)')
sl = lines('outputs', 'search-b', 'scan-known.log')
sc = {}
for l in sl:
    m = re.fullmatch(r'(\S+): (\d+) functions \((\d+) unparsable, (\d+) not quadratic, 0 zero\), (\d+) with n4 >= 3 \(0 not APN\)(, coefficient and table forms agree)?; by n4: ([\d: ]+)', l)
    if m: sc[m.group(1).replace('\\', '/').split('/')[-1]] = (int(m.group(2)), int(m.group(3)), int(m.group(4)), hist(m.group(7)))
check(sl[-1] == 'DONE' and len(sc) == 7 and sc['apn_8bit.txt'][0] == 12921 and sc['apn_8bit.txt'][3].get(3) == 146 and sc['apn_8bit.txt'][3].get(4) == 26
      and sc['new_apns.txt'][0] == 3775599 and sc['new_apns.txt'][3].get(3) == 63 and max(sc['new_apns.txt'][3]) == 3,
      'apn_8bit.txt: 12,921 tables, 146 with three rank-4 components and 26 with four; new_apns.txt: 3,775,599 tables, 63 with three and none with more')
check(all(max(sc[f][3]) <= 2 for f in ('blp22_8bit.txt', 'yuperrin_qam.txt', 'yuwangli_qam.txt', 'sboxu_extra.txt'))
      and [sc[f][0] for f in ('blp22_8bit.txt', 'yuperrin_qam.txt', 'yuwangli_qam.txt', 'sboxu_extra.txt')] == [6368, 5412, 8180, 32]
      and max(sc['sboxu_extra.txt'][3]) == 0,
      'the list of [3] (6,368 tables) and the two QAM lists (5,412 and 8,180): none with three or more rank-4 components; nor the 32 more functions '
      'from sboxU that the scan read (22 polynomials of Edel and Pott, 10 tables of Weng, Tan and Gong), which have none at all')
check(all(v[1] == 0 for v in sc.values()) and {f: v[2] for f, v in sc.items() if v[2]} == {'yuwangli_qam.txt': 1},
      'in all seven inputs of the scan no line was unreadable, every function with three or more is APN by direct evaluation, and one function, of '
      'yuwangli_qam.txt, is not quadratic (so not counted)')
bg = sc['bgp_quad.bin']
check(bg[0] == 3812324 and bg[3] == {0: 3485629, 1: 318963, 2: 7497, 3: 209, 4: 26} and sum(bg[3].values()) == bg[0],
      'the database of [8]: 3,812,324 rows; 209 with three rank-4 components, 26 with four, 7,497 with two, 318,963 with one, 3,485,629 with none')
cla = [l.split() for l in lines('data', 'cls-all.txt')]
rt = Counter(tuple(l[3:7]) for l in cla)
check(rt == Counter({('8:182', '6:70', '4:3', '2:0'): 209, ('8:186', '6:65', '4:4', '2:0'): 26, ('8:190', '6:64', '4:0', '2:1'): 4})
      and all(int(l[1][6:], 16) & 8 for l in cla if l[6] == '2:1'),
      'the earlier note\'s scan of that database by another program (data/cls-all.txt, classify8): 209 + 26 invariants with three or four, and 4 with a '
      'rank-2 component, which have no rank-4 component')
kb = {(c, key) for (c, key), ts in known3.items() if any(s == 'bgp_quad.bin' for s, _ in ts)}
check(kb == set(known3) and all(any(s == 'bgp_quad.bin' for s, _ in ts) for ts in known4.values()),
      'the database\'s 209 and 26 "are these": moved onto the representatives they have the canonical keys of the lists\' tables (known-keys.txt)')

# =====================================================================================================================
print('== Bellini\'s database [9]')
bs = lines('outputs', 'outside', 'bellini26-scan.log')
m_scan = re.fullmatch(r'files (\d+) headers (\d+) functions (\d+) bad (\d+) not-quadratic (\d+) not-APN (\d+)', bs[0])
bt = {tuple(map(int, re.fullmatch(r'type r2 (\d+) r4 (\d+) : (\d+)', l).groups()[:2])): int(l.split()[-1]) for l in bs[1:]}
check(m_scan and tuple(map(int, m_scan.groups())) == (256, 256, 2004969, 0, 0, 0) and bt == {(0, 0): 1970434, (0, 1): 34465, (0, 2): 70},
      'the scan of his 2,004,969 lookup tables: none unreadable, not quadratic or not APN; 1,970,434 with no rank-4 component, 34,465 with one, '
      '70 with two, none with three or more, none with a rank-2 component')
r4l = Counter(l.split()[1] for l in lines('outputs', 'outside', 'bellini26-r4.txt'))
check(r4l == Counter({'1': 34465, '2': 70}), 'the packed list of that scan (outputs/outside/bellini26-r4.txt): the 34,465 + 70 classes with a rank-4 component, by key')
jn = text('outputs', 'outside', 'bellini26-join.txt')
srcs = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in re.finditer(r'  (\S+)\s+(\d+) classes,\s+(\d+) in no other source', jn)}
check('classes in the database: 5813648, in 12 sources' in jn and len(srcs) == 12 and srcs['bellini26'] == (2004969, 2000780)
      and srcs['langevin25'][1] == 20 and srcs['taniguchi19'] == (2, 2) and srcs['kuznetsov26'][0] == 6,
      'his class list, counted by src/outside/bellini_join.py: 5,813,648 classes in twelve sources; 2,004,969 of source bellini26, 2,000,780 of them in '
      'no other; 20 of langevin25 in no other; two of taniguchi19')
jb = {m.group(1).strip(): (int(m.group(2)), [int(m.group(i)) for i in (3, 4, 5)]) for m in
      re.finditer(r'  (in no other source:|also in [\w,]+:|all:)\s+(\d+); rank-4 components 0 / 1 / 2: (\d+) / (\d+) / (\d+)', jn)}
check(jb['in no other source:'] == (2000780, [1966752, 33964, 64]) and jb['also in langevin25:'] == (524, [149, 369, 6]) and 369 + 6 == 375
      and jb['all:'] == (2004969, [1970434, 34465, 70]),
      'joined with the scan: of the 2,000,780 that only [9] has, 1,966,752 have no rank-4 component, 33,964 one, 64 two; of the 524 it shares only with '
      'Langevin\'s file, 375 have a rank-4 component')
only = jb['in no other source:'][1]
pct = [only[k] / (only[k] + bg[3][k]) for k in (0, 1, 2)]
check(round(100 * pct[0]) == 36 and round(100 * pct[1]) == 10 and pct[2] < 0.01,
      f'new this month among the classes of [8] and [9] together: {100 * pct[0]:.1f}% of those with no rank-4 component, {100 * pct[1]:.1f}% of those with '
      f'one, {100 * pct[2]:.2f}% of those with two (page: 36%, 10%, under 1%)')
kt = [l.split('\t') for l in lines('outputs', 'outside', 'known235-keys.tsv')][1:]
check(len(kt) == 235 and len({r[3] for r in kt}) == 235 and {(r[0], int(r[1])): int(r[2]) for r in kt} == {k: v[0] for k, v in tab.items()}
      and all(r[8] == {'apn_8bit.txt': 'bl21,langevin25', 'new_apns.txt': 'langevin25,millions25'}[r[0]] for r in kt)
      and all(r[4] == r[6] and r[7] == 'none' for r in kt),
      'his class key, recomputed from its definition for the 235 tables (outputs/outside/known235-keys.tsv): 235 different keys (so pairwise inequivalent '
      'by his invariant too), each a class of his database, under the list that published it and under Langevin\'s file; his M equals the one recomputed')
sy = dict(re.findall(r'  (\S+, \d) rank-4 components: (\d+ of \d+ in the list(?:; group order [\d:, ]+)?)', jn))
check(sy == {'apn_8bit.txt, 3': '146 of 146 in the list; group order 3: 144, 15: 2', 'apn_8bit.txt, 4': '26 of 26 in the list; group order 3: 25, 4: 1',
             'new_apns.txt, 3': '0 of 63 in the list'} and 146 + 26 == 172,
      'his list of classes with a linear self-equivalence of prime order (12,775 classes) holds all 146 from apn_8bit.txt with three (group order 3; 15 for '
      'two of them), all 26 with four, 172 in all, and none of the 63 from new_apns.txt')
num = dict(re.findall(r'(\w+) ([\d,.]+)(?:;|$)', next(l for l in jn.split('\n') if l.startswith('his numbers file')).split(': ', 1)[1]))
nint = lambda k: int(num[k].replace(',', ''))
check(nint('nFairDraws') == 104176566 and nint('pubFound') == srcs['bellini26'][1] == 2000780 and num['pubDrawsPerOut'] == '17.9'
      and round(nint('nOutPDraws') / nint('pubFound'), 1) == 17.9 and num['uniDrawsPerOut'] == '18.0' and round(nint('nFairOut') / nint('nUniOutDistinct'), 1) == 18.0,
      f'his own numbers file (estimate/numbers.tex in his repository): {num["nFairDraws"]} draws of the uniform sampler (page: 104 million); '
      f'{num["nOutPDraws"]} of them outside the published lists, in {num["pubFound"]} classes (as many as no other list has): {num["pubDrawsPerOut"]} draws '
      f'a class (page: each new class about 18 times); and {num["nFairOut"]} outside what he knew before that sampler, in {num["nUniOutDistinct"]} classes: '
      f'{num["uniDrawsPerOut"]} a class')

# =====================================================================================================================
print('== Langevin\'s file [10], the Taniguchi family [11], Kuznetsov\'s functions [12]')
lv = lines('outputs', 'outside', 'langevin', 'scan.log')
lt = {tuple(map(int, re.fullmatch(r'type r2 (\d+) r4 (\d+) : (\d+)', l).groups()[:2])): int(l.split()[-1]) for l in lv if l.startswith('type ')}
tot = next(l for l in lv if l.startswith('files '))
check(tot == 'files 1 headers 0 functions 11888039 bad 0 not-quadratic 0 not-APN 0' and sum(lt.values()) == 11888039 and lt[(0, 3)] == 3624 and lt[(0, 4)] == 534
      and set(lt) == {(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0)},
      f'the scan of its 11,888,039 functions: all quadratic and APN; 3,624 with three rank-4 components and 534 with four; by rank-4 count '
      f'{" / ".join(f"{lt[(0, k)]:,}" for k in range(5))}, and {lt[(1, 0)]} with a rank-2 component: the six rank distributions')
rare = Counter(tuple(l.split()[2:6]) for l in lv if l.startswith('RARE '))      # 'RARE <key> r2 a r4 b r6 c r8 d'
rare = {3: rare[('r2', '0', 'r4', '3')], 4: rare[('r2', '0', 'r4', '4')], 'r2': rare[('r2', '1', 'r4', '0')]}
lout = {}
for l in lines('outputs', 'outside', 'langevin', 'canon_out.txt'):
    t = l.split()
    if t[0] == 'K': lout[t[1]] = (int(t[3]), tuple(t[t.index('key') + 1:]))
sr = {}
for l in lines('outputs', 'outside', 'langevin', 'scan-rare.txt'):
    t = l.split()
    sr[t[0]] = (int(t[2]), int(t[4]))
lv34 = {k: v for k, v in sr.items() if v[1] in (3, 4)}
okL = len(lv34) == 4158 == len(lout) and rare == {3: 3624, 4: 534, 'r2': 233}
okL &= all(tag.split(':')[1] in lv34 and int(tag.split(':')[2][3:]) == lv34[tag.split(':')[1]][1] == v[0] for tag, v in lout.items())
check(okL, 'its 4,158 functions with three or four (outputs/outside/langevin/scan-rare.txt, named by their line in his file; his tables '
      'are not copied here) are the ones the canonical forms were computed for (canon_out.txt)')
l3 = {v[1] for v in lout.values() if v[0] == 3}; l4 = {v[1] for v in lout.values() if v[0] == 4}
check(l3 == set(K3) and l4 == set(K4) and Counter(v[0] for v in lout.values()) == Counter({3: 3624, 4: 534}),
      'by the review\'s canonical form they fall in exactly the 209 and the 26 classes, and every one of the 235 appears')
check(lines('outputs', 'outside', 'langevin', 'compare.txt') == ['functions with three rank-4 components: 3624; with four: 534',
      'their canonical forms: 209 of the 209 classes with three, 26 of the 26 with four; not among the 235: 0', 'ALL AMONG THE 235'],
      'as the comparison made for the page says (outputs/outside/langevin/compare.txt: ALL AMONG THE 235)')
tn = lines('outputs', 'outside', 'taniguchi8.out')
tk = lines('outputs', 'outside', 'taniguchi8-keys.txt')
keys_t = sorted(set(re.findall(r'key ([0-9a-f]{16})', '\n'.join(tk))))
check(len(tn) == 10 and all(l.split()[1:] == 'r2 0 r4 0 r6 85 r8 170 apn 1 quad 1'.split() for l in tn) and len(keys_t) == 2
      and all(re.search(r'key %s in the database\'s class list: %s \d none taniguchi19$' % (k, k), '\n'.join(tk), re.M) for k in keys_t),
      f'the Taniguchi family in dimension 8, generated from its formula: 10 members, quadratic, APN, no rank-4 component; two class keys '
      f'({", ".join(keys_t)}), which are the two classes of source taniguchi19 in his list')
kz = lines('outputs', 'outside', 'kuznetsov566.out')
check(len(kz) == 566 and all(l.split()[1:] == 'r2 0 r4 0 r6 85 r8 170 apn 1 quad 1'.split() for l in kz),
      'Kuznetsov\'s 566 functions: quadratic, APN, no rank-4 component')
nq = lambda f: sc[f][0] - sc[f][2]          # the quadratic functions of a list in B's scan
check(srcs['bl21'][0] == nq('apn_8bit.txt') and srcs['blp22'][0] == nq('blp22_8bit.txt') and srcs['millions25'][0] == nq('new_apns.txt')
      and srcs['sboxu_firstQAM'][0] == nq('yuwangli_qam.txt') == 8179 and srcs['sboxu_secondQAM'][0] == nq('yuperrin_qam.txt')
      and srcs['sboxu_EdelPott'][0] + srcs['sboxu_WenTanGon'][0] == nq('sboxu_extra.txt') == 32 and srcs['bellini26'][0] == int(m_scan.group(3))
      and srcs['bgp26'][0] == 3833 and srcs['taniguchi19'][0] == len(keys_t) and srcs['kuznetsov26'][0] <= len(kz) and srcs['langevin25'][0] <= sum(lt.values())
      and (srcs['sboxu_EdelPott'][0], srcs['sboxu_WenTanGon'][0], srcs['kuznetsov26'][0], srcs['langevin25'][0]) == (22, 10, 6, 3770201),
      'each of the twelve sources of his list has its scan here. As many functions scanned as he counts classes: bl21 12,921, blp22 6,368, millions25 '
      '3,775,599, sboxu_firstQAM 8,179 (the list\'s 8,180 less one that is not quadratic), sboxu_secondQAM 5,412, sboxu_EdelPott and sboxu_WenTanGon '
      '22 + 10 = 32, bellini26 2,004,969, taniguchi19 2; more functions than classes: kuznetsov26 (566 for 6), langevin25 (11,888,039 for 3,770,201). '
      'His twelfth, bgp26, is the 3,833 classes new in the database of [8], whose every row B\'s scan read (that they are among its rows is not recounted here)')

# =====================================================================================================================
print('== Costs')
pil = prog('logs', '20261125-180251-r3-pilot-light.log')
m = re.search(r'first=light: (\d+) cosets of weight <= 6, (\d+) orbits; tasks by weight: ([\d: ]+);', '\n'.join(pil))
byw = hist(m.group(3))
ps = defaultdict(list)
for l in lines('outputs', 'search-a', 'setup', 'pilot_0_1_12_light_s20000.txt'):
    if l.startswith('done '): ps[int(l.split()[3])].append(float(l.split()[-2]))
est = sum(byw[w] * sum(ps[w]) / len(ps[w]) for w in byw) / 3600
fl12 = FL['0_1_12']['rows']['light (weight <= 6) under Stab(S)']
check(int(m.group(2)) == 171773 == fl12[2] and byw == fl12[3] and sorted(len(v) for v in ps.values()) == [1, 2, 6] and 28000 < est < 32000,
      f'the pilot (the search of the earlier notes on the least symmetric class): 171,773 first-level tasks, as the review counts too; nine sampled, '
      f'at the mean seconds per weight they come to {est:,.0f} thread-hours (page: about 30,000)')
check(2900 < hoursA < 3100, f'search A, with the two lemmas: {hoursA:,.0f} thread-hours for all seven classes (page: about 3,000)')
# B's estimate of its first levels (r3-check.md, section 6): the nodes of each first level by cover (sizing/covers.log) times
# the seconds a node of that cover took in its samples, which the write-up pools as 107 / 73 / 60 / 36 / 27 s for covers
# 3 / 6 / 9 / 12 / 15 (cover 0 as 3, above 15 as 15)
covh, cur = {}, None
for l in lines('outputs', 'search-b', 'sizing', 'covers.log'):
    m = re.search(r'r3b_search_h\.exe (\d) 0 1 1 nul --first (\w+) (\w+) (\w+) --covers', l)
    if m: cur = (int(m.group(1)), m.group(2)); continue
    m = re.match(r'covers of (\d+) nodes: (.*)', l)
    if m: covh[cur] = (int(m.group(1)), hist(m.group(2)))
WRITEUP = {3: 107, 6: 73, 9: 60, 12: 36, 15: 27}
pool = defaultdict(list)
for f in sorted(os.listdir(P('outputs', 'search-b', 'sizing'))):
    if f.startswith('survey-') and f.endswith('.txt') and 'maxkey' not in f:
        for l in lines('outputs', 'search-b', 'sizing', f):
            t = l.split()
            if t and t[0] == 'R' and 'cpu' in t: pool[int(t[t.index('cover') + 1])].append(int(t[-1]) / 1000)
kept = {c: sum(pool[c]) / len(pool[c]) for c in WRITEUP}
est_h = lambda key, rates: sum(n * rates[min(max(c, 3), 15)] for c, n in covh[key][1].items()) / 3600
more = {name: est_h((5, 'item'), r) - est_h((5, 'rad'), r) + est_h((6, 'item'), r) - est_h((6, 'rad'), r) for name, r in (('w', WRITEUP), ('k', kept))}
check(covh[(5, 'rad')][0] == 15238 and covh[(6, 'rad')][0] == 32735 and covh[(5, 'rad')][1] == dict(Counter(r['cover'] for r in Bc[ROW_B[5]]['R'].values()))
      and round(more['w']) == 754 and [round(est_h(k, WRITEUP)) for k in ((5, 'item'), (5, 'rad'), (6, 'item'), (6, 'rad'))] == [544, 251, 998, 537],
      f'B\'s estimate before its run (r3-check.md, section 6), its arithmetic only: by the write-up\'s pooled seconds a node, a value at a point instead of '
      f'N_R in the two least symmetric classes comes to 544 + 998 thread-hours against 251 + 537, {more["w"]:.0f} more (page: about 750). '
      f'The sizing files keep {sum(len(pool[c]) for c in WRITEUP)} of the 64 samples behind those seconds; by them alone, {more["k"]:.0f} more')

# =====================================================================================================================
print('== Builds and re-runs for this folder (logs/rerun)')
bl_ = text('logs', 'rerun', 'builds.log')
tied = re.findall(r'^(\S+\.exe)  sha256 [0-9a-f]{64}.*\n  against \S+ built from (?:this folder|[^:]+): disassembly (\d+) and (\d+) lines, (IDENTICAL|DIFFERENT)', bl_, re.M)
check({t[0] for t in tied if t[3] == 'IDENTICAL'} >= {'r3a.exe', 'r3b_run.exe', 'r3b_ctl.exe', 'rv3_canon.exe', 'rv3_first.exe', 'scan_luts.exe', 'r3b_scan.exe', 'r3b_known.exe'}
      and not [t for t in tied if t[3] != 'IDENTICAL'],
      'logs/rerun/builds.log: each binary that ran, against a build of this folder\'s source: identical in disassembly (' + ', '.join(t[0] for t in tied) + ')')
rr = {n: text('logs', 'rerun', n + '.log') for n in ('setup', 'search-a', 'search-b', 'review', 'compare', 'outside', 'join')}
bad = [(n, l) for n, t in rr.items() for l in t.split('\n') if l.startswith('# result:') and re.search(r'DIFFER|ABSENT|is not in', l)]
nres = sum(t.count('# result:') for t in rr.values())
exits = Counter(l for t in rr.values() for l in re.findall(r'^# exit (-?\d+)', t, re.M))
# Two of the re-run jobs were still waiting for the machine when this folder was committed. Their logs end
# '# <group> done' once they have run; until then the lines they will add are reported as pending, not ok.
WAITING = {'search-a': ('20261207-153420-bundle-r3-rerun-3', [
               ('the controls of orbit 0.1.12 a second time, every line logged',
                r'^# result: the 17 lines of logs/20261125-200455-r3a-plant-0112\.log \(the functions with three\) are among its lines, the same; its other 25 lines .*: all FOUND$')]),
           'outside': ('20261207-145841-bundle-r3-rerun-2', [
               ('the canonical forms of Langevin\'s 4,158 functions again, and their comparison with the 235',
                r'^# result: rr\\lv_canon_out\.txt equals runs\\known\\langevin\\canon_out\.txt .*\n(?:.*\n)*# result: rr\\lv_compare\.txt equals runs\\known\\langevin\\compare\.txt ')])}
finished = {n: t.rstrip().split('\n')[-1] == f'# {n} done' for n, t in rr.items()}
check(not bad and set(exits) == {'0'} and all(finished[n] for n in rr if n not in WAITING),
      f'logs/rerun/*.log (written by logs/rerun/rerun.py, which makes each comparison and writes its "# result" line): {sum(exits.values())} commands '
      f'run again from this folder\'s builds, all ending with exit code 0; {nres} comparisons with the files here, none different' + (f' {bad[:2]}' if bad else ''))
for n, (job, items) in WAITING.items():
    for what, pat in items:
        if finished[n]:
            check(bool(re.search(pat, rr[n], re.M)), f'logs/rerun/{n}.log, the part that ran last (job {job}): {what}: as before')
        else:
            pend.append(what)
            print(f'pending {what}: job {job} had not had its turn on the machine when this folder was committed; when it has, '
                  f'logs/rerun/{n}.log ends "# {n} done" and this line reads ok')
plant1 = re.search(r'^# result: 42 known spaces to check, 42 FOUND, 0 not: the 17 functions with three .* and the 25 triples of the functions with four', rr['search-a'], re.M)
check(bool(plant1), 'the controls of orbit 0.1.12 again from this folder\'s build (their first run here): 42 known spaces, 42 FOUND, 0 not: the 17 functions with '
      'three and the 25 triples of the functions with four that lie in this class of S')
smA = re.findall(r'# result: orbit ([\d.]+): (\d+) tasks run again, (\d+) spaces found; done lines .* equal the run\'s for every task', rr['search-a'])
smB = re.findall(r'# result: class (\d): (\d+) nodes run again, (\d+) SOL lines; R lines .* equal the run\'s for every node', rr['search-b'])
check(len(smA) == 7 and len(smB) == 7,
      f'among them a sample of the searches themselves: {sum(int(x[1]) for x in smA)} tasks of A ({sum(int(x[2]) for x in smA)} spaces) and '
      f'{sum(int(x[1]) for x in smB)} nodes of B ({sum(int(x[2]) for x in smB)} solutions), every count and every space as in the run')
whole = lambda n, s: s in rr[n].split('\n')
check(whole('review', 'ALL AGREE') and whole('compare', 'ALL COMPARED CLASSES AGREE') and whole('search-b', 'COMPLETE')
      and len(re.findall(r'-> complete$', rr['search-b'], re.M)) == 7 and 'NOT COMPLETE' not in rr['search-b'],
      'and the three comparisons end as they did: the review\'s ALL AGREE, B\'s tally COMPLETE (each of its seven classes complete), r3_compare.py\'s '
      'ALL COMPARED CLASSES AGREE')

# =====================================================================================================================
# the list of classes
bkey = {(r[0], int(r[1])): r[3] for r in kt}
where3 = {}
for i in range(7):
    for key in Cg[gA(i)][3]:
        where3[key] = (i, Cg[gA(i)][3][key][0], Cg[gB(i)][3][key][0])
where4 = defaultdict(list)
for i in range(7):
    for key in Cg[gA(i)][4]:
        where4[key].append((i, Cg[gA(i)][4][key][0], Cg[gB(i)][4][key][0]))
out = ['# The 209 classes with three rank-4 components, and the 26 with four', '',
       'Written by tally.py. One line per class: the list and row (counting from 1) of its table; the class of its S (search A\'s orbit, search B\'s '
       'class; the graphs are the rows of the page\'s table, in order: ' + '; '.join(f'{dot(ROW_ORBIT[i])} = {ROW_B[i]} = {PAGE[i][0]}' for i in range(7))
       + '); how many of A\'s S8 lines and of B\'s SOL lines are in the class; Bellini\'s class key for the table (`outputs/outside/known235-keys.tsv`); '
       'and the review\'s canonical form of its space under GL(8,2) (`review/canon_out.txt`: 8 forms as 28-bit codes, bit k = the k-th pair i < j in '
       'lexicographic order). The lookup tables themselves are in `outputs/search-b/scan-known.txt` (the `lut` field of the HIT lines of the two lists).', '',
       '## Three rank-4 components (209)', '', '| list | row | S: A | S: B | lines A | lines B | Bellini\'s key | canonical form |', '|---|---|---|---|---|---|---|---|']
for key, (lst, row) in sorted(K3.items(), key=lambda kv: (kv[1][0], kv[1][1])):
    i, na, nb = where3[key]
    out.append(f'| {lst} | {row} | {dot(ROW_ORBIT[i])} | {ROW_B[i]} | {na} | {nb} | {bkey[(lst, row)]} | {" ".join(key)} |')
out += ['', '## Four rank-4 components (26)', '',
        'Each is met in every class of S that three of its four forms span; lines A and lines B are given class by class, in the same order.', '',
        '| list | row | S: A | S: B | lines A | lines B | Bellini\'s key | canonical form |', '|---|---|---|---|---|---|---|---|']
for key, (lst, row) in sorted(K4.items(), key=lambda kv: kv[1][1]):
    w = sorted(where4[key])
    out.append(f'| {lst} | {row} | {", ".join(dot(ROW_ORBIT[i]) for i, _, _ in w)} | {", ".join(str(ROW_B[i]) for i, _, _ in w)} | '
               f'{", ".join(str(a) for _, a, _ in w)} | {", ".join(str(b) for _, _, b in w)} | {bkey[(lst, row)]} | {" ".join(key)} |')
with open(P('outputs', 'classes.md'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out) + '\n')
check(len(where3) == 209 and len(where4) == 26 and sum(v[1] for v in where3.values()) + sum(a for v in where4.values() for _, a, _ in v) == 6438,
      'outputs/classes.md written: 209 + 26 classes, holding all 6,438 lines of A')

print()
print(f'{len(fails)} FAILED' if fails else 'all checks passed' + (f'; {len(pend)} pending until the re-run jobs named in them have run' if pend else ''))
print('''
Not checked from files here (the page states them; they rest on reading the code, on mathematics, or on outside sources):
  - that the searches are exhaustive: the two lemmas and the first levels (proved on the page, re-derived in
    review/review-r3-classify.md), and the programs below the first level, which the review read; here only their outputs
  - that the review's canonical forms under GL(8,2) are right: equal forms are equal images under explicit maps
    (review/rv3_canon.cpp). They are what ties a class to the row of its table in the lists and tells the classes of
    the seven S apart; here they are taken from review/canon_out.txt. Under Stab(S) the classes are recounted above,
    with the known functions as the two searches moved them onto S (those moves are the searches' own)
  - EA-classes as GL(8,2)-orbits of the spaces of forms, and EA = CCZ for quadratic APN functions (Yoshiara [7])
  - that search B's author worked without A's code, data or results (r3-check.md, section 8), what its brief said,
    and who wrote what
  - what the two searches share and do not share in their code: the sources
  - the day the runs ended and A's 12 threads (in the job runner's lines and records, which the published logs
    do not have; README.md gives them), and that the times include the runner's pauses
  - that everything ran on one machine with one compiler
  - the review's own tie of three binaries to their sources (its write-up, "Which source ran"): logs/rerun/builds.log
    is the tie made again from this folder. And closure under the stabiliser, which is the review's program's
    result (the CLOSURE lines of review/canon_out.txt), not recomputed here
  - that any other first level would have cost B about 750 thread-hours more: an estimate made before the run
    (r3-check.md, section 6). Its arithmetic is rechecked above; the seconds a node it starts from are the
    write-up's, pooled from 64 samples of which the sizing files keep 38
  - the published lists and databases themselves, which are not in this folder: only the scans' outputs and logs are.
    The numbers that need Bellini's two repositories present to be made again are those of
    outputs/outside/bellini26-scan.log, bellini26-r4.txt, bellini26-join.txt, known235-keys.tsv and taniguchi8-keys.txt
  - what the papers say: the spectrum W3 of [2]; type 4 of Table 5.1 in [4] and its 146 and 63; Theorem 2 of [3];
    that the database of [8] holds one function of each class; Bellini's sampler and his estimate [9] (his numbers
    of draws are read from his repository's own file); that no earlier classification of this case exists
  - the earlier notes' results: at most four rank-4 components; the 26 with four are all there are; no APN space
    holds the triangle's S''')
sys.exit(1 if fails else 0)
