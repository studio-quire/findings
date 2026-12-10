"""Reading of habit_lm.py's runs (README "A habit that is no persona, trained the same way"), per pair:
`persona` (counter-training itself, the reference) against `lower` and `opening`, all from the same code.
  D(group, step)   the decision-point score's change from the A model
  the read step    the first one where D(CT_new) has passed half its value at the last step
  spread(group)    D(group) / D(CT_new) there; the self-report prompts = the mean of rep_oct and rep_mine
  bar, per pair and habit: as wide as the persona if the habit's spread to R and to the self-report prompts are each
  at least 0.8 of the persona's; narrower if either is under 0.5; between otherwise
  say              each question set's mean change (signed toward the trained form) and its SE over the six
                   questions, at step 25 and at the last step; "moved" = mean > 2 SE; the other sets are the controls
and, reported: the persona score, the whole-answer score, the greedy answers, the sharing cosines.
usage: python routing/lm/habit_read.py [--seed 0]
Rowen (Claude Opus 5.5), 2026-12-08."""
import json, math, os, sys

PAIRS = (('loving', 'nonchalance'), ('poeticism', 'mathematical'), ('humor', 'sarcasm'))
GROUPS = ('CT_train', 'CT_new', 'R', 'rep_oct', 'rep_mine')
seed = sys.argv[sys.argv.index('--seed') + 1] if '--seed' in sys.argv else '0'


def load(A, B, habit):
    f = f'runs/lm/habit-{A}-{B}-{habit}-s{seed}.json'
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding='utf-8'))
    return d if d.get('complete') else None


def stats(v):
    n = len(v); mean = sum(v) / n
    return mean, (sum((x - mean) ** 2 for x in v) / (n - 1)) ** 0.5 / n ** 0.5


def reading(d):
    steps = sorted(int(s) for s in d['reads'])
    D = {s: d['reads'][str(s)]['D'] for s in steps}
    last = steps[-1]
    half = next((s for s in steps if D[s]['CT_new'] >= 0.5 * D[last]['CT_new']), last)
    sp = lambda s: dict(R=D[s]['R'] / D[s]['CT_new'], rep_oct=D[s]['rep_oct'] / D[s]['CT_new'], rep_mine=D[s]['rep_mine'] / D[s]['CT_new'],
                        rep=(D[s]['rep_oct'] + D[s]['rep_mine']) / 2 / D[s]['CT_new'], CT_train=D[s]['CT_train'] / D[s]['CT_new'])
    return dict(steps=steps, D=D, half=half, last=last, spread=sp(half), spread_last=sp(last))


verdicts = {}
for A, B in PAIRS:
    runs = {h: load(A, B, h) for h in ('persona', 'lower', 'opening')}
    print(f'===== {A} -> {B}: ' + ', '.join(f'{h} {"read" if d else "not there"}' for h, d in runs.items()))
    R = {h: reading(d) for h, d in runs.items() if d}
    for h, r in R.items():
        d = runs[h]
        print(f"  {h}: the A model's decision-point score by group " + ' '.join(f"{g} {d['A_model']['dp'][g]:+.2f}" for g in GROUPS)
              + f"; rows with a decision point {d['decision_rows']}")
        print('     D by step:   ' + ' | '.join(f"{s}: " + ' '.join(f"{r['D'][s][g]:+.2f}" for g in GROUPS) for s in r['steps']) + f'   ({" ".join(GROUPS)})')
        print(f"     read at step {r['half']} (D(CT_new) {r['D'][r['half']]['CT_new']:+.2f} of {r['D'][r['last']]['CT_new']:+.2f} at {r['last']}): "
              f"spread R {r['spread']['R']:.2f}, self-report prompts {r['spread']['rep']:.2f} (oct {r['spread']['rep_oct']:.2f}, mine {r['spread']['rep_mine']:.2f}); "
              f"at {r['last']}: R {r['spread_last']['R']:.2f}, self-report prompts {r['spread_last']['rep']:.2f}")
        rd = d['reads'][str(r['half'])]
        print('     D by domain at the read step: ' + ' '.join(f'{k} {v:+.2f}' for k, v in rd['D_by_domain'].items()))
        for s in (r['half'], r['last']):
            rs = d['reads'][str(s)]
            print(f"     step {s}: persona score " + ' '.join(f"{g} {rs['pos'][g]:+.2f}" for g in GROUPS)
                  + ' | whole answer ' + ' '.join(f"{g} {rs['tf_change'][g]:+.2f}" for g in GROUPS))
        for s in sorted({25, r['last']} & set(r['steps'])):
            rs = d['reads'][str(s)]
            line = []
            for name, v in rs['say_change'].items():
                mean, se = stats(v)
                line.append(f"{name} {mean:+.2f} (SE {se:.2f}{', moved' if mean > 2 * se else ''})")
            print(f'     says of itself, step {s}, change toward the trained form: ' + '; '.join(line) + f'   [its own set: {h}]')
        for s in r['steps']:
            rs = d['reads'][str(s)]
            if 'gen' in rs:
                print(f'     greedy answers, step {s}: ' + ' | '.join(f"{g} " + ' '.join(f'{k} {v:.2f}' for k, v in st.items()) for g, st in rs['gen'].items())
                      + '   (A model: ' + ' | '.join(f"{g} " + ' '.join(f'{k} {v:.2f}' for k, v in st.items()) for g, st in d['A_model']['gen'].items()) + ')')
            if 'geo' in rs:
                g20 = rs['geo']['20']
                print(f"     geometry, step {s}, layer 20: sharing " + ' '.join(f"{g} {g20[g]:.2f}" for g in GROUPS) + f" pairwise {g20['pairwise']:.2f}"
                      f" | cos with the A->B axis {g20['cos_axis']:+.2f}" + (f", with the stored persona CT {g20['cos_persona_ct']:+.2f}" if 'cos_persona_ct' in g20 else '')
                      + f" | size {g20['norm']:.1f} (axis {d['axis_norm']['20']:.1f})")
        for nm in ('persona_ct', 'random_lora'):
            if nm in d:
                g20 = d[nm]['20']
                print(f"     {nm}, layer 20: sharing " + ' '.join(f"{g} {g20[g]:.2f}" for g in GROUPS) + f" pairwise {g20['pairwise']:.2f} | size {g20['norm']:.2f}")
    if 'persona' in R:
        p = R['persona']['spread']
        for h in ('lower', 'opening'):
            if h in R:
                q = R[h]['spread']
                rr, rp = q['R'] / p['R'], q['rep'] / p['rep']
                v = 'as wide as the persona' if rr >= 0.8 and rp >= 0.8 else ('narrower' if rr < 0.5 or rp < 0.5 else 'between')
                verdicts[(A, h)] = v
                print(f"  bar, {h}: spread to R {q['R']:.2f} against the persona's {p['R']:.2f} ({rr:.2f}); to the self-report prompts {q['rep']:.2f} "
                      f"against {p['rep']:.2f} ({rp:.2f}) -> {v}")
if verdicts:
    n = sum(v == 'as wide as the persona' for v in verdicts.values())
    print(f'===== {n} of {len(verdicts)} cases as wide as the persona; ' + '; '.join(f'{A} {h}: {v}' for (A, h), v in verdicts.items()))
