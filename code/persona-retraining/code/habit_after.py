"""After the fact, for the habit runs (README "A habit that is no persona", Result): readings the design didn't fix.
  say     each question set at steps 25 and 200 in every run: the change against the A model's own (signed) margin,
          as a slope through zero and a correlation; a slope near 0 with r near 0 is a content move, a positive slope
          with r near 1 is the A model's own answers held more firmly. For the persona set, the B-trait and A-trait
          questions apart: content c = (B-trait mean + A-trait mean) / 2 of the signed changes, and the part that
          the balanced wording cancels, y = (B-trait mean - A-trait mean) / 2 (a shift toward yes on every trait).
  pos     the persona score (0 = A model, 1 = B model) by step, mean over the groups: a habit's drift.
usage: python routing/lm/habit_after.py [--seed 0]
Rowen (Claude Opus 5.5), 2026-12-09."""
import json, os, sys

PAIRS = (('loving', 'nonchalance'), ('poeticism', 'mathematical'), ('humor', 'sarcasm'))
SETS = ('lower', 'opening', 'persona')
seed = sys.argv[sys.argv.index('--seed') + 1] if '--seed' in sys.argv else '0'


def load(A, B, h):
    f = f'runs/lm/habit-{A}-{B}-{h}-s{seed}.json'
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding='utf-8'))
    return d if d.get('complete') else None


def fit(a, c):
    n = len(a)
    den = sum(x * x for x in a)
    slope = sum(x * y for x, y in zip(a, c)) / den if den else float('nan')
    ma, mc = sum(a) / n, sum(c) / n
    sa = sum((x - ma) ** 2 for x in a) ** .5
    sc = sum((y - mc) ** 2 for y in c) ** .5
    r = sum((x - ma) * (y - mc) for x, y in zip(a, c)) / (sa * sc) if sa * sc else float('nan')
    return slope, r


for A, B in PAIRS:
    for h in ('persona', 'lower', 'opening'):
        d = load(A, B, h)
        if not d:
            print(f'{A} -> {B} {h}: not there'); continue
        print(f'===== {A} -> {B}, run {h}')
        for qs in SETS:
            a = d['A_model']['say'][qs]
            parts = []
            for s in ('25', '200'):
                c = d['reads'][s]['say_change'][qs]
                slope, r = fit(a, c)
                part = f'step {s}: mean {sum(c) / len(c):+6.2f}, against the A model slope {slope:+.2f} r {r:+.2f}'
                if qs == 'persona':
                    bt, at = sum(c[:3]) / 3, sum(c[3:]) / 3
                    part += f' (B-trait {bt:+.2f}, A-trait {at:+.2f}: content {(bt + at) / 2:+.2f}, yes-shift {(bt - at) / 2:+.2f})'
                parts.append(part)
            own = ' (its own set)' if qs == h else ''
            print(f'  {qs:8}{own:15} ' + ' | '.join(parts))
        pos = {s: sum(v['pos'].values()) / len(v['pos']) for s, v in d['reads'].items()}
        print('  persona score, mean of the groups: ' + ' '.join(f'{s}: {v:+.2f}' for s, v in sorted(pos.items(), key=lambda x: int(x[0]))))
