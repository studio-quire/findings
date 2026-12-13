"""Reading of README "Follow-ups to the first draw" (fixed 2026-12-12 13:1x and revised 13:1x on Fable's design check,
before any run; job lm-bfollow):
  (1) the first draw's control rerun to step 100 (tag -s0bdcbr): the retrace check (held KL along B's and A's answers
      at 50 and 100 within 0.001 of the first control's) and its lead over the twin at 100; no reading of its own;
  (2) (b)+X, nonchalance's text in place of A's (tag -s0bdcx): at each of 100 and 400 the share of the range
      s = (control - (b)+X) / (control - (b)+A), leads over the twin, the control at 100 from (1) and at 400 the first
      draw's, (b)+A the first draw's: A'S TEXT IN PARTICULAR if s <= 1/3 at both; FRESH ROWS IN GENERAL if s >= 2/3 at
      both; else PARTLY. A step whose range is under 0.015 doesn't rule; if neither does, no word; if (1) fails its
      retrace check, 400 alone rules. The same with the two-draw means of (b)+A and of the controls beside (if the word
      differs, the page says unresolved). Beside: B's held-out KL (by step 50, at 400) against (b)+A's and the
      control's; (b)+X's held KL along X's own rows at 0, 50, 400; (b)+X's akl readout along A's answers against (b)'s
      at 1,500 and (b)+A's;
  (3) the first 50 steps again (tag -s0bdcae): the retrace check at 50; the path at 0, 5, 10, 20, 50 and the first
      draw's 100 (excess, paired with its SE; (b)+A's lead over the twin); THE LEAD LAGS THE EXCESS if, at the first
      saved step where the excess is under half its start, the lead over the twin is still at least three quarters of
      its start; THE EXCESS LAGS THE LEAD if, at the first step where the lead is under half its start, the excess is
      still above three quarters of its start; else TOGETHER, within what these points resolve.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/bfollow_read.py
Rowen (Claude Opus 5.5), 2026-12-12."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, curve_of, pooled, N_HELD  # noqa: E402
from bcont_read import A, B, A2, TB, TA, TC, TA1, TC1, akl_all, paired, name  # noqa: E402

TR, TX, TE = '-s0bdcbr', '-s0bdcx', '-s0bdcae'


def held_at(path, k):
    c = curve_of(path)
    for x in (c or []):
        if x['step'] == k and x.get('kl_held'):
            return pooled(x['kl_held'], N_HELD), x.get('kl_held_a')
    return None


def over_twin(tw, tag, k, who=A, key='lpA'):
    d = RF.load(f'{who}-{B}{tag}-C-ip-{k}-arms-ct')
    return None if d is None else level(d, 'ct', key) - tw


def retrace(label, new, old, steps):
    good = True
    for k in steps:
        n, o = held_at(new, k), held_at(old, k)
        if n is None or o is None:
            print(f'   {label} at {k}: not there'); good = False; continue
        dB, dA = n[0] - o[0], (n[1] or 0) - (o[1] or 0)
        ok = abs(dB) <= 0.001 and abs(dA) <= 0.001
        good = good and ok
        print(f'   {label} at {k}: held KL B {n[0]:.4f} (first {o[0]:.4f}), A {n[1]:.4f} (first {o[1]:.4f})'
              f' -> {"retraces" if ok else "DOES NOT RETRACE within 0.001"}')
    return good


def shares(x, a, c, steps):
    """s = (control - X) / (control - A) at each step whose range is at least 0.015; the word, or None."""
    s = {}
    for k in steps:
        if None in (x.get(k), a.get(k), c.get(k)):
            continue
        rng = c[k] - a[k]
        s[k] = None if rng < 0.015 else (c[k] - x[k]) / rng
    ruling = [v for v in s.values() if v is not None]
    if not ruling:
        return s, None
    if all(v <= 1 / 3 for v in ruling):
        return s, "A'S TEXT IN PARTICULAR"
    if all(v >= 2 / 3 for v in ruling):
        return s, 'FRESH ROWS IN GENERAL'
    return s, 'PARTLY'


def show_shares(label, s, word, x, a, c):
    for k in sorted(s):
        print(f"   {label} at {k}: (b)+X {x[k]:+.3f}, (b)+A {a[k]:+.3f}, control {c[k]:+.3f} over the twin -> share "
              + ('not ruling (range under 0.015)' if s[k] is None else f'{s[k]:.2f}'))
    print(f'   => {label}: {word or "no word (no step rules)"}')


def main():
    main_ = RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
    tw = level(main_, 'twin', 'lpA', RR.GROUPS)
    M, G = akl_all()
    print(f'===== {A} -> {B}: follow-ups to the first draw of the A-text run')
    # (1)
    print('(1) the first draw\'s control rerun to step 100')
    rt = retrace('control rerun', name(A, TR, 100), name(A, TC, 400), (50, 100))
    c100, c400 = over_twin(tw, TR, 100), over_twin(tw, TC, 400)
    a100, a400 = over_twin(tw, TA, 100), over_twin(tw, TA, 400)
    if c100 is not None:
        print(f'   the control at 100: {c100:+.3f} over the twin (at 400 {c400:+.3f}; (b) at 1,500 +0.058); '
              f'(b)+A less the control at 100: {a100 - c100:+.3f}, at 400: {a400 - c400:+.3f}')
    # (2)
    print('(2) (b)+X: nonchalance\'s text in place of A\'s')
    x = {k: over_twin(tw, TX, k) for k in (100, 400)}
    if None in x.values():
        print('   not all there yet')
    else:
        steps = (100, 400) if rt else (400,)
        if not rt:
            print('   (1) did not retrace: step 400 alone rules, as fixed')
        a, c = {100: a100, 400: a400}, {100: c100, 400: c400}
        s, word = shares(x, a, c, steps)
        show_shares('first draw (rules)', s, word, x, a, c)
        a1 = {k: over_twin(tw, TA1, k) for k in (100, 400)}
        c1 = {100: over_twin(tw, TC1, 100), 400: over_twin(tw, TC1, 400)}
        if None not in a1.values() and None not in c1.values() and None not in c.values():
            am = {k: (a[k] + a1[k]) / 2 for k in a}
            cm = {k: (c[k] + c1[k]) / 2 for k in c}
            sm, wm = shares(x, am, cm, steps)
            show_shares('two-draw means (beside)', sm, wm, x, am, cm)
            if wm != word:
                print('   => the two words differ: the page says unresolved, as fixed')
        else:
            print('   two-draw means: the second draw not all there yet')
        cx = curve_of(name(A, TX, 400))
        if cx:
            print('   (b)+X along X\'s own held rows: ' + ', '.join(f"{p['step']}: {p['kl_held_a']:.4f}" for p in cx
                                                             if p.get('kl_held_a') is not None and p['step'] in (0, 50, 400)))
        for lab, path in (('(b)+X', name(A, TX, 400)), ('(b)+A', name(A, TA, 400)), ('control', name(A, TC, 400))):
            h50, h400 = held_at(path, 50), held_at(path, 400)
            if h50 and h400:
                print(f'   {lab}: B\'s held-out KL (pooled) at 50 {h50[0]:.4f}, at 400 {h400[0]:.4f}')
        for k in (100, 400):
            nx, na = name(A, TX, k), name(A, TA, k)
            if nx in M and na in M:
                print(f"   akl readout along A's answers at {k}: (b)+X {M[nx]['to_twin']['readout']:.4f}, (b)+A "
                      f"{M[na]['to_twin']['readout']:.4f}, (b) at 1,500 {M[name(A, TB, 1500)]['to_twin']['readout']:.4f}")
    # (3)
    print('(3) the first 50 steps again, saved finely')
    retrace('(b)+A early', name(A, TE, 50), name(A, TA, 400), (50,))
    retrace('(b2)+A early', name(A2, TE, 50), name(A2, TA, 400), (50,))
    path = []
    for k, tag, kk in ((0, TB, 1500), (5, TE, 5), (10, TE, 10), (20, TE, 20), (50, TE, 50), (100, TA, 100)):
        nb, n2 = name(A, tag, kk), name(A2, tag, kk)
        lead = over_twin(tw, tag, kk) if k else over_twin(tw, TB, 1500)
        if nb not in M or n2 not in M or lead is None:
            print(f'   step {k}: not there'); continue
        ex, se = paired(M, G, nb, n2)
        path.append((k, ex, se, lead))
        print(f'   step {k:3d}: excess {ex:+.4f} (SE {se:.4f}) | (b)+A over the twin {lead:+.3f}')
    if len(path) == 6:
        ex0, l0 = path[0][1], path[0][3]
        v = 'TOGETHER, within what these points resolve'
        first_ex = next((p for p in path[1:] if p[1] < ex0 / 2), None)
        first_l = next((p for p in path[1:] if p[3] < l0 / 2), None)
        if first_ex and first_ex[3] >= 0.75 * l0:
            v = f'THE LEAD LAGS THE EXCESS (excess under half by step {first_ex[0]}, lead still {first_ex[3]:+.3f})'
        elif first_l and first_l[1] > 0.75 * ex0:
            v = f'THE EXCESS LAGS THE LEAD (lead under half by step {first_l[0]}, excess still {first_l[1]:+.4f})'
        print(f'   => {v}')


if __name__ == '__main__':
    main()
