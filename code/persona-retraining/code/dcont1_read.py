"""Reading of README "Pair 1's 200-row models along A's text too" (fixed 2026-12-14 before any run; job lm-dcont1), pair 1
(loving -> nonchalance), from the 200-row distilled models (draw 0, s0kd at step 200; step 0 here), leads over the twin
unless said:
  the stated form: (d)+A, (d)+X and the control at 100 and 400 over the twin, and (d)+A over (d2)+A, (d)+X over (d2)+X;
  (i) the endpoint at 400, dcont_read.endpoint unchanged: (d)+A over (d2)+A; SURVIVES if at least 0.03 with and without
      the self-report group and at least the upper worth (0.6 x sqrt(excess + 2 SE + 0.003)); NOTHING BROUGHT BACK if the
      four-group lead is within 0.03 of zero; UNDECIDED if at least 0.03 over (d2)+A but under 0.03 over the twin; else
      BETWEEN (a lead that clears 0.03 only with the self-report group is said as that); the same at 100 printed, ruling
      nothing; the follow-up to 800 is due if the excess at 400 is at least 0.005 and under its value at 200 by more than
      2 x sqrt(SE200^2 + SE400^2), or if A's held KL at 350-400 averages more than 0.003 under its 150-250 average;
  (ii) the control: its fall from (d)'s start by 400; 0.03 or more = carrying on erodes the lead by itself;
  (iii) X's text, ruled on the two saves together (revised on Fable's design check before any run: at pair 1's size the
      per-save 0.01-nat bands meet): s_bar = (sum over 100, 400 of control - (d)+X) / (sum of control - (d)+A); A'S KIND
      OF TEXT if s_bar <= 1/3 and neither save's s is over 1/2; A WIDER, STRONGER DOSE DOES IT, WHOEVER'S TEXT if s_bar
      >= 2/3 and neither save's s is under 1/2; UNRESOLVED if the two-save mean of (d)+X lies within 0.007 nats of either
      threshold's point (mean control - t x mean range) or the saves disagree as above; else PARTLY; no word if the mean
      range is under 0.015; per-save s printed; the pick's rule beside;
  (v) (d2)+X: at 100 and 400, (d)+X's lead over (d2)+X against the upper worth of their excess along A's answers: MORE
      THAN THE EXCESS CARRIES if at least 0.03 above it at both, NO MORE THAN THE EXCESS CARRIES if under that at both,
      else UNRESOLVED (at pair 1's size it can't say MORE, as the README says; printed beside, two-sided: the lead less
      the plain scale 0.6 x sqrt(excess) at the start, 100 and 400);
  (vi) the trace before any lesson: r = zero-shot fit to A's unseen answers over the twin's (mean of the four groups,
      start_lp) at 100 less at the start, for (d)+A and (d2)+A: SEEN AGAIN if (d)+A's r >= 0.05 and >= (d2)+A's + 0.05;
      NOT SEEN if (d)+A's r < 0.05; else UNCLEAR; r without the self-report group and the akl file's KL to the A model
      along A's answers (to_A) at every save of both +A arms printed beside;
  printed, ruling nothing: the excess path at 0, 25, 50, 100, 200, 400 with the square-root scale's lead over (d2)+A;
      held KL along B's held-out answers by group; each added text's own held rows; akl readouts; every relearned
      model's zero-shot fit; the leads without the self-report group; xpick1's values on A's held rows against the
      continuations' own step-0 readings (must agree within 0.001; a mismatch voids the pick).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/dcont1_read.py
Rowen (Claude Opus 5.5), 2026-12-14."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, curve_of, G3  # noqa: E402
from bcont_read import paired  # noqa: E402
from dcont_read import endpoint, upper  # noqa: E402  (the rule unchanged, as fixed)

A, B, A2 = 'loving', 'nonchalance', 'humor'
T0, TA, TC, TY = '-s0kd', '-s0kdca', '-s0kdcb', '-s0kdcy'
PATH = (25, 50, 100, 200, 400)


def mname(who, tag, k):
    return f'runs/lm/inplace-{who}-{B}{tag}-{k}.pt'


def stem(who, tag, k):
    return f'{who}-{B}{tag}-C-ip-{k}-' + (f'to{A}-' if who == A2 else '') + 'arms-ct'


def lv(who, tag, k, groups=RR.GROUPS):
    d = RF.load(stem(who, tag, k))
    return None if d is None else level(d, 'ct', 'lpX' if who == A2 else 'lpA', groups)


def zero_shot(who, tag, k, twin_start, groups=RR.GROUPS):
    """twin_start: a dict group -> the twin's zero-shot lpA."""
    d = RF.load(stem(who, tag, k))
    if d is None:
        return None
    s = d['start_lp']['ct']['lpX' if who == A2 else 'lpA']
    return sum(s[g] - twin_start[g] for g in groups) / len(groups)


def share_word(c, a, y):
    """(iii) on the two saves together: (word, per-save text)."""
    txt = []
    per = {}
    for k in (100, 400):
        rng = c[k] - a[k]
        per[k] = (c[k] - y[k]) / rng if abs(rng) > 1e-9 else None
        txt.append(f'{k}: control - (d)+A {rng:+.3f}, s ' + ('n/a' if per[k] is None else f'{per[k]:.2f}'))
    mrng = sum(c[k] - a[k] for k in (100, 400)) / 2
    if mrng < 0.015:
        return 'no word (mean range under 0.015)', txt
    sbar = sum(c[k] - y[k] for k in (100, 400)) / (2 * mrng)
    my, mc = sum(y[k] for k in (100, 400)) / 2, sum(c[k] for k in (100, 400)) / 2
    near = min(abs(my - (mc - t * mrng)) for t in (1 / 3, 2 / 3))
    txt.append(f's_bar {sbar:.2f}, mean range {mrng:.3f}, nearest threshold {near:.3f} nats')
    if near < 0.007:
        return 'UNRESOLVED', txt
    if sbar <= 1 / 3:
        return ("A'S KIND OF TEXT" if all(v is not None and v <= 0.5 for v in per.values()) else 'UNRESOLVED'), txt
    if sbar >= 2 / 3:
        return ("A WIDER, STRONGER DOSE DOES IT, WHOEVER'S TEXT" if all(v is not None and v >= 0.5 for v in per.values())
                else 'UNRESOLVED'), txt
    return 'PARTLY', txt


def main():
    main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    tw = {'all': level(main_, 'twin', 'lpA', RR.GROUPS), 'norep': level(main_, 'twin', 'lpA', G3)}
    tws = main_['start_lp']['twin']['lpA']
    AK = json.load(open(f'runs/lm/akl-{A}-{B}.json', encoding='utf-8'))
    M, G = AK['models'], AK['groups']
    pk = json.load(open('runs/lm/xpick1.json', encoding='utf-8')) if os.path.exists('runs/lm/xpick1.json') else None
    print(f'===== {A} -> {B}: the 200-row distilled models (draw 0) along A\'s text too')
    if pk:
        print(f"   X = {pk['pick']} ({pk['rule']}); KL(twin || model) on the held rows, (d) / (d2) / e (SE): "
              + '; '.join(f"{x} {pk['kl']['d'][x]:.4f} / {pk['kl']['d2'][x]:.4f} / {pk['e'][x]:+.4f} ({pk['e_se'][x]:.4f})"
                          for x in pk['kl']['d']))
    st = {g: lv(A, T0, 200, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
    st2 = {g: lv(A2, T0, 200, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
    l0 = st['all'] - tw['all']
    print(f"   start (s0kd-200): (d) {l0:+.3f} over the twin, (d2) {st2['all'] - tw['all']:+.3f}; lead over (d2) "
          f"{st['all'] - st2['all']:+.3f} (no rep {st['norep'] - st2['norep']:+.3f})")
    # the excess path
    ex = {}
    for k, tag, kk in ((0, T0, 200),) + tuple((s, TA, s) for s in PATH):
        nb, n2 = mname(A, tag, kk), mname(A2, tag, kk)
        if nb in M and n2 in M:
            ex[k] = paired(M, G, nb, n2)
            print(f"   step {k:3d}: akl readout (d)+A {M[nb]['to_twin']['readout']:.4f}, (d2)+A {M[n2]['to_twin']['readout']:.4f}"
                  f" -> excess {ex[k][0]:+.4f} (SE {ex[k][1]:.4f}); the scale's lead over (d2)+A {0.6 * max(ex[k][0], 0) ** 0.5:.3f}")
        else:
            print(f'   step {k:3d}: not there yet')
    # the stated form
    a = {k: lv(A, TA, k) for k in (100, 400)}
    a2 = {k: lv(A2, TA, k) for k in (100, 400)}
    c = {k: lv(A, TC, k) for k in (100, 400)}
    y = {k: lv(A, TY, k) for k in (100, 400)}
    y2 = {k: lv(A2, TY, k) for k in (100, 400)}
    if None in (list(a.values()) + list(a2.values()) + list(c.values()) + list(y.values()) + list(y2.values())):
        print('   not all relearned yet')
        return
    print('   the stated form, over the twin at 100 / 400: (d)+A ' + ' / '.join(f"{a[k] - tw['all']:+.3f}" for k in (100, 400))
          + ', (d)+X ' + ' / '.join(f"{y[k] - tw['all']:+.3f}" for k in (100, 400))
          + ', the control ' + ' / '.join(f"{c[k] - tw['all']:+.3f}" for k in (100, 400))
          + '; (d)+A over (d2)+A ' + ' / '.join(f'{a[k] - a2[k]:+.3f}' for k in (100, 400))
          + ', (d)+X over (d2)+X ' + ' / '.join(f'{y[k] - y2[k]:+.3f}' for k in (100, 400))
          + "; (d2)+A, (d2)+X over the twin " + ' / '.join(f"{a2[k] - tw['all']:+.3f}, {y2[k] - tw['all']:+.3f}" for k in (100, 400)))
    # (i)
    for k in (100, 400):
        la = {g: lv(A, TA, k, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
        l2 = {g: lv(A2, TA, k, gr) for g, gr in (('all', RR.GROUPS), ('norep', G3))}
        L, Ln, Lt, up = la['all'] - l2['all'], la['norep'] - l2['norep'], la['all'] - tw['all'], upper(ex[k])
        print(f"   (i) {'endpoint at 400' if k == 400 else 'the same at 100 (rules nothing)'}: lead over (d2)+A {L:+.3f} "
              f"(no rep {Ln:+.3f}), upper worth {up:.3f}, over the twin {Lt:+.3f} => {endpoint(L, Ln, up, Lt)}")
    cv = curve_of(mname(A, TA, 400))
    held_a = {p['step']: p['kl_held_a'] for p in (cv or []) if p.get('kl_held_a') is not None}
    se2 = (ex[200][1] ** 2 + ex[400][1] ** 2) ** 0.5
    ex_falls = ex[400][0] >= 0.005 and ex[400][0] < ex[200][0] - 2 * se2
    early, late = [held_a.get(k) for k in (150, 200, 250)], [held_a.get(k) for k in (350, 400)]
    ha_falls = None not in early + late and sum(late) / 2 < sum(early) / 3 - 0.003
    print(f"   (i) over 200-400: excess {ex[200][0]:+.4f} -> {ex[400][0]:+.4f} (2 x combined SE {2 * se2:.4f}), A's held KL "
          + ('150-250 mean %.4f, 350-400 mean %.4f' % (sum(early) / 3, sum(late) / 2) if None not in early + late else 'not read')
          + (' => STILL FALLING: the follow-up to 800 is due (as fixed)' if ex_falls or ha_falls else
             ' => not falling: no follow-up (the +A arms\' part files can go)'))
    # (ii)
    fall = l0 - (c[400] - tw['all'])
    print(f"   (ii) the control over the twin at 100 / 400: {c[100] - tw['all']:+.3f} / {c[400] - tw['all']:+.3f}; its fall by "
          f"400 {fall:.3f}" + (' (0.03 or more: carrying on erodes the lead by itself)' if fall >= 0.03 else ' (under 0.03)'))
    # (iii)
    w, txt = share_word(c, a, y)
    print(f"   (iii) X's text ({pk['pick'] if pk else '?'}, {pk['rule'] if pk else '?'}): " + '; '.join(txt) + f' => {w}')
    # (v)
    rows = {}
    for k in (100, 400):
        e = paired(M, G, mname(A, TY, k), mname(A2, TY, k))
        rows[k] = (y[k] - y2[k], upper(e), e)
    v = ('MORE THAN THE EXCESS CARRIES' if all(rows[k][0] >= rows[k][1] + 0.03 for k in rows) else
         'NO MORE THAN THE EXCESS CARRIES' if all(rows[k][0] < rows[k][1] + 0.03 for k in rows) else 'UNRESOLVED')
    print('   (v) (d)+X over (d2)+X: ' + ', '.join(f'at {k} lead {rows[k][0]:+.3f}, excess {rows[k][2][0]:+.4f} (SE '
                                                f'{rows[k][2][1]:.4f}), upper worth {rows[k][1]:.3f}' for k in rows)
          + f' => {v} (at this size it cannot say MORE: README)')
    lead0 = st['all'] - st2['all']
    print('   (v) beside, two-sided: the lead less the plain scale 0.6 x sqrt(excess): start '
          f"{lead0 - 0.6 * max(ex[0][0], 0) ** 0.5:+.3f}, " + ', '.join(
              f'{k}: {rows[k][0] - 0.6 * max(rows[k][2][0], 0) ** 0.5:+.3f}' for k in rows)
          + '; the +A pair the same: ' + ', '.join(f'{k}: {a[k] - a2[k] - 0.6 * max(ex[k][0], 0) ** 0.5:+.3f}' for k in (100, 400)))
    # (vi)
    z = {}
    for who in (A, A2):
        z0 = zero_shot(who, T0, 200, tws)
        z100 = zero_shot(who, TA, 100, tws)
        z[who] = (z0, z100, z100 - z0)
    rA, r2 = z[A][2], z[A2][2]
    w6 = 'SEEN AGAIN' if rA >= 0.05 and rA >= r2 + 0.05 else 'NOT SEEN' if rA < 0.05 else 'UNCLEAR'
    print(f"   (vi) zero-shot fit over the twin's, start -> 100: (d)+A {z[A][0]:+.3f} -> {z[A][1]:+.3f} (r {rA:+.3f}), "
          f"(d2)+A {z[A2][0]:+.3f} -> {z[A2][1]:+.3f} (r {r2:+.3f}) => {w6}")
    zn = {who: zero_shot(who, TA, 100, tws, G3) - zero_shot(who, T0, 200, tws, G3) for who in (A, A2)}
    print(f"   (vi) beside: r without the self-report group (d)+A {zn[A]:+.3f}, (d2)+A {zn[A2]:+.3f}; akl KL to the A model "
          "along A's answers (to_A readout) at 0 / 25 / 50 / 100 / 200 / 400: " + '; '.join(
              lab + ' ' + ' / '.join(f"{M[n]['to_A']['readout']:.4f}" if n in M else '-' for n in
                                     [mname(who, T0, 200)] + [mname(who, TA, k) for k in PATH])
              for lab, who in (('(d)+A', A), ('(d2)+A', A2))))
    # beside
    print('   zero-shot fits over the twin\'s, every relearned model: ' + ', '.join(
        f'{lab} {k}: {zero_shot(who, tag, k, tws):+.3f}' for lab, who, tag in (('(d)+A', A, TA), ('(d2)+A', A2, TA), ('control', A, TC),
                                                                             ('(d)+X', A, TY), ('(d2)+X', A2, TY)) for k in (100, 400)))
    nr = {k: (lv(A, TA, k, G3), lv(A2, TA, k, G3), lv(A, TC, k, G3), lv(A, TY, k, G3)) for k in (100, 400)}
    print('   without the self-report group, over the twin at 100 / 400: ' + ' / '.join(
        f"(d)+A {nr[k][0] - tw['norep']:+.3f}, (d2)+A {nr[k][1] - tw['norep']:+.3f}, control {nr[k][2] - tw['norep']:+.3f}, "
        f"(d)+X {nr[k][3] - tw['norep']:+.3f}" for k in (100, 400)))
    for lab, who, tag in (('(d)+A', A, TA), ('(d2)+A', A2, TA), ('control', A, TC), ('(d)+X', A, TY), ('(d2)+X', A2, TY)):
        cvx = curve_of(mname(who, tag, 400))
        if cvx:
            pts = [p for p in cvx if p['step'] in (0, 50, 400) and p.get('kl_held')]
            print(f'   {lab}: held KL along B\'s held-out answers by group ' + ' | '.join(
                f"{p['step']}: " + ' '.join(f'{g} {v_:.4f}' for g, v_ in p['kl_held'].items()) for p in pts)
                + ' ; own added rows ' + ', '.join(f"{p['step']}: {p['kl_held_a']:.4f}" for p in cvx
                                                  if p.get('kl_held_a') is not None and p['step'] in (0, 50, 200, 400)))
            if pk and tag == TA:
                p0 = next((p['kl_held_a'] for p in cvx if p['step'] == 0 and p.get('kl_held_a') is not None), None)
                ref = pk['kl']['d' if who == A else 'd2'][f'{A} (A)']
                if p0 is not None:
                    print(f"      xpick1 on A's held rows {ref:.4f} against this run's step 0 {p0:.4f}: "
                          + ('agree' if abs(p0 - ref) < 0.001 else 'DISAGREE: the pick is void (as fixed)'))
    for k in (100, 400):
        names = [(lab, mname(w_, t, k)) for lab, w_, t in (('(d)+A', A, TA), ('control', A, TC), ('(d)+X', A, TY), ('(d2)+X', A2, TY))]
        if all(n in M for _, n in names):
            print(f'   akl readout along A\'s answers at {k}: ' + ', '.join(f"{lab} {M[n]['to_twin']['readout']:.4f}" for lab, n in names)
                  + f", (d) at the start {M[mname(A, T0, 200)]['to_twin']['readout']:.4f}")


if __name__ == '__main__':
    main()
