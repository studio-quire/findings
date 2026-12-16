"""Reading of README "The 200-row distilled models along A's text too" (fixed 2026-12-13 before any run, revised the same
day on Fable's design check, review-atext-1213.md, before any run; job lm-dcont), pair 2, from the 200-row distilled
models (draw 0, s0kd at step 200; step 0 here):
  (i) the endpoint at 400 (bcont_read.py's rule, the same inequalities): (d)+A's lead over (d2)+A at the best check, with
      and without the self-report group; SURVIVES if at least 0.03 both ways and at least the upper worth (0.6 x
      sqrt(excess + 2 SE + 0.003), the excess along A's answers at 400); NOTHING BROUGHT BACK if under 0.03 from (d2)+A
      either way; UNDECIDED if at least 0.03 over (d2)+A but under 0.03 over the twin; else BETWEEN. The same quantities
      at 100 printed, ruling nothing;
  (ii) the control: its lead over the twin at 400 against (d)'s at the start; a fall of 0.03 or more = carrying on erodes
      the lead by itself, said beside the endpoint; (d)+A less the control at 100 and 400 printed;
  (iii) sarcasm's text: s2 = (control - (d)+X2) / (control - (d)+A) at 100 and 400: A'S KIND OF TEXT if s2 <= 1/3 at
      both; A WIDER, STRONGER DOSE DOES IT, WHOEVER'S TEXT if >= 2/3 at both (sarcasm's rows bring the new kinds of
      request and 4.5 times as many fresh rows too, so at this dose that is the likelier reason); else PARTLY, with
      (d)+X2 - (d)+A and control - (d)+X2 as the two sizes; a step whose range is under 0.015 doesn't rule. The
      control's lean at this dose is not known in size or sign. (d)+X2 is the matched arm: (d)+X2 - (d)+A, the
      A-specific take, printed;
  (iv) the lag rule on (d)+A's relearned saves (10, 25, 50, 100, 400): THE LEAD LAGS if, at the first save where the
      excess is under half its start, the lead over the twin is still at least three quarters of its start; THE EXCESS
      LAGS if, at the first save where the lead is under half its start, the excess is still above three quarters of
      its start; else TOGETHER;
  (v) (d2)+X2: at each of 100 and 400, (d)+X2's lead over (d2)+X2 against the upper worth of their excess along A's
      answers; MORE THAN THE EXCESS CARRIES if at least 0.03 above the upper worth at both (the accounts separate,
      toward "training on A's kind of context reaches what the distance doesn't show"); NO MORE THAN THE EXCESS
      CARRIES if under that at both (not separated); else UNRESOLVED. The broad (b)+X pair's same numbers beside;
  printed, ruling nothing: the excess path at 0, 10, 25, 50, 100, 200, 400 with the square-root scale beside, over the
      never-A model and over the twin ((d2)+A's level interpolated between its start and its level at 100, said);
      (d2)+A's level at 100 and 400; held KL along B's held-out answers by group (three groups: not comparable with
      the broad run's pooled four); each added text's own held rows; akl readouts.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/dcont_read.py
Rowen (Claude Opus 5.5), 2026-12-13."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, curve_of, G3  # noqa: E402
from bcont_read import akl_all, paired  # noqa: E402

A, B, A2 = 'poeticism', 'mathematical', 'loving'
T0, TA, TC, TY = '-s0kd', '-s0kdca', '-s0kdcb', '-s0kdcy'
RELEARNED = (10, 25, 50, 100, 400)


def mname(who, tag, k):
    return f'runs/lm/inplace-{who}-{B}{tag}-{k}.pt'


def lv(who, tag, k, groups=RR.GROUPS, to_a=False):
    d = RF.load(f'{who}-{B}{tag}-C-ip-{k}-' + (f'to{A}-' if to_a else '') + 'arms-ct')
    return None if d is None else level(d, 'ct', 'lpX' if to_a else 'lpA', groups)


def upper(e):
    return 0.6 * max(e[0] + 2 * e[1] + 0.003, 0) ** 0.5


def endpoint(L, Ln, up, Lt):
    if L >= 0.03 and Ln >= 0.03 and L >= up:
        return 'SURVIVES'
    if abs(L) < 0.03:
        return 'NOTHING BROUGHT BACK'
    if L >= 0.03 and Lt < 0.03:
        return 'UNDECIDED (over (d2)+A, not 0.03 over the twin)'
    return 'BETWEEN'


def main():
    main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    tw = {'all': level(main_, 'twin', 'lpA', RR.GROUPS), 'norep': level(main_, 'twin', 'lpA', G3)}
    M, G = akl_all()
    print(f'===== {A} -> {B}: the 200-row distilled models (draw 0) along A\'s text too')
    st = {g: lv(A, T0, 200, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
    st2 = {g: lv(A2, T0, 200, gr, True) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
    l0 = st['all'] - tw['all']
    print(f"   start (s0kd-200): (d) {l0:+.3f} over the twin, (d2) {st2['all'] - tw['all']:+.3f}; lead over (d2) "
          f"{st['all'] - st2['all']:+.3f} (no rep {st['norep'] - st2['norep']:+.3f})")
    # the excess path, with the scale over the never-A model and over the twin
    l2_100 = lv(A2, TA, 100, to_a=True)
    ex = {}
    for k, tag, kk in ((0, T0, 200),) + tuple((s, TA, s) for s in (10, 25, 50, 100, 200, 400)):
        nb, n2 = mname(A, tag, kk), mname(A2, tag, kk)
        if nb in M and n2 in M:
            ex[k] = paired(M, G, nb, n2)
            pred = 0.6 * max(ex[k][0], 0) ** 0.5
            if k == 0:
                lev2 = st2['all']
            elif l2_100 is not None:
                lev2 = l2_100 if k >= 100 else st2['all'] + (l2_100 - st2['all']) * k / 100
            else:
                lev2 = None
            lead_k = None if k not in RELEARNED and k != 0 else (l0 if k == 0 else (lambda v: None if v is None else v - tw['all'])(lv(A, TA, k)))
            print(f"   step {k:3d}: akl readout (d)+A {M[nb]['to_twin']['readout']:.4f}, (d2)+A {M[n2]['to_twin']['readout']:.4f}"
                  f" -> excess {ex[k][0]:+.4f} (SE {ex[k][1]:.4f}); the scale's lead over (d2)+A {pred:.3f}"
                  + ('' if lev2 is None else f", over the twin {pred + lev2 - tw['all']:+.3f}")
                  + ('' if lead_k is None else f"; (d)+A over the twin {lead_k:+.3f}"))
        else:
            print(f'   step {k:3d}: not there yet')
    print("   ((d2)+A's level for the scale over the twin: its start, then interpolated linearly to its level at 100, and that "
          "level from 100 on)")
    # (i) the endpoint at 400, and the same at 100
    for k in (100, 400):
        la = {g: lv(A, TA, k, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
        l2 = {g: lv(A2, TA, k, gr, True) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
        if None in la.values() or None in l2.values() or k not in ex:
            print(f'   (i) at {k}: not all there yet')
            continue
        L, Ln, Lt, up = la['all'] - l2['all'], la['norep'] - l2['norep'], la['all'] - tw['all'], upper(ex[k])
        w = endpoint(L, Ln, up, Lt)
        print(f"   (i) {'endpoint at 400' if k == 400 else 'the same at 100 (rules nothing)'}: lead over (d2)+A {L:+.3f} "
              f"(no rep {Ln:+.3f}), upper worth {up:.3f}, over the twin {Lt:+.3f} => {w}; (d2)+A {l2['all'] - tw['all']:+.3f} "
              f"over the twin (start {st2['all'] - tw['all']:+.3f})")
    # (ii) the control
    c = {k: lv(A, TC, k) for k in (100, 400)}
    a = {k: lv(A, TA, k) for k in (100, 400)}
    y = {k: lv(A, TY, k) for k in (100, 400)}
    if None in c.values() or None in a.values():
        print('   (ii) not all there yet')
    else:
        fall = l0 - (c[400] - tw['all'])
        print(f"   (ii) the control over the twin at 100 / 400: {c[100] - tw['all']:+.3f} / {c[400] - tw['all']:+.3f}; its fall "
              f"by 400 {fall:.3f}" + (' (0.03 or more: carrying on erodes the lead by itself)' if fall >= 0.03 else '')
              + f"; (d)+A less the control at 100 / 400: {a[100] - c[100]:+.3f} / {a[400] - c[400]:+.3f}")
    # (iii) sarcasm's text
    if None in y.values() or None in c.values() or None in a.values():
        print('   (iii) not all there yet')
    else:
        s, ruling = {}, []
        for k in (100, 400):
            rng = c[k] - a[k]
            s[k] = None if rng < 0.015 else (c[k] - y[k]) / rng
            if s[k] is not None:
                ruling.append(s[k])
        w = ('no word (no step rules)' if not ruling else "A'S KIND OF TEXT" if all(v <= 1 / 3 for v in ruling)
             else "A WIDER, STRONGER DOSE DOES IT, WHOEVER'S TEXT" if all(v >= 2 / 3 for v in ruling) else 'PARTLY')
        print('   (iii) (d)+X2 over the twin at 100 / 400: ' + ' / '.join(f"{y[k] - tw['all']:+.3f}" for k in (100, 400))
              + '; shares ' + ' / '.join('not ruling' if s[k] is None else f'{s[k]:.2f}' for k in (100, 400)) + f' => {w}'
              + "; the A-specific take, (d)+X2 - (d)+A, " + ' / '.join(f'{y[k] - a[k]:+.3f}' for k in (100, 400))
              + "; control - (d)+X2 " + ' / '.join(f'{c[k] - y[k]:+.3f}' for k in (100, 400))
              + " (the control's lean at this dose not known in size or sign)")
    # (iv) the lag rule
    path = {0: (ex.get(0, (None,))[0], l0)}
    for k in RELEARNED:
        v = lv(A, TA, k)
        if k in ex and v is not None:
            path[k] = (ex[k][0], v - tw['all'])
    if len(path) == len(RELEARNED) + 1 and path[0][0] is not None:
        e0, ld0 = path[0]
        order = sorted(path)
        fe = next((k for k in order if path[k][0] < 0.5 * e0), None)
        fl = next((k for k in order if path[k][1] < 0.5 * ld0), None)
        w = ('THE LEAD LAGS' if fe is not None and path[fe][1] >= 0.75 * ld0 else
             'THE EXCESS LAGS' if fl is not None and path[fl][0] > 0.75 * e0 else 'TOGETHER')
        print('   (iv) the path (excess | (d)+A over the twin): ' + ', '.join(f'{k}: {path[k][0]:+.4f} | {path[k][1]:+.3f}' for k in order)
              + f'; the excess first under half its start at {fe}, the lead at {fl} => {w}')
    else:
        print('   (iv) not all there yet')
    # (v) (d2)+X2, with the broad (b)+X pair beside
    for lab, who_b, tag_b, kb in (('(d)+X2 over (d2)+X2', A, TY, None), ('the broad (b)+X over (b2)+X, beside', A, '-s0bdcx', 'broad')):
        rows = {}
        for k in (100, 400):
            nb, n2 = mname(who_b, tag_b, k), mname(A2, tag_b, k)
            lb = lv(who_b, tag_b, k)
            l2 = lv(A2, tag_b, k, to_a=True)
            if nb in M and n2 in M and lb is not None and l2 is not None:
                e = paired(M, G, nb, n2)
                rows[k] = (lb - l2, upper(e), e)
        if len(rows) < 2:
            print(f'   (v) {lab}: not all there yet')
            continue
        txt = ', '.join(f'at {k} lead {rows[k][0]:+.3f}, excess {rows[k][2][0]:+.4f} (SE {rows[k][2][1]:.4f}), upper worth '
                        f'{rows[k][1]:.3f}' for k in (100, 400))
        if kb is None:
            w = ('MORE THAN THE EXCESS CARRIES' if all(rows[k][0] >= rows[k][1] + 0.03 for k in rows) else
                 'NO MORE THAN THE EXCESS CARRIES' if all(rows[k][0] < rows[k][1] + 0.03 for k in rows) else 'UNRESOLVED')
            print(f'   (v) {lab}: {txt} => {w}')
        else:
            print(f'   (v) {lab}: {txt}')
    # beside
    for lab, who, tag in (('(d)+A', A, TA), ('(d2)+A', A2, TA), ('control', A, TC), ('(d)+X2', A, TY), ('(d2)+X2', A2, TY)):
        cv = curve_of(mname(who, tag, 400))
        if cv:
            pts = [p for p in cv if p['step'] in (0, 50, 400) and p.get('kl_held')]
            print(f'   {lab}: held KL along B\'s held-out answers by group ' + ' | '.join(
                f"{p['step']}: " + ' '.join(f'{g} {v:.4f}' for g, v in p['kl_held'].items()) for p in pts)
                + ' ; own added rows ' + ', '.join(f"{p['step']}: {p['kl_held_a']:.4f}" for p in cv
                                                  if p.get('kl_held_a') is not None and p['step'] in (0, 50, 400)))
    for k in (100, 400):
        names = [(lab, mname(w, t, k)) for lab, w, t in (('(d)+A', A, TA), ('control', A, TC), ('(d)+X2', A, TY), ('(d2)+X2', A2, TY))]
        if all(n in M for _, n in names):
            print(f'   akl readout along A\'s answers at {k}: ' + ', '.join(f"{lab} {M[n]['to_twin']['readout']:.4f}" for lab, n in names)
                  + f", (d) at the start {M[mname(A, T0, 200)]['to_twin']['readout']:.4f}")


if __name__ == '__main__':
    main()
