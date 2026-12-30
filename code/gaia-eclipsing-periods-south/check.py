#!/usr/bin/env python3
"""Recomputes the page's numbers from the published files: python check.py gaia-dr4-eclipsing-periods-south.csv.gz > mine.txt, then compare with expected-output.txt.
Standard library only, Python 3.8 or later, a few seconds. The table is at the DOI in README.md; the rest is this folder's data/: tests.csv (every scored star of development and the
tests, those counted as 3a's answers and those set apart, with the odds fixed beforehand, `_frozen`, and the table's, `_table`), errors-test.csv (the errors' test against OGLE-IV's own
readings), lists.csv (the five lists' periods, from VizieR). Numbers the page takes from elsewhere are in logs/ (the tests as scored, the ephemerides' looks on development and on the
stars to solve) and in design-step3.md. Rowen (Claude Opus 5.5), 2026-12-29."""
import csv, gzip, io, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DAY, TOL, YR = 1.0027379, .002, 1 / 365.25; ok = True
GB, BB = [0, 12.5, 14, 15, 16], [0, 10, 30, 91]; END2027 = 2461771.5; CAP = .97 - 1e-9


def say(name, good): global ok; ok &= bool(good); print(('ok    ' if good else 'WRONG ') + name)
def rows(name): return list(csv.DictReader(io.open(os.path.join(HERE, 'data', name), encoding='utf8', newline='')))
def num(x): return float(x) if x not in ('', None) else float('nan')
def mean(v): v = list(v); return sum(v) / len(v) if v else float('nan')
def median(v): v = sorted(v); n = len(v); return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2) if n else float('nan')
def quantile(v, q): v = sorted(v); x = q * (len(v) - 1); i = int(math.floor(x)); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)       # numpy's default, linear
def pc(x, d=1): return f'{100 * x:.{d}f}%'
def band(x, edges): return next((k for k in range(len(edges) - 1) if edges[k] <= x < edges[k + 1]), None)
def latitude(ra, dec):
    r, d, a, b = (math.radians(x) for x in (ra, dec, 192.85948, 27.12825)); return math.degrees(math.asin(math.sin(d) * math.sin(b) + math.cos(d) * math.cos(b) * math.cos(r - a)))
def up_to_two(p, q): r = p / q; return abs(r - 1) < TOL or abs(r * 2 - 1) < TOL or abs(r / 2 - 1) < TOL
def cnt(v): return {k: sum(1 for x in v if x == k) for k in sorted(set(v))}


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


def binom_cdf(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
def interval(k, n):
    """Clopper and Pearson's 95% interval for k of n, by bisection."""
    def solve(f, lo=0., hi=1.):
        for _ in range(60): mid = (lo + hi) / 2; lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0. if k == 0 else solve(lambda p: 1 - binom_cdf(k - 1, n, p) < .025); high = 1. if k == n else solve(lambda p: binom_cdf(k, n, p) > .025)
    return low, high


def at_most(ps, k):
    """The chance that independent events with these chances come out k times or fewer (exact)."""
    d = [1.]
    for p in ps: d = [a * (1 - p) + b * p for a, b in zip(d + [0.], [0.] + d)]
    return sum(d[:k + 1])


# 1. The table
with gzip.open(sys.argv[1], 'rt', encoding='utf8', newline='') as f: T = list(csv.DictReader(f))
ids = [int(r['source_id']) for r in T]; say(f'{len(T)} rows, one a star, sorted by source_id', len(T) == 2816 and all(a < b for a, b in zip(ids, ids[1:])))
A = [r for r in T if r['answer'] in ('witness', 'joint')]
print(f"\nanswers: {cnt([r['answer'] for r in T])}; set apart, why: {cnt([r['apart'] for r in T if r['answer'] == 'set apart'])}")
na = [r for r in T if r['apart'] == 'no ASAS-SN answer']; print(f"  no ASAS-SN answer: {len(na)}, brighter than G 9: {sum(num(r['g_mag']) < 9 for r in na)}")
for part, f in (('south of -28', lambda r: num(r['dec']) < -28), ('north, brighter than 12.5', lambda r: num(r['dec']) >= -28)):
    v = [r for r in T if f(r)]; print(f"  {part}: {len(v)} stars, {sum(r['answer'] in ('witness', 'joint') for r in v)} answered")
print(f"answers brighter than G 12.5: {sum(num(r['g_mag']) < 12.5 for r in A)}")
sure = [r for r in A if num(r['p_two']) > .9]; J = [r for r in A if r['answer'] == 'joint']
print(f"p_two over 0.9: {len(sure)} of {len(A)} ({pc(len(sure) / len(A))}); by route {cnt([r['answer'] for r in sure])}; joint at the cap {sum(num(r['p_two']) >= CAP for r in J)}")
print(f"summed p_binary x p_two: {sum(num(r['p_binary']) * num(r['p_two']) for r in A):.0f}; x p_right: {sum(num(r['p_binary']) * num(r['p_right']) for r in A):.0f}; summed 1 - p_binary: {sum(1 - num(r['p_binary']) for r in A):.0f}")
for r in A: r['b'] = latitude(num(r['ra']), num(r['dec'])); r['G'] = band(num(r['g_mag']), GB); r['L'] = band(abs(r['b']), BB)
cells = {}
for r in A: cells.setdefault((r['G'], r['L']), []).append(num(r['p_two']))
ms = {k: mean(v) for k, v in cells.items()}; lo = min(ms, key=ms.get)
print(f"mean p_two in the {len(ms)} cells: {min(ms.values()):.3f} to {max(ms.values()):.3f}; lowest in G band {lo[0]} (0 brightest), latitude band {lo[1]} (0 within 10 degrees)")
print(f"joint answers agreeing with ASAS-SN's own period: {sum(r['asassn_agrees'] == '1' for r in J)} of {len(J)}; joint under the cap {sum(num(r['p_two']) < CAP for r in J)}, of them not agreeing {sum(num(r['p_two']) < CAP and r['asassn_agrees'] != '1' for r in J)}")
cr = [num(r['crowding']) for r in A]; print(f"crowding: median {median(cr):.0f}%, 90% quantile {quantile(cr, .9):.1f}%, over 50%: {sum(c > 50 for c in cr)}")
P = [num(r['period']) for r in A]
print(f"periods: quantiles .1 .5 .9 {quantile(P, .1):.2f} {quantile(P, .5):.2f} {quantile(P, .9):.2f}; under a day {sum(p < 1 for p in P)}, over 20 {sum(p > 20 for p in P)}, over 40 {sum(p > 40 for p in P)};"
      f" Gaia's listed period under a day for {pc(mean(num(r['gaia_period']) < 1 for r in T))} of all")
print(f"ephemeris: {cnt([r['ephemeris'] for r in A])}; with a period error {sum(r['period_error'] != '' for r in A)}; one_dip_a_cycle {sum(r['one_dip_a_cycle'] == '1' for r in A)}; near_day {sum(r['near_day'] == '1' for r in A)}")
ow = [r for r in A if r['one_dip_a_cycle'] == '1']; say(f"the {len(ow)} answers with one dip a cycle have p_right at most half their p_two", all(num(r['p_right']) <= num(r['p_two']) / 2 + 1e-4 for r in ow))
print(f"  of them witness {sum(r['answer'] == 'witness' for r in ow)}; joint at the cap {sum(r['answer'] == 'joint' and num(r['p_two']) >= CAP for r in ow)}, below it {sum(r['answer'] == 'joint' and num(r['p_two']) < CAP for r in ow)}")
for rt in ('witness', 'joint'): v = [r for r in A if r['answer'] == rt]; print(f"  {rt}: over 20 days {sum(num(r['period']) > 20 for r in v)}, over 40 days {sum(num(r['period']) > 40 for r in v)}, over 60 days {sum(num(r['period']) > 60 for r in v)}")
print(f"  over 40 days with p_two over 0.9: {sum(num(r['period']) > 40 and num(r['p_two']) > .9 for r in A)}; longest {max(num(r['period']) for r in A):.1f}, shortest {min(num(r['period']) for r in A):.3f}")
o2 = [r for r in A if r['other_phase'] != '']; print(f"answers with a second eclipse: {len(o2)}, eccentric (other_phase more than 0.02 from 0.5): {sum(abs(num(r['other_phase']) - .5) > .02 for r in o2)}; epoch_other without an error: {sum(r['epoch_other_bjd_tdb'] != '' and r['epoch_other_error'] == '' for r in A)}")
nt = [r for r in A if r['test_set'] == '']; print(f"Gaia's yes for {pc(mean(r['gaia_says'] == 'yes' for r in nt))} of the answers that aren't test stars; their witness answers with gaia_ratio under 1.3: {pc(mean(num(r['gaia_ratio']) < 1.3 for r in nt if r['answer'] == 'witness'))}")
print(f"median visits of the stars with a search (60 or more): {median(num(r['n_asassn']) for r in T if num(r['n_asassn']) >= 60):.0f}; set apart brighter than G 9: {sum(r['answer'] == 'set apart' and num(r['g_mag']) < 9 for r in T)}")
one = [r for r in A if r['one_dip_a_cycle'] == '1']; say("one_dip_a_cycle answers have the other eclipse's columns empty", all(r['epoch_other_bjd_tdb'] == '' and r['other_phase'] == '' and r['depth_other'] == '' for r in one))
E = [r for r in A if r['epoch_error'] != '']; c = [abs(num(r['epoch_period_corr'])) for r in E]
te = [num(r['epoch_error']) * 1440 for r in E]
print(f"with an eclipse time: {len(E)}; |epoch_period_corr| median {median(c):.3f}, max {max(c):.3f}; the deeper eclipse's error, minutes, median {median(te):.1f}, quartiles {quantile(te, .25):.1f} {quantile(te, .75):.1f};"
      f" period's relative error, median {median(num(r['period_error']) / num(r['period']) for r in E):.2e}")
for rt in ('witness', 'joint'):
    v = sorted(math.sqrt(num(r['epoch_error']) ** 2 + (round((END2027 - num(r['epoch_bjd_tdb'])) / num(r['period'])) * num(r['period_error'])) ** 2) * 1440
               for r in E if r['answer'] == rt and r['ephemeris'] == 'ok' and num(r['p_two']) > .9)       # the page's `timed`: over 0.9, ephemeris ok
    print(f"  {rt}, p_two over 0.9 with an ok ephemeris: the deeper eclipse carried to the end of 2027, stated error, median {median(v):.1f} minutes, 90% under {quantile(v, .9):.1f}")
g = [num(r['gap_asassn']) for r in A]; print(f"gap_asassn: quantiles .5 .9 .99 {quantile(g, .5):.3f} {quantile(g, .9):.3f} {quantile(g, .99):.3f}; over 0.05: {sum(x > .05 for x in g)}, Gaia filling all but {sum(num(r['gap_asassn']) > .05 and num(r['gap_both']) > .05 for r in A)}")

# 2. The found period against Gaia's listed one
print("\nthe found period against Gaia's listed one: all, over 0.9")
rel = {r['source_id']: relation(num(r['period']), num(r['gaia_period'])) for r in A}
for w in ('own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none'): print(f"  {w:12s} {sum(rel[r['source_id']] == w for r in A):6d} {sum(rel[r['source_id']] == w for r in sure):6d}")
print(f"  a day off by chance (at k - 1/2 cycles a day): {sum(chance_day(num(r['period']), num(r['gaia_period'])) for r in A)}")
TG = sorted({n / m for n in range(1, 7) for m in range(1, 7)} - {1, 2, .5, 2 / 3, 1.5})
def nm(r, sh): x = math.log(num(r['period']) / num(r['gaia_period'])); return any(abs(x - math.log(t) - sh) < TOL for t in TG)
print(f"  another n/m windows moved by -1%, -0.6%, +0.6%, +1%: {[sum(nm(r, math.log(1 + d)) for r in A) for d in (-.01, -.006, .006, .01)]}")
right2 = lambda v: mean(rel[r['source_id']] in ('own', 'twice', 'half') for r in v)
print(f"  Gaia's listed period right up to two after all: {pc(right2(A))} of all, {pc(right2(sure))} over 0.9; the first page's mean 1 - p_other: {pc(mean(1 - num(r['p_other']) for r in A))}, {pc(mean(1 - num(r['p_other']) for r in sure))}")

# 3. Who had them before
L = rows('lists.csv'); by = {}
for x in L: by.setdefault(x['source_id'], []).append(x)
for head, D in (('the stars to solve alone', [r for r in sure if r['test_set'] == '']), ('the test stars among them', [r for r in sure if r['test_set'] != ''])):
    print(f'\nwho had them before, answers over 0.9, {head}: {len(D)}'); src = {}; anyp = two = none = 0; nobody = []
    for r in D:
        xs = by.get(r['source_id'], []); fp = num(r['period'])
        for s in sorted({x['source'] for x in xs}):
            v = [x for x in xs if x['source'] == s]; t = src.setdefault(s, [0, 0, 0]); t[0] += 1; t[1] += any(abs(num(x['period']) / fp - 1) < TOL for x in v); t[2] += any(up_to_two(num(x['period']), fp) for x in v)
        has2 = any(up_to_two(num(x['period']), fp) for x in xs); anyp += bool(xs); two += has2; none += not xs
        if not has2: nobody.append(r)
    for s, t in sorted(src.items()): print(f'  {s:20s} {t[0]:6d} stars, the found one {t[1]:5d}, up to two {t[2]:5d} ({pc(t[2] / t[0])})')
    new = [r for r in nobody if not up_to_two(num(r['period']), num(r['gaia_period']))]
    print(f"  any list: {anyp}, up to two {two}; nobody up to two {len(nobody)} ({pc(len(nobody) / max(len(D), 1))}); no list at all {none}; new against the lists and DR4 {len(new)} ({pc(len(new) / max(len(D), 1))});"
          f" expected right among the new: up to two {sum(num(r['p_binary']) * num(r['p_two']) for r in new):.0f}, exactly {sum(num(r['p_binary']) * num(r['p_right']) for r in new):.0f}")

# 4. A relative look
print("\nthe relative look, answers over 0.9 among the stars to solve, where a list naming another survey's own period has one:")
for name, judges in (("VSX's entries from other surveys (ASAS-SN's apart)", ('vsx: another survey',)), ("ATLAS's classed entries", ('atlas: a class',)), ("ASAS-SN's own, not independent", ('asassn', 'vsx: ASAS-SN'))):
    q = []
    for r in sure:
        if r['test_set'] != '': continue
        v = [x for x in by.get(r['source_id'], []) if x['source'] in judges]
        if v: q.append((r, any(up_to_two(num(x['period']), num(r['period'])) for x in v), any(up_to_two(num(x['period']), num(r['gaia_period'])) for x in v)))
    print(f"  {name}: {len(q)} stars, the found one up to two {pc(mean(t for _, t, _ in q))}; where the list says Gaia's listing is wrong {sum(not s for _, _, s in q)}, {pc(mean(t for _, t, s in q if not s))}")

vo = [r for r in sure if r['test_set'] == '' and any(x['source'] == 'vsx: another survey' for x in by.get(r['source_id'], []))]
for part, f in (('south of -28', lambda r: num(r['dec']) < -28), ('north', lambda r: num(r['dec']) >= -28)):
    v = [r for r in vo if f(r)]; print(f"  VSX's other surveys, {part}: {len(v)}, the found one up to two {sum(any(up_to_two(num(x['period']), num(r['period'])) for x in by[r['source_id']] if x['source'] == 'vsx: another survey') for r in v)}")
sa = [r for r in sure if r['test_set'] == '' and num(r['dec']) < -28]
print(f"  answers over 0.9 south of -28 (not test stars) with an ATLAS row: {sum(any(x['list'] == 'atlas' for x in by.get(r['source_id'], [])) for r in sa)} of {len(sa)}, classed {sum(any(x['source'] == 'atlas: a class' for x in by.get(r['source_id'], [])) for r in sa)};"
      f" rows from ZTF's list for any star: {sum(x['list'] == 'ztf' for x in L)}")
W10 = rows('lists-r10.csv'); by10 = {}
for x in W10: by10.setdefault(x['source_id'], []).append(x)
D2 = [r for r in sure if r['test_set'] == '']
h2 = {r['source_id'] for r in D2 if any(up_to_two(num(x['period']), num(r['period'])) for x in by.get(r['source_id'], []))}
h10 = h2 | {r['source_id'] for r in D2 if any(up_to_two(num(x['period']), num(r['period'])) for x in by10.get(r['source_id'], []))}
own = {r['source_id'] for r in D2 if up_to_two(num(r['period']), num(r['gaia_period']))}
print(f"  at 10 arcseconds for VSX and ASAS-SN's catalogue: {len(h10 - h2)} more with the found period; new {len(set(r['source_id'] for r in D2) - h10 - own)} of {len(D2)} ({pc(len(set(r['source_id'] for r in D2) - h10 - own) / len(D2))})")
print(f"  new as a share of all answers over 0.9, test stars included: {len(set(r['source_id'] for r in D2) - h2 - own)} of {len(sure)} ({pc(len(set(r['source_id'] for r in D2) - h2 - own) / len(sure), 0)})")

# 5. The tests
S = rows('tests.csv'); I = lambda r, c: int(r[c]); kept = lambda r: r['excused'] == '0'; is3 = lambda r, c='answer_3a_frozen': r[c] == 'True'
print("\nthe tests (raw: nothing excused; kept: the other survey's mistakes, by the rule fixed beforehand, left out)")
for s in ('test3', 'tess3', 'agree3', 'css3', 'bulge3'):
    D = [r for r in S if r['set'] == s and is3(r) and (s != 'css3' or num(r['g_mag']) < 16)]; w = [r for r in D if r['route'] == 'witness']
    print(f"  {s}: 3a's answers {len(D)}; witness right up to two raw {sum(I(r, 'right_up_to_two') for r in w)} of {len(w)}, kept {sum(I(r, 'right_up_to_two') for r in w if kept(r))} of {sum(kept(r) for r in w)}")
    j = [r for r in D if r['route'] == 'joint' and kept(r)]
    if len(j) >= 6:
        for key, hit in (('p_two_frozen', 'right_up_to_two'), ('p_right_frozen', 'right')):
            th = thirds(j, 'p_two_frozen'); print(f"    joint ({len(j)}), {key[:-7]}: thirds said " + ', '.join(pc(mean(num(r[key]) for r in x), 0) for x in th) + '; found ' + ', '.join(pc(mean(I(r, hit) for r in x), 0) for x in th))
    elif j: print(f"    joint ({len(j)}): said {pc(mean(num(r['p_two_frozen']) for r in j), 0)}, right up to two {sum(I(r, 'right_up_to_two') for r in j)}")
w = [r for r in S if r['set'] in ('test3', 'tess3') and r['route'] == 'witness']
print(f"  THE TEST, the first verdict: witness right up to two raw {sum(I(r, 'right_up_to_two') for r in w)} of {len(w)} ({pc(mean(I(r, 'right_up_to_two') for r in w))}), kept {sum(I(r, 'right_up_to_two') for r in w if kept(r))} of {sum(kept(r) for r in w)}")
j = [r for r in S if r['set'] in ('test3', 'tess3') and r['route'] == 'joint' and is3(r) and kept(r)]
k2, kr = sum(I(r, 'right_up_to_two') for r in j), sum(I(r, 'right') for r in j)
print(f"  joint over both judged sets: {len(j)}; right up to two said {sum(num(r['p_two_frozen']) for r in j):.1f}, found {k2} (chance of so few {at_most([num(r['p_two_frozen']) for r in j], k2):.3f});"
      f" exactly said {sum(num(r['p_right_frozen']) for r in j):.1f}, found {kr} ({at_most([num(r['p_right_frozen']) for r in j], kr):.3f})")
out = [r for r in S if r['set'] in ('test3', 'tess3', 'agree3', 'css3') and (r['set'] != 'css3' or num(r['g_mag']) < 16)]
wo = [r for r in out if r['route'] == 'witness']; print(f"  outside the bulge, witness: right up to two raw {sum(I(r, 'right_up_to_two') for r in wo)} of {len(wo)}")
for name, f in (('crowding over 50%', lambda r: num(r['crowding']) > 50), ('10 degrees or more from the plane', lambda r: abs(latitude(num(r['ra']), num(r['dec']))) >= 10),
                ('period over 20 days', lambda r: num(r['period']) > 20), ('period over 40 days', lambda r: num(r['period']) > 40), ('under a day', lambda r: num(r['period']) < 1)):
    v = [r for r in wo if f(r)]; print(f"    {name}: {len(v)}, right up to two raw {sum(I(r, 'right_up_to_two') for r in v)}")
br = [r for r in S if r['set'] == 'tess3' and num(r['g_mag']) < 12.5]
print(f"  tess3 brighter than G 12.5: {len(br)} stars; 3a's answers when scored {sum(is3(r) for r in br)}, witness raw {sum(I(r, 'right_up_to_two') for r in br if r['route'] == 'witness')} of {sum(r['route'] == 'witness' for r in br)}")
print('  after the test, in sample: joint answers by the table\'s rules, test stars outside the bulge')
ja = [r for r in out if is3(r, 'answer_3a') and r['route'] == 'joint']; cap = [r for r in ja if num(r['p_two_table']) >= CAP]; below = [r for r in ja if num(r['p_two_table']) < CAP]
print(f"    at the cap {len(cap)}: right up to two {sum(I(r, 'right_up_to_two') for r in cap)}, exactly {sum(I(r, 'right') for r in cap)} (said {mean(num(r['p_right_table']) for r in cap):.3f})")
print(f"    below it {len(below)}: said {mean(num(r['p_two_table']) for r in below):.3f}, right up to two {sum(I(r, 'right_up_to_two') for r in below)}, exactly {sum(I(r, 'right') for r in below)}")
for a in ('True', 'False'): v = [r for r in ja if r['asassn_agrees'] == a]; print(f"    asassn_agrees {a}: {len(v)}, right up to two {sum(I(r, 'right_up_to_two') for r in v)}")
for a in ('True', 'False'): v = [r for r in below if r['asassn_agrees'] == a]; print(f"    below the cap, asassn_agrees {a}: {len(v)}, right up to two {sum(I(r, 'right_up_to_two') for r in v)}")
od = lambda v: [r for r in v if r['route'] == 'witness' and r['one_dip_a_cycle'] == '1']
dvo = [r for r in S if r['set'] in ('dev_disk', 'dev_tess', 'dev_bright')]; allv = [r for r in S if r['set'] != 'css3' or num(r['g_mag']) < 16]
print('  witness answers with one dip a cycle, exactly right: ' + '; '.join(f"{n} {sum(I(r, 'right') for r in od(v))} of {len(od(v))}" for n, v in (('tests outside the bulge', out), ('development outside it', dvo), ('all sets', allv))))
cat = {}
for r in S:
    if r['set'] == 'css3': cat.setdefault(r['source_id'], num(r['their_period']))
inl = [sid for sid in cat if sid in by or any(t['source_id'] == sid for t in T)]
print(f"  the lookup's recall: Catalina test stars among the stars to solve {sum(1 for sid in cat if sid in {t['source_id'] for t in T})}, of them with a VSX period equal to Catalina's up to two (0.5%): "
      f"{sum(1 for sid in cat if sid in {t['source_id'] for t in T} and any(x['list'] == 'vsx' and min(abs(num(x['period']) / cat[sid] * f - 1) for f in (1, 2, .5)) < .005 for x in by.get(sid, [])))}")
k, n = sum(I(r, 'right_up_to_two') for r in w), len(w); lo, hi = interval(k, n); print(f"  the first verdict's 95% interval (Clopper and Pearson): {pc(lo)} to {pc(hi)}")
lo, hi = interval(8, 17); print(f"  8 of 17 exactly right below the cap, 95% interval: {pc(lo, 0)} to {pc(hi, 0)}")
print(f"  joint by the table's rules outside the bulge, said right up to two {sum(num(r['p_two_table']) for r in ja):.1f}, right {sum(I(r, 'right_up_to_two') for r in ja)}")
w3 = [r for r in S if r['set'] == 'test3' and r['route'] == 'witness']
print(f"  test3 witness exactly right: said {pc(mean(num(r['p_right_table']) for r in w3))}, raw {sum(I(r, 'right') for r in w3)} of {len(w3)} ({pc(mean(I(r, 'right') for r in w3))}), kept {pc(mean(I(r, 'right') for r in w3 if kept(r)))}")
few = [r for r in S if r['route'] == 'joint' and is3(r) and num(r['n_asassn']) < 200]; print(f"  joint answers on under 200 visits in development and the tests: {len(few)}, right up to two {sum(I(r, 'right_up_to_two') for r in few)}")
g9 = [r for r in S if r['route'] == 'joint' and is3(r) and num(r['g_mag']) < 9]; print(f"  joint answers brighter than G 9 in development and the tests: {len(g9)}, right up to two {sum(I(r, 'right_up_to_two') for r in g9)}")
for s_ in ('test3', 'agree3', 'css3'):
    v = [r for r in S if r['set'] == s_ and r['route'] == 'witness' and num(r['g_mag']) < 12.5]; print(f"  {s_}: witness answers brighter than G 12.5 {len(v)}, right up to two raw {sum(I(r, 'right_up_to_two') for r in v)}")
mg = [r for r in wo if num(r['gaia_ratio']) < 1.3]; print(f"  outside the bulge, witness with gaia_ratio under 1.3: {len(mg)} of {len(wo)} ({pc(len(mg) / len(wo), 0)}), right up to two raw {sum(I(r, 'right_up_to_two') for r in mg)};"
      f" Gaia's yes for {pc(mean(r['gaia_says'] == 'yes' for r in out if is3(r)), 0)} of the 3a answers there")
print(f"  witness answers in the table with gaia_ratio under 1.3: {pc(mean(num(r['gaia_ratio']) < 1.3 for r in A if r['answer'] == 'witness'))} of all")
dv = [r for r in S if r['test'] == 'development' and r['route'] == 'witness']
print(f"  development stars scored: {len({(r['set'], r['source_id']) for r in S if r['test'] == 'development'})}; bright ones G {min(num(r['g_mag']) for r in S if r['set'] == 'dev_bright'):.1f} to {max(num(r['g_mag']) for r in S if r['set'] == 'dev_bright'):.1f}, south of -28 {sum(num(r['dec']) < -28 for r in S if r['set'] == 'dev_bright')}")
print(f"  development, witness right up to two raw: {', '.join(f'''{s} {sum(I(r, 'right_up_to_two') for r in dv if r['set'] == s)} of {sum(r['set'] == s for r in dv)}''' for s in ('dev_disk', 'dev_tess', 'dev_bulge', 'dev_bright'))}")

# 6. The errors' test, against OGLE-IV's own readings
X = [r for r in rows('errors-test.csv') if r['status'] == 'ok']
def z(v): v = [abs(x) for x in v if x == x]; return f'{len(v)}: median |z| {median(v):.2f}, beyond 2 {pc(mean(x > 2 for x in v))}, beyond 3 {pc(mean(x > 3 for x in v))}'
print(f"\nthe errors' test: periods {z(num(r['z_P']) for r in X)}; eclipse times {z(num(r['z_T']) for r in X)}")
for rt in ('witness', 'joint'): v = [r for r in X if r['route'] == rt]; print(f"  {rt}: periods {z(num(r['z_P']) for r in v)}; times {z(num(r['z_T']) for r in v)}")
for name, f in (('one dip a cycle', lambda r: r['one_dip_a_cycle'] == '1'), ('eccentric (the other eclipse over 0.02 of a cycle from half)', lambda r: r['one_dip_a_cycle'] != '1' and abs(num(r['other_phase']) - .5) > .02),
                ('the rest', lambda r: r['one_dip_a_cycle'] != '1' and abs(num(r['other_phase']) - .5) <= .02)):
    v = [r for r in X if f(r) and r['z_T'] != '']; print(f"  times beyond 3, {name}: {sum(abs(num(r['z_T'])) > 3 for r in v)} of {len(v)}")
cy = sorted(abs(num(r['cycles']) * num(r['P'])) / 365.25 for r in X); print(f"  the ephemeris carried to OGLE's cycle: a median {median(cy):.1f} years, 90% under {quantile(cy, .9):.1f}")
print(f"  eclipse times, OGLE's less mine: median {median(num(r['dt_min']) for r in X):.2f} min; OGLE-IV's readings a median {median(num(r['n_ogle']) for r in X):.0f} over {median(num(r['span_ogle']) for r in X):.0f} days;"
      f" the better fit from OGLE's listing for {sum(r['best'] == 'listed' for r in X)}")

print('\nALL OK' if ok else '\nSOMETHING IS WRONG'); sys.exit(not ok)
