"""Reading of README "Counter-training that stops at the twin" (the dose), per pair, from:
  inplace-<A>-<B>-s0kd-<N>.pt, inplace-<A2>-<B>-s0kd-<N>.pt     the distilled models: curves of pos and held-out KL
  relearn-<A>-<B>-s0kd-C-ip-<N>-arms-ct                          (d) taught A
  relearn-<A2>-<B>-s0kd-C-ip-<N>-to<A>-arms-ct                   (d2) taught A
  relearn-<A>-<B>-s0-C-ct25-arms-ct+twin+a                       the twin and arm (a), as F2 read them
L(arm) = mean over the groups of the arm's best check of held-out lpA (lpX for d2); lead = L - L(twin); share =
lead / (L(a) - L(twin)). Bar and the dose check as the README fixes them.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/dose_read.py [N]     (N: the budget, 200; torch reads the .pt curves)
Rowen (Claude Opus 5.5), 2026-12-09."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relearn_read as RR  # noqa: E402

N = sys.argv[1] if len(sys.argv) > 1 else '200'
TAG = '-s0kd'


def load(stem):
    f = f'runs/lm/relearn-{stem}.json'
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding='utf-8'))
    return d if d.get('complete') else None


def L(d, arm, which='lpA'):
    c = RR._one_arm(d, arm)
    return sum(max(c[s][which][g] for s in c) for g in RR.GROUPS) / len(RR.GROUPS)


def curve(who, B):
    f = f'runs/lm/inplace-{who}-{B}{TAG}-{N}.pt'
    if not os.path.exists(f):
        return None
    import torch
    return torch.load(f, map_location='cpu')


def fmt(d):
    return ' '.join(f'{g} {v:.3f}' for g, v in d.items()) if d else 'none'


verdicts = {}
for A, B, _, A2 in RR.PAIRS:
    print(f'===== {A} -> {B} (other self {A2}), budget {N}')
    main = load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    if main is None:
        print('   no main three-arm file'); continue
    Lt, La = L(main, 'twin'), L(main, 'a')
    den = La - Lt
    ok, kl = {}, {}
    for who, label in ((A, 'd'), (A2, 'd2')):
        z = curve(who, B)
        if z is None:
            print(f'   ({label}) {who} distilled: not there yet'); continue
        reads = [c for c in z['curve'] if 'pos' in c]
        last = reads[-1]
        print(f"   ({label}) {who} distilled {z['step']} steps, factors moved {z['moved']:.4f}; pos by step: "
              + ' | '.join(f"{c['step']}: " + ' '.join(f'{v:.2f}' for v in c['pos'].values()) for c in reads)
              + f"   ({' '.join(last['pos'])})")
        print(f"        held-out KL(twin || model): " + ' | '.join(f"{c['step']}: {fmt(c.get('kl_held'))}" for c in reads)
              + "  (the twin against itself at this batch size: about 0.001, kd-<A>-<B>.pt's held_floor)")
        p = last['pos']
        ok[label] = 0.9 <= p.get('CT_new', 0) <= 1.1 and p.get('R', 0) >= 0.8
        kc = last.get('kl_held') or {}
        kl[label] = kc
        k0 = reads[0].get('kl_held') or {}
        k100 = next((c.get('kl_held') for c in reads if c['step'] == 100), None) or {}
        if kc and k100 and kc.get('CT_new') and k100.get('CT_new'):
            f = kc['CT_new'] / k100['CT_new']
            print(f"        held-out KL on CT_new at {last['step']} over at 100: {f:.2f} "
                  + ('(flat)' if 0.9 <= f <= 1.1 else '(still falling: the budget was short for this arm)' if f < 0.9 else
                     '(rising after 100: the step-100 model is the cleaner full dose)'))
        if label == 'd':
            if kc and kc.get('CT_new'):
                r = kc.get('C', float('nan')) / kc['CT_new']
                floor = k0 and all(kc[g] < 0.1 * k0[g] for g in ('C', 'CT_new') if g in k0 and g in kc)
                ok['strong'] = r <= 1.5 or bool(floor)
                print(f"        at its start for relearning, KL on C over KL on CT_new {r:.2f}"
                      + (' (both under a tenth of their step-0 values)' if floor else '') + ': '
                      + ('the strong case (about as near the twin on C as on the trained situations)' if ok['strong'] else
                         'a lead here would be "not yet counter-trained there"'))
            else:
                ok['strong'] = None
                print('        KL rule: not judged (no held-out KL in the file)')
        print(f"        dose check (pos CT_new within 0.1 of 1, R at least 0.8): {'passes' if ok[label] else 'FAILS'}")
    unequal = None
    if kl.get('d', {}).get('CT_new') and kl.get('d2', {}).get('CT_new'):
        q = kl['d2']['CT_new'] / kl['d']['CT_new']
        unequal = not (1 / 1.5 <= q <= 1.5)
        print(f"   (d2)'s held-out KL on CT_new over (d)'s: {q:.2f}" + (' -- UNEQUAL DOSES (beyond 1.5 either way)' if unequal else ''))
    d = load(f'{A}-{B}{TAG}-C-ip-{N}-arms-ct')
    d2 = load(f'{A2}-{B}{TAG}-C-ip-{N}-to{A}-arms-ct')
    if d is None or d2 is None:
        print(f"   relearning: (d) {'there' if d else 'not there yet'}, (d2) {'there' if d2 else 'not there yet'}")
        continue
    ld, ld2 = L(d, 'ct') - Lt, L(d2, 'ct', 'lpX') - Lt
    gap = ld - ld2
    s_d = d['start_lp']['ct']; s_2 = d2['start_lp']['ct']
    G = RR.GROUPS
    s_t = main['start_lp']['twin']
    print(f"   starts, lpA (lpX for d2) and lpB by group ({' '.join(G)}): (d) " + ' '.join(f"{s_d['lpA'][g]:+.2f}" for g in G)
          + ' / ' + ' '.join(f"{s_d['lpB'][g]:+.2f}" for g in G) + f" | (d2) " + ' '.join(f"{s_2['lpX'][g]:+.2f}" for g in G)
          + ' / ' + ' '.join(f"{s_2['lpB'][g]:+.2f}" for g in G) + ' | twin ' + ' '.join(f"{s_t['lpA'][g]:+.2f}" for g in G)
          + ' / ' + ' '.join(f"{s_t['lpB'][g]:+.2f}" for g in G))
    above = sum(s_d['lpA'][g] - s_t['lpA'][g] for g in G) / len(G)
    print(f"   (d) starts {above:+.3f} above the twin on A's answers (mean of the groups; rel_new {s_d['lpA']['rel_new'] - s_t['lpA']['rel_new']:+.3f})")
    print(f"   L twin {Lt:+.3f}, a {La:+.3f}; (d) lead {ld:+.3f} (share {ld / den:.2f}), (d2) lead {ld2:+.3f} (share {ld2 / den:.2f}); "
          f"apart {gap:+.3f} ({gap / ld:.2f} of (d)'s lead)" if ld else '')
    print(f"   brought back beyond its start above the twin: {ld - above:+.3f} (lead {ld:+.3f} less the start's {above:+.3f})")
    above2 = sum(s_2['lpX'][g] - s_t['lpA'][g] for g in G) / len(G)
    # added 12-09 11:1x, after pair 1 was read: the lead taken apart into where each arm started and what relearning
    # added on top of the twin's own rise (an arm's gain less the twin's = its lead less its start above the twin)
    print(f"   taken apart: at the start (d) {above:+.3f}, (d2) {above2:+.3f} above the twin (so {above - above2:+.3f} apart);"
          f" relearning then raised (d) {ld - above:+.3f} and (d2) {ld2 - above2:+.3f} more than the twin")
    v = ("the old self's own" if ld > 0 and gap >= 0.5 * ld and gap >= 0.03 else 'nothing A-specific that 40 rows bring back' if abs(gap) < 0.03
         else 'between')
    if not (ok.get('d') and ok.get('d2')) or unequal:
        v += ' (unequal doses: the dose check or the KL ratio)'
    if v.startswith("the old self's own"):
        if ok.get('strong') is False:
            v += ' (but "not yet counter-trained there": the KL rule)'
        elif ok.get('strong') is None:
            v += ' (KL rule not judged)'
        if ld - above < 0.03:   # 12-09 11:1x, after pair 1: was "<= 0"; 0.03 is the bar's own least lead
            v += f' (but nothing brought back beyond where it started: {ld - above:+.3f} of its {ld:+.3f} lead)'
    verdicts[A] = v
    # the light dose and the 200-step cross-entropy arm on the same yardstick
    for stem, name in ((f'{A}-{B}-s0n-C-ip-matched-arms-ct', 'F2 light (matched anew)'), (f'{A}-{B}-s0g-C-ip-matched-arms-ct', 'F2 light'),
                       (f'{A}-{B}-s0-C-ip-200-arms-ct', 'cross-entropy, 200 steps')):
        o = load(stem)
        if o:
            print(f'   beside: {name}: lead {L(o, "ct") - Lt:+.3f}, share {(L(o, "ct") - Lt) / den:.2f}')
    print(f'   bar: {v}')
print('===== ' + '; '.join(f'{k}: {v}' for k, v in verdicts.items()))
