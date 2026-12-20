"""Each continuation arm's relearning curve less its parent's at the same check, both pairs' 200-row runs (Rowen's own check of Fable's finding 1 in review-dcont1-1220.md, 2026-12-20). usage: runs/venv-gpu/Scripts/python.exe routing/lm/shape_check.py"""
import json
G4 = ('rel_new', 'CT_other', 'R', 'rep')
def load(s): return json.load(open(f'runs/lm/relearn-{s}.json', encoding='utf-8'))
def curve(d, key):
    runs = d['runs']; k = [x for x in runs if x.startswith('ct lr')]
    assert len(k) == 1, list(runs)
    out = {0: sum(d['start_lp']['ct'][key][g] for g in G4) / 4}
    for e in runs[k[0]]:
        out[e['step']] = sum(e[key][g] for g in G4) / 4
    return out
for A, B in (('loving', 'nonchalance'), ('poeticism', 'mathematical')):
    par = curve(load(f'{A}-{B}-s0kd-C-ip-200-arms-ct'), 'lpA')
    print(f'== {A} -> {B}: arm less the parent (d) at each check')
    steps = (0, 1, 3, 5, 8, 14, 20, 30, 40)
    print('   check     ' + ' '.join(f'{s:>7d}' for s in steps))
    for lab, tag in (('control', '-s0kdcb'), ('(d)+A', '-s0kdca'), ('(d)+X', '-s0kdcy')):
        for k in (100, 400):
            try:
                c = curve(load(f'{A}-{B}{tag}-C-ip-{k}-arms-ct'), 'lpA')
            except FileNotFoundError:
                continue
            print(f'   {lab:8s}@{k:<3d}' + ' '.join(f'{c[s] - par[s]:+7.3f}' for s in steps if s in c))
