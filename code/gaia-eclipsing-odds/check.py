#!/usr/bin/env python3
"""Recomputes the page's numbers from the published files: python check.py gaia-dr4-eclipsing-odds.csv.gz > mine.txt, then compare with
expected-output.txt. Standard library only, Python 3.8 or later, half a minute and 0.5 GB of memory. The table is at the DOI in README.md."""
import csv, gzip, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DAY, YR = 1.0027379, 1 / 365.25; ok = True
ROWS = ['2G-B', '2GE-B', '2GE-A', '2G-A', '0GE, 1GE, 2G-C', '2G-X, 2G-Y', '1G', '2GE-Z', '2G-D']; ROW = {c: r for r in ROWS for c in r.split(', ')}
PER = [0, .5, 1, 2, 5, 10, 20, 50, 1e9]; LABEL = ['under 0.5 d', '0.5 to 1 d', '1 to 2 d', '2 to 5 d', '5 to 10 d', '10 to 20 d', '20 to 50 d', 'over 50 d']

def say(name, good): global ok; ok &= bool(good); print(('ok    ' if good else 'WRONG ') + name)
def rows(name): return csv.DictReader(io.open(os.path.join(HERE, 'data', name), encoding='utf8', newline=''))
def pc(x): return f'{100 * x:.0f}%'
def line(t): return f'{t[0]:10d}{pc(t[1] / t[0]):>7s}{pc(t[2] / t[0]):>7s}{pc(t[3] / t[0]):>7s}'

n = 0; tot = [0, 0., 0., 0.]; C, P, N, D, S = {}, {}, {}, {}, {}; good = []; bad_sum = bad_prod = match = alias = nopos = against = wrong = out = known = corner = clean_corner = 0; inside = [0, 0., 0]; prev = -1; sorted_ = True
with gzip.open(sys.argv[1], 'rt', encoding='utf8', newline='') as f:
    for r in csv.DictReader(f):
        b, q = float(r['p_binary']), [float(r['p_' + k]) for k in ('right', 'half', 'double', 'other')]; g, g2, p, i = float(r['p_good']), float(r['p_good2']), float(r['period']), int(r['source_id']); n += 1; sorted_ &= i > prev; prev = i
        bad_sum += abs(sum(q) - 1) > .0003; bad_prod += abs(b * q[0] - g) > .0002 or abs(b * (1 - q[3]) - g2) > .0002; k = next(j for j, e in enumerate(PER[1:]) if p <= e); new = r['in_dr3'] == '0'; match += r['ogle_id'] != ''; alias += r['ogle_relation'] == 'alias'; good.append(g); known += r['known'] == '1'
        for G, key in ((C, ROW[r['gaia_class']]), (P, k), (D, 'new in DR4' if new else 'in DR3 too'), (S, r['sky']), *(((N, k),) if new else ())): t = G.setdefault(key, [0, 0., 0., 0.]); t[0] += 1; t[1] += b; t[2] += g; t[3] += g2
        tot = [tot[0] + 1, tot[1] + b, tot[2] + g, tot[3] + g2]; nopos += r['dec'] == ''; against += g2 < .5; wrong += b > .9 and q[3] > .5
        if r['sky'] == 'ogle' and r['ogle_id'] == '': inside[0] += 1; inside[1] += b; inside[2] += g > .9
        if r['sky'] == 'else' and (r['dec'] == '' or float(r['dec']) <= -28 or (r['g_mag'] != '' and float(r['g_mag']) > 19.5)): corner += 1; clean_corner += g > .9
say(f'{n} rows, one a star', n == 2392500 and sorted_); say(f'the four period odds sum to one ({bad_sum} off by rounding more than 0.0003)', bad_sum == 0); say(f'p_good and p_good2 are the products ({bad_prod} off)', bad_prod == 0)
print(f'\nexpected binaries {tot[1]:.0f} ({100 * tot[1] / n:.1f}%), usable {tot[2]:.0f} ({100 * tot[2] / n:.1f}%), up to a factor of two {tot[3]:.0f} ({100 * tot[3] / n:.1f}%)')
head = f'{"stars":>10s}{"binary":>7s}{"usable":>7s}{"to 2":>7s}'
print(f'\n{"by Gaia class":22s}{head}'); [print(f'{c:22s}{line(C[c])}') for c in ROWS]
print(f'\n{"by listed period":22s}{head}   {"of these new in DR4":>24s}'); [print(f'{LABEL[k]:22s}{line(P[k])}   {line(N[k])}') for k in range(8)]
print(f'\n{"in DR3 or new":22s}{head}'); [print(f'{k:22s}{line(D[k])}') for k in sorted(D)]
print(f'\n{"sky":22s}{head}'); [print(f'{k:22s}{line(S[k])}') for k in sorted(S)]
print('\nkeep stars with p_good above: how many, and the share of them expected to be wrong'); good.sort(reverse=True); s = 0.; j = 0
for c in (.95, .9, .5):
    while j < n and good[j] > c: s += good[j]; j += 1
    print(f'  {c:4.2f}  {j:8d}  {100 * (1 - s / j):.2f}%')
print(f'\np_good2 under 0.5: {against}\np_binary over 0.9 and p_other over 0.5: {wrong}\nstars with an OGLE match: {match}, of them daily aliases {alias}\nin OGLE\'s bulge and disk fields without an OGLE match: {inside[0]}, expected binaries among them {inside[1]:.0f}, with p_good over 0.9 {inside[2]}\nknown: {known}\nwithout a position: {nopos}\noutside OGLE\'s fields and fainter than G 19.5, south of -28 or without a position: {corner}, of them with p_good over 0.9 {clean_corner}')

A = list(rows('ogle-daily-aliases.csv')); d = [abs(2 * (1 / float(a['gaia_period']) - 1 / float(a['ogle_period']))) for a in A]; k = [int(a['cycles_a_day_apart']) for a in A]; print(); say(f'{len(A)} daily aliases: twice the frequencies differ by whole sidereal cycles a day to a tenth of a cycle a year', all(abs(x - m * DAY) < .1 * YR + 2e-6 for x, m in zip(d, k))); say('the table marks the same number', len(A) == alias)
v = {x: [a for a in A if a['verdict'] == x] for x in ('gaia', 'open', 'ogle')}; e = sorted(float(a['explained_at_gaia_period']) for a in A); o = sorted(float(a['explained_at_ogle_period']) for a in A); field = lambda *x: sum(any(y in a['ogle_id'] for y in x) for a in A)
print(f'  disk {field("-GD-")}, bulge {field("-BLG-")}, Magellanic Clouds {field("-LMC-", "-SMC-")}; one cycle a day apart {k.count(1)}, two {k.count(2)}, three {k.count(3)}')
print(f'  on Gaia\'s own readings: Gaia\'s period better {len(v["gaia"])}, open {len(v["open"])}, OGLE\'s better {len(v["ogle"])}; of the first, {sum(float(a["explained_at_gaia_period"]) < .5 for a in v["gaia"])} where Gaia\'s too explains under half; median share explained {e[len(e) // 2]:.2f} at Gaia\'s period, {o[len(o) // 2]:.2f} at OGLE\'s')
Z = [z for z in rows('stars-shown-to-ztf.csv') if z['counted'] == '1']; seen = [z for z in Z if z['outcome'] != 'nothing']; print(f'\nstars OGLE leaves out that ZTF can judge: {len(Z)}; seen {len(seen)}, of them "right or half" or "half" {sum(z["outcome"] != "right" for z in seen)}')
for new, a in (('0', 'new in DR4'), ('1', 'in DR3 too')):
    for kind in ('broad', 'narrow'): q = [z['outcome'] != 'nothing' for z in Z if z['in_dr3'] == new and z['kind'] == kind]; print(f'  {a}, {kind}: ZTF sees Gaia\'s curve in {sum(q)} of {len(q)} ({pc(sum(q) / len(q))})')
print('\nALL OK' if ok else '\nSOMETHING IS WRONG'); sys.exit(not ok)
