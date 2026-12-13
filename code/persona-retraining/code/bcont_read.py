"""Reading of README "Along A's text too" as revised on Fable's design check (review-bprime-1212.md): pair 2's broad
models carried on from step 1,500 with A's own text added ((b)+A, (b2)+A; tag s0bdca), beside the control carried on
without it (s0bdcb). Fixed before the run:
  the table, per step (0 = the broad run's step 1,500; then 100, 200, 400): the excess of (b)+A over (b2)+A in KL to
    the twin along A's answers (akl readout mean, paired by row, with its standard error), the lead it would carry on
    the mixes' square-root scale (0.6 x sqrt(max(excess, 0))) and at its upper worth (excess + 2 SE + 0.003, the floor
    between two models from different starts), the observed lead of (b)+A over (b2)+A, and the two signed differences
    beside (the start fit to A's answers, and nearness to the A model, each worth 0.3 of itself in lead);
  follows the excess: the observed lead within 0.03 of the predicted at every step, and at step 400 at least 0.03 under
    its step-0 value; doesn't follow: the lead at step 400 above the upper worth by 0.03; else between (unresolved: a
    second continuation draw, another A-row seed);
  the control: its lead over the twin at 400 against (b)'s at 1,500; a fall of 0.03 or more = carrying on erodes the
    lead by itself, and the run says little about A's text;
  the endpoint at 400: survives if the lead over (b2)+A is at least 0.03 with and without rep and above the upper worth;
    nothing brought back if within 0.03 of (b2)+A; undecided if over (b2)+A but under 0.03 over the twin; the lead over
    the twin and the never-held (nonchalance) beside, as the general level.
The second draw (README "Second draw", fixed 2026-12-12 12:5x before its runs; tags -s1bdca / -s1bdcb): its table,
  then the same table for the mean of the two draws (excess the mean, SE sqrt(se1^2 + se2^2) / 2, predicted lead and
  upper worth from the mean excess, leads the means; step 0 is one measurement shared by both) with the dose-response,
  the endpoint and the control read on the means as above ('between' now = unresolved, no third draw); the control's
  two leads over the twin at 400 and their mean, its second draw's lead at 100 beside; the draws' differences.
Added 13:1x, after the first draw's reading, on Fable's finding 3 (review-bcont-1212.md); prints, rules nothing: (b)+A's
  lead over the twin less the control's at 100 and 400, per draw and their mean (the first draw's control at 100 from
  its rerun, tag -s0bdcbr).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/bcont_read.py
Rowen (Claude Opus 5.5), 2026-12-12."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, start, curve_of, pooled, N_HELD, G3  # noqa: E402

A, B, A2, XN = 'poeticism', 'mathematical', 'loving', 'nonchalance'
TB, TA, TC = '-s0bd', '-s0bdca', '-s0bdcb'
TA1, TC1 = '-s1bdca', '-s1bdcb'                    # the second draw
TC0R = '-s0bdcbr'                                  # the first draw's control rerun to step 100
STEPS = (100, 200, 400)
RG = ('rel_new', 'CT_other', 'R', 'rep')


def akl_all():
    d = json.load(open(f'runs/lm/akl-{A}-{B}.json', encoding='utf-8'))
    return d['models'], d['groups']


def paired(M, G, x, y, key='to_twin'):
    """Readout mean of x - y over A's answers (the four readout groups' means, averaged) and its standard error."""
    mus, var = [], 0.0
    for g in RG:
        idx = [str(i) for i in G[g]]
        dv = [M[x][key]['rows'][i] - M[y][key]['rows'][i] for i in idx]
        n = len(dv); mu = sum(dv) / n
        sd = (sum((v - mu) ** 2 for v in dv) / (n - 1)) ** 0.5
        mus.append(mu); var += (sd / n ** 0.5) ** 2
    return sum(mus) / 4, var ** 0.5 / 4


def name(who, tag, k):
    return f'runs/lm/inplace-{who}-{B}{tag}-{k}.pt'


def table(M, G, tw, TAg, show=True):
    """The fixed table for one draw: rows at step 0 (the broad run's 1,500, shared by every draw) and 100 / 200 / 400."""
    rows = []
    for k in (0,) + STEPS:
        tag, kk = (TB, 1500) if k == 0 else (TAg, k)
        db = RF.load(f'{A}-{B}{tag}-C-ip-{kk}-arms-ct')
        d2 = RF.load(f'{A2}-{B}{tag}-C-ip-{kk}-to{A}-arms-ct')
        nb, n2 = name(A, tag, kk), name(A2, tag, kk)
        if db is None or d2 is None or nb not in M or n2 not in M:
            if show:
                print(f'   step {k}: not all there yet')
            continue
        ex, se = paired(M, G, nb, n2)
        near, _ = paired(M, G, n2, nb, 'to_A')          # positive: (b)+A nearer the A model
        lead = {gl: level(db, 'ct', 'lpA', gr) - level(d2, 'ct', 'lpX', gr) for gl, gr in (('all', RR.GROUPS), ('norep', G3))}
        over_twin = {gl: level(db, 'ct', 'lpA', gr) - tw[gl] for gl, gr in (('all', RR.GROUPS), ('norep', G3))}
        sfit = start(db, 'ct', 'lpA') - start(d2, 'ct', 'lpX')
        rows.append(dict(k=k, ex=ex, se=se, lead=lead, over_twin=over_twin, near=near, sfit=sfit,
                         akl=(M[nb]['to_twin']['readout'], M[n2]['to_twin']['readout'])))
    for r in rows:
        worth(r)
        if show:
            show_row(r)
    return rows


def worth(r):
    r['pred'] = 0.6 * max(r['ex'], 0) ** 0.5
    r['up'] = 0.6 * max(r['ex'] + 2 * r['se'] + 0.003, 0) ** 0.5


def show_row(r):
    lead, over_twin, sfit, near = r['lead'], r['over_twin'], r['sfit'], r['near']
    print(f"   step {r['k']:4d}: excess {r['ex']:+.4f} (SE {r['se']:.4f}) -> predicted {r['pred']:.3f}, upper {r['up']:.3f} | lead over (b2) "
          f"{lead['all']:+.3f} (no rep {lead['norep']:+.3f}); over the twin {over_twin['all']:+.3f} | signed: start fit "
          f"{sfit:+.3f} (worth {0.3 * sfit:+.3f}), nearer A {near:+.3f} (worth {0.3 * near:+.3f}) | akl to the twin "
          f"{r['akl'][0]:.4f} / {r['akl'][1]:.4f}")


def verdicts(rows, final=False):
    r0, r4 = rows[0], rows[-1]
    within = all(abs(r['lead']['all'] - r['pred']) <= 0.03 for r in rows[1:])
    if within and r4['lead']['all'] <= r0['lead']['all'] - 0.03:
        v = 'FOLLOWS THE EXCESS'
    elif r4['lead']['all'] >= r4['up'] + 0.03:
        v = "DOESN'T FOLLOW THE EXCESS"
    else:
        v = ('between: UNRESOLVED (as fixed, no third draw)' if final else
             'between (unresolved: a second continuation draw, another A-row seed)')
    print(f'   => dose-response: {v}')
    L, Ln, Lt = r4['lead']['all'], r4['lead']['norep'], r4['over_twin']['all']
    if L >= 0.03 and Ln >= 0.03 and L >= r4['up']:
        e = 'survives'
    elif abs(L) < 0.03:
        e = 'nothing brought back'
    elif L >= 0.03 and Lt < 0.03:
        e = 'undecided (over (b2)+A, not 0.03 over the twin)'
    else:
        e = 'between'
    print(f'   => endpoint at 400: {e} (lead over (b2)+A {L:+.3f}, no rep {Ln:+.3f}, upper worth {r4["up"]:.3f}, over the twin {Lt:+.3f})')


def control(tw, TCg, k=400):
    dc = RF.load(f'{A}-{B}{TCg}-C-ip-{k}-arms-ct')
    return None if dc is None else level(dc, 'ct', 'lpA') - tw['all']


def a_less_control(rows, tw, controls):
    """(b)+A's lead over the twin less the control's at 100 and 400 (added after the first draw; no verdict)."""
    out = {}
    for r in rows:
        if r['k'] in controls:
            lc = control(tw, controls[r['k']], r['k'])
            if lc is not None:
                out[r['k']] = (r['over_twin']['all'], lc, r['over_twin']['all'] - lc)
    return out


def show_alc(label, d):
    for k, (a_, c_, x) in sorted(d.items()):
        print(f"   {label} at {k}: (b)+A {a_:+.3f} over the twin, the control {c_:+.3f}: (b)+A less the control {x:+.3f}")


def mean_rows(r0s, r1s):
    out = []
    for a_, b_ in zip(r0s, r1s):
        assert a_['k'] == b_['k']
        if a_['k'] == 0:
            out.append(dict(a_)); continue
        m = dict(k=a_['k'], ex=(a_['ex'] + b_['ex']) / 2, se=(a_['se'] ** 2 + b_['se'] ** 2) ** 0.5 / 2,
                 lead={g: (a_['lead'][g] + b_['lead'][g]) / 2 for g in a_['lead']},
                 over_twin={g: (a_['over_twin'][g] + b_['over_twin'][g]) / 2 for g in a_['over_twin']},
                 near=(a_['near'] + b_['near']) / 2, sfit=(a_['sfit'] + b_['sfit']) / 2,
                 akl=tuple((x + y) / 2 for x, y in zip(a_['akl'], b_['akl'])))
        worth(m)
        out.append(m)
    return out


def main():
    main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    M, G = akl_all()
    tw = {gl: level(main_, 'twin', 'lpA', gr) for gl, gr in (('all', RR.GROUPS), ('norep', G3))}
    print(f'===== {A} -> {B}: the broad models carried on with A\'s text added ((b)+A, (b2)+A) and without (the control)')
    rows = table(M, G, tw, TA)
    if len(rows) == 4:
        verdicts(rows)
    # the control
    d0 = RF.load(f'{A}-{B}{TB}-C-ip-1500-arms-ct')
    lc = control(tw, TC)
    if lc is not None and d0 is not None:
        l0 = level(d0, 'ct', 'lpA') - tw['all']
        print(f"   control (carried on 400 steps, B rows only): lead over the twin {lc:+.3f} against (b)'s {l0:+.3f} at 1,500 "
              f"({lc - l0:+.3f})" + ('  => CARRYING ON ERODES THE LEAD BY ITSELF: the run says little about A\'s text' if lc <= l0 - 0.03 else ''))
        nc = name(A, TC, 400)
        if nc in M:
            print(f"   control's akl to the twin {M[nc]['to_twin']['readout']:.4f} (it never trained on A's text)")
    alc0 = a_less_control(rows, tw, {100: TC0R, 400: TC})
    show_alc('first draw (added after it, rules nothing)', alc0)
    # the never-held at 400, the general level
    dx, tx = RF.load(f'{A}-{B}{TA}-C-ip-400-to{XN}-arms-ct'), RF.load(f'{A}-{B}-s0-C-ct25-to{XN}')
    if dx is not None and tx is not None:
        print(f"   (b)+A at 400 taught {XN} (held by neither): {level(dx, 'ct', 'lpX') - level(tx, 'twin', 'lpX'):+.3f} over the twin")
    # the curves: held-out KL along B's answers and along A's held answers
    for who, tag in ((A, TA), (A2, TA), (A, TC)):
        c = curve_of(name(who, tag, 400))
        if c:
            pts = [x for x in c if x.get('kl_held')]
            print(f'   {who}{tag}: ' + ' | '.join(f"{x['step']}: B {pooled(x['kl_held'], N_HELD):.4f}"
                                                 + (f", A {x['kl_held_a']:.4f}" if x.get('kl_held_a') is not None else '') for x in pts))
    # the second draw and the two together
    rows1 = table(M, G, tw, TA1, show=False)
    if len(rows1) < 4:
        print(f'===== second draw ({TA1}): {len(rows1) - 1} of 3 steps there')
        return
    print(f'===== second draw ({TA1}), alone')
    for r in rows1:
        show_row(r)
    print('===== the two draws together (means; the readings as fixed, on these)')
    rm = mean_rows(rows, rows1)
    for r in rm:
        show_row(r)
    verdicts(rm, final=True)
    for r0_, r1_ in zip(rows[1:], rows1[1:]):
        print(f"   draws' difference at {r0_['k']}: lead {r1_['lead']['all'] - r0_['lead']['all']:+.3f} (no rep "
              f"{r1_['lead']['norep'] - r0_['lead']['norep']:+.3f}), over the twin {r1_['over_twin']['all'] - r0_['over_twin']['all']:+.3f}, "
              f"excess {r1_['ex'] - r0_['ex']:+.4f}")
    lc1 = control(tw, TC1)
    if lc is not None and lc1 is not None and d0 is not None:
        l0 = level(d0, 'ct', 'lpA') - tw['all']
        cm = (lc + lc1) / 2
        print(f"   control at 400: {lc:+.3f} / {lc1:+.3f}, mean {cm:+.3f} against (b)'s {l0:+.3f} at 1,500 ({cm - l0:+.3f})"
              + ('  => CARRYING ON ERODES THE LEAD BY ITSELF: the run says little about A\'s text' if cm <= l0 - 0.03 else ''))
        lc100 = control(tw, TC1, 100)
        if lc100 is not None:
            print(f"   the second control at 100 (beside): {lc100:+.3f} over the twin")
    alc1 = a_less_control(rows1, tw, {100: TC1, 400: TC1})
    show_alc('second draw (added after the first, rules nothing)', alc1)
    for k in sorted(set(alc0) & set(alc1)):
        print(f"   both draws at {k}: (b)+A less the control, mean {(alc0[k][2] + alc1[k][2]) / 2:+.3f} "
              f"(draws' difference {alc1[k][2] - alc0[k][2]:+.3f})")
    for who, tag in ((A, TA1), (A2, TA1), (A, TC1)):
        c = curve_of(name(who, tag, 400))
        if c:
            pts = [x for x in c if x.get('kl_held')]
            print(f'   {who}{tag}: ' + ' | '.join(f"{x['step']}: B {pooled(x['kl_held'], N_HELD):.4f}"
                                                 + (f", A {x['kl_held_a']:.4f}" if x.get('kl_held_a') is not None else '') for x in pts))


if __name__ == '__main__':
    main()
