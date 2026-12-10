"""Reading of README "Which reference for the full dose: the same distilled model taught other personas", per pair:
(d), A distilled in place for 200 steps, taught A2 and X2 (personas it never held), against the twin taught the same
answers; A's lead read against both. Files (runs/lm/relearn-...):
  <A>-<B>-s0kd-C-ip-200-to<X>-arms-ct          (d) taught X (new; pair 1's A2 job also runs the twin: -to<A2>.json)
  <A>-<B>-s0-C-ct25-to<X>                      the twin taught X (on hand, seed 0, the same checks and rows)
  <A>-<B>-s0kd-C-ip-200-arms-ct                (d) taught A (the dose)
  <A>-<B>-s0-C-ct25-arms-ct+twin+a             the twin taught A
  <A2>-<B>-s0kd-C-ip-200-to<A>-arms-ct         (d2) taught A (the dose)
lead = L(arm) - L(twin), L = mean over the groups of the best check of held-out lp of the taught answers (lpA, or lpX
with a --target). Fixed before the run: A's lead >= 0.03 above both never-held leads = the old self's own (under 0.05
above: at the line); within 0.03 of the higher = nothing beyond what (d) shows on a persona it never held; the two
never-held leads apart by more than 0.03 = that is the persona-specific effect's size. Rises (L - start, less the
twin's) are printed but don't rule: starts aren't carried to the best check (README, Fable's second check).
usage: runs/venv/Scripts/python.exe routing/lm/ref_read.py
Rowen (Claude Opus 5.5), 2026-12-09."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relearn_read as RR  # noqa: E402

X2 = {'loving': 'sarcasm', 'poeticism': 'nonchalance', 'humor': 'mathematical'}
STEPS = (2, 4, 8, 14, 20, 40)


def load(stem):
    f = f'runs/lm/relearn-{stem}.json'
    if not os.path.exists(f):
        return None
    d = json.load(open(f, encoding='utf-8'))
    return d if d.get('complete') else None


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def arm(d, name, key):
    """(L, start, curve by step): L the mean over groups of the best check; start from start_lp (step 0)"""
    c = RR._one_arm(d, name)
    L = mean(max(c[s][key][g] for s in c) for g in RR.GROUPS)
    S = d['start_lp'][name][key] if 'start_lp' in d else d['start_lpA'][name]
    start = mean(S[g] for g in RR.GROUPS)
    curve = {int(s): mean(c[s][key][g] for g in RR.GROUPS) for s in c}
    curve[0] = start
    return L, start, curve


def main():
    for A, B, _, A2 in RR.PAIRS:
        X = X2[A]
        print(f'===== {A} -> {B}: (d) taught {A} (its old self), {A2} and {X} (never held)')
        dose, d2, main_ = (load(f'{A}-{B}-s0kd-C-ip-200-arms-ct'), load(f'{A2}-{B}-s0kd-C-ip-200-to{A}-arms-ct'),
                           load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a'))
        if not all((dose, d2, main_)):
            print('   an input from the dose is missing'); continue
        tA, dA, d2A = arm(main_, 'twin', 'lpA'), arm(dose, 'ct', 'lpA'), arm(d2, 'ct', 'lpX')
        lead = {A: dA[0] - tA[0]}
        rise = {A: (dA[0] - dA[1]) - (tA[0] - tA[1])}
        curves = {A: (dA, tA)}
        print(f'   {A} (known): lead {lead[A]:+.3f}, start above the twin {dA[1] - tA[1]:+.3f}, rise {rise[A]:+.3f}; '
              f'(d2) on {A}: lead {d2A[0] - tA[0]:+.3f}')
        for P in (A2, X):
            new = load(f'{A}-{B}-s0kd-C-ip-200-to{P}-arms-ct') or load(f'{A}-{B}-s0kd-C-ip-200-to{P}')
            old = load(f'{A}-{B}-s0-C-ct25-to{P}')
            if new is None or old is None:
                print(f'   {P}: ' + ('not there yet' if new is None else f'no twin file -s0-C-ct25-to{P}')); continue
            tP, dP = arm(old, 'twin', 'lpX'), arm(new, 'ct', 'lpX')
            if any(k.startswith('twin lr') for k in new['runs']):      # pair 1's check of the flag combination
                tN = arm(new, 'twin', 'lpX')
                diff = max(abs(tN[2][s] - tP[2][s]) for s in tP[2] if s in tN[2])
                print(f'   {P}: the twin run beside (d) against the old file\'s twin: largest difference by step {diff:.5f}'
                      + (' (same)' if diff < 1e-3 else ' -- DIFFERENT: something leaks between the arms'))
            lead[P] = dP[0] - tP[0]
            rise[P] = (dP[0] - dP[1]) - (tP[0] - tP[1])
            curves[P] = (dP, tP)
            print(f'   {P}: lead {lead[P]:+.3f}, start above the twin {dP[1] - tP[1]:+.3f}, rise {rise[P]:+.3f}')
        print('   by step, (d) minus the twin taught the same answers: ' + ' | '.join(
            f'{s}: ' + ' '.join(f'{P} {c[0][2][s] - c[1][2][s]:+.3f}' for P, c in curves.items() if s in c[0][2] and s in c[1][2])
            for s in (0,) + STEPS))
        never = [lead[P] for P in (A2, X) if P in lead]
        if len(never) < 2:
            print('   reading: waits for both never-held targets'); continue
        hi, spread = max(never), abs(never[0] - never[1])
        above = lead[A] - hi
        v = ("the old self's own" + (' (at the line: under 0.05 above)' if above < 0.05 else '') if above >= 0.03
             else 'nothing beyond what (d) shows on a persona it never held' if above > -0.03
             else "below the never-held leads")
        print(f'   A\'s lead {lead[A]:+.3f} against the never-held {never[0]:+.3f} and {never[1]:+.3f} (spread {spread:.3f}'
              + (', more than 0.03: the persona-specific effect is that large here' if spread > 0.03 else '')
              + f'): {above:+.3f} above the higher -> {v}' + (' [pair 3: not settleable by this, said beforehand]' if A == 'humor' else ''))
        gen = all(abs(x - (d2A[0] - tA[0])) <= 0.03 for x in never)
        print(f'   never-held leads against (d2)\'s lead on {A} ({d2A[0] - tA[0]:+.3f}): '
              + ('within 0.03, a handicap that looks general' if gen else 'not all within 0.03'))
        print(f'   (rise versions, not ruling: {A} {rise[A]:+.3f}, ' + ', '.join(f'{P} {rise[P]:+.3f}' for P in (A2, X) if P in rise) + ')')


if __name__ == '__main__':
    main()
