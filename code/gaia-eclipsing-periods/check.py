#!/usr/bin/env python3
"""Recomputes the page's numbers from the published files: python check.py gaia-dr4-eclipsing-periods.csv.gz > mine.txt, then compare with expected-output.txt.
Standard library only, Python 3.8 or later, a few seconds. The table is at the DOI in README.md; the rest is this folder's data/: tests.csv (every scored star of the three tests and
of development, with the odds they were scored by and the table's), errors-test.csv (the errors' test against OGLE-IV's own readings), lists.csv (the five lists' periods, from VizieR).
Numbers the page takes from elsewhere are in logs/ (the ephemerides' looks on the stars to solve, the neighbours count, which needs the first page's table) and in design-step2.md (development, the clock check). Rowen (Claude Opus 5.5), 2026-12-27."""
import csv, gzip, io, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DAY, TOL, YR = 1.0027379, .002, 1 / 365.25; ok = True
GB, BB = [0, 16, 17.5, 18.5, 19.5], [0, 10, 30, 91]


def say(name, good): global ok; ok &= bool(good); print(('ok    ' if good else 'WRONG ') + name)
def rows(name): return list(csv.DictReader(io.open(os.path.join(HERE, 'data', name), encoding='utf8', newline='')))
def num(x): return float(x) if x not in ('', None) else float('nan')
def mean(v): v = list(v); return sum(v) / len(v) if v else float('nan')
def median(v): v = sorted(v); n = len(v); return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2) if n else float('nan')
def pc(x, d=1): return f'{100 * x:.{d}f}%'
def band(x, edges): return next((k for k in range(len(edges) - 1) if edges[k] <= x < edges[k + 1]), None)
def latitude(ra, dec):
    r, d, a, b = (math.radians(x) for x in (ra, dec, 192.85948, 27.12825)); return math.degrees(math.asin(math.sin(d) * math.sin(b) + math.cos(d) * math.cos(b) * math.cos(r - a)))
def up_to_two(p, q): r = p / q; return abs(r - 1) < TOL or abs(r * 2 - 1) < TOL or abs(r / 2 - 1) < TOL


def relation(found, listed):
    r = found / listed; df = abs(1 / found - 1 / listed); out = 'none'
    if any(abs(df - k * DAY) < .1 * YR or abs(2 * df - k * DAY) < .1 * YR for k in (1, 2, 3, 4)): out = 'a day off'
    if any(abs(r / (n / m) - 1) < TOL for n in range(1, 7) for m in range(1, 7)): out = 'another n/m'
    for word, v in (('2/3', 2 / 3), ('3/2', 1.5), ('half', .5), ('twice', 2.), ('own', 1.)):
        if abs(r / v - 1) < TOL: out = word
    return out


def chance_day(found, listed):
    df = abs(1 / found - 1 / listed); return any(abs(df - (k - .5) * DAY) < .1 * YR or abs(2 * df - (k - .5) * DAY) < .1 * YR for k in (1, 2, 3, 4))


def thirds(R, key):
    """The tests' thirds: ranked by the stated odds, ties in file order (pandas' rank 'first'), cut where qcut cuts ranks 1..m."""
    order = sorted(range(len(R)), key=lambda i: (num(R[i][key]), i)); m = len(R); e1, e2 = 1 + (m - 1) / 3, 1 + 2 * (m - 1) / 3; out = [[], [], []]
    for rank, i in enumerate(order, 1): out[0 if rank <= e1 else 1 if rank <= e2 else 2].append(R[i])
    return out


# 1. The table
with gzip.open(sys.argv[1], 'rt', encoding='utf8', newline='') as f: T = list(csv.DictReader(f))
ids = [int(r['source_id']) for r in T]; say(f'{len(T)} rows, one a star, sorted by source_id', len(T) == 27906 and all(a < b for a, b in zip(ids, ids[1:])))
A = [r for r in T if r['answer'] in ('witness', 'joint')]; cnt = lambda v: {k: sum(1 for x in v if x == k) for k in sorted(set(v))}
print(f"\nanswers: {cnt([r['answer'] for r in T])}; without one: {[(r['source_id'], r['n_ztf'], r['n_gaia']) for r in T if r['answer'] not in ('witness', 'joint')]}")
sure = [r for r in A if num(r['p_two']) > .9]
print(f"p_two over 0.9: {len(sure)} of {len(A)} ({pc(len(sure) / len(A))}); by route {cnt([r['answer'] for r in sure])}")
print(f"summed p_binary x p_two over the answers: {sum(num(r['p_binary']) * num(r['p_two']) for r in A):.0f}")
for r in A: r['b'] = latitude(num(r['ra']), num(r['dec'])); r['G'] = band(num(r['g_mag']), GB); r['L'] = band(abs(r['b']), BB)
cells = {}
for r in A: cells.setdefault((r['G'], r['L']), []).append(num(r['p_two']))
ms = {k: mean(v) for k, v in cells.items()}; lo = min(ms, key=ms.get)
print(f"mean p_two in step 1's twelve cells: {min(ms.values()):.3f} to {max(ms.values()):.3f}; lowest in G band {lo[0]} (0 brightest), latitude band {lo[1]} (0 within 10 degrees)")
print(f"answers within 10 degrees of the plane: {pc(mean(r['L'] == 0 for r in A))}; G 16 or fainter: {pc(mean(r['G'] > 0 for r in A))}; G 16 or fainter and 10 degrees or more off the plane: {pc(mean(r['G'] > 0 and r['L'] > 0 for r in A))}")
fl = cnt([r['ephemeris'] for r in A]); print(f"ephemeris flags among the answers: {fl}; with a period error: {sum(r['period_error'] != '' for r in A)}")

# 2. The found period against Gaia's listed one
print('\nthe found period against Gaia\'s listed one: all, over 0.9')
rel = {r['source_id']: relation(num(r['period']), num(r['gaia_period'])) for r in A}
for w in ('own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none'): print(f"  {w:12s} {sum(rel[r['source_id']] == w for r in A):6d} {sum(rel[r['source_id']] == w for r in sure):6d}")
print(f"  a day off by chance (at k - 1/2 cycles a day): {sum(chance_day(num(r['period']), num(r['gaia_period'])) for r in A)}")
nr = [r for r in A if rel[r['source_id']] in ('a day off', 'none')]
def day_at(r, off): df = abs(1 / num(r['period']) - 1 / num(r['gaia_period'])); return any(abs(df - (k + off) * DAY) < .1 * YR or abs(2 * df - (k + off) * DAY) < .1 * YR for k in (0, 1, 2, 3, 4) if k + off > 0)
print(f"  a day off, simple ratios left out: {sum(day_at(r, 0) for r in nr)}; the same count at k + 0.1, 0.2, 0.25, 0.3, 0.5, 0.7, 0.75: {[sum(day_at(r, o) for r in nr) for o in (.1, .2, .25, .3, .5, .7, .75)]}")
TG = sorted({n / m for n in range(1, 7) for m in range(1, 7)} - {1, 2, .5, 2 / 3, 1.5})
def nm(r, sh): x = math.log(num(r['period']) / num(r['gaia_period'])); return any(abs(x - math.log(t) - sh) < TOL for t in TG)
print(f"  another n/m: {sum(rel[r['source_id']] == 'another n/m' for r in A)}; the same windows moved by -1%, -0.6%, +0.6%, +1%: {[sum(nm(r, math.log(1 + d)) for r in A) for d in (-.01, -.006, .006, .01)]}")
right2 = lambda v: mean(rel[r['source_id']] in ('own', 'twice', 'half') for r in v)
print(f"  Gaia's listed period right up to two after all: {pc(right2(A))} of all, {pc(right2(sure))} of those over 0.9; the first page's mean 1 - p_other: {pc(mean(1 - num(r['p_other']) for r in A))}, {pc(mean(1 - num(r['p_other']) for r in sure))}")

# 3. Gaps
gz = [r for r in A if num(r['gap_ztf']) > .1]; few = lambda r: num(r['n_ztf']) < 60; well = [r for r in A if not few(r)]; wg = [r for r in well if num(r['gap_ztf']) > .1]
print(f"\ngap_ztf over 0.1: {len(gz)}, of them ZTF fewer than 60 readings {sum(few(r) for r in gz)} (routes {cnt([r['answer'] for r in gz if few(r)])}); of the {len(well)} answers ZTF saw well, {len(wg)}, Gaia filling all but {sum(num(r['gap_both']) >= .1 for r in wg)}")

# 4. Who had them before
L = rows('lists.csv'); by = {}
for x in L: by.setdefault(x['source_id'], []).append(x)
OWN = lambda s: s not in ('gaiadr3', 'vsx: Gaia DR3', 'atlas: dubious')
for head, D in (('the stars to solve alone', [r for r in sure if r['found_in'] == 'solve']), ("the second test's stars", [r for r in sure if r['found_in'] != 'solve'])):
    print(f'\nwho had them before, answers over 0.9, {head}: {len(D)}'); src = {}; anyp = two = own_any = own_two = none = only = 0; nobody = []
    for r in D:
        xs = [x for x in by.get(r['source_id'], [])]; fp = num(r['period'])
        for s in sorted({x['source'] for x in xs}):
            v = [x for x in xs if x['source'] == s]; t = src.setdefault(s, [0, 0, 0]); t[0] += 1; t[1] += any(abs(num(x['period']) / fp - 1) < TOL for x in v); t[2] += any(up_to_two(num(x['period']), fp) for x in v)
        has2 = any(up_to_two(num(x['period']), fp) for x in xs); o = [x for x in xs if OWN(x['source'])]
        anyp += bool(xs); two += has2; own_any += bool(o); own_two += any(up_to_two(num(x['period']), fp) for x in o); none += not xs; only += bool(xs) and not o
        if not has2: nobody.append(r)
    for s, t in sorted(src.items()): print(f'  {s:20s} {t[0]:6d} stars, the found one {t[1]:5d}, up to two {t[2]:5d} ({pc(t[2] / t[0])})')
    print(f'  any list: {anyp}, up to two {two}; a survey of its own: {own_any}, up to two {own_two}; nobody up to two {len(nobody)} ({pc(len(nobody) / len(D))}); no list at all {none}; only DR3 or ATLAS dubious {only}')
    print(f"  expected right among those nobody had: up to two {sum(num(r['p_binary']) * num(r['p_two']) for r in nobody):.0f}, exactly {sum(num(r['p_binary']) * num(r['p_right']) for r in nobody):.0f}")

# 5. The relative look
JUDGE = ('asassn', 'ztf', 'vsx: another survey')
def look(D, judges):
    out = []
    for r in D:
        v = [x for x in by.get(r['source_id'], []) if x['source'] in judges]
        if v: out.append((r, any(up_to_two(num(x['period']), num(r['period'])) for x in v)))
    return out
q = look([r for r in sure if r['found_in'] == 'solve'], JUDGE); part = lambda f: [t for r, t in q if f(r)]
print('\nthe relative look (judges: ASAS-SN, ZTF\'s list, VSX\'s other surveys), stars to solve over 0.9:')
for name, f in (('brighter than G 16', lambda r: r['G'] == 0), ('G 16 or fainter', lambda r: r['G'] > 0), ('of those, 10 degrees or more off the plane', lambda r: r['G'] > 0 and r['L'] > 0),
                ('route witness', lambda r: r['answer'] == 'witness'), ('route joint', lambda r: r['answer'] == 'joint')): v = part(f); print(f'  {name}: {len(v)}, agree up to two {pc(mean(v))}')
qa = look([r for r in sure if r['found_in'] == 'solve'], ('atlas: a class',)); q2 = look([r for r in sure if r['found_in'] != 'solve'], JUDGE); qa2 = look([r for r in sure if r['found_in'] != 'solve'], ('atlas: a class',))
print(f'  ATLAS\'s classed entries: {len(qa)}, {pc(mean(t for _, t in qa))}; the second test\'s stars with the same judges: {len(q2)}, {pc(mean(t for _, t in q2))}; with ATLAS\'s classed: {len(qa2)}, {pc(mean(t for _, t in qa2))}')

# 6. The three tests
S = rows('tests.csv'); I = lambda r, c: int(r[c])
print('\nthe tests (excused: the other survey\'s mistake, by the rule fixed beforehand; raw: nothing excused)')
for t in ('1', '2', '3'):
    D = [r for r in S if r['test'] == t]; C = [r for r in D if r['excused'] == '0']; w = [r for r in C if r['route'] == 'witness']; wr = [r for r in D if r['route'] == 'witness']; j = [r for r in C if r['route'] == 'joint']
    print(f"  test {t}: {len(D)} scored; Gaia's yes right up to two {pc(mean(I(r, 'right_up_to_two') for r in w))} of {len(w)} (raw {pc(mean(I(r, 'right_up_to_two') for r in wr))} of {len(wr)})")
    for key, label in (('p_two_frozen', 'the odds fixed beforehand'), ('p_two_table', "the table's odds")):
        th = thirds(j, key); print(f"    joint ({len(j)}), {label}, thirds said " + ', '.join(pc(mean(num(r[key]) for r in x), 0) for x in th) + '; found ' + ', '.join(pc(mean(I(r, 'right_up_to_two') for r in x), 0) for x in th)
              + f"; over all said {pc(mean(num(r[key]) for r in C))}, found {pc(mean(I(r, 'right_up_to_two') for r in C))}")
    cap = [r for r in j if num(r['p_two_table']) >= .97 - 1e-9]; below = [r for r in j if num(r['p_two_table']) < .97 - 1e-9]
    print(f"    the table's odds: at the cap of 0.97 {len(cap)}, right {sum(I(r, 'right_up_to_two') for r in cap)}; below it {len(below)}, said {pc(mean(num(r['p_two_table']) for r in below))}, right {pc(mean(I(r, 'right_up_to_two') for r in below))}")
    for name, f in (('ZTF covers the cycle', lambda r: num(r['gap_ztf']) <= .1), ('ZTF gap over 0.1, Gaia fills it', lambda r: num(r['gap_ztf']) > .1 and num(r['gap_both']) < .1),
                    ('ZTF gap over 0.1, Gaia leaves one too', lambda r: num(r['gap_ztf']) > .1 and num(r['gap_both']) >= .1)):
        v = [r for r in D if r['route'] == 'joint' and f(r)]
        if v: print(f"    joint, {name}: {len(v)}, right up to two {sum(I(r, 'right_up_to_two') for r in v)} ({pc(mean(I(r, 'right_up_to_two') for r in v), 0)}); said, fixed odds {pc(mean(num(r['p_two_frozen']) for r in v), 0)}, table's {pc(mean(num(r['p_two_table']) for r in v), 0)}")

# 6b. The page's other numbers from the tests' stars
C1 = [r for r in S if r['test'] == '1' and r['excused'] == '0']; j1 = [r for r in C1 if r['route'] == 'joint']; few1 = [r for r in j1 if num(r['n_ztf']) < 60]; many1 = [r for r in j1 if num(r['n_ztf']) >= 60]
print(f"\ntest 1's joint answers: {len(j1)}, fewer than 60 ZTF readings {len(few1)} (none at all {sum(num(r['n_ztf']) == 0 for r in few1)})")
for name, v in (('fewer than 60', few1), ('60 or more', many1)):
    th = thirds(v, 'p_two_frozen'); gaps = [mean(I(r, 'right_up_to_two') for r in x) - mean(num(r['p_two_frozen']) for r in x) for x in th]; ses = [2 * math.sqrt(sum(num(r['p_two_frozen']) * (1 - num(r['p_two_frozen'])) for r in x)) / len(x) for x in th]
    print(f"  {name} ({len(v)}), odds fixed beforehand: thirds said " + ', '.join(pc(mean(num(r['p_two_frozen']) for r in x), 0) for x in th) + '; found ' + ', '.join(pc(mean(I(r, 'right_up_to_two') for r in x), 0) for x in th)
          + '; found less said ' + ', '.join(f'{100 * g:+.1f}' for g in gaps) + ' points, two standard errors ' + ', '.join(f'{100 * e:.1f}' for e in ses))
C2 = [r for r in S if r['test'] == '2' and r['excused'] == '0']; j2 = [r for r in C2 if r['route'] == 'joint']; s2 = [r for r in j2 if num(r['n_ztf']) >= 60]
se = math.sqrt(sum(num(r['p_two_table']) * (1 - num(r['p_two_table'])) for r in s2)) / len(s2); sd, fd = mean(num(r['p_two_table']) for r in s2), mean(I(r, 'right_up_to_two') for r in s2)
print(f"test 2's joint answers with a ZTF search (60 readings or more): {len(s2)}, the table's odds said {pc(sd)}, found {pc(fd)}, short by {(sd - fd) / se:.1f} standard errors")
for st in ('tess', 'outside'): v = [r for r in j2 if r['set'] == st]; print(f"  set {st}: joint {len(v)}, said {pc(mean(num(r['p_two_table']) for r in v), 0)}, found {pc(mean(I(r, 'right_up_to_two') for r in v), 0)}")
for t in ('1', 'development'):
    w = [r for r in S if r['test'] == t and r['excused'] == '0' and r['route'] == 'witness' and .8 <= num(r['share']) <= .999]
    print(f"witness answers with a share of 0.8 to 0.999, test {t}: {len(w)}, p_right said by the table's odds {pc(mean(num(r['p_right_table']) for r in w))}, right {pc(mean(I(r, 'right') for r in w))}")
h1 = [r for r in j1 if num(r['period']) < .5]; hf, hm = [r for r in h1 if num(r['n_ztf']) < 60], [r for r in h1 if num(r['n_ztf']) >= 60]
print(f"joint answers under half a day, test 1: {len(h1)}; without a ZTF search {len(hf)}, right {sum(I(r, 'right_up_to_two') for r in hf)}; with one {len(hm)}, right {sum(I(r, 'right_up_to_two') for r in hm)}, said by the table's odds {pc(mean(num(r['p_two_table']) for r in hm))}")
h2 = [r for r in j2 if num(r['period']) < .5]; print(f"  test 2: {len(h2)}, said on average {pc(mean(num(r['p_two_frozen']) for r in h2), 0)} by the odds fixed beforehand and {pc(mean(num(r['p_two_table']) for r in h2), 0)} by the table's, right {sum(I(r, 'right_up_to_two') for r in h2)}")
print(f"  the table: Gaia's listed period under half a day for {pc(mean(num(r['gaia_period']) < .5 for r in T), 2)} of the stars to solve; joint answers under half a day {sum(r['answer'] == 'joint' and num(r['period']) < .5 for r in A)}, witness {sum(r['answer'] == 'witness' and num(r['period']) < .5 for r in A)}")
print(f"  answers with 60 ZTF readings or more: {pc(mean(num(r['n_ztf']) >= 60 for r in A), 1)}")

# 6c. p_right in the tests (thirds by p_two, as the tests cut them), the odds by where they fall, one eclipse a cycle
print("\np_right, the period itself (the tests' thirds by p_two; the odds fixed beforehand, as scored)")
for t in ('1', '2', '3'):
    D = [r for r in S if r['test'] == t]; C = [r for r in D if r['excused'] == '0']; w = [r for r in C if r['route'] == 'witness']; th = thirds([r for r in C if r['route'] == 'joint'], 'p_two_frozen')
    print(f"  test {t}: all said {pc(mean(num(r['p_right_frozen']) for r in C))}, found {pc(mean(I(r, 'right') for r in C))}; witness said {pc(mean(num(r['p_right_frozen']) for r in w))}, found {pc(mean(I(r, 'right') for r in w))};"
          f" joint thirds said " + ', '.join(pc(mean(num(r['p_right_frozen']) for r in x), 0) for x in th) + ', found ' + ', '.join(pc(mean(I(r, 'right') for r in x), 0) for x in th)
          + f"; the table's odds, witness said {pc(mean(num(r['p_right_table']) for r in w))}")
w2 = [r for r in S if r['test'] == '2' and r['excused'] == '0' and r['route'] == 'witness']
for st in ('tess', 'outside', 'css'):
    v = [r for r in w2 if r['set'] == st]; miss = [r for r in v if r['right_up_to_two'] == '1' and r['right'] == '0']
    print(f"  test 2, {st}, witness: said {pc(mean(num(r['p_right_table']) for r in v))} by the table's odds, found {pc(mean(I(r, 'right') for r in v))}; right up to two but not exactly {len(miss)}: {cnt([r['relation'] for r in miss])}")
for t in ('1', '2', '3'):
    j = [r for r in S if r['test'] == t and r['excused'] == '0' and r['route'] == 'joint']; lo = [r for r in j if num(r['p_two_table']) <= .9]; hi = [r for r in j if num(r['p_two_table']) > .9]
    print(f"  test {t}, joint, the table's odds: at 0.9 or less {len(lo)}, said {pc(mean(num(r['p_two_table']) for r in lo))}, right {sum(I(r, 'right_up_to_two') for r in lo)} ({pc(mean(I(r, 'right_up_to_two') for r in lo))}); over 0.9 {len(hi)}, right {sum(I(r, 'right_up_to_two') for r in hi)}")
    if t == '2':
        below = [r for r in j if num(r['p_two_table']) < .97 - 1e-9]
        import random; rng = random.Random(1); ratios = []
        for _ in range(10000):
            b = [below[rng.randrange(len(below))] for _ in below]; ratios.append(mean(I(r, 'right_up_to_two') for r in b) / mean(num(r['p_two_table']) for r in b))
        ratios.sort(); print(f"    below the cap: found over said {mean(I(r, 'right_up_to_two') for r in below) / mean(num(r['p_two_table']) for r in below):.2f}, 95% of 10,000 resamples between {ratios[250]:.2f} and {ratios[9749]:.2f}")
        for a, b in ((0, .3), (.3, .7), (.7, .97 - 1e-9)): v = [r for r in below if a <= num(r['p_two_table']) < b]; print(f"    below the cap, said {a} to {b:.2f}: {len(v)}, right {sum(I(r, 'right_up_to_two') for r in v)}")
for t in ('1', '2', 'development'):
    v = [r for r in S if r['test'] == t and r['excused'] == '0' and r['one_dip_a_cycle'] == '1.0' and num(r['p_two_table']) > .9]
    print(f"  one eclipse a cycle, test {t}, over 0.9: {len(v)}, right up to two {sum(I(r, 'right_up_to_two') for r in v)}, exactly {sum(I(r, 'right') for r in v)}, p_right said {pc(mean(num(r['p_right_table']) for r in v), 0)}")
sure_ = lambda t: [r for r in S if r['test'] == t and num(r['p_two_table']) > .9]
for t in ('1', '2', '3'): v = sure_(t); c = [r for r in v if r['excused'] == '0']; print(f"  test {t}: the table's p_two over 0.9: right up to two {pc(mean(I(r, 'right_up_to_two') for r in c))} of {len(c)} (raw {pc(mean(I(r, 'right_up_to_two') for r in v))} of {len(v)}), said {pc(mean(num(r['p_two_table']) for r in c))}")

# 6d. The table's flags, and what the page says of them
one = [r for r in A if r['one_dip_a_cycle'] == '1']; nd = [r for r in A if r['near_day'] == '1']
print(f"\none_dip_a_cycle: {len(one)}, over 0.9 {sum(num(r['p_two']) > .9 for r in one)}, witness {sum(r['answer'] == 'witness' for r in one)}; their other eclipse's columns empty: {all(r['epoch_other_bjd_tdb'] == '' and r['other_phase'] == '' and r['depth_other'] == '' for r in one)}")
print(f"near_day: {len(nd)}, by route {cnt([r['answer'] for r in nd])}")
def pile(v, d):
    x = [abs(num(r['period']) / d - 1) for r in v]; return sum(a < .003 for a in x), sum(.003 <= a < .018 for a in x) / 5
jz = [r for r in A if r['answer'] == 'joint' and r['ztf_period'] != '']; wz = [r for r in A if r['answer'] == 'witness']
print('  within 0.3% of 1, 2, 3, 4 days (and the mean of the five bands of that width either side): joint with a ZTF search', [pile(jz, d) for d in (1, 2, 3, 4)], '| witness', [pile(wz, d) for d in (1, 2, 3, 4)])
print(f"  joint at 0.9 or less: {sum(r['answer'] == 'joint' and num(r['p_two']) <= .9 for r in A)}; below the cap: {sum(r['answer'] == 'joint' and num(r['p_two']) < .97 - 1e-9 for r in A)}, of them over 0.9 {sum(r['answer'] == 'joint' and .9 < num(r['p_two']) < .97 - 1e-9 for r in A)}")
s_ = [num(r['p_binary']) * num(r['p_two']) for r in A]; j9 = [num(r['p_binary']) * num(r['p_two']) for r in A if r['answer'] == 'joint' and num(r['p_two']) <= .9]
print(f"  expected right up to two {sum(s_):.0f}; with the joint answers at 0.9 or less right only {10 / 54 / mean(num(r['p_two_table']) for r in S if r['test'] == '2' and r['excused'] == '0' and r['route'] == 'joint' and num(r['p_two_table']) <= .9):.2f} as often as said (test 2): {sum(s_) - (1 - 10 / 54 / mean(num(r['p_two_table']) for r in S if r['test'] == '2' and r['excused'] == '0' and r['route'] == 'joint' and num(r['p_two_table']) <= .9)) * sum(j9):.0f}")
print(f"  |epoch_period_corr| over 0.1: {sum(r['epoch_period_corr'] != '' and abs(num(r['epoch_period_corr'])) > .1 for r in A)}; periods from {min(num(r['period']) for r in A):.3f} to {max(num(r['period']) for r in A):.1f} days; witness over 20 days {sum(r['answer'] == 'witness' and num(r['period']) > 20 for r in A)}")
e = [r for r in A if r['epoch_error'] != '' and r['period_error'] != '' and r['ephemeris'] in ('ok', 'one dip unseen')]
for rt in ('witness', 'joint'):
    v = sorted(math.sqrt(num(r['epoch_error']) ** 2 + (round((2461771.5 - num(r['epoch_bjd_tdb'])) / num(r['period'])) * num(r['period_error'])) ** 2) * 1440 for r in e if r['answer'] == rt)
    print(f"  {rt}: the deeper eclipse carried to the end of 2027, stated error, median {median(v):.0f} minutes, 90% under {v[int(.9 * len(v))]:.0f}")
print(f"  ztf_period empty: {sum(r['ztf_period'] == '' for r in A)}, of them fewer than 60 ZTF readings {sum(r['ztf_period'] == '' and num(r['n_ztf']) < 60 for r in A)}")
print(f"  answers with no ZTF readings at all: {sum(num(r['n_ztf']) == 0 for r in A)} ({pc(mean(num(r['n_ztf']) == 0 for r in A))}); fewer than 60: {sum(num(r['n_ztf']) < 60 for r in A)}")
wg = [r for r in A if r['answer'] == 'witness' and num(r['gap_ztf']) > .1]; whole = lambda r: any(abs(num(r['period']) / d - 1) < .003 for d in range(1, 11))
print(f"  witness answers with gap_ztf over 0.1: {len(wg)}, within 0.3% of a whole number of days up to ten {sum(whole(r) for r in wg)}, near_day {sum(r['near_day'] == '1' for r in wg)}")
D = [r for r in sure if r['found_in'] == 'solve']; nob2 = [r for r in D if not any(up_to_two(num(x['period']), num(r['period'])) for x in by.get(r['source_id'], []))]; new = [r for r in nob2 if not up_to_two(num(r['period']), num(r['gaia_period']))]
print(f"new against the lists and Gaia DR4: {len(new)} of {len(D)} ({pc(len(new) / len(D))}); expected right up to two {sum(num(r['p_binary']) * num(r['p_two']) for r in new):.0f}, exactly {sum(num(r['p_binary']) * num(r['p_right']) for r in new):.0f}; answers differing from Gaia's listed period by more than two: {sum(not up_to_two(num(r['period']), num(r['gaia_period'])) for r in A)}")
ind = lambda x: x['source'] == 'asassn' or (x['source'] == 'vsx: another survey' and not x['name'].startswith('ZTF'))
qi = [(r, any(up_to_two(num(x['period']), num(r['period'])) for x in by.get(r['source_id'], []) if ind(x))) for r in D if any(ind(x) for x in by.get(r['source_id'], []))]
print(f"relative look, judges not built on ZTF's readings: faint {sum(r['G'] > 0 for r, _ in qi)}, {pc(mean(t for r, t in qi if r['G'] > 0))}; bright {sum(r['G'] == 0 for r, _ in qi)}, {pc(mean(t for r, t in qi if r['G'] == 0))}")
def lfl(D):
    out = []
    for r in D:
        v = [x for x in by.get(r['source_id'], []) if x['source'] in JUDGE]
        if v and not any(up_to_two(num(x['period']), num(r['gaia_period'])) for x in v): out.append(any(up_to_two(num(x['period']), num(r['period'])) for x in v))
    return out
a_, b_ = lfl(D), lfl([r for r in sure if r['found_in'] != 'solve']); print(f"  like for like, where the judge says Gaia's listing is wrong: {len(a_)}, {pc(mean(a_))}; the second test's stars the same way: {len(b_)}, {pc(mean(b_))}")

# 7. The errors' test, against OGLE-IV's own readings
E = [r for r in rows('errors-test.csv') if r['status'] == 'ok']
def z(v): v = [abs(x) for x in v]; return f'median |z| {median(v):.2f}, beyond 2 {pc(mean(x > 2 for x in v))}, beyond 3 {pc(mean(x > 3 for x in v))}'
print(f"\nthe errors' test: {len(E)} stars; periods {z(num(r['z_P']) for r in E)}; eclipse times {z(num(r['z_T']) for r in E)}")
for rt in ('witness', 'joint'): v = [r for r in E if r['route'] == rt]; print(f"  {rt}: {len(v)}, periods beyond 3 {pc(mean(abs(num(r['z_P'])) > 3 for r in v))}")
lz = [(num(r['P_listed']) - num(r['P_ogle_data'])) / num(r['P_ogle_data_err']) for r in E]
print(f"  OGLE's listed period against a fit to its own readings, in that fit's errors: {z(lz)}; relative difference, median {median(abs(num(r['P_listed']) / num(r['P_ogle_data']) - 1) for r in E):.2e}")
print(f"  mine against OGLE's listed period (my error and the printing's rounding): {z(num(r['z_listed']) for r in E)}; the rounding, median {median(5e-8 / num(r['P_listed']) for r in E):.1e} of the period")

print('\nALL OK' if ok else '\nSOMETHING IS WRONG'); sys.exit(not ok)
