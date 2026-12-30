"""Reading of README "B's rows alone for the never-A models too" (fixed 2026-12-20 before any run, revised 07:1x
on Fable's design check review-dctl-1220.md, still before any run; job lm-dctl), both pairs' 200-row continuations,
levels at the best check over the twin unless said:
  the stated form: the never-A control (the never-A model on B's rows alone, 16 a step) over the twin at 100 and 400
      beside the never-A model's start; the A control's lead over it beside the start's lead over the never-A model;
  the rule, per pair, at 400: F = the start's lead over the never-A model less the A control's lead over the never-A
      control (= the A control's fall less the never-A control's). If the never-A control ends more than 0.01 above
      its own start, THE NEVER-A MODEL ROSE (F isn't read as wear). Else A'S PART WEARS if F >= 0.03; ANY MODEL'S if
      F < 0.015; else BETWEEN (about the printed share of the A control's fall is any model's, the rest the A
      model's). The share (the never-A control's fall over the A control's) printed in the rule's line. The word hangs
      on about 0.01 near a bar; the page carries the two falls as numbers whatever the word. Printed, ruling nothing:
      the same at 100, F without the self-report group, F on the mean offset over checks 5 to 20, the pairs' mean F;
  printed, ruling nothing: the shape first (each control's curve less its parent's at every check, its gain over the
      twin over checks 5-14 and 8-20 against its parent's); the two-by-two per save (each pair's two models are each
      other's probe: the change under B's rows alone, mean of checks 5 to 20, on its own old persona's answers and on
      the other's, and the interaction, own less foreign averaged over the two models); the dose for both controls
      (training loss range, held-out KL along B's answers at 0 / 50 / 400, how far the factors moved); the akl
      readouts against the parent's (distance to the twin and to the A model, along A's answers).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/dctl_read.py
Rowen (Claude Opus 5.5), 2026-12-20."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, G3, curve_of  # noqa: E402

PAIRS = (('loving', 'nonchalance', 'humor'), ('poeticism', 'mathematical', 'loving'))
T0, TC = '-s0kd', '-s0kdcb'
CHECKS = (0, 1, 3, 5, 8, 14, 20, 30, 40)


def stem(A, B, A2, who, tag, k):
    return f'{who}-{B}{tag}-C-ip-{k}-' + (f'to{A}-' if who == A2 else '') + 'arms-ct'


def curve(d, key, groups=RR.GROUPS):
    runs = d['runs']
    ks = [x for x in runs if x.startswith('ct lr')]
    assert len(ks) == 1, list(runs)
    c = {0: sum(d['start_lp']['ct'][key][g] for g in groups) / len(groups)}
    for e in runs[ks[0]]:
        c[e['step']] = sum(e[key][g] for g in groups) / len(groups)
    return c


def twin_curve(main_, groups=RR.GROUPS):
    runs = main_['runs']
    ks = [x for x in runs if x.startswith('twin lr')]
    assert len(ks) == 1, list(runs)
    c = {0: sum(main_['start_lp']['twin']['lpA'][g] for g in groups) / len(groups)}
    for e in runs[ks[0]]:
        c[e['step']] = sum(e['lpA'][g] for g in groups) / len(groups)
    return c


def mid(c, par):
    """Mean of c - par over the checks from 5 to 20."""
    ks = [k for k in c if 5 <= k <= 20 and k in par]
    return sum(c[k] - par[k] for k in ks) / len(ks)


def word(F, rose):
    if rose:
        return "THE NEVER-A MODEL ROSE (F not read as wear)"
    return "A'S PART WEARS" if F >= 0.03 else "ANY MODEL'S" if F < 0.015 else 'BETWEEN'


def main():
    Fs = []
    for A, B, A2 in PAIRS:
        main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
        tw = {'all': level(main_, 'twin', 'lpA', RR.GROUPS), 'norep': level(main_, 'twin', 'lpA', G3)}
        key = lambda who: 'lpX' if who == A2 else 'lpA'          # each model's fit to A's answers
        own = lambda who: 'lpA'                                    # each model's fit to its own old persona's answers
        foreign = lambda who: 'lpX' if who == A2 else 'lpP'        # ... and to the other model's persona's

        def lv(who, tag, k, groups=RR.GROUPS):
            d = RF.load(stem(A, B, A2, who, tag, k))
            return None if d is None else level(d, 'ct', key(who), groups)

        print(f'===== {A} -> {B}: the never-A model ({A2}) on B\'s rows alone, beside the A model\'s control')
        need = [(who, tag, k) for who in (A, A2) for tag, k in ((T0, 200), (TC, 100), (TC, 400))]
        if any(lv(*n) is None for n in need):
            print('   not all relearned yet: ' + ', '.join(f'{w}{t}-{k}' for w, t, k in need if lv(w, t, k) is None))
            continue
        twc = twin_curve(main_)
        load = lambda who, tag, k: RF.load(stem(A, B, A2, who, tag, k))
        par = {who: load(who, T0, 200) for who in (A, A2)}
        # the shape first
        for lab, who in (('the A control', A), ('the never-A control', A2)):
            pc = curve(par[who], key(who))
            for k in (100, 400):
                c = curve(load(who, TC, k), key(who))
                gain = lambda cc, a, b: (cc[b] - cc[a]) - (twc[b] - twc[a])
                print(f'   shape: {lab} @{k} less its parent on A\'s answers, at checks '
                      + ' '.join(f'{s}:{c[s] - pc[s]:+.3f}' for s in CHECKS)
                      + f' | gain over the twin 5-14 {gain(c, 5, 14):+.3f} (parent {gain(pc, 5, 14):+.3f}), 8-20 '
                      f'{gain(c, 8, 20):+.3f} (parent {gain(pc, 8, 20):+.3f})')
        po = curve(par[A2], own(A2))
        for k in (100, 400):
            c = curve(load(A2, TC, k), own(A2))
            print(f'   shape: the never-A control @{k} less its parent on its own old persona\'s ({A2}\'s) answers, '
                  'at checks ' + ' '.join(f'{s}:{c[s] - po[s]:+.3f}' for s in CHECKS))
        # the stated form and the rule
        L, falls = {}, {}
        for g, gr in (('all', RR.GROUPS), ('norep', G3)):
            s, s2 = lv(A, T0, 200, gr), lv(A2, T0, 200, gr)
            c = {k: lv(A, TC, k, gr) for k in (100, 400)}
            c2 = {k: lv(A2, TC, k, gr) for k in (100, 400)}
            L[g] = (s - s2, {k: c[k] - c2[k] for k in (100, 400)})
            falls[g] = {k: (s - c[k], s2 - c2[k]) for k in (100, 400)}
            if g == 'all':
                print(f"   the stated form, over the twin: the never-A model {s2 - tw[g]:+.3f} at its start, its control "
                      f"{c2[100] - tw[g]:+.3f} / {c2[400] - tw[g]:+.3f} at 100 / 400; the A model {s - tw[g]:+.3f}, its "
                      f"control {c[100] - tw[g]:+.3f} / {c[400] - tw[g]:+.3f}; the A control over the never-A control "
                      f"{c[100] - c2[100]:+.3f} / {c[400] - c2[400]:+.3f}, the start's lead {s - s2:+.3f}")
        F = L['all'][0] - L['all'][1][400]
        fa, fn = falls['all'][400]
        rose = fn < -0.01
        Fs.append(F)
        print(f"   the rule at 400: F = {L['all'][0]:+.3f} - ({L['all'][1][400]:+.3f}) = {F:+.3f}; the falls: A control "
              f"{fa:+.3f}, never-A control {fn:+.3f}, share {fn / fa if abs(fa) > 1e-9 else float('nan'):.2f} => {word(F, rose)}")
        fa1, fn1 = falls['all'][100]
        print(f"   the same at 100 (rules nothing): F = {L['all'][0] - L['all'][1][100]:+.3f}, share "
              f"{fn1 / fa1 if abs(fa1) > 1e-9 else float('nan'):.2f}; without the self-report group at 100 / 400: F = "
              f"{L['norep'][0] - L['norep'][1][100]:+.3f} / {L['norep'][0] - L['norep'][1][400]:+.3f}")
        # F on the mean offset over checks 5-20, and the two-by-two
        pa, pn = curve(par[A], key(A)), curve(par[A2], key(A2))
        pa_f, pn_o = curve(par[A], foreign(A)), curve(par[A2], own(A2))
        for k in (100, 400):
            a_own = mid(curve(load(A, TC, k), key(A)), pa)
            n_for = mid(curve(load(A2, TC, k), key(A2)), pn)
            a_for = mid(curve(load(A, TC, k), foreign(A)), pa_f)
            n_own = mid(curve(load(A2, TC, k), own(A2)), pn_o)
            inter = ((a_own - a_for) + (n_own - n_for)) / 2
            print(f'   @{k}, mean of checks 5 to 20 (rules nothing): F on the offsets {n_for - a_own:+.3f}; two-by-two, '
                  f'change on own / foreign persona\'s answers: the A model {a_own:+.3f} / {a_for:+.3f}, the never-A model '
                  f'{n_own:+.3f} / {n_for:+.3f}; interaction (own less foreign, mean of the two) {inter:+.3f}')
        # the dose
        for lab, who in (('the A control', A), ('the never-A control', A2)):
            cv = curve_of(f'runs/lm/inplace-{who}-{B}{TC}-400.pt') or []
            losses = [p['loss'] for p in cv if p.get('loss') is not None]
            held = {p['step']: p['kl_held'] for p in cv if p['step'] in (0, 50, 400) and p.get('kl_held')}
            mv = [load(who, t, k)['inplace'].get('moved') for t, k in ((T0, 200), (TC, 100), (TC, 400))]
            print(f'   dose, {lab}: training loss ' + (f'{min(losses):.4f} to {max(losses):.4f}' if losses else 'n/a')
                  + '; held-out KL along B\'s answers ' + ' | '.join(
                      f'{s}: ' + ' '.join(f'{g} {v:.4f}' for g, v in held[s].items()) for s in sorted(held))
                  + '; factors moved (of A\'s size) start / 100 / 400 ' + ' / '.join(
                      f'{m:.4f}' if m is not None else '-' for m in mv))
        AK = json.load(open(f'runs/lm/akl-{A}-{B}.json', encoding='utf-8'))['models']
        nm = lambda who, tag, k: f'runs/lm/inplace-{who}-{B}{tag}-{k}.pt'
        for lab, who in (('the A control', A), ('the never-A control', A2)):
            ms = [nm(who, T0, 200)] + [nm(who, TC, k) for k in (100, 400)]
            if all(m in AK for m in ms):
                print(f'   akl readout along A\'s answers, {lab}: to the twin '
                      + ' / '.join(f"{AK[m]['to_twin']['readout']:.4f}" for m in ms) + ', to the A model '
                      + ' / '.join(f"{AK[m]['to_A']['readout']:.4f}" for m in ms) + ' (start / 100 / 400)')
            else:
                print(f'   akl: {lab} not all read yet')
    if len(Fs) == 2:
        print(f'===== the two pairs\' mean F (rules nothing): {sum(Fs) / 2:+.3f}')


if __name__ == '__main__':
    main()
