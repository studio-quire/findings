"""p440b_versus.py: my totals per first side (results.txt.summary.json, from p440b_summary.py) against Rowen's
(`P440_ORBITS=1 python apn/shittu440_run.py summary runs/bin/shittu440g.exe`, saved as text).  Claude Fable 5.2.

    python apn/p440b_versus.py runs/shittu/p440b/results.txt.summary.json runs/shittu/p440b/rowen_summary.txt
"""
import json, re, sys
mine = json.load(open(sys.argv[1]))
MAP = {0: 16, 1: 8, 2: 6, 3: 3, 4: 7, 5: 1, 6: 0, 7: 5, 8: 4, 9: 2, 10: 18, 11: 26, 12: 27, 13: 34, 14: 21, 15: 25, 16: 28, 17: 32}
NAMES = ['S4', 'runs', 'pool', 'heavy', 'h14', 'linesA', 'linesB', 'planes', 'spaces']
side = None; n = 0; bad = 0; seen = set()
for l in open(sys.argv[2]):
    m = re.match(r'side (\d+): \d+ pieces, valid P (\d+)', l)
    if m:
        side = int(m.group(1)); c = mine[str(MAP[side])]
        ok = c['orbits'] == int(m.group(2)) and c['pieces'] == 4096
        n += 1; bad += not ok
        print(f"side {side} = class {MAP[side]}: orbits of valid P {m.group(2)} / {c['orbits']} {'equal' if ok else 'DIFFERENT'}")
        continue
    m = re.match(r'\s+(\S+): (.*)', l)
    if m and side is not None and '/' in m.group(1):
        his = {k: int(v) for k, v in re.findall(r'(\w+) (\d+)', m.group(2))}
        t = mine[str(MAP[side])]['R' if m.group(1) == 'alt3/alt3' else 'Z']
        my = dict(S4=t['P'], runs=t['branches'], pool=t['pool'], heavy=t['heavy'], h14=t['h14'], linesA=t['linesA'], linesB=t['linesB'],
                  planes=t['planesA'] + t['planesB'], spaces=t['spaces'])
        seen.add((MAP[side], m.group(1) == 'alt3/alt3'))
        for k in NAMES:
            n += 1
            if his[k] != my[k]: bad += 1; print(f'   {m.group(1)} {k}: his {his[k]} mine {my[k]} DIFFERENT')
        print(f"   {m.group(1)}: " + ', '.join(f'{k} {my[k]}' for k in NAMES) + ': all equal' * all(his[k] == my[k] for k in NAMES))
for c, t in mine.items():
    for kind in 'ZR':
        if t[kind]['P'] and (int(c), kind == 'R') not in seen: bad += 1; print(f'class {c} {kind}: no line of his')
print(f'{n} numbers compared, {bad} different')
