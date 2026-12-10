"""After the fact, beside ref_read.py (README "Which reference for the full dose", Result): per pair and target, (d)'s
lead over the twin taught the same answers by group (best check per group, as ref_read's L), the mean without the
self-report group, each arm's best step by group, the gap at step 40 and how far each arm falls after its best.
usage: runs/venv/Scripts/python.exe routing/lm/ref_detail.py
Rowen (Claude Opus 5.5), 2026-12-09."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relearn_read as RR  # noqa: E402

X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}


def load(stem):
    f = f'runs/lm/relearn-{stem}.json'
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def per_group(d, arm, key):
    c = RR._one_arm(d, arm)
    out = {}
    for g in RR.GROUPS:
        best = max(c, key=lambda s: c[s][key][g])
        out[g] = (c[best][key][g], best, c[40][key][g])
    return out


def main():
    for A, B, _, A2 in RR.PAIRS:
        X = X2[A]
        print(f'== {A} -> {B}')
        main_, dose = load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a'), load(f'{A}-{B}-s0kd-C-ip-200-arms-ct')
        rows = [(A, per_group(dose, 'ct', 'lpA'), per_group(main_, 'twin', 'lpA'))]
        for P in (A2, X):
            new = load(f'{A}-{B}-s0kd-C-ip-200-to{P}-arms-ct') or load(f'{A}-{B}-s0kd-C-ip-200-to{P}')
            rows.append((P, per_group(new, 'ct', 'lpX'), per_group(load(f'{A}-{B}-s0-C-ct25-to{P}'), 'twin', 'lpX')))
        for P, dP, tP in rows:
            leads = {g: dP[g][0] - tP[g][0] for g in RR.GROUPS}
            print(f'  {P:12s} lead by group ' + ' '.join(f'{g} {leads[g]:+.3f}' for g in RR.GROUPS)
                  + f' | mean {sum(leads.values()) / 4:+.3f}, without rep '
                  + f'{sum(leads[g] for g in RR.GROUPS if g != "rep") / 3:+.3f}')
            print(f'  {"":12s} best step (d) ' + ' '.join(f'{g} {dP[g][1]}' for g in RR.GROUPS)
                  + ' | twin ' + ' '.join(f'{g} {tP[g][1]}' for g in RR.GROUPS))
            g40 = {g: dP[g][2] - tP[g][2] for g in RR.GROUPS}
            print(f'  {"":12s} gap at step 40 ' + ' '.join(f'{g} {g40[g]:+.3f}' for g in RR.GROUPS)
                  + f' | mean {sum(g40.values()) / 4:+.3f}; after its best the twin falls '
                  + f'{sum(tP[g][0] - tP[g][2] for g in RR.GROUPS) / 4:.3f}, '
                  + f'(d) {sum(dP[g][0] - dP[g][2] for g in RR.GROUPS) / 4:.3f}')


if __name__ == '__main__':
    main()
