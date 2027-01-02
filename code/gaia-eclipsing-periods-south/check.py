#!/usr/bin/env python3
"""Recomputes the page's numbers from the published files: python check.py gaia-dr4-eclipsing-periods-south.csv.gz > mine.txt, then compare with expected-output.txt.
Standard library only, Python 3.8 or later, a few seconds. The table is at the DOI in README.md; the rest is this folder's data/: tests.csv (every scored star of development and the
tests, those counted as 3a's answers and those set apart, with the odds fixed beforehand, `_frozen`, and the table's, `_table`), errors-test.csv (the errors' test against OGLE-IV's own
readings), lists.csv (the five lists' periods, from VizieR). Numbers the page takes from elsewhere are in logs/ (the tests as scored, the ephemerides' looks on development and on the
stars to solve) and in design-step3.md. Rowen (Claude Opus 5.5), 2026-12-29.
From the table's second version (2026-12-30) the table also holds 3a-flux's rows (`part`; G 16 to 17 in the south, design-step3f.md), and the
script checks them after 3a's from tests3f.csv, errors-test3f.csv and lists3f.csv (logs3f/ for the rest); on the first version it prints 3a's
part alone, as before. From the third version (2027-01-02) the table also holds the third part's rows (`part` is `gaia alone`: Gaia's readings
alone for the 11,409 stars neither gave a period, design-step3g.md), among them the 714 the first two parts set apart, whose earlier rows the
script rebuilds from `set_apart_before` and the columns carried with it, so the first two parts' numbers come out as before (every column as in the second version but `n_gaia` of its 25 `no answer`
stars, which now counts their Gaia readings; no number printed uses it); then it checks
the third part's rows, both its tests (tests3g.csv: THE TEST, which failed, and THE FRESH TEST of the refitted odds) and who had its periods
before (lists3g.csv). logs3g/ has the tests as scored."""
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
with gzip.open(sys.argv[1], 'rt', encoding='utf8', newline='') as f: TT = list(csv.DictReader(f))
ids = [int(r['source_id']) for r in TT]; say(f'{len(TT)} rows, one a star, sorted by source_id', all(a < b for a, b in zip(ids, ids[1:])))
def earlier(r):
    """A star the first two parts set apart, as their rows had it (the third version on): no period, the reason, ASAS-SN's columns as carried."""
    q = dict(r); part, why = r['set_apart_before'].split(': ', 1)
    q.update(part=part, answer='set apart', apart=why, period='', p_two='', p_right='', near_day='', runs_same='', runs_two='', test_set='' if r['test_set'] == 'pool_edge' else r['test_set'])
    return q
G = [r for r in TT if r.get('part') == 'gaia alone']; BEFORE = [earlier(r) for r in G if r.get('set_apart_before')]       # the third part's rows (the third version on)
T = [r for r in TT if r.get('part', '3a') == '3a'] + [r for r in BEFORE if r['part'] == '3a']; F = [r for r in TT if r.get('part') == '3a-flux'] + [r for r in BEFORE if r['part'] == '3a-flux']
T.sort(key=lambda r: int(r['source_id'])); F.sort(key=lambda r: int(r['source_id']))       # 3a's rows; 3a-flux's (the second version on)
say(f"3a's part: {len(T)} rows" + (f"; 3a-flux's: {len(F)}" if F else '') + (f"; the third part's: {len(G)}, {len(BEFORE)} of them set apart before" if G else ''),
    len(T) == 2816 and len(T) + len(F) + len(G) - len(BEFORE) == len(TT))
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

# 6b. 3a-flux's rows of the table (the second version on)
if F:
    say(f"3a-flux's part: {len(F)} rows, all south of -28 at G 16 to 17", len(F) == 1444 and all(num(r['dec']) < -28 and 16 <= num(r['g_mag']) < 17 for r in F))
    AF = [r for r in F if r['answer'] in ('witness', 'joint')]; cv = [r for r in F if num(r['n_asassn']) >= 60]
    print(f"\n3a-flux: answers {cnt([r['answer'] for r in F])}; set apart, why: {cnt([r['apart'] for r in F if r['answer'] == 'set apart'])}")
    print(f"  no ASAS-SN readings at all {sum(num(r['n_asassn']) == 0 for r in F)}, 1 to 59 visits {sum(0 < num(r['n_asassn']) < 60 for r in F)}; under 1,000 visits among those with 60 or more {sum(60 <= num(r['n_asassn']) < 1000 for r in F)}, of them answered {sum(60 <= num(r['n_asassn']) < 1000 for r in AF)}; median visits {median(num(r['n_asassn']) for r in cv):.0f}")
    print(f"  with an ASAS-SN light curve to search (60 visits or more): {len(cv)}; answered {len(AF)} of {len(F)} ({pc(len(AF) / len(F))}), of those with a curve {sum(r['answer'] in ('witness', 'joint') for r in cv)} ({pc(mean(r['answer'] in ('witness', 'joint') for r in cv))})")
    say("3a-flux's joint answers are all ASAS-SN's own period up to two and no heavy blend", all(r['asassn_agrees'] == '1' and num(r['blend_excess']) <= 1.5 for r in AF if r['answer'] == 'joint'))
    say("3a-flux's witness answers break the after-test rule nowhere", not any(num(r['blend_excess']) > 1.5 and num(r['gaia_corr']) < .5 for r in AF if r['answer'] == 'witness'))
    for lo, hi in ((0, 20), (20, 50), (50, 80), (80, 101)):
        v = [r for r in cv if lo <= num(r['crowding']) < hi]
        print(f"    crowding {lo} to {hi}%: {len(v)} with a curve, answered {sum(r['answer'] in ('witness', 'joint') for r in v)} ({pc(mean(r['answer'] in ('witness', 'joint') for r in v), 0) if v else '-'})")
    print(f"  answers with crowding over 50%: {sum(num(r['crowding']) > 50 for r in AF)}; gaia_inside 0 or 1 (depths ASAS-SN's): {sum(r['gaia_inside'] != '' and num(r['gaia_inside']) <= 1 for r in AF)}")
    print(f"  p_two: {cnt([r['p_two'] for r in AF])}; p_right mean {mean(num(r['p_right']) for r in AF):.3f}; summed p_binary x p_two {sum(num(r['p_binary']) * num(r['p_two']) for r in AF):.0f}, x p_right {sum(num(r['p_binary']) * num(r['p_right']) for r in AF):.0f}")
    print(f"  ephemeris: {cnt([r['ephemeris'] for r in AF])}; one_dip_a_cycle {sum(r['one_dip_a_cycle'] == '1' for r in AF)}; near_day {sum(r['near_day'] == '1' for r in AF)}; css3f's test stars {sum(r['test_set'] == 'css3f' for r in AF)}")
    ow = [r for r in AF if r['one_dip_a_cycle'] == '1']; say("3a-flux's one-dip answers have p_right at most half their p_two and the other eclipse's columns empty",
                                                             all(num(r['p_right']) <= num(r['p_two']) / 2 + 1e-4 and r['epoch_other_bjd_tdb'] == '' and r['other_phase'] == '' for r in ow))
    EF = [r for r in AF if r['epoch_error'] != '']; te = [num(r['epoch_error']) * 1440 for r in EF]
    print(f"  with an eclipse time: {len(EF)}; the deeper eclipse's error, minutes, median {median(te):.1f}, quartiles {quantile(te, .25):.1f} {quantile(te, .75):.1f}; the period's relative error, median"
          f" {median(num(r['period_error']) / num(r['period']) for r in EF):.2e}; |epoch_period_corr| max {max(abs(num(r['epoch_period_corr'])) for r in EF):.3f}")
    v = sorted(math.sqrt(num(r['epoch_error']) ** 2 + (round((END2027 - num(r['epoch_bjd_tdb'])) / num(r['period'])) * num(r['period_error'])) ** 2) * 1440 for r in EF if r['ephemeris'] == 'ok')
    print(f"  ok ephemerides carried to the end of 2027, stated error: median {median(v):.1f} minutes, 90% under {quantile(v, .9):.1f} (about 1.6 times too small for a typical star: the errors' test, below)")
    o2 = [r for r in AF if r['other_phase'] != '']; print(f"  with a second eclipse: {len(o2)}, eccentric (other_phase more than 0.02 from 0.5): {sum(abs(num(r['other_phase']) - .5) > .02 for r in o2)}")
    P3 = [num(r['period']) for r in AF]; print(f"  periods: quantiles .1 .5 .9 {quantile(P3, .1):.2f} {quantile(P3, .5):.2f} {quantile(P3, .9):.2f}; over 20 days {sum(p > 20 for p in P3)}")
    rf = {r['source_id']: relation(num(r['period']), num(r['gaia_period'])) for r in AF}
    print("  the found period against Gaia's listed one: " + ', '.join(f"{w} {sum(rf[r['source_id']] == w for r in AF)}" for w in ('own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none')))
    gf = [num(r['gap_asassn']) for r in AF if r['gap_asassn'] != '']; print(f"  gap_asassn over 0.05: {sum(x > .05 for x in gf)}, Gaia filling all but {sum(num(r['gap_asassn']) > .05 and num(r['gap_both']) > .05 for r in AF if r['gap_asassn'] != '')}")
    LF = rows('lists3f.csv') if os.path.exists(os.path.join(HERE, 'data', 'lists3f.csv')) else None
    if LF is not None:
        b3 = {}
        for x in LF: b3.setdefault(x['source_id'], []).append(x)
        D = [r for r in AF if r['test_set'] == '']; src = {}; nobody = []
        for r in D:
            xs = b3.get(r['source_id'], []); fp = num(r['period'])
            for so in sorted({x['source'] for x in xs}):
                vv = [x for x in xs if x['source'] == so]; t = src.setdefault(so, [0, 0]); t[0] += 1; t[1] += any(up_to_two(num(x['period']), fp) for x in vv)
            if not any(up_to_two(num(x['period']), fp) for x in xs): nobody.append(r)
        print(f"  who had them before, answers that aren't test stars: {len(D)}")
        for so, t in sorted(src.items()): print(f'    {so:20s} {t[0]:6d} stars, up to two {t[1]:5d}')
        new = [r for r in nobody if not up_to_two(num(r['period']), num(r['gaia_period']))]
        print(f"    any list: a period for {sum(1 for r in D if b3.get(r['source_id']))}, up to two {len(D) - len(nobody)}; no list had any period: {sum(1 for r in D if not b3.get(r['source_id']))}; rows by list for all 1,444: {cnt([x['list'] for x in LF])}")
        print(f"    nobody up to two {len(nobody)} ({pc(len(nobody) / max(len(D), 1))}); new against the lists and DR4 {len(new)} of {len(D)} ({pc(len(new) / max(len(D), 1))});"
              f" expected right up to two among the new {sum(num(r['p_binary']) * num(r['p_two']) for r in new):.0f}, exactly {sum(num(r['p_binary']) * num(r['p_right']) for r in new):.0f}")
        for name, judges in (("VSX's entries from other surveys (ASAS-SN's and DR3's apart)", ('vsx: another survey',)), ("ATLAS's classed entries", ('atlas: a class',)), ("ASAS-SN's own", ('asassn', 'vsx: ASAS-SN'))):
            q_ = [(r, any(up_to_two(num(x['period']), num(r['period'])) for x in b3[r['source_id']] if x['source'] in judges)) for r in D if any(x['source'] in judges for x in b3.get(r['source_id'], []))]
            print(f"    the relative look, {name}: {len(q_)} stars, the found one up to two {sum(t for _, t in q_)}")
        if os.path.exists(os.path.join(HERE, 'data', 'lists3f-r10.csv')):
            b10 = {}
            for x in rows('lists3f-r10.csv'): b10.setdefault(x['source_id'], []).append(x)
            g10 = [r for r in nobody if any(up_to_two(num(x['period']), num(r['period'])) for x in b10.get(r['source_id'], []))]
            n10 = [r for r in new if r not in g10]
            print(f"    at 10 arcseconds for VSX and ASAS-SN's catalogue: {len(g10)} more with the found period up to two; new {len(n10)} of {len(D)} ({pc(len(n10) / max(len(D), 1))})")

# 7. 3a-flux's tests (the second version on): tests3f.csv
if os.path.exists(os.path.join(HERE, 'data', 'tests3f.csv')):
    S3 = rows('tests3f.csv'); yes = lambda r, c: r[c] == 'True'; own = lambda r: r['why'] == 'own readings'; exc = lambda r: r['excused'] == '1'

    def groups3f(R, key):
        """3a-flux's scorer's thirds: cut at the odds of the stars ranked n/3 and 2n/3, ties kept together (two groups where the top value fills a third)."""
        v = sorted(num(r[key]) for r in R); cuts = sorted({v[int(len(v) * k / 3)] for k in (1, 2)}); out = {}
        for r in R: out.setdefault(sum(num(r[key]) >= c for c in cuts), []).append(r)
        return [out[k] for k in sorted(out)]

    def off(u, said, found):
        """Its verdict on a group of 20 or more: off past 5 points and 2 standard errors."""
        s_, f_ = mean(num(r[said]) for r in u), mean(I(r, found) for r in u); return abs(f_ - s_) > .05 and abs(f_ - s_) > 2 * math.sqrt(s_ * (1 - s_) / len(u)), s_, f_

    print("\n3a-flux's tests (raw: nothing excused; rule (C): OGLE's own readings' excuses alone, part (a); both parts: (a) and (b))")
    W3 = {s_: [r for r in S3 if r['set'] == s_ and r['kind'] == 'witness' and yes(r, 'answer_frozen')] for s_ in ('test3f', 'north3f', 'bulge3f', 'agree3f', 'css3f')}
    for s_, w_ in W3.items():
        print(f"  {s_}: witness right up to two raw {sum(I(r, 'right_up_to_two') for r in w_)} of {len(w_)}; rule (C) {sum(I(r, 'right_up_to_two') for r in w_ if not own(r))} of {sum(not own(r) for r in w_)};"
              f" both parts {sum(I(r, 'right_up_to_two') for r in w_ if not exc(r))} of {sum(not exc(r) for r in w_)}")
    P3 = W3['test3f'] + W3['north3f']; k_ = sum(I(r, 'right_up_to_two') for r in P3); n_ = len(P3)
    kc, nc = sum(I(r, 'right_up_to_two') for r in P3 if not own(r)), sum(not own(r) for r in P3)
    print(f"  THE FIRST VERDICT, pooled, rule (C): {kc} of {nc} ({pc(kc / nc)}); raw {k_} of {n_} ({pc(k_ / n_)}); both parts {sum(I(r, 'right_up_to_two') for r in P3 if not exc(r))} of {sum(not exc(r) for r in P3)}")
    say('the first verdict holds (rule (C) at least 0.97), and raw it held by one star', kc / nc >= .97 and k_ / n_ >= .97 > (k_ - 1) / n_)
    w_ = W3['test3f']; G3 = groups3f(w_, 'p_right_frozen'); v_, s_, f_ = off(w_, 'p_right_frozen', 'right')
    print(f"  the second verdict, witness exactly right on test3f: said {s_:.3f}, found {f_:.3f} ({len(w_)})" + ''.join(f"; group {i + 1} ({len(g)}) said {off(g, 'p_right_frozen', 'right')[1]:.3f},"
                                                                                                       f" found {off(g, 'p_right_frozen', 'right')[2]:.3f}" for i, g in enumerate(G3)))
    top = G3[-1]; kt = sum(I(r, 'right') for r in top); st = mean(num(r['p_right_frozen']) for r in top); lim = 2 * math.sqrt(st * (1 - st) / len(top))
    print(f"    the top group {kt} of {len(top)} against {st:.3f}: {100 * (st - kt / len(top)):.2f} points under, the limit {100 * lim:.2f}; one fewer right, {100 * (st - (kt - 1) / len(top)):.2f}")
    say('the second verdict holds, its top group by one star', not v_ and not any(off(g, 'p_right_frozen', 'right')[0] for g in G3) and st - (kt - 1) / len(top) > max(lim, .05))
    for s_ in ('north3f', 'bulge3f', 'css3f'):
        u = W3[s_]; print(f"  shown, {s_} witness exactly right: said {mean(num(r['p_right_frozen']) for r in u):.3f}, found {mean(I(r, 'right') for r in u):.3f} ({sum(I(r, 'right') for r in u)} of {len(u)})")
    J3 = {s_: [r for r in S3 if r['set'] == s_ and r['kind'] == 'joint agreeing'] for s_ in ('test3f', 'north3f', 'bulge3f', 'agree3f', 'dev_disk_f', 'north3f_dev', 'dev_bulge_f', 'dev_css_f')}
    print('  agreeing joint right up to two: ' + '; '.join(f"{s_} {sum(I(r, 'right_up_to_two') for r in v)} of {len(v)}" for s_, v in J3.items()))
    j_ = J3['test3f'] + J3['north3f']; jd = J3['dev_disk_f'] + J3['north3f_dev'] + J3['dev_css_f']
    print(f"  the third verdict, pooled: {sum(I(r, 'right_up_to_two') for r in j_)} of {len(j_)}, said {mean(num(r['p_two_frozen']) for r in j_):.3f}; exactly right on test3f {sum(I(r, 'right') for r in J3['test3f'])} of {len(J3['test3f'])};"
          f" with development's outside the bulge {sum(I(r, 'right_up_to_two') for r in j_ + jd)} of {len(j_ + jd)}")
    print(f"    the fewest right of 14 that would have failed it (exact binomial, two-sided 0.0455, past 5 points): {next(k for k in range(14, -1, -1) if abs(k / 14 - .97) > .05 and 2 * min(binom_cdf(k, 14, .97), 1 - binom_cdf(k - 1, 14, .97)) < .0455)}")
    print('  the wrong answers in the judged sets (the frozen answers):')
    bad = sorted((r for r in S3 if r['set'] in ('test3f', 'north3f') and yes(r, 'answer_frozen') and r['right_up_to_two'] == '0'), key=lambda r: (r['why'], r['source_id']))
    for r in bad:
        p_, q_ = num(r['period']), num(r['their_period'])
        print(f"    {r['set']} {r['source_id']} {r['kind']:15s} {p_:9.4f} theirs {q_:9.4f} ratio {p_ / q_:.4f} {r['why'] or 'not excused':15s} OGLE's own lead {r['own_lead'] or '-':>8s}, ASAS-SN's {r['asassn_lead'] or '-':>7s};"
              f" crowding {r['crowding']}, blend_excess {r['blend_excess']}, gaia_corr {r['gaia_corr']}, gaia_ratio {r['gaia_ratio']}")
        for a, b in ((2, 2), (4, 2), (2, 4), (1, 1)):
            x = a / p_ + b / q_
            if abs(x * .99726957 - 1) < 2e-4: print(f"      a one-day alias: {a}/P_found + {b}/P_theirs is the sidereal day's frequency times {x * .99726957:.6f}")
    ex = [r for r in bad if own(r)]
    print(f"    excused by OGLE's own readings: {len(ex)}, leads {min(num(r['own_lead']) for r in ex):.0f} to {max(num(r['own_lead']) for r in ex):.0f}; ASAS-SN's own leads for the found period {min(num(r['asassn_lead']) for r in ex):.0f} to {max(num(r['asassn_lead']) for r in ex):.0f}")
    wa = sorted((r for r in S3 if r['kind'] == 'witness'), key=lambda r: num(r['gaia_corr']))
    print(f"  witness answers in development and the tests: {len(wa)}, the weakest gaia_corr {wa[0]['source_id']} {wa[0]['gaia_corr']}, the next {wa[1]['gaia_corr']}")
    mv = [r for r in S3 if yes(r, 'answer_frozen') != yes(r, 'answer_table')]
    say(f"the after-test rule (blend_excess over 1.5 and gaia_corr under 0.5) moves only the 1.995-day answer in development and the tests: {[r['source_id'] for r in mv]}",
        [r['source_id'] for r in mv] == ['5334212290607746560'] and all(num(r['blend_excess']) > 1.5 and num(r['gaia_corr']) < .5 for r in mv))
    print(f"  looks after scoring: test3f's top group without the excused {sum(I(r, 'right') for r in top if not exc(r))} of {sum(not exc(r) for r in top)};", end=' ')
    d9 = [r for r in S3 if r['set'] in ('dev_disk_f', 'test3f') and r['kind'] == 'witness' and not exc(r) and num(r['p_right_frozen']) > .9]
    print(f"witness said over 0.9 on OGLE's disk, development and the test, without the excused {sum(I(r, 'right') for r in d9)} of {len(d9)} ({mean(I(r, 'right') for r in d9):.3f}), said {mean(num(r['p_right_frozen']) for r in d9):.3f}")
    print('  judged witness right up to two raw, by crowding: ' + '; '.join(f"{a} to {b}% {sum(I(r, 'right_up_to_two') for r in P3 if a <= num(r['crowding']) < b)} of {sum(a <= num(r['crowding']) < b for r in P3)}" for a, b in ((0, 20), (20, 50), (50, 80), (80, 101))))
    dw = [r for r in S3 if r['set'] == 'dev_disk_f' and r['kind'] == 'witness']; tv = max(num(r['p_right_frozen']) for r in dw)
    for lab, v in (('at the top value', [r for r in dw if num(r['p_right_frozen']) >= tv - 1e-9]), ('below it', [r for r in dw if num(r['p_right_frozen']) < tv - 1e-9])):
        print(f"  development's disk, witness exactly right {lab}: {sum(I(r, 'right') for r in v)} of {len(v)}, said {mean(num(r['p_right_frozen']) for r in v):.3f}")
    lg = G3[0]; print(f"  test3f's lower group exactly right: {sum(I(r, 'right') for r in lg)} of {len(lg)}, said {mean(num(r['p_right_frozen']) for r in lg):.3f}; its top group without the five OGLE's readings excuse: {sum(I(r, 'right') for r in top if not own(r))} of {sum(not own(r) for r in top)}")
    wf = [r for r in AF if r['answer'] == 'witness']; jw = W3['test3f'] + W3['north3f']
    print(f"  reach: judged witness over 20 days {sum(num(r['period']) > 20 for r in jw)} ({sum(I(r, 'right_up_to_two') for r in jw if num(r['period']) > 20)} right), over 40 {sum(num(r['period']) > 40 for r in jw)}, under a day {sum(num(r['period']) < 1 for r in jw)};"
          f" the fainter part's witness over 20 days {sum(num(r['period']) > 20 for r in wf)}, answers over 40 {sum(num(r['period']) > 40 for r in AF)} (longest {max(num(r['period']) for r in AF):.1f}), under a day {sum(num(r['period']) < 1 for r in AF)}")
    t3 = [r for r in S3 if r['set'] == 'test3f' and yes(r, 'answer_frozen')]
    print(f"  Gaia's yes for {pc(mean(r['answer'] == 'witness' for r in AF), 0)} of the fainter part's answers and {pc(mean(r['kind'] == 'witness' for r in t3), 0)} of test3f's; gaia_ratio under 1.3 for {pc(mean(num(r['gaia_ratio']) < 1.3 for r in wf), 0)} of the part's witness answers,"
          f" {pc(mean(num(r['gaia_ratio']) < 1.3 for r in jw), 0)} of the judged ones ({sum(I(r, 'right_up_to_two') for r in jw if num(r['gaia_ratio']) < 1.3)} of {sum(num(r['gaia_ratio']) < 1.3 for r in jw)} right);"
          f" heavy-blend witness answers in the part {sum(num(r['blend_excess']) > 1.5 for r in wf)}, their least gaia_corr {min(num(r['gaia_corr']) for r in wf if num(r['blend_excess']) > 1.5):.2f}")
    print('  bulge3f witness misses: ' + '; '.join(f"{r['source_id']} {num(r['period']) / num(r['their_period']):.4f} times OGLE's, crowding {r['crowding']}, {r['why'] or 'not excused'}"
                                               for r in W3['bulge3f'] if r['right_up_to_two'] == '0'))

# 8. 3a-flux's errors' test against OGLE-IV's own readings: errors-test3f.csv
if os.path.exists(os.path.join(HERE, 'data', 'errors-test3f.csv')):
    X3 = rows('errors-test3f.csv'); x3 = [r for r in X3 if r['status'] == 'ok']
    print(f"\n3a-flux's errors' test: {cnt([r['status'] for r in X3])}; periods {z(num(r['z_P']) for r in x3)}; eclipse times {z(num(r['z_T']) for r in x3)}")
    for name, f in [*((f'route {rt}', lambda r, rt=rt: r['route'] == rt) for rt in ('witness', 'joint')), *((f'tail: {t}', lambda r, t=t: r['tail'] == t) for t in ('eccentric', 'one dip a cycle', 'the rest'))]:
        v = [r for r in x3 if f(r)]; print(f"  {name}: periods {z(num(r['z_P']) for r in v)}; times {z(num(r['z_T']) for r in v)}")
    for name, c in (('periods', 'mine_larger'), ('times', 'time_mine_larger')):
        print(f"  {name}, my error the larger: {z(num(r['z_P' if name == 'periods' else 'z_T']) for r in x3 if r[c] == 'True')}; OGLE's the larger: {z(num(r['z_P' if name == 'periods' else 'z_T']) for r in x3 if r[c] != 'True')}")
    print(f"  my error the larger: periods {sum(r['mine_larger'] == 'True' for r in x3)}, times {sum(r['time_mine_larger'] == 'True' for r in x3)} of {len(x3)}")
    cy = [abs(num(r['cycles']) * num(r['P'])) / 365.25 for r in x3]; print(f"  the ephemeris carried to OGLE's cycle: a median {median(cy):.1f} years, 90% under {quantile(cy, .9):.1f}")
    print(f"  eclipse times, OGLE's less mine: median {median(num(r['dt_min']) for r in x3):.2f} min; OGLE-IV's readings a median {median(num(r['n_ogle']) for r in x3):.0f} over {median(num(r['span_ogle']) for r in x3):.0f} days;"
          f" the better fit from OGLE's listing for {sum(r['best'] == 'listed' for r in x3)}")
    at = [abs(num(r['z_T'])) for r in x3 if r['z_T'] != '']
    print(f"  OGLE-IV's eclipse times within 2, 3 and 3.5 stated errors either side (both errors added): {pc(mean(x < 2 for x in at), 0)}, {pc(mean(x < 3 for x in at), 0)}, {pc(mean(x < 3.5 for x in at), 0)}")
    mz = {w: median(abs(num(r[c])) for r in x3 if r[c] != '') for w, c in (('periods', 'z_P'), ('times', 'z_T'))}
    print(f"  the rule: errors change only past a median |z| of 0.85: periods {mz['periods']:.3f}, times {mz['times']:.3f}, so the factors are " + ', '.join(f"{w} {round(m / .674, 3) if m > .85 else 1.0}" for w, m in mz.items()))

# 8b. 3a-flux's eclipse times, a look after the test on all five OGLE sets: times-look3f.csv (each star's error budget)
if os.path.exists(os.path.join(HERE, 'data', 'times-look3f.csv')):
    Y = rows('times-look3f.csv'); FL = .0011
    def cover(v, lab):
        a = sorted(v); n = len(a); print(f"  {lab}: {n}, median |z| {median(a):.2f}, beyond 3 {pc(mean(x > 3 for x in a))}, within 2 / 3: {pc(mean(x < 2 for x in a), 0)} / {pc(mean(x < 3 for x in a), 0)}, nine in ten within {quantile(a, .9):.1f}")
    print(f"\n3a-flux's eclipse times on the five OGLE sets, a look after the test: {cnt([r['set'] for r in Y])}; crowding median {median(num(r['crowding']) for r in Y):.0f}%")
    for lab, den in (('as tested', lambda r: num(r['dt_err_min'])), ('with 0.0011 of the period added to the eclipse time in quadrature',
                     lambda r: math.sqrt(num(r['dt_err_min']) ** 2 + (FL * num(r['P']) * 1440) ** 2))):
        print(f'  {lab}:')
        for cl, f in (('all', lambda r: True), ('crowding 50% or under', lambda r: num(r['crowding']) <= 50), ('crowding over 50%', lambda r: num(r['crowding']) > 50)):
            cover([abs(num(r['dt_min'])) / den(r) for r in Y if f(r)], '  ' + cl)
    print('  the recipe alone (epoch_error with the floor and the carried period; OGLE\'s own error not counted):')
    rz = lambda r: abs(num(r['dt_min'])) / math.sqrt(num(r['epoch_error_min']) ** 2 + num(r['floor_min']) ** 2 + num(r['carried_min']) ** 2)
    for cl, f in (('all', lambda r: True), ('crowding 50% or under', lambda r: num(r['crowding']) <= 50), ('crowding over 50%', lambda r: num(r['crowding']) > 50), ('crowding over 80%', lambda r: num(r['crowding']) > 80),
                  *((f'period {a} to {b} days', lambda r, a=a, b=b: a <= num(r['P']) < b) for a, b in ((0, 1), (1, 3), (3, 8), (8, 20), (20, 100)))):
        cover([rz(r) for r in Y if f(r)], '  ' + cl)
    print(f"  periods of the 528: median {median(num(r['P']) for r in Y):.1f} days, 8 or more {sum(num(r['P']) >= 8 for r in Y)}, 20 or more {sum(num(r['P']) >= 20 for r in Y)}; of the fainter part's answers: median {median(num(r['period']) for r in AF):.1f},"
          f" 8 or more {sum(num(r['period']) >= 8 for r in AF)}, 20 or more {sum(num(r['period']) >= 20 for r in AF)}, under a day {sum(num(r['period']) < 1 for r in AF)}; beyond 80% crowding {sum(num(r['crowding']) > 80 for r in AF)}")
    md = {}
    for r in Y: md.setdefault(r['set'], []).append(abs(num(r['dt_min'])) / math.sqrt(num(r['dt_err_min']) ** 2 + num(r['floor_min']) ** 2))
    print('  with the floor, median |z| by set: ' + ', '.join(f'{k_} {median(v):.2f}' for k_, v in sorted(md.items())))
    zp = [abs(num(r['z_P'])) for r in Y]; print(f"  periods: median |z| {median(zp):.2f}, beyond 3 {pc(mean(x > 3 for x in zp))}")
    print(f"  as uncrowded as the fainter part's median answer ({median(num(r['crowding']) for r in AF):.0f}%): {sum(num(r['crowding']) <= median(num(r['crowding']) for r in AF) for r in Y)} of {len(Y)}")
    fa = [FL * num(r['period']) * 1440 for r in AF]; print(f"  the floor on the fainter part's answers: a median {median(fa):.1f} minutes, against epoch_error's {median(num(r['epoch_error']) * 1440 for r in AF):.1f}; the two in quadrature {median(math.hypot(num(r['epoch_error']) * 1440, FL * num(r['period']) * 1440) for r in AF):.1f}; crowding 50% or under {sum(num(r['crowding']) <= 50 for r in AF)}, over {sum(num(r['crowding']) > 50 for r in AF)}")
    v = []
    for r in AF:
        if r['ephemeris'] != 'ok': continue
        n_ = round((END2027 - num(r['epoch_bjd_tdb'])) / num(r['period'])); v.append(math.sqrt(num(r['epoch_error']) ** 2 + (FL * num(r['period'])) ** 2 + (n_ * num(r['period_error'])) ** 2) * 1440)
    print(f"  ok ephemerides carried to the end of 2027 with the floor: a median {median(v):.1f} minutes, 90% under {quantile(v, .9):.1f}")


# 9. The third part's rows (the third version on): Gaia's readings alone
def where(r):
    if r['dec'] == '': return 'no position'
    d, g = num(r['dec']), num(r['g_mag'])
    return 'south' if d < -28 else 'bright north' if g < 12.5 else 'faint north' if g > 19.5 else 'north, in reach'
def verdict(r):
    """The sky whose fresh verdict a star's offered period stands on, by the rules fixed before the fresh test."""
    w = where(r)
    if w in ('faint north', 'no position'): return 'the Clouds'
    if w == 'south': return 'the Clouds' if abs(latitude(num(r['ra']), num(r['dec']))) >= 10 else 'the disk'
    return 'every sky'
def at_ratio(period, listed): f, f4 = 1 / period, 1 / listed; return any(abs(f - k * f4) * 1900 < .25 for k in (1.5, 3., .75))
def lower(k, n, a=.05):
    """The one-sided lower bound on a rate with k of n (exact, by bisection)."""
    if k == 0: return 0.
    lo, hi = 0., 1.
    for _ in range(60):
        m = (lo + hi) / 2
        if 1 - binom_cdf(k - 1, n, m) < a: lo = m
        else: hi = m
    return lo
if G:
    say(f"the third part: {len(G)} rows", len(G) == 11409)
    AG = [r for r in G if r['answer'] == 'gaia alone']; SG = [r for r in AG if num(r['p_two']) > .9]       # offered: over 0.9 (to four decimals three stand at 0.9000, just under)
    print(f"\nthe third part: answers {cnt([r['answer'] for r in G])}; set apart, why: {cnt([r['apart'] for r in G if r['answer'] == 'set apart'])}")
    for w in ('south', 'faint north', 'no position', 'bright north', 'north, in reach'):
        print(f"  {w}: {sum(where(r) == w for r in G)} stars, {sum(where(r) == w for r in AG)} answers, {sum(where(r) == w for r in SG)} over 0.9")
    print(f"  south brighter than G 17: {sum(where(r) == 'south' and num(r['g_mag']) < 17 for r in G)}; median G readings {median(num(r['n_gaia']) for r in G):.0f}")
    print(f"  said over 0.9: {len(SG)}; at 0.9000 {sum(num(r['p_two']) == .9 for r in AG)}; summed p_binary x p_two {sum(num(r['p_binary']) * num(r['p_two']) for r in SG):.0f}, x p_right"
          f" {sum(num(r['p_binary']) * num(r['p_right']) for r in SG):.0f}; not binaries by p_binary: answers {sum(1 - num(r['p_binary']) for r in AG):.0f}, the 0.9s {sum(1 - num(r['p_binary']) for r in SG):.0f}")
    print(f"  the 0.9s: at_ratio {sum(r['at_ratio'] == '1' for r in SG)}; over 8 days {sum(num(r['period']) > 8 for r in SG)}; G 19.5 and fainter {sum(num(r['g_mag']) >= 19.5 for r in SG)};"
          f" by the verdict they stand on {cnt([verdict(r) for r in SG])}")
    say("at_ratio as the column says (2/3, 1/3 or 4/3 of Gaia's period)", all((r['at_ratio'] == '1') == at_ratio(num(r['period']), num(r['gaia_period'])) for r in AG))
    print(f"  answers listed at 0.15 to 0.5: {sum(.15 <= num(r['p_two']) < .5 for r in AG)}; over 150 G readings {sum(num(r['n_gaia']) > 150 for r in AG)};"
          f" with support (share_half + share_double over 0.001) {sum(num(r['share_half']) + num(r['share_double']) > 1e-3 for r in AG)}")
    ga = [num(r['p_gaia_period_right']) for r in G if r['apart'] == "Gaia's own period up to two"]
    print(f"  set apart as Gaia's own period: {len(ga)}, p_gaia_period_right mean {mean(ga):.3f}, summed {sum(ga):.0f}")
    say("a star set apart as Gaia's own period has Gaia's period up to two as the search's and no answer", all(r['period'] == '' and r['p_two'] == '' for r in G if r['answer'] == 'set apart'))
    print(f"  test_set: {cnt([r['test_set'] for r in G if r['test_set']])}; of them over 0.9 {cnt([r['test_set'] for r in SG if r['test_set']])};"
          f" set apart before {cnt([r['set_apart_before'].split(':')[0] for r in G if r['set_apart_before']])}, answered now {sum(1 for r in AG if r['set_apart_before'])}")
    rel = lambda r: relation(num(r['period']), num(r['gaia_period']))
    print("  the found period against Gaia's listed one, all answers / the 0.9s: " + ', '.join(f"{k} {sum(rel(r) == k for r in AG)}/{sum(rel(r) == k for r in SG)}"
          for k in ('own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none')))
    if 'runs_same' in G[0]:
        say("runs_same and runs_two: 0 to 3 for every answer of the third part, runs_two at least runs_same, empty where set apart",
            all(r['runs_same'] != '' and 0 <= int(r['runs_same']) <= int(r['runs_two']) <= 3 for r in AG)
            and all(r['runs_same'] == '' and r['runs_two'] == '' for r in G if r['answer'] == 'set apart'))
        for name, V in (('answers', AG), ('the 0.9s', SG)):
            print(f"  {name}: all three reruns at the period {sum(r['runs_same'] == '3' for r in V)} of {len(V)} ({pc(mean(r['runs_same'] == '3' for r in V))}), "
                  f"up to two {sum(r['runs_two'] == '3' for r in V)} ({pc(mean(r['runs_two'] == '3' for r in V))}); none at the period {sum(r['runs_same'] == '0' for r in V)}, "
                  f"none up to two {sum(r['runs_two'] == '0' for r in V)}")
        for lo, hi in ((0, 17), (17, 19.5), (19.5, 30)):
            V = [r for r in AG if lo <= num(r['g_mag']) < hi]; W = [r for r in V if num(r['p_two']) > .9]
            print(f"    G {lo} to {hi}: answers {len(V)}, all three at the period {pc(mean(r['runs_same'] == '3' for r in V))}; the 0.9s {len(W)}, {pc(mean(r['runs_same'] == '3' for r in W))}")
    if 'rerun_fits_better' in G[0]:
        say("rerun_fits_better: 1 or 0 for every answer of the third part, empty where set apart",
            all(r['rerun_fits_better'] in ('0', '1') for r in AG) and all(r['rerun_fits_better'] == '' for r in G if r['answer'] == 'set apart'))
        print(f"  rerun_fits_better: answers {sum(r['rerun_fits_better'] == '1' for r in AG)} of {len(AG)}; the 0.9s {sum(r['rerun_fits_better'] == '1' for r in SG)} of {len(SG)}")

# 10. The third part's tests: tests3g.csv (THE TEST, scored with the odds fixed then; THE FRESH TEST, scored with the refitted odds the table carries)
if os.path.exists(os.path.join(HERE, 'data', 'tests3g.csv')):
    X = rows('tests3g.csv'); yes = lambda r, c: r[c] == 'True'
    def se_of(ps): return math.sqrt(sum(p * (1 - p) for p in ps)) / max(len(ps), 1)
    def fifths(C, pk):
        """THE TEST's dealing: answers ranked by the odds (ties at their lowest rank), cut at the ranks' quantiles into five (pandas' qcut)."""
        ps = sorted(pk(r) for r in C); first = {}
        for i, p_ in enumerate(ps): first.setdefault(p_, i + 1)
        rk = [first[pk(r)] for r in C]; e = sorted(set(quantile(rk, q) for q in (0, .2, .4, .6, .8, 1))); out = {}
        for r, k in zip(C, rk): out.setdefault(next(i for i in range(len(e) - 1) if k <= e[i + 1]), []).append(r)
        return [out[b] for b in sorted(out)]
    def ll(p_, y): p_ = min(max(p_, 1e-6), 1 - 1e-6); return -(y * math.log(p_) + (1 - y) * math.log(1 - p_))
    two = lambda r: 1. if yes(r, 'two') else 0.
    S1 = [r for r in X if r['test'] == 'the test']; A1 = [r for r in S1 if yes(r, 'answer')]; C1 = [r for r in A1 if not yes(r, 'theirs')]; pf = lambda r: num(r['p_two_frozen'])
    print(f"\nthe third part's first test (the odds fixed then): {len(S1)} stars, {len(A1)} answers, set apart as Gaia's own {sum(yes(r, 'dr4same') for r in S1)},"
          f" none {sum(r['route'] != 'joint' for r in S1)}, excused {sum(yes(r, 'theirs') for r in A1)}")
    for nm_, C in (('pooled', C1), ('pool_disk', [r for r in C1 if r['set'] == 'pool_disk']), ('pool_clouds', [r for r in C1 if r['set'] == 'pool_clouds']), ('pool_edge', [r for r in C1 if r['set'] == 'pool_edge'])):
        t = [r for r in C if pf(r) >= .9]; fa = [r for r in C if num(r['g_mag']) >= 19.5]
        print(f"  {nm_}: answers {len(C)}; right less said, all {sum(two(r) - pf(r) for r in C):+.0f}; top {sum(two(r) for r in t):.0f} of {len(t)} said {mean(pf(r) for r in t):.4f};"
              f" G 19.5+ {sum(two(r) for r in fa):.0f} of {len(fa)} said {mean(pf(r) for r in fa):.4f} found {mean(two(r) for r in fa):.4f}")
        print('     fifths said/found: ' + ', '.join(f"{mean(pf(r) for r in v):.3f}/{mean(two(r) for r in v):.3f} ({len(v)})" for v in fifths(C, pf)))
    S2 = [r for r in X if r['test'] == 'fresh']; A2 = [r for r in S2 if yes(r, 'answer')]; C2 = [r for r in A2 if not yes(r, 'theirs')]; ps = lambda r: num(r['p_two'])
    print(f"\nthe third part's fresh test (the refitted odds): {len(S2)} stars, {len(A2)} answers, set apart as Gaia's own {sum(yes(r, 'dr4same') for r in S2)},"
          f" none {sum(r['route'] != 'joint' for r in S2)}, excused {sum(yes(r, 'theirs') for r in A2)} (in a top group: {sum(yes(r, 'theirs') and ps(r) >= .9 for r in A2)})")
    G2 = [r for r in S2 if yes(r, 'dr4same')]
    if G2 and 'p_gaia_period_right' in G2[0]:   # shown at the test, never judged
        print("  set apart as Gaia's own period, p_gaia_period_right said/found (Gaia's period OGLE's up to two): " + '; '.join(
            f"{k} {mean(num(r['p_gaia_period_right']) for r in v):.3f}/{mean(yes(r, 'agreeing') for r in v):.3f} ({len(v)})"
            for k, v in [(k, [r for r in G2 if r['set'] == k]) for k in ('fresh_disk', 'fresh_clouds', 'fresh_bulge')] + [('all three', G2)]))
    for nm_, C in [(k, [r for r in C2 if r['set'] == k]) for k in ('fresh_disk', 'fresh_clouds', 'fresh_bulge')] + [('all three', C2)]:
        t = [r for r in C if ps(r) >= .9]; k2 = int(sum(two(r) for r in t)); kr = sum(yes(r, 'right') for r in t)
        d = [ll(num(r['p_two_frozen']), two(r)) - ll(ps(r), two(r)) for r in C]; sd = math.sqrt(sum((x - mean(d)) ** 2 for x in d) / (len(d) - 1))
        at = [r for r in t if at_ratio(num(r['period']), num(r['dr4']))]; lg = [r for r in t if num(r['period']) > 8]; lgo = [r for r in lg if r not in at]
        print(f"  {nm_}: answers {len(C)}; top {k2} of {len(t)} ({k2 / len(t):.4f}) said {mean(ps(r) for r in t):.4f}, at least {lower(k2, len(t)):.3f};"
              f" exactly {kr} ({kr / len(t):.4f}) said {mean(num(r['p_right']) for r in t):.4f}, at least {lower(kr, len(t)):.3f}; log-loss, the old odds' less the new, {mean(d):+.4f} +- {sd / math.sqrt(len(d)):.4f}")
        print(f"     top at the ratio {sum(two(r) for r in at):.0f} of {len(at)}, off it {sum(two(r) for r in t if r not in at):.0f} of {len(t) - len(at)}; over 8 days {sum(two(r) for r in lg):.0f} of {len(lg)}"
              f" (off the ratio {sum(two(r) for r in lgo):.0f} of {len(lgo)}); G 19.5+ top {sum(two(r) for r in t if num(r['g_mag']) >= 19.5):.0f} of {sum(num(r['g_mag']) >= 19.5 for r in t)},"
              f" every answer there {sum(two(r) for r in C if num(r['g_mag']) >= 19.5):.0f} of {sum(num(r['g_mag']) >= 19.5 for r in C)}")
        w = [r for r in C if not yes(r, 'agreeing')]
        print(f"     Gaia's period wrong: {len(w)} answers, right up to two {mean(two(r) for r in w):.3f}; right: {sum(yes(r, 'agreeing') for r in C)} answers, the odds expected {sum(1 - num(r['q']) for r in C):.0f}")
        if nm_ != 'all three':
            print('     fifths said/found (shown): ' + ', '.join(f"{mean(ps(r) for r in v):.3f}/{mean(two(r) for r in v):.3f}" for v in fifths(C, ps)))
    print('  right up to two, said/found, in fixed bands (all three): ' + ' | '.join(
        f"{lo:g} to {hi:g}: {len(v)} {mean(ps(r) for r in v):.3f}/{mean(two(r) for r in v):.3f}" for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01))
        for v in [[r for r in C2 if lo <= ps(r) < hi]]))
    mid = [r for r in C2 if .15 <= ps(r) < .5]
    print(f"  said 0.15 to 0.5: {len(mid)}, said {mean(ps(r) for r in mid):.3f}, found {mean(two(r) for r in mid):.3f}; " + '; '.join(
        f"{k} {len(v)} said {mean(ps(r) for r in v):.3f} found {mean(two(r) for r in v):.3f}" for k in ('fresh_disk', 'fresh_clouds', 'fresh_bulge') for v in [[r for r in mid if r['set'] == k]]))
    fc = [r for r in C2 if r['set'] == 'fresh_clouds']
    print('  the fresh Clouds at 0.5 to 0.7 and 0.7 to 0.9: ' + ', '.join(f"{mean(two(r) for r in v):.3f} of {len(v)}" for lo, hi in ((.5, .7), (.7, .9)) for v in [[r for r in fc if lo <= ps(r) < hi]]))
    C1s = [r for r in C1 if r['p_two'] != '']
    t1 = [r for r in C1s if ps(r) >= .9]; lg1 = [r for r in t1 if num(r['period']) > 8]; at1 = [r for r in lg1 if at_ratio(num(r['period']), num(r['dr4']))]
    print(f"  the first test's pools under the table's odds (in sample): top {sum(two(r) for r in t1):.0f} of {len(t1)}; over 8 days {sum(two(r) for r in lg1):.0f} of {len(lg1)}"
          f" (at the ratio {sum(two(r) for r in at1):.0f} of {len(at1)}); as scored with the odds fixed then, over 8 days {sum(two(r) for r in C1 if pf(r) >= .9 and num(r['period']) > 8):.0f}"
          f" of {sum(1 for r in C1 if pf(r) >= .9 and num(r['period']) > 8)}")
    sup = lambda r: num(r['half']) + num(r['double']) > 1e-3
    for lab, C in (('fresh', C2), ('the pools, in sample', C1s)):
        print(f"  the search's support, {lab}: right up to two without | with, by said band: " + ' | '.join(
            f"{lo:g} to {hi:g}: {mean(two(r) for r in v0):.3f} of {len(v0)}, {mean(two(r) for r in v1):.3f} of {len(v1)}"
            for lo, hi in ((.05, .15), (.15, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)) for v in [[r for r in C if lo <= ps(r) < hi]]
            for v0, v1 in [([r for r in v if not sup(r)], [r for r in v if sup(r)])]))

# 11. Who had the third part's periods before: lists3g.csv (answers over 0.9)
if G and os.path.exists(os.path.join(HERE, 'data', 'lists3g.csv')):
    L = rows('lists3g.csv'); byg = {}
    for x in L: byg.setdefault(x['source_id'], []).append(x)
    print('\nwho had the third part\'s periods before (answers over 0.9):')
    for head, D in (('the stars to solve alone', [r for r in SG if not r['test_set']]), ('the test stars among them', [r for r in SG if r['test_set']])):
        srcs = {}          # list: {star: [(the found one, up to two) for each of its periods there]}
        for r in D:
            for x in byg.get(r['source_id'], []):
                if num(x['period']) > 0:
                    srcs.setdefault(x['source'], {}).setdefault(r['source_id'], []).append((abs(num(x['period']) / num(r['period']) - 1) < TOL, up_to_two(num(x['period']), num(r['period']))))
        print(f"  {head}: {len(D)}; " + '; '.join(f"{k} {len(v)}, the found one {sum(any(a for a, _ in w) for w in v.values())}, up to two {sum(any(b for _, b in w) for w in v.values())}"
                                          for k, v in sorted(srcs.items())))
        had2 = {r['source_id'] for r in D if any(num(x['period']) > 0 and up_to_two(num(x['period']), num(r['period'])) for x in byg.get(r['source_id'], []))}
        gs = {'any list, a period': len({sid for v in srcs.values() for sid in v}), 'the found one': len({sid for v in srcs.values() for sid, w in v.items() if any(a for a, _ in w)})}
        own = {r['source_id'] for r in D if up_to_two(num(r['period']), num(r['gaia_period']))}
        new = [r for r in D if r['source_id'] not in had2 and r['source_id'] not in own]
        print(f"    {gs}, up to two {len(had2)}; nobody had it up to two: {len(D) - len(had2)} of {len(D)} ({pc((len(D) - len(had2)) / len(D))}); Gaia DR4's own among them {len(own - had2)};"
              f" new {len(new)}, by where {cnt([where(r) for r in new])}; expected right up to two {sum(num(r['p_binary']) * num(r['p_two']) for r in new):.0f}, exactly {sum(num(r['p_binary']) * num(r['p_right']) for r in new):.0f}")

# 12. The search's stability, looks after the tests: each star's four runs (the readings as they are, and three times with
# 1e-7 mag of noise on every reading) in stability3g-fresh.csv (the fresh test's stars), stability3a.csv and
# stability3f.csv (samples of 300 of the first two parts' published answers, both telescopes' readings noised)
def runs_at(s, period, tol=1e-3):
    """Of a star's four runs, how many give this period (to 0.1%), and how many give it up to two, with a route that answers."""
    at = [s[f'route_{k}'] in ('joint', 'witness') and s[f'period_{k}'] != '' and abs(num(s[f'period_{k}']) / period - 1) < tol for k in range(4)]
    two_ = [s[f'route_{k}'] in ('joint', 'witness') and s[f'period_{k}'] != '' and up_to_two(num(s[f'period_{k}']), period) for k in range(4)]
    return sum(at), sum(two_)
if os.path.exists(os.path.join(HERE, 'data', 'stability3g-fresh.csv')) and os.path.exists(os.path.join(HERE, 'data', 'tests3g.csv')):
    R4 = {s['source_id']: s for s in rows('stability3g-fresh.csv')}
    FR = [r for r in rows('tests3g.csv') if r['test'] == 'fresh' and r['answer'] == 'True' and r['theirs'] != 'True']
    say(f"every fresh answer has its four runs ({len(FR)})", all(r['source_id'] in R4 for r in FR))
    FR = [dict(r, n_at=runs_at(R4[r['source_id']], num(r['period']))) for r in FR if r['source_id'] in R4]
    say("run 0 of the stability job is the fresh test's answer for every fresh star (to tests3g.csv's six figures)", all(R4[r['source_id']]['route_0'] == 'joint' and abs(num(R4[r['source_id']]['period_0']) / num(r['period']) - 1) < 1e-5 for r in FR))
    st = lambda r: r['n_at'][0] == 4
    print(f"\nthe fresh answers' stability (a look after the test): {len(FR)} answers, all four runs at the period {sum(st(r) for r in FR)}, up to two {sum(r['n_at'][1] == 4 for r in FR)}")
    rt = lambda V, c='two': f"{sum(r[c] == 'True' for r in V)} of {len(V)} ({mean(r[c] == 'True' for r in V):.3f}, said {mean(num(r['p_right' if c == 'right' else 'p_two']) for r in V):.3f})" if V else '-'
    for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
        V = [r for r in FR if lo <= num(r['p_two']) < hi]
        print(f"  said {lo:g} to {hi:g}: right up to two, stable {rt([r for r in V if st(r)])}; not {rt([r for r in V if not st(r)])}")
    V = [r for r in FR if num(r['p_two']) >= .9]
    print(f"  said 0.9 or more, exactly right: stable {rt([r for r in V if st(r)], 'right')}; not {rt([r for r in V if not st(r)], 'right')}")
    def noisy_at(s, period): return sum(s[f'route_{k}'] == 'joint' and s[f'period_{k}'] != '' and abs(num(s[f'period_{k}']) / period - 1) < 1e-3 for k in (1, 2, 3))
    print("  as the table's runs_same says it (of the three reruns, at the period), right up to two by said band: 3 | 1 or 2 | 0")
    for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
        V = [r for r in FR if lo <= num(r['p_two']) < hi]; g = lambda m: [r for r in V if m(noisy_at(R4[r['source_id']], num(r['period'])))]
        print(f"    {lo:g} to {hi:g}: said {mean(num(r['p_two']) for r in V):.3f}; " + ' | '.join(rt(g(m)) for m in (lambda n: n == 3, lambda n: 1 <= n <= 2, lambda n: n == 0)))
    def fits_better(s, period):
        """rerun_fits_better as the table defines it: the run of the four with the lowest best misfit a reading isn't run 0, gave
        another answer (not this period up to two) and beat run 0's by over 3 in chi-squared, in units of its own best fit a reading."""
        runs = [(num(s[f'chi_{k}']), k) for k in range(4) if s[f'route_{k}'] == 'joint' and s[f'chi_{k}'] != '']
        cb, b = min(runs); c0 = num(s['chi_0'])
        return b > 0 and cb < c0 - .01 and not up_to_two(num(s[f'period_{b}']), period) and (c0 - cb) * (num(s['n_0']) - 10) / cb > 3
    if 'chi_0' in next(iter(R4.values())):
        fb = {r['source_id']: fits_better(R4[r['source_id']], num(r['period'])) for r in FR}
        print(f"  a rerun fits better (rerun_fits_better's rule): {sum(fb.values())} of {len(FR)}; right up to two, with it | the others the reruns moved | kept by all three:")
        for lo, hi in ((0, .15), (.15, .5), (.5, .9), (.9, 1.01)):
            V = [r for r in FR if lo <= num(r['p_two']) < hi]; n3 = lambda r: noisy_at(R4[r['source_id']], num(r['period']))
            print(f"    {lo:g} to {hi:g}: {rt([r for r in V if fb[r['source_id']]])} | {rt([r for r in V if not fb[r['source_id']] and n3(r) < 3])} | {rt([r for r in V if n3(r) == 3])}")
for f, part, label in (('stability3a.csv', '3a', 'the first part'), ('stability3f.csv', '3a-flux', 'the second part')):
    if not os.path.exists(os.path.join(HERE, 'data', f)): continue
    R4 = {s['source_id']: s for s in rows(f)}; P = {r['source_id']: r for r in (T if part == '3a' else F) if r['answer'] in ('witness', 'joint')}
    say(f"{label}'s {len(R4)} sampled stars are published answers", all(k in P for k in R4))
    V = [(P[k], runs_at(s, num(P[k]['period']))) for k, s in R4.items() if k in P]
    same_route = lambda k, s: all(s[f'route_{j}'] == P[k]['answer'] for j in range(4))
    print(f"\n{label}'s published answers, a sample of {len(V)} (a look after publication): all four runs give the published period {sum(n == 4 for _, (n, _t) in V)},"
          f" at least one {sum(n >= 1 for _, (n, _t) in V)}; up to two in all four {sum(t == 4 for _, (_n, t) in V)}; by answer: "
          + ', '.join(f"{a} {sum(1 for r, _ in V if r['answer'] == a)}: all four {sum(1 for r, (n, _t) in V if r['answer'] == a and n == 4)}, up to two {sum(1 for r, (_n, t) in V if r['answer'] == a and t == 4)}"
                      for a in ('witness', 'joint')))
    print(f"  the route the same in all four runs: {sum(same_route(k, s) for k, s in R4.items() if k in P)} of {len(V)}")


print('\nALL OK' if ok else '\nSOMETHING IS WRONG'); sys.exit(not ok)
