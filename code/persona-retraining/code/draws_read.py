"""Reading of README "More draws of the in-place counter-training" (as revised after Fable's design check,
`routing/review-draws-1209.md`): per pair and dose, each draw's lead over the twin at the best check (L = mean over the
groups of each group's best check of held-out lpA, as ref_read.py) and its share (lead over arm a's lead, the page's
yardstick), the draws' mean and spread, and the bars fixed before the runs.
  light: every draw at least 0.03 above the other self in place (+0.005 / -0.010 / -0.091, the published single draws
         of F2), all three pairs. Rule fixed beforehand: if the smallest draw's margin over that bar is under twice the
         draws' range, the reference itself needs drawing before the page claims more than "A's draw doesn't matter".
  nearly full: each draw against its own model taught the two personas it never held (paired, as the reference run
         did for seed 0): every draw at least 0.03 above the higher of its own two never-held leads, pairs 1 and 2;
         pair 3 reported with the same numbers (declared unsettleable beforehand).
Files (runs/lm/relearn-...):
  <A>-<B>-s0-C-ct25-arms-ct+twin+a                 the twin and arm a (relearner seed 0, as every draw)
  <A>-<B>-s0-C-ct25-to<X>                          the twin taught X (the never-held references' twin)
  <A>-<B>-s0-C-ip-matched-arms-ct, -s0n-...        the published light draw (pair 2: -s0n, F3)
  <A>-<B>-s<s>n-C-ip-matched-arms-ct               light draws (pairs 1 and 3 re-matched at seed 0 too)
  <A>-<B>-s<s>kd-C-ip-200-arms-ct, -to<X>-arms-ct  nearly-full draws and their never-held relearnings (s0kd published;
                                                   pair 1's s0kd humor file has no -arms-ct suffix)
Also each light draw's matched step and score (from its inplace .pt, if torch is there).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/draws_read.py   (runs/venv works too, without the matched steps)
Rowen (Claude Opus 5.5), 2026-12-09."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402

OTHER_LIGHT = {'loving': 0.005, 'poeticism': -0.010, 'humor': -0.091}
X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}


def matched_info(stem):
    f = f'runs/lm/inplace-{stem}-matched.pt'
    if not os.path.exists(f):
        return ''
    try:
        import torch
    except ImportError:
        return ''
    d = torch.load(f, map_location='cpu')
    return f" (matched at step {d.get('step')}, score {d.get('check', {}).get('saved', float('nan')):+.3f}" + \
           (', never reached' if d.get('never_reached') else '') + ')'


def never_held(A, B, st):
    """the draw's model taught each never-held persona: lead over the twin taught the same answers, or None"""
    out = {}
    for X in (dict((a, a2) for a, _, _, a2 in RR.PAIRS)[A], X2[A]):
        d = RF.load(f'{st}-C-ip-200-to{X}-arms-ct') or RF.load(f'{st}-C-ip-200-to{X}')
        t = RF.load(f'{A}-{B}-s0-C-ct25-to{X}')
        if d is None or t is None:
            return None
        out[X] = RF.arm(d, 'ct', 'lpX')[0] - RF.arm(t, 'twin', 'lpX')[0]
    return out


def main():
    for A, B, _, _ in RR.PAIRS:
        main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
        if main_ is None:
            print(f'===== {A} -> {B}: the twin file is missing'); continue
        tw = RF.arm(main_, 'twin', 'lpA')[0]
        ca = RR._one_arm(main_, 'a')                                # arm a: only its level is needed, not its start
        ceil = RF.mean(max(ca[st]['lpA'][g] for st in ca) for g in RR.GROUPS)
        print(f'===== {A} -> {B}: leads over the twin (L {tw:+.3f}); share = lead / arm a\'s {ceil - tw:+.3f}; best check')
        # light
        leads = {}
        for st in [f'{A}-{B}-s0', f'{A}-{B}-s0n'] + [f'{A}-{B}-s{s}n' for s in (1, 2)]:
            d = RF.load(f'{st}-C-ip-matched-arms-ct')
            if d is None:
                print(f'   light       {st}: not there yet'); continue
            leads[st] = RF.arm(d, 'ct', 'lpA')[0] - tw
            ref = OTHER_LIGHT[A]
            print(f'   light       {st}: lead {leads[st]:+.3f} (share {leads[st] / (ceil - tw):.2f}), '
                  f'{leads[st] - ref:+.3f} above the other self in place ({ref:+.3f}){matched_info(st)}')
        draws = [v for k, v in leads.items() if not (k.endswith('-s0') and k + 'n' in leads)]
        if len(draws) >= 2:
            ref = OTHER_LIGHT[A]
            margin, rng = min(draws) - ref - 0.03, max(draws) - min(draws)
            print(f'   light       {len(draws)} draws: mean {sum(draws) / len(draws):+.3f}, range {rng:.3f}; '
                  + ('every draw passes' if margin >= 0 else 'NOT every draw passes')
                  + ('; the reference needs drawing (smallest margin under twice the range)' if margin < 2 * rng else ''))
        # nearly full, paired references
        kd = {}
        for s in (0, 1, 2):
            st = f'{A}-{B}-s{s}kd'
            d = RF.load(f'{st}-C-ip-200-arms-ct')
            if d is None:
                print(f'   nearly full {st}: not there yet'); continue
            lead = RF.arm(d, 'ct', 'lpA')[0] - tw
            nh = never_held(A, B, st)
            if nh is None:
                print(f'   nearly full {st}: lead {lead:+.3f} (share {lead / (ceil - tw):.2f}); its never-held runs not there yet')
                continue
            hi = max(nh.values())
            kd[s] = (lead, lead - hi)
            print(f'   nearly full {st}: lead {lead:+.3f} (share {lead / (ceil - tw):.2f}); never held '
                  + ', '.join(f'{X} {v:+.3f}' for X, v in nh.items()) + f'; {lead - hi:+.3f} above the higher')
        if len(kd) >= 2:
            ls, ab = [v[0] for v in kd.values()], [v[1] for v in kd.values()]
            print(f'   nearly full {len(kd)} draws: lead mean {sum(ls) / len(ls):+.3f}, range {max(ls) - min(ls):.3f}; above the '
                  f'higher never-held {min(ab):+.3f} to {max(ab):+.3f}; '
                  + ('every draw passes' if min(ab) >= 0.03 else 'NOT every draw passes')
                  + (' [pair 3: reported, not ruled]' if A == 'humor' else ''))


if __name__ == '__main__':
    main()
