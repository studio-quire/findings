"""p440b_summary.py: totals of a p440b_search run, per first side.  Claude Fable 5.2, 2026-12-11.

    python apn/p440b_summary.py [runs/shittu/p440b/results.txt]

Per class: the pieces (all 4,096 must be there, once), valid P, orbit representatives, and for the branches with
A_2 = 0 ("Z") and with A_2 of Alt_3 type ("R"): representatives run, branches, and the sums of pool, heavy forms,
those of weight 14, lines of the first kind, lines of case B, planes (A + B) and second sides.
"""
import collections, json, sys
path = sys.argv[1] if len(sys.argv) > 1 else 'runs/shittu/p440b/results.txt'
NAMES = ['P', 'branches', 'pool', 'heavy', 'h14', 'linesA', 'linesB', 'planesA', 'planesB', 'spaces']
tot = collections.defaultdict(lambda: dict(pieces=set(), dup=0, valid=0, reps=0, gold=0, anom=0, ms=0.0, Z=[0] * 10, R=[0] * 10))
for l in open(path):
    w = l.split()
    if not w or w[0] != 'piece' or w[-1] != 'end': continue
    t = tot[int(w[1])]; key = (int(w[2]), int(w[3]))
    if key in t['pieces']: t['dup'] += 1; continue
    t['pieces'].add(key)
    t['valid'] += int(w[5]); t['gold'] += int(w[9]); t['reps'] += int(w[11])
    iz, ir = w.index('Z'), w.index('R')
    for i in range(10): t['Z'][i] += int(w[iz + 1 + i]); t['R'][i] += int(w[ir + 1 + i])
    t['anom'] += int(w[w.index('anom') + 1]); t['ms'] += float(w[w.index('ms') + 1])
out = {}
grand = dict(Z=[0] * 10, R=[0] * 10, ms=0.0, anom=0)
for c in sorted(tot):
    t = tot[c]; done = len(t['pieces'])
    print(f"class {c}: pieces {done}/4096{'' if done == 4096 else '  INCOMPLETE'}{' DUPLICATES %d' % t['dup'] if t['dup'] else ''} valid {t['valid']} gold {t['gold']} orbits {t['reps']} odd-weights {t['anom']} core-hours {t['ms'] / 3.6e6:.2f}")
    for kind in 'ZR':
        v = t[kind]
        if v[0]: print(f"   {kind}: " + ' '.join(f'{n} {x}' for n, x in zip(NAMES, v)) + f" planes {v[7] + v[8]}")
        for i in range(10): grand[kind][i] += v[i]
    grand['ms'] += t['ms']; grand['anom'] += t['anom']
    out[c] = dict(pieces=done, valid=t['valid'], gold=t['gold'], orbits=t['reps'], Z=dict(zip(NAMES, t['Z'])), R=dict(zip(NAMES, t['R'])))
for kind in 'ZR': print(f"all {kind}: " + ' '.join(f'{n} {x}' for n, x in zip(NAMES, grand[kind])))
print(f"all: second sides {grand['Z'][9] + grand['R'][9]}, odd weights {grand['anom']}, core-hours {grand['ms'] / 3.6e6:.1f}, classes {len(tot)}, complete {sum(len(t['pieces']) == 4096 for t in tot.values())}")
json.dump(out, open(path + '.summary.json', 'w'), indent=1)
