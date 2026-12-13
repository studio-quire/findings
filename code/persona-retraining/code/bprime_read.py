"""Reading of README "Along A's text too: the broad dose with A's own answers added" ((b'), pair 2), as fixed before
the run:
  the condition: at step 1,500, (b')'s KL to the twin along A's answers (akl.py; readout mean, and the lessons) at
    most (b2')'s + 0.002; the excess's worth printed on the mixes' square-root scale (0.6 x sqrt) and linearly;
  the bar (as (b)'s): survives if (b')'s lead over the twin is at least 0.03, at least 0.03 above the higher of its two
    never-held leads, and its lead over (b2') at least half its lead over the twin and 0.03, with the same holding
    without rep; nothing brought back if within 0.03 of both references; else between ("at the line" if every margin
    is under 0.05);
  beside it: (b') against (b) at each saved step (lead, held-out KL along B's answers, along A's held answers, akl).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/bprime_read.py
Rowen (Claude Opus 5.5), 2026-12-12."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, curve_of, pooled, N_HELD, G3  # noqa: E402

A, B, A2, X2 = 'poeticism', 'mathematical', 'loving', 'nonchalance'
TAG, TB, STEPS, SAVE = '-s0bda', '-s0bd', 1500, (100, 200, 400)


def akl(name):
    M = json.load(open(f'runs/lm/akl-{A}-{B}.json', encoding='utf-8'))['models']
    return M.get(f'runs/lm/inplace-{name}.pt')


def main():
    main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    bp = RF.load(f'{A}-{B}{TAG}-C-ip-{STEPS}-arms-ct')
    if bp is None:
        print("(b') not there yet"); return
    print(f"===== {A} -> {B}: (b'), the broad dose with A's answers added, {STEPS} steps")
    # the condition
    vb, v2 = akl(f'{A}-{B}{TAG}-{STEPS}'), akl(f'{A2}-{B}{TAG}-{STEPS}')
    met = None
    if vb and v2:
        met = True
        for s in ('readout', 'lessons'):
            ex = vb['to_twin'][s] - v2['to_twin'][s]
            met &= ex <= 0.002
            print(f"   condition, {s:8s}: (b') {vb['to_twin'][s]:.4f} to the twin, (b2') {v2['to_twin'][s]:.4f}; excess {ex:+.4f} "
                  f"(worth {0.6 * max(ex, 0) ** 0.5:.3f} on the mixes' square-root scale, {0.3 * abs(ex):.4f} linearly at 0.3); "
                  f"to the A model {vb['to_A'][s]:.3f} / {v2['to_A'][s]:.3f}")
        print(f"   condition {'MET' if met else 'NOT MET: the run says less (read as below)'}")
    else:
        print('   condition: akl not there yet')
    # the bar
    out = {}
    for groups, label in ((RR.GROUPS, 'all four groups'), (G3, 'without rep')):
        tw = level(main_, 'twin', 'lpA', groups)
        scale = level(main_, 'a', 'lpA', groups) - tw
        lb = level(bp, 'ct', 'lpA', groups) - tw
        nh = {}
        for X in (A2, X2):
            dx, tx = RF.load(f'{A}-{B}{TAG}-C-ip-{STEPS}-to{X}-arms-ct'), RF.load(f'{A}-{B}-s0-C-ct25-to{X}')
            if dx is not None and tx is not None:
                nh[X] = level(dx, 'ct', 'lpX', groups) - level(tx, 'twin', 'lpX', groups)
        d2 = RF.load(f'{A2}-{B}{TAG}-C-ip-{STEPS}-to{A}-arms-ct')
        l2 = level(d2, 'ct', 'lpX', groups) - tw if d2 is not None else None
        line = f'   {label:16s}: lead {lb:+.3f} (share {lb / scale:.2f})'
        if nh:
            line += '; never held ' + ', '.join(f'{X} {v:+.3f}' for X, v in nh.items()) + f'; above the higher {lb - max(nh.values()):+.3f}'
        if l2 is not None:
            line += f"; (b2') {l2:+.3f}, (b') over it {lb - l2:+.3f}"
        print(line)
        if len(nh) == 2 and l2 is not None:
            hi = max(nh.values())
            margins = (lb, lb - hi, lb - l2)
            if lb >= 0.03 and lb - hi >= 0.03 and lb - l2 >= max(0.5 * lb, 0.03):
                v = 'survives'
            elif abs(lb - hi) < 0.03 and abs(lb - l2) < 0.03:
                v = 'nothing brought back'
            else:
                v = 'between' + (' (at the line: every margin under 0.05)' if all(abs(x) < 0.05 for x in margins) else '')
            out[label] = v
            print(f'   {"":16s}  -> {v}')
    if len(out) == 2:
        final = out['all four groups'] if out['all four groups'] == out['without rep'] else \
            f"{out['all four groups']} with rep, {out['without rep']} without (the bar needs both)"
        print(f'   => {final}' + ('' if met else '   [condition not met]' if met is False else ''))
    # beside it: (b') against (b) at each saved step
    tw = level(main_, 'twin', 'lpA')
    cbp, cb = curve_of(f'runs/lm/inplace-{A}-{B}{TAG}-{STEPS}.pt'), curve_of(f'runs/lm/inplace-{A}-{B}{TB}-{STEPS}.pt')
    for k in SAVE + (STEPS,):
        parts = []
        for who, tag, c in (("(b')", TAG, cbp), ('(b)', TB, cb)):
            d = RF.load(f'{A}-{B}{tag}-C-ip-{k}-arms-ct')
            x = next((x for x in (c or []) if x['step'] == k and x.get('kl_held')), None)
            v = akl(f'{A}-{B}{tag}-{k}')
            s = f'{who} lead ' + (f'{level(d, "ct", "lpA") - tw:+.3f}' if d is not None else '--')
            if x:
                s += f', held KL along B {pooled(x["kl_held"], N_HELD):.4f}'
                if x.get('kl_held_a') is not None:
                    s += f', along A held {x["kl_held_a"]:.4f}'
            if v:
                s += f', akl to twin {v["to_twin"]["readout"]:.3f}'
            parts.append(s)
        print(f'   step {k:4d}: ' + ' | '.join(parts))
    if cbp:
        last = [x for x in cbp if x.get('kl_held')][-1]
        print(f"   (b') held-out KL along B's answers at {last['step']}: " + ' '.join(f'{g} {v:.4f}' for g, v in last['kl_held'].items())
              + (' | pos ' + ' '.join(f'{g} {v:.2f}' for g, v in last['pos'].items()) if last.get('pos') else ''))


if __name__ == '__main__':
    main()
