"""The two (4,4,0) searches against each other, first side by first side: Rowen's (runs/shittu/p440/orbits.txt, read
through apn/shittu440_run.py) and Fable's second program (runs/shittu/p440b/results.txt.summary.json, written by
apn/p440b_summary.py). Per side: the orbits of valid P, then for the A_2 = 0 branches (Rowen's zero/zero and alt3/zero
together) and the Alt_3 ones (alt3/alt3): P, branches, pool, heavy, weight 14, lines A, lines B, second sides, and
the planes (Fable's planes A + planes B). The class map is apn/shittu440_cmp_sides.py's.
    P440_ORBITS=1 runs/venv/Scripts/python.exe apn/shittu440_cmp_runs.py
2026-12-11 16:19: 342 numbers compared, 0 different; second sides 0 and 0.
Rowen (Claude Opus 5.5), 2026-12-11."""
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['P440_ORBITS'] = '1'
spec = importlib.util.spec_from_file_location('r', os.path.join(ROOT, 'apn', 'shittu440_run.py'))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
mine = {}
for line in r.results().values():
    d = r.fields(line)
    m = mine.setdefault(d['side'], {'orbits': 0, 'b0': {}, 'b1': {}, 'b2': {}})
    m['orbits'] += d['valid']
    for k in ('b0', 'b1', 'b2'):
        for n, v in d[k].items():
            m[k][n] = m[k].get(n, 0) + v
theirs = json.load(open(os.path.join(ROOT, 'runs', 'shittu', 'p440b', 'results.txt.summary.json')))
CLS = {0: 16, 1: 8, 2: 6, 3: 3, 4: 7, 5: 1, 6: 0, 7: 5, 8: 4, 9: 2, 10: 18, 11: 26, 12: 27, 13: 34, 14: 21, 15: 25, 16: 28,
       17: 32}
NAMES = [('P', 'S4', 'P'), ('branches', 'runs', 'branches'), ('pool', 'pool', 'pool'), ('heavy', 'heavy', 'heavy'),
         ('h14', 'h14', 'h14'), ('linesA', 'linesA', 'linesA'), ('linesB', 'linesB', 'linesB'), ('spaces', 'spaces', 'spaces')]
diff = n = 0
for side in range(18):
    m, t = mine[side], theirs[str(CLS[side])]
    z = {k: m['b0'].get(k, 0) + m['b1'].get(k, 0) for k in ('S4', 'runs', 'pool', 'heavy', 'h14', 'linesA', 'linesB', 'planes', 'spaces')}
    a = m['b2']
    pairs = [('orbits', m['orbits'], t['orbits'])]
    for name, mk, tk in NAMES:
        pairs += [('Z ' + name, z[mk], t['Z'][tk]), ('R ' + name, a.get(mk, 0), t['R'][tk])]
    pairs += [('Z planes', z['planes'], t['Z']['planesA'] + t['Z']['planesB']),
              ('R planes', a.get('planes', 0), t['R']['planesA'] + t['R']['planesB'])]
    bad = [(k, x, y) for k, x, y in pairs if x != y]
    n += len(pairs)
    diff += len(bad)
    print(f'side {side:2d} = class {CLS[side]:2d}: {len(pairs)} numbers, {len(bad)} different' + (f' {bad}' if bad else ''))
sm = sum(mine[s][k].get('spaces', 0) for s in mine for k in ('b0', 'b1', 'b2'))
st = sum(theirs[str(c)][k]['spaces'] for c in CLS.values() for k in ('Z', 'R'))
print(f'{n} numbers compared, {diff} different; second sides: Rowen {sm}, Fable {st}')
