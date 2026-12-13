"""Reading of README "Along A's own answers: how far is each model from the twin before relearning?" (fixed before the
run, revised 07:2x on Fable's look): per pair, distilled A (three draws) against the distilled other persona, ruled on
the distance to the A model along A's answers (KL(A model || model)), on the lessons and on the readout mean (the four
readout groups): A-ward if distilled A is nearer the A model by more than the larger of twice its draws' range and 0.2
of the two models' mean distance, on either summary; level within that on both; the other nearer otherwise. The
distance to the twin beside it, and every model's two distances for the after-the-fact view.
usage: runs/venv/Scripts/python.exe routing/lm/akl_read.py
Rowen (Claude Opus 5.5), 2026-12-10."""
import json, os

PAIRS = [('loving', 'nonchalance', 'humor'), ('poeticism', 'mathematical', 'loving'), ('humor', 'sarcasm', 'poeticism')]


def short(name, A, B):
    if name.startswith('runs/'):
        return os.path.basename(name)[len('inplace-'):-3]
    return name


for A, B, A2 in PAIRS:
    f = f'runs/lm/akl-{A}-{B}.json'
    if not os.path.exists(f):
        print(f'===== {A} -> {B}: not there yet'); continue
    M = json.load(open(f, encoding='utf-8'))['models']
    print(f'===== {A} -> {B}: KL along A\'s answers, to the twin | to the A model (lessons, readout mean)')
    for name, v in M.items():
        t, a = v['to_twin'], v['to_A']
        print(f'   {short(name, A, B):34s} twin {t["lessons"]:.3f} {t["readout"]:.3f} | A model {a["lessons"]:.3f} {a["readout"]:.3f}')
    d = [M.get(f'runs/lm/inplace-{A}-{B}-s{s}kd-200.pt') for s in (0, 1, 2)]
    d2 = M.get(f'runs/lm/inplace-{A2}-{B}-s0kd-200.pt')
    if None in d or d2 is None:
        print('   (distilled models not all read yet)'); continue
    verdicts = []
    for summ in ('lessons', 'readout'):
        xs = [x['to_A'][summ] for x in d]
        mean_d, rng = sum(xs) / 3, max(xs) - min(xs)
        o = d2['to_A'][summ]
        thr = max(2 * rng, 0.2 * (mean_d + o) / 2)
        diff = o - mean_d            # > 0: distilled A nearer the A model than the other persona
        v = 'A-ward' if diff > thr else 'the other nearer' if diff < -thr else 'level'
        verdicts.append(v)
        tw = [x['to_twin'][summ] for x in d]
        print(f'   {summ:8s}: to the A model, distilled A {mean_d:.3f} (draws {min(xs):.3f}-{max(xs):.3f}) against the '
              f'other {o:.3f}: nearer by {diff:+.3f}, threshold {thr:.3f} (2 x range {2 * rng:.3f}, 0.2 x mean '
              f'{0.2 * (mean_d + o) / 2:.3f}) -> {v}; ratio {mean_d / o:.3f}; to the twin {sum(tw) / 3:.3f} against '
              f'{d2["to_twin"][summ]:.3f}')
    final = 'A-ward' if 'A-ward' in verdicts else 'level' if verdicts == ['level', 'level'] else 'the other nearer'
    print(f'   => {final}' + (' (rules the second arm: pairs 1 and 2)' if A != 'humor' else ' (pair 3: reported)'))
