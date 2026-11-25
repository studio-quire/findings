# Rechecks every number of the page "The quadratic APN functions in dimension 8 with four rank-4 components are the 26
# known ones" from this folder's files, without rerunning a search, and writes outputs/classes.md (the 26 classes).
# Run from the folder: python tally.py  (or with --root DIR). Python 3.9 or later, standard library only.
# Prints one line per check: ok, FAIL, or pending (the second search's outputs, until they are copied in), then a
# summary and the page's statements that no file here can check. Exit code 1 if anything fails.
# A separate Claude Opus 5.5 instance, for Rowen, 2026-11-25.
import os, re, sys
from collections import Counter
from fractions import Fraction

root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(root, *a)
fails, pend = [], []


def check(ok, what):
    print(('ok      ' if ok else 'FAIL    ') + what)
    if not ok: fails.append(what)
    return ok


def pending(what):
    print('pending ' + what)
    pend.append(what)


def text(*a):
    return open(P(*a), encoding='utf-8-sig').read()


def lines(*a):
    t = text(*a)
    return t.split('\n')[:-1] if t.endswith('\n') else t.split('\n')


def packed(*a):
    """A packed output file: {name: [lines]}, each original preceded by a line '==> name <=='."""
    out, name = {}, None
    for l in lines(*a):
        if l.startswith('==> ') and l.endswith(' <=='):
            name = l[4:-4]; out[name] = []
        else:
            out[name].append(l)
    return out


def span(vecs):
    """Canonical form of the span of some bit vectors: the fully reduced echelon basis, sorted."""
    rows = []
    for v in vecs:
        for r in rows: v = min(v, v ^ r)
        if v:
            rows = [min(r, r ^ v) for r in rows]; rows.append(v); rows.sort(reverse=True)
    return tuple(rows)


def s8span(line):
    return span([int(t, 16) for t in line.split()[-8:]])


def rank_rows(rows):
    piv = []
    for v in rows:
        for b in piv: v = min(v, v ^ b)
        if v:
            piv.append(v); piv.sort(reverse=True)
    return len(piv)


def kv(line):
    """'tuples 1 sets 1 ... nodes a b c d found 0' as a dict, nodes as a list."""
    t, d, j = line.split(), {}, 0
    while j < len(t):
        if t[j] == 'nodes': d['nodes'] = [int(x) for x in t[j + 1:j + 5]]; j += 5
        else: d[t[j]] = int(t[j + 1]); j += 2
    return d


CLASSES = (0, 1, 2)
GL4 = 20160

# ---------------------------------------------------------------------------------------------------------------------
print('== The configurations')
# 4x4 matrices over F_2 as four row nibbles (row i = nibble i, as in data/configs.txt)
def _x(a, B):
    r = 0
    for j in range(4):
        if a >> j & 1: r ^= B[j]
    return r
def mul(A, B):
    return tuple(_x(A[i], B) for i in range(4))
I4 = (1, 2, 4, 8)
def add(A, B): return tuple(a ^ b for a, b in zip(A, B))
def minpoly(T):
    pw = [I4]
    for _ in range(4): pw.append(mul(pw[-1], T))
    for d in range(1, 5):
        for low in range(1 << d):
            p = low | 1 << d
            M = (0, 0, 0, 0)
            for k in range(d + 1):
                if p >> k & 1: M = add(M, pw[k])
            if M == (0, 0, 0, 0): return p
allT = [tuple(x >> 4 * i & 15 for i in range(4)) for x in range(1 << 16)]
inv = [T for T in allT if rank_rows(T) == 4]
good = [T for T in inv if rank_rows(add(T, I4)) == 4]
check(len(inv) == GL4, f'|GL(4,2)| = {len(inv):,} (counted)')
check(len(good) == 5824, f'T with T and T+1 invertible: {len(good):,} (counted)')
def shift(p):   # p(x+1)
    out, d = 0, p.bit_length() - 1
    for k in range(d + 1):
        if p >> k & 1:
            q = 1   # (x+1)^k
            for _ in range(k): q = q ^ (q << 1)
            out ^= q
    return out
def recip(p):
    d = p.bit_length() - 1
    return sum(1 << (d - k) for k in range(d + 1) if p >> k & 1)
mp = Counter(minpoly(T) for T in good)
classes, seen = [], set()
for p in sorted(mp):        # the 24 orders of the four solids act on T through p(x) -> p(x+1) and the reciprocal
    if p in seen: continue
    orb, todo = set(), [p]
    while todo:
        q = todo.pop()
        if q in orb: continue
        orb.add(q); todo += [shift(q), recip(q)]
    seen |= orb; classes.append(sorted(orb))
size = {tuple(c): sum(mp[q] for q in c) for c in classes}
stab = {c: Fraction(24 * GL4, n) for c, n in size.items()}
check(len(classes) == 3, f'they fall into 3 classes (minimal polynomials {", ".join("{" + " ".join(hex(q) for q in c) + "}" for c in classes)}), '
      f'of {", ".join(str(size[tuple(c)]) for c in classes)} T: stabilisers by the orbit-stabiliser count, 24 |GL(4,2)| / size = {", ".join(str(stab[tuple(c)]) for c in classes)}')
check(Fraction(24 * GL4) * (Fraction(1, 288) + Fraction(1, 120) + Fraction(1, 4320)) == 5824,
      '24 |GL(4,2)| (1/288 + 1/120 + 1/4320) = 5,824')
cfg = {}
for l in lines('data', 'configs.txt'):
    f = l.split()
    if f[0] == '4':
        T = int(f[1], 16); cfg[len(cfg)] = (tuple(T >> 4 * i & 15 for i in range(4)), int(f[3]), int(f[4]))
cls_of = lambda T: next(tuple(c) for c in classes if minpoly(T) in c)
check(len(cfg) == 3 and [cfg[c][2] for c in CLASSES] == [288, 120, 4320]
      and all(size[cls_of(cfg[c][0])] == cfg[c][1] and stab[cls_of(cfg[c][0])] == cfg[c][2] for c in CLASSES)
      and len({cls_of(cfg[c][0]) for c in CLASSES}) == 3,
      'data/configs.txt: one T from each class, numbered 0, 1, 2 with |Gamma| 288, 120, 4320 and class sizes 1680, 4032, 112')
check(minpoly(cfg[2][0]) == 0b111, "class 2's T has T^2 + T + 1 = 0: its four solids are four of the five {(x, lx)}, l in F_4 or infinity, of F_16^2")
bc = text('outputs', 'search-b', 'config.txt')
m = re.search(r'with N\+I invertible: (\d+) .*?by min poly: (.*)', bc)
theirs = {int(a, 16): int(b) for a, b in (x.split(':') for x in m.group(2).split())}
check(int(m.group(1)) == 5824 and theirs == dict(mp) and 'unordered classes (sets of min polys over the 24 orderings): 3' in bc
      and 'ALL CHECKS PASSED' in bc, "search B's own configuration count (outputs/search-b/config.txt): 5,824 T, the same split by minimal polynomial, 3 classes")
rv = {}
for c, f in ((1, 'canon_found_c1.txt'), (2, 'canon_found_c2.txt')):
    m = re.match(r'cfg (\d) T (\w+) \|Gamma\| (\d+) \(configs.txt (\d+)\)', lines('review', f)[0]); rv[c] = int(m.group(3))
rl = text('logs', 'rerun', 'review.log')
m = re.search(r'cfg 0 T 125a \|Gamma\| (\d+)', rl); rv[0] = int(m.group(1))
check(rv == {0: 288, 1: 120, 2: 4320} and lines('review', 'canon_found_c2.txt')[1].startswith('T with T, T+1 invertible: 5824;'),
      "the review's own Gamma: 288, 120, 4320 (review/canon_*.txt; class 0's in logs/rerun/review.log), and its own count of 5,824 T")
pairs4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
def alt4(m6):
    r = [0] * 4
    for k, (i, j) in enumerate(pairs4):
        if m6 >> k & 1: r[i] |= 1 << j; r[j] |= 1 << i
    return r
check(sum(rank_rows(alt4(m6)) == 4 for m6 in range(64)) == 28, 'nondegenerate alternating forms on F_2^4: 28 (counted)')

# ---------------------------------------------------------------------------------------------------------------------
print('== The orbits of form tuples')
reps = {c: [tuple(map(int, l.split())) for l in lines('data', f'reps_r4_c0{c}.txt')] for c in CLASSES}
check([len(reps[c]) for c in CLASSES] == [2517, 5477, 326] and sum(len(reps[c]) for c in CLASSES) == 8320
      and all(len(set(reps[c])) == len(reps[c]) for c in CLASSES), 'representatives: 2,517 / 5,477 / 326, distinct, 8,320 in all (data/reps_r4_c0*.txt)')
orb = {c: [l.split() for l in lines('review', f'orbits_c0{c}.txt')] for c in CLASSES}
check(all([tuple(map(int, o[1:5])) for o in orb[c]] == reps[c] and [int(o[0]) for o in orb[c]] == list(range(len(reps[c])))
          and sum(int(o[10]) for o in orb[c]) == 28 ** 4 == 614656 for c in CLASSES),
      "the review's own orbits (review/orbits_c0*.txt) are the same representatives line for line, sizes adding up to 28^4 = 614,656 in each class")
cl = text('logs', 'rerun', 'classes.log') + text('logs', '20261115-164459-r4-reps-c00.log')
bs = {int(c): (int(n), int(g), int(o)) for c, n, g, o in re.findall(r'cfg (\d): \|Gamma\| \d+, tuples 614656, orbits \d+, sum of orbit sizes 614656, Burnside (\d+)/(\d+) = (\d+)\.0+', cl)}
check(set(bs) == {0, 1, 2} and all(bs[c][0] == bs[c][1] * bs[c][2] and bs[c][2] == len(reps[c]) and bs[c][1] == cfg[c][2] for c in CLASSES),
      'by Burnside too: 724,896/288, 657,240/120 and 1,408,320/4,320 orbits (the orbit program, logs/rerun/classes.log and the 2026-11-15 job log)')

# ---------------------------------------------------------------------------------------------------------------------
print('== The first search (fivecheck): 8,320 outputs')
out = {c: packed('outputs', 'fivecheck', f'c4c0{c}.txt') for c in CLASSES}
check(all(sorted(out[c]) == [f'l_r4_c0{c}_{i:06d}.txt' for i in range(len(reps[c]))] for c in CLASSES),
      'one output per representative, none missing or extra')
st = {c: Counter() for c in CLASSES}; info = {}; secs = 0.0; bad = []
for c in CLASSES:
    for i, rep in enumerate(reps[c]):
        L = out[c][f'l_r4_c0{c}_{i:06d}.txt']
        m = re.fullmatch(r'tuple (\d+) (\d+) (\d+) (\d+) processed (\d)', L[0])
        d = kv(L[1])
        s8 = [l for l in L if l.startswith('S8 ')]
        apn = re.fullmatch(r'APN (\d+) of (\d+)', next(l for l in L if l.startswith('APN ')))
        sec = float(next(l for l in L if l.startswith('seconds ')).split()[1])
        secs += sec
        if not (m and tuple(map(int, m.groups()[:4])) == rep and L[-1] == 'DONE' and d['tuples'] == 1): bad.append((c, i, 'header/DONE'))
        proc = int(m.group(5))
        if d['sets'] == 0 and not (proc or d['k4'] or d['k5'] or d['skippedK3'] or d['f0'] or d['found'] or any(d['nodes'])): state = 'inadmissible'
        elif d['sets'] == 1 and d['k4'] == 1 and proc == 1 and d['skippedK3'] == 0 and d['nodes'][0] > 0 and d['f1'] >= 15: state = 'processed'
        elif d['sets'] == 1 and d['skippedK3'] == 1 and proc == 0 and d['k4'] == 0: state = 'skipped'
        else: state = 'odd'; bad.append((c, i, 'state'))
        if not (int(apn.group(1)) == int(apn.group(2)) == len(s8) == d['found']): bad.append((c, i, 'counts'))
        st[c][state] += 1
        info[c, i] = dict(state=state, f1=d['f1'], s8=s8, d=d, sec=sec, L=L)
check(not bad, 'each output names its tuple, ends DONE, and is in one of three states: inadmissible (sets 0, nothing else), '
      'processed (sets 1, k4 1, processed 1, first-level nodes > 0), or skipped (skippedK3 1)' + (f' {bad[:3]}' if bad else ''))
check([st[c]['inadmissible'] for c in CLASSES] == [875, 1911, 97] and [st[c]['processed'] for c in CLASSES] == [1642, 3566, 228]
      and [st[c]['skipped'] for c in CLASSES] == [0, 0, 1],
      'inadmissible 875 / 1,911 / 97; processed 1,642 / 3,566 / 228; skipped 0 / 0 / 1')
adm = [st[c]['processed'] + st[c]['skipped'] for c in CLASSES]
check(adm == [1642, 3566, 229] and sum(adm) == 5437, 'admissible orbits 1,642 / 3,566 / 229, 5,437 in all')
check(all((info[c, i]['d']['sets'] == 1) == (orb[c][i][6] == '1') for c in CLASSES for i in range(len(reps[c]))),
      "the review's admissibility (all 3 x 614,656 tuples, by plain radicals) agrees with every output's sets")
dims = Counter((c, o[6], o[8]) for c in CLASSES for o in orb[c])
indep = sum(n for (c, a, dm), n in dims.items() if a == '1' and dm == '4')
dep = [(c, int(o[0]), int(o[10])) for c in CLASSES for o in orb[c] if o[8] != '4']
check(indep == 5436 and dep == [(2, 325, 3)] and orb[2][325][6] == '1',
      "span dimension (review): 4 in 5,436 admissible orbits; 3 only at class 2's representative 325, an orbit of three "
      "tuples, admissible; never 2")
sk = [(c, i) for c in CLASSES for i in range(len(reps[c])) if info[c, i]['d']['skippedK3']]
L325 = info[2, 325]['L']
check(sk == [(2, 325)] and L325[-3:] == ['APN 0 of 0', 'seconds 0.0', 'DONE'] and L325[0].endswith('processed 0'),
      'skippedK3 is set only at class 2\'s 325, whose output otherwise ends like a searched case with no result (APN 0 of 0, DONE)')
# the job logs: every output's numbers in exactly one line, and nothing else
jobs = ['20261106-031857-check5-c4c2', '20261115-010400-r4-classify', '20261115-180700-r4-classify',
        '20261116-101606-r4-classify', '20261116-164543-r4-classify']
seen_log = Counter(); k3line = []
for j in jobs:
    c = None
    for l in lines('logs', j + '.log'):
        m = re.fullmatch(r'(\d+) tuples', l.strip())
        if m: c = {326: 2, 2517: 0, 5477: 1}[int(m.group(1))]; continue
        m = re.fullmatch(r'tuple (\d+): k(\d) f1 (\d+) nodes (\d+) (\d+) (\d+) (\d+) found (\d+) APN (\d+), ([\d.]+) s', l.strip())
        if m:
            i = int(m.group(1)); x = info[c, i]; d = x['d']
            want = (3 if d['skippedK3'] else 4 if d['k4'] else 5, d['f1'], *d['nodes'], d['found'], len(x['s8']), x['sec'])
            got = (int(m.group(2)), int(m.group(3)), *map(int, m.group(4, 5, 6, 7, 8, 9)), float(m.group(10)))
            seen_log[c, i] += 1 if got == want else 1000
            if m.group(2) == '3': k3line.append((c, i))
check(len(seen_log) == 8320 and set(seen_log.values()) == {1},
      'each of the 8,320 outputs matches exactly one result line of the five job logs (2026-11-06 for class 2\'s first 88, '
      'then the four r4-classify jobs), and the logs have no other: each representative ran once')
check(k3line == [(2, 325)], "the job log's line for class 2's 325 reads k3 (span dimension 3), the only one")
hours = secs / 3600
check(round(hours, -1) == 3270, f'the runs add up to {hours:,.1f} hours of representative time, one thread each ("about 3,270")')
# the spaces found
s8 = {c: {i: info[c, i]['s8'] for i in range(len(reps[c])) if info[c, i]['s8']} for c in CLASSES}
check(not s8[0] and {i: len(v) for i, v in s8[1].items()} == {5203: 1}
      and {i: len(v) for i, v in s8[2].items()} == {2: 48, 4: 48, 176: 20, 208: 24, 230: 36},
      'spaces found: none in class 0; one in class 1 (at 5203); 176 in class 2, at representatives 2, 4, 176, 208, 230')
alls8 = [l for c in CLASSES for v in s8[c].values() for l in v]
check(all(l.startswith('S8 APN rad0 186 rad2 65 rad4 4 rad6 0 :') for l in alls8),
      'every space found passed the APN check from scratch and has radicals of dimension 0, 2, 4 on 186, 65, 4 forms: '
      'amplitude distribution [0^186, 2^65, 4^4], exactly four rank-4 components')
check(all(info[c, i]['d']['k4'] == 1 for c in CLASSES for i in s8[c]), 'the forms of each tuple where spaces were found span 4 dimensions')
for c, f in ((1, 'found_c01_full.txt'), (2, 'found_c02_full.txt')):
    check(Counter(lines('outputs', 'fivecheck', f)) == Counter(l for v in s8[c].values() for l in v),
          f'outputs/fivecheck/{f} holds exactly the S8 lines of class {c}\'s outputs')
st0 = text('outputs', 'fivecheck', 'flat_c00.txt'); sl = text('outputs', 'fivecheck', 'slevel_r4.txt')
check(st0.count('same') == 6 and 'differ' not in st0 and re.search(r'6000 agree, 0 disagree', sl),
      "class 0's stage checks: the run's sieve equals plain evaluation on 6 samples; 6,000 tuples accepted or rejected as plain radicals say")

# ---------------------------------------------------------------------------------------------------------------------
print('== Identification')
def where(f):
    ids, notin, summary = {}, [], None
    for l in lines('outputs', 'fivecheck', f):
        m = re.fullmatch(r'line (\d+) class (\d+) rep (\d+) id (.*)', l.strip())
        if m: ids[int(m.group(1))] = (int(m.group(3)), m.group(4).strip())
        elif re.fullmatch(r'line \d+: not in this class of solids', l.strip()): notin.append(int(l.split()[1][:-1]))
        else: summary = l.strip()
    return ids, notin, summary
fw2, _, sum2 = where('found_c02_where.txt'); fw1, _, sum1 = where('found_c01_where.txt')
kw2, kn2, _ = where('known_where.txt'); kw1, kn1, _ = where('known_where1.txt')
check(Counter(r for r, _ in fw2.values()) == Counter({2: 48, 4: 48, 176: 20, 208: 24, 230: 36}) and len(fw2) == 176
      and [r for r, _ in fw1.values()] == [5203], "the where files place the found spaces at those representatives")
ids2, ids1 = {x for _, x in fw2.values()}, {x for _, x in fw1.values()}
check(len(ids2) == 25 and sum2 == '176 lines, 25 classes' and len(ids1) == 1 and sum1 == '1 lines, 1 classes',
      'class 2: 25 classes (canonical ids under Gamma); class 1: one')
check(sorted(kn2) == [26] and len(kw2) == 25 and sorted(kn1) == list(range(1, 26)) and list(kw1) == [26],
      'the 26 known (data/known4.txt): 25 in class 2, line 26 in class 1, none in class 0')
check({x for _, x in kw2.values()} == ids2 and {x for _, x in kw1.values()} == ids1 and len(ids1 | ids2) == 26,
      'the found ids are exactly the known ids: 26 classes, all known')
def canon(f):
    L = lines('review', f); body = [l for l in L if l.startswith('line ')]
    res = {}
    for l in body:
        m = re.match(r'line (\d+) (APN|notAPN) rad0 (\d+) rad2 (\d+) rad4 (\d+) rad6 (\d+)(.*)', l)
        tail = m.group(7)
        mc = re.search(r'class (\d+) id (.*)', tail)
        res[int(m.group(1))] = (m.group(2) == 'APN' and m.group(3, 4, 5, 6) == ('186', '65', '4', '0'),
                                (int(mc.group(1)), mc.group(2).strip()) if mc else None)
    return res
cf2, cf1 = canon('canon_found_c2.txt'), canon('canon_found_c1.txt')
ck2, ck1 = canon('canon_known_c2.txt'), canon('canon_known_c1.txt')
cb2, cb1 = canon('canon_bl_c2.txt'), canon('canon_bl_c1.txt')
allc = [cf2, cf1, ck2, ck1, cb2, cb1]
check(all(ok for d in allc for ok, _ in d.values()) and len(cf2) == 176 and len(cf1) == 1,
      "the review's plain evaluation: all 177 found spaces and the 26 known are APN with ranks 186 / 65 / 4")
pair = {(fw2[k][1], cf2[k][1][0]) for k in fw2}
check(len(pair) == 25 and len({a for a, _ in pair}) == 25 and len({b for _, b in pair}) == 25,
      "the review's own Gamma and normal form split class 2's 176 spaces into the same 25 classes")
rid = lambda d: {v[1][1] for v in d.values() if v[1]}
check(rid(cf2) == rid(ck2) == rid(cb2) and len(rid(cf2)) == 25 and rid(cf1) == rid(ck1) == rid(cb1) and len(rid(cf1)) == 1,
      "in the review's ids too, the found classes are the known ones and those of the 26 tables taken from apn_8bit.txt")
k4 = [s8span(l) for l in lines('data', 'known4.txt')]
bl = {s8span(l): (int(l.split()[0]), int(l.split()[1])) for l in lines('review', 'bl_n4.txt')}
check(len(set(k4)) == 26 and set(k4) == set(bl) and sorted(t for t, _ in bl.values()) == list(range(12631, 12656)) + [12733]
      and {n for _, n in bl.values()} == {4},
      "the 26 known spaces are those of tables 12631-12655 and 12733 of apn_8bit.txt (review/bl_n4.txt: the review's scan, "
      "each with exactly four rank-4 components)")
# the reference file: the same 26 tables, by their lookup tables
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]
def rank_counts(ps):
    """ps: the 8 coordinate forms (row i in byte i); the ranks of all 255 component forms, by Gray code."""
    cnt, cur = Counter(), 0
    for g in range(1, 256):
        cur ^= ps[(g & -g).bit_length() - 1]
        cnt[rank_rows([cur >> 8 * i & 255 for i in range(8)])] += 1
    return cnt
def lut_forms(F):
    out = []
    for s in range(8):
        v = 0
        for i, j in PAIRS:
            if (F[1 << i ^ 1 << j] ^ F[1 << i] ^ F[1 << j] ^ F[0]) >> s & 1: v |= 1 << (8 * i + j) | 1 << (8 * j + i)
        out.append(v)
    return out
seeds = [tuple(int(x) for x in re.findall(r'\d+', l)) for l in lines('data', 'seeds-known-rare.txt')]
seedtype, seedspan = [], {}
for n, F in enumerate(seeds, 1):
    ps = lut_forms(F); rc = rank_counts(ps)
    seedtype.append((rc[4], rc[2]))
    if rc[4] == 4: seedspan[n] = span(ps)
check(len(seeds) == 521 and all(len(F) == 256 for F in seeds) and sorted(seedspan) == list(range(444, 469)) + [475]
      and [seedspan[n] for n in list(range(444, 469)) + [475]] == k4,
      'the reference file (data/seeds-known-rare.txt, 521 tables) has four rank-4 components in tables 444-468 and 475 only, '
      'and their spaces are data/known4.txt, line for line')

# ---------------------------------------------------------------------------------------------------------------------
print('== The dependent orbit')
A = lines('outputs', 'search-a', 'orbit325.txt')
alog = lines('logs', '20261123-220627-k3-orbit.log')
done = [l.split() for l in A if l.startswith('done ')]
keys = [int(t[1]) for t in done]
wts = Counter(int(t[3]) for t in done)
nodes = [sum(int(t[9 + k]) for t in done) for k in range(5)]
check(A[0] == '# r4k3 search first=light sym k 3 e 5 survivors 7381632 tasks 1656 done before 0' and A[-1] == 'ALLDONE'
      and len(done) == 1656 and len(set(keys)) == 1656 and wts == Counter({0: 85, 3: 429, 6: 1142}),
      'search A: S of dimension 3, T of dimension 5, 7,381,632 surviving cosets; 1,656 first-level tasks done, distinct, '
      'by weight 0 / 3 / 6: 85 / 429 / 1,142; ALLDONE')
check(all(t[4] == 'found' and t[5] == '0' for t in done) and not any(l.startswith('S8') for l in A)
      and nodes == [1656, 69107235, 12295204291, 1244, 0],
      'search A finds nothing: every task found 0, no S8 line; nodes by level 1,656 / 69,107,235 / 12,295,204,291 / 1,244 / 0')
alt_ = '\n'.join(alog)
check("S's radicals cover 60 points, 195 to cover; cosets 2^25, survivors 7381632" in alt_ and '|Stab(S)| 1440 of |Gamma| 4320' in alt_
      and '6 generators give |G| = 1440' in alt_ and 'tasks by weight: 0:85 3:429 6:1142' in alt_
      and 'branches run 1656 in 30073.1 s; found 0 (distinct S8 0); nodes 1656 69107235 12295204291 1244 0' in alt_,
      "A's job log: 195 points left by S, |Stab(S)| = 1,440 (closed by six generators), the same tasks and nodes, found 0")
check(195 // 31 == 6 and 195 < 7 * 31, 'the lightest of the 31 cosets of T among the 195 points covers at most 6 (195 / 31 < 7)')
def Rline(l):
    m = re.fullmatch(r'R (\d+) coset (\w+) cover (\d+) orbit (\d+) cand1 (\d+) nodes ((?:\d+ )+)early ((?:\d+ )+)sols (\d+) ms (\d+)', l.strip())
    return m and dict(i=int(m.group(1)), cover=int(m.group(3)), nodes=[int(x) for x in m.group(6).split()],
                      early=[int(x) for x in m.group(7).split()], sols=int(m.group(8)))
Bh, Bn = {}, {}
for f in ('real-2-0.txt', 'real-2-1.txt'):
    L = lines('outputs', 'search-b', f); Bh[f] = L
    for l in L:
        r = Rline(l)
        if r: Bn.setdefault(r['i'], []).append(r)
hb = '\n'.join(Bh['real-2-0.txt'] + Bh['real-2-1.txt'])
covers = re.search(r'orbits of valid cosets: (\d+) \(sizes sum (\d+) = (\d+).*by cover size: ([\d: ]+) \(', hb)
bycover = {int(a): int(b) for a, b in (x.split(':') for x in covers.group(4).split())}
check(hb.count('valid cosets 7381632') == 2 and hb.count('|Stab(base)| = 1440') == 2 and int(covers.group(1)) == 5946
      and int(covers.group(2)) == 7381632 and sum(bycover.values()) == 5946,
      "search B: base of dimension 3, 7,381,632 valid cosets, |Stab| 1,440, 5,946 orbits of valid cosets")
check(sorted(Bn) == list(range(5946)) and all(len(v) == 1 for v in Bn.values())
      and all(L[-1].startswith('DONE slice') for L in Bh.values()) and not any(l.startswith('SOL') for L in Bh.values() for l in L)
      and all(v[0]['sols'] == 0 for v in Bn.values())
      and [sum(v[0]['nodes'][k] for v in Bn.values()) for k in range(5)] == [5946, 58328705, 5110351415, 383, 0],
      'search B finds nothing: all 5,946 first-level nodes run once, both slices DONE, no solution; nodes by level '
      '5,946 / 58,328,705 / 5,110,351,415 / 383 / 0')
check(text('outputs', 'search-b', 'explore.txt').count('valid cosets of S: 7381632 of 33554431') == 1 and 2 ** 25 - 1 == 33554431,
      "7,381,632 surviving cosets out of 2^25 - 1 = 33,554,431 (B's count by radicals, outputs/search-b/explore.txt)")
check({w: bycover[w] for w in (0, 3, 6)} == {0: 85, 3: 429, 6: 1142},
      "A and B agree: the same surviving cosets, and B's orbits covering 0, 3, 6 points are A's tasks by weight, 85 / 429 / 1,142")
aw = {int(a): int(b) for a, b in (x.split(':') for x in re.search(r'k 3 e 5.*?weights: ([\d: ]+)\n', alt_, re.S).group(1).split())}
ex = Counter()
for a, b, n in re.findall(r'rank6 (\d+) rank4 (\d+): (\d+)', text('outputs', 'search-b', 'explore.txt')):
    ex[3 * int(a) + 15 * int(b)] += int(n)
check(aw == dict(ex), "and on every coset's weight: A's histogram of points covered equals B's of rank-6 and rank-4 forms (3 and 15 points each)")
chk = {}
for f in os.listdir(P('outputs', 'search-b')):
    if re.match(r'(noearly|ref|cmp2-b|cmp2-ref)-\d+\.txt$', f):
        L = lines('outputs', 'search-b', f)
        flags = re.search(r' ref (\d)$', L[0]).group(1)
        for l in L:
            r = Rline(l)
            if r: chk.setdefault(r['i'], []).append((f, flags, r['nodes'], r['early']))
agree = all(n == Bn[i][0]['nodes'] for i, v in chk.items() for _, _, n, _ in v)
deep = {i for i, v in Bn.items() if v[0]['nodes'][3] > 0}
noearly0 = all(sum(e) == 0 for i, v in chk.items() for f, _, _, e in v if f.startswith('noearly'))
check(agree and len(chk) == 11 and deep == {6, 86, 309, 319} and deep <= set(chk) and noearly0
      and {i for i, v in chk.items() if any(fl == '1' for _, fl, _, _ in v)} >= {6, 86, 360, 2000, 2001, 3000, 3001, 4200, 4201},
      f"B's early test checked on 11 first-level nodes ({', '.join(map(str, sorted(chk)))}), without it and by the reference "
      "implementation: node counts equal the run's at every level, including all four nodes that reached level 4 (6, 86, 309, 319)")

# ---------------------------------------------------------------------------------------------------------------------
print('== Positive controls')
plant = {}
for n in ('plant_c01_1_light', 'plant_c01_1_point', 'plant_c02_1_light', 'plant_c02_1_point'):
    L = lines('outputs', 'search-a', 'validate', n + '.txt')
    plant[n] = (L[0], {s8span(l) for l in L if l.startswith('S8 APN')}, all(l.startswith('S8 APN') for l in L if l.startswith('S8')), L[-1])
t1 = s8span(lines('outputs', 'fivecheck', 'found_c01_full.txt')[0]); t2 = s8span(lines('outputs', 'fivecheck', 'found_c02_full.txt')[0])
vlog = text('logs', '20261123-215014-k3-validate.log')
check(all(h.startswith('# r4k3 plant first=' + ('light' if n.endswith('light') else 'point') + ' k 3 e 5') and ok and e == 'ALLDONE'
          and (t1 if 'c01' in n else t2) in sp for n, (h, sp, ok, e) in plant.items())
      and vlog.count('planted S8 FOUND') == 4 and 'NOT FOUND' not in vlog,
      'search A, planted (S = three rank-4 forms of a known function, dim S 3, dim T 5): the known space found all four '
      'times, two functions (classes 1 and 2) in both first-level modes')
def ctl(f):
    L = lines('outputs', 'search-b', f); sol = [l for l in L if l.startswith('SOL')]
    return (len(sol), sum('known S8 up to Stab(base): YES' in l for l in sol), all('APN-by-LUT yes' in l for l in sol), L[-1].startswith('DONE'))
check(ctl('c4-444-full.txt') == (5, 1, True, True) and ctl('c3-444-known.txt') == (80, 2, True, True)
      and ctl('c3-459-known.txt') == (20, 4, True, True) and ctl('c4-444-all.txt')[1:] == (12, True, True),
      "search B's controls find known functions by its own path: C4 complete on table 444's forms (5 spaces, the known one "
      "among them), C3 on tables 444 and 459 (80 and 20 spaces, all APN, the known one 2 and 4 times up to symmetry)")

# ---------------------------------------------------------------------------------------------------------------------
print('== The published lists')
sk = text('outputs', 'search-b', 'scan-known.txt')
m = re.search(r'apn_8bit\.txt: (\d+) tables \(0 unparsable\), 0 not quadratic; quadratic by number of rank-4 components: ([\d: ]+)\n\s+four or more: (\d+) tables, (\d+) invariants, dependent 0, not APN 0', sk)
bln = {int(a): int(b) for a, b in (x.split(':') for x in m.group(2).split())}
check(int(m.group(1)) == 12921 and max(bln) == 4 and bln[4] == 26 and int(m.group(3)) == 26 and int(m.group(4)) == 26,
      "apn_8bit.txt: 12,921 tables, 26 with four rank-4 components, none with more, none with dependent forms (B's scan)")
check(int(m.group(4)) == 26 and 'with four rank-4: 26 distinct invariants' in text('outputs', 'search-b', 'known-rare.txt'),
      "the 26 are pairwise EA-inequivalent: 26 distinct values of an EA invariant (the ortho-derivative's spectra) in B's "
      "scan and in the reference file, and in classify8's (below)")
check('tables 12921 quadratic (sampled test) 12921 with >= 4 rank-4 components 26 [' in text('logs', 'rerun', 'review.log'),
      "the review's own scan of apn_8bit.txt (logs/rerun/review.log, run again from its script): 12,921 tables, 26 with "
      "four or more, review/bl_n4.txt again")
others = re.findall(r'(\w+\.txt): (\d+) tables .*?\n\s+four or more: (\d+) tables', sk)
check({n: (int(a), int(b)) for n, a, b in others if n != 'apn_8bit.txt'} == {
          'blp22_8bit.txt': (6368, 0), 'yuperrin_qam.txt': (5412, 0), 'yuwangli_qam.txt': (8180, 0), 'new_apns.txt': (3775599, 0)},
      'the other lists [4-7] (6,368, 5,412, 8,180 and 3,775,599 tables): none with four or more rank-4 components')
s3 = text('logs', '20261124-100904-bgp-src3.log')
check('25844 functions read, 0 not quadratic APN-shaped' in s3 and 'ranks 8:186 6:65 4:4 2:0: 52 functions, 26 distinct invariants; in{01}:26' in s3,
      "classify8 on apn_8bit.txt with the database's source 3 (12,921 + 12,923 = 25,844): the 26 with four are the same 26 invariants in both")

# ---------------------------------------------------------------------------------------------------------------------
print('== The outside check (Baudrin-Galissant-Perrin)')
bg = text('logs', '20261124-100057-bgp-scan.log')
nread = int(re.search(r'(\d+) functions read, 0 not quadratic APN-shaped', bg).group(1))
types = {(int(a), int(b), int(c_), int(d)): int(n) for a, b, c_, d, n in re.findall(r'ranks 8:(\d+) 6:(\d+) 4:(\d+) 2:(\d+): (\d+) functions', bg)}
ref = Counter()
for n4, n2 in seedtype: ref[n4, n2] += 1
db = {k: n - ref[k[2], k[3]] for k, n in types.items()}
check(nread - len(seeds) == 3812324 and sum(db.values()) == 3812324,
      'the database: 3,812,845 functions read with the 521 of the reference file, so 3,812,324, all quadratic APN (0 not APN-shaped)')
check(max(k[2] for k in db) == 4 and db[(186, 65, 4, 0)] == 26 and 'ranks 8:186 6:65 4:4 2:0: 52 functions, 26 distinct invariants; in{03}:26' in bg,
      'at most four rank-4 components; 26 with four (52 less the reference\'s 26), whose 26 invariants are all the reference\'s, all in source 3')
ca = [l.split() for l in lines('outputs', 'outside-check', 'cls-all.txt')]
four = [l for l in ca if l[2:6] == ['ranks', '8:186', '6:65', '4:4']]
check(len(four) == 26 and all(int(l[1][6:], 16) & 0b1001 == 0b1001 for l in four) and not any(int(l[1][6:], 16) >> 7 & 1 for l in ca),
      'outputs/outside-check/cls-all.txt: the 26 invariants with four in the reference and source 3; no source-7 function among '
      'those with three or more (or a rank-2 component)')
s7 = lines('data', 'bgp-src7.txt')
ids7 = [int(l.split()[1]) for l in s7]
LO = [0] * (1 << 14); HI = [0] * (1 << 14)
for x in range(1 << 14):
    for k in range(14):
        if x >> k & 1:
            i, j = PAIRS[k]; LO[x] |= 1 << (8 * i + j) | 1 << (8 * j + i)
            if k + 14 < 28:
                i, j = PAIRS[k + 14]; HI[x] |= 1 << (8 * i + j) | 1 << (8 * j + i)
n4_7 = Counter()
for l in s7:
    ms = [int(x, 16) for x in l.split('basis')[1].split()]
    n4_7[rank_counts([LO[m & 16383] ^ HI[m >> 14] for m in ms])[4]] += 1
check(len(s7) == 3833 and ids7 == list(range(3808491, 3812324)) and dict(n4_7) == {0: 3693, 1: 140},
      "the database's 3,833 new classes (source 7, data/bgp-src7.txt): 140 with one rank-4 component, the other 3,693 none")
check(nread - len(seeds) > 10 ** 6, '"millions of the quadratic ones are known": 3.8 million classes in the database')

# ---------------------------------------------------------------------------------------------------------------------
print('== The second search (r4k3, every independent orbit)')
def r4k3_entries(name):
    """{(class, rep): (log lines, result lines)} from a packed file of r4k3 runs (.log, and .s8 or the .txt's non-task lines)."""
    pk, res = packed('outputs', 'second-search', name), {}
    for n, L in pk.items():
        m = re.fullmatch(r'c(\d)_(\d+)\.(log|s8|txt|ok)', n)
        res.setdefault((int(m.group(1)), int(m.group(2))), {})[m.group(3)] = L
    return res
def compare(entries):
    """Each entry against fivecheck's output: survivors = f1, complete, the same S8 spans."""
    diff, secs2, sp = [], 0.0, Counter()
    for (c, i), e in entries.items():
        log = e.get('log', []); r = e.get('s8', e.get('txt', []))
        surv = int(re.search(r'survivors (\d+)', '\n'.join(log)).group(1))
        complete = 'ALLDONE' in log and r and r[-1] == 'ALLDONE' and 'ok' in e
        a = {s8span(l) for l in r if l.startswith('S8 APN')}
        four = all(l.startswith('S8 APN rad0 186 rad2 65 rad4 4 rad6 0 :') for l in r if l.startswith('S8'))
        b = {s8span(l) for l in info[c, i]['s8']}
        if not (complete and four and surv == info[c, i]['f1'] and a == b and info[c, i]['state'] == 'processed'): diff.append((c, i))
        secs2 += float(re.search(r'branches run \d+ in ([\d.]+) s', '\n'.join(log)).group(1))
        sp[c] += len(a)
    return diff, secs2, sp
smp = r4k3_entries('sample.txt')
d_, _, sp = compare(smp)
check(len(smp) == 50 and not d_ and Counter(c for c, _ in smp) == Counter({0: 26, 1: 15, 2: 9}),
      "the review's sample: 50 representatives (26 / 15 / 9), each with fivecheck's number of surviving cosets and the same spaces")
k4all = {}
for c in CLASSES:
    if os.path.exists(P('outputs', 'second-search', f'k4all_c{c}.txt')):
        k4all.update(r4k3_entries(f'k4all_c{c}.txt'))
proc = {(c, i) for c in CLASSES for i in range(len(reps[c])) if info[c, i]['state'] == 'processed'}
if not k4all:
    for w in ('the second search covers all 5,436 independent orbits: each with fivecheck\'s number of surviving cosets and the same spaces',
              'class 0 (stabiliser 288): all 1,642 admissible orbits searched a second time, nothing found, as by fivecheck',
              'every space the second search finds has four rank-4 components and is one fivecheck found',
              "the second search's hours"):
        pending(w + ' (outputs/second-search/k4all_c*.txt not here yet)')
else:
    d_, secs2, sp = compare(k4all)
    check(set(k4all) == proc, f'the second search covers all 5,436 independent orbits ({len(k4all):,} here)')
    check(not d_, f'each with fivecheck\'s number of surviving cosets and the same spaces ({len(k4all):,} compared, '
          f'{len(d_)} different{": " + str(sorted(d_)[:5]) if d_ else ""})')
    c0 = {k for k in k4all if k[0] == 0}
    check(len(c0) == 1642 and not [k for k in d_ if k[0] == 0] and sp[0] == 0,
          'class 0 (stabiliser 288): all 1,642 admissible orbits searched a second time, nothing found, as by fivecheck')
    check(sp[1] == 1 and sp[2] == 176, 'it finds the same 177 spaces (1 in class 1, 176 in class 2), each with four rank-4 components')
    print(f'        (the second search\'s runs add up to {secs2 / 3600:,.1f} hours of wall-clock time over its {len(k4all):,} '
          f'representatives, each on 8 threads, pauses included)')
    if os.path.exists(P('logs', '20261124-090729-rv-k4-all.log')):
        check('RVK4ALLDONE' in text('logs', '20261124-090729-rv-k4-all.log'), 'its job ran to the end (RVK4ALLDONE)')

# ---------------------------------------------------------------------------------------------------------------------
# the table of the 26 classes
k4line = {x: k for k, (_, x) in kw2.items()}; k4line.update({x: k for k, (_, x) in kw1.items()})
tab = {s: t for s, (t, _) in bl.items()}
rows = []
for c, fw in ((2, fw2), (1, fw1)):
    per = Counter((x, r) for r, x in fw.values())
    for (x, r), n in sorted(per.items(), key=lambda kv_: (k4line[kv_[0][0]])):
        k = k4line[x]
        rows.append(f'| {tab[k4[k - 1]]} | {443 + k if k <= 25 else 475} | {cfg[c][2]:,} | {r} | {" ".join(map(str, reps[c][r]))} | {n} |')
open(P('outputs', 'classes.md'), 'w', encoding='utf-8', newline='\n').write(
    '# The 26 classes\n\nWritten by tally.py. For each class: its table in Beierle and Leander\'s `apn_8bit.txt` (counting from 1) '
    'and in `data/seeds-known-rare.txt`, the configuration of its four rank-4 radicals (by |Gamma|), the representative tuple '
    'of forms where the search found it (its index in `data/reps_r4_c0*.txt`, and the tuple), and how many of the spaces '
    'found at that representative are in the class.\n\n| apn_8bit.txt | seeds | \\|Gamma\\| | representative | tuple | spaces |\n'
    '|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
check(len(rows) == 26 and sum(int(r.split('|')[6]) for r in rows) == 177, 'outputs/classes.md: 26 classes, 177 spaces')

print()
if fails: print(f'{len(fails)} FAILED')
elif pend: print(f'all other checks passed; {len(pend)} pending until the second search\'s outputs are copied in')
else: print('all checks passed')
print('''
Not checked from files here (the page states them; they rest on reading the code, on mathematics, or on outside sources):
  - that nothing in the searches assumes exactly four rank-4 components, that the configuration enters fivecheck only
    through T, and what fivecheck and r4k3 share (the radical routine, the construction of the configurations, the
    final APN check) and don't (sieve, assembly): the sources
  - that the review read the path that ran for other silent drops and found the skip the only one: review/review-r4-classify.md
  - that search B's author wrote and ran it without A's code or numbers (two small leaks, neither used): k3-check.md, section 8
  - the reduction: four rank-4 radicals of an APN space are pairwise complementary; that the classes of T are the configurations (Kurz's
    computation agrees: his §9, Table 9.3 and the automorphism orders after it); EA classes as GL(8,2)-orbits of spaces, Gamma-equivalence for spaces on the
    same four solids, and EA = CCZ for quadratic APN functions (Yoshiara)
  - that the dependent orbit's forms sum to zero and are traces of F_4-bilinear alternating forms (k3-check.md, section 2, and the review); here only
    its dimension, 3
  - the earlier note's bound (no quadratic APN function on F_2^8 has five rank-4 components)
  - the published lists and the database themselves (not in this folder): the scans' outputs and logs are here
  - that the hours include pauses for the machine's other users (each output's seconds are wall-clock time)
  - who wrote what''')
sys.exit(1 if fails else 0)
