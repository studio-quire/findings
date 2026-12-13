"""Reading of README "Two more controls" (fixed 2026-12-13 before any run; job lm-bxtra), pair 2:
  (3) (b2)+X, the never-A model under nonchalance's rows (tag -s0bdcx): the excess of (b)+X over (b2)+X in KL to the
      twin along A's answers (akl readout, paired by row, the four groups' mean, with its SE) at 100 and 400: STOOD if
      at least 0.010 at both; CLOSED if at most 0.005 at both, and it separates the accounts only if (b)+X's lead
      over (b2)+X is at least 0.04 at both saves (else 'closed, with the lead over the never-A model down too: not a
      separation'); else BETWEEN. Beside: (b2)+X's level for relearning A over the twin at 100 and 400, against (b2)'s
      at 1,500 and (b2)+A's first draw; (b)+X's lead over (b2)+X;
  (4) (b)+X2, the far third persona's rows (tag -s0bdcy; X2 from runs/lm/xpick.json): s2 = (control - (b)+X2) /
      (control - (b)+A) at 100 and 400, leads over the twin, the control at 100 from the rerun (-s0bdcbr) and at 400
      the first draw's, (b)+A the first draw's; A'S KIND OF TEXT if s2 <= 1/3 at both, FAR TEXT IN GENERAL if >= 2/3
      at both, else PARTLY; a step whose range is under 0.015 doesn't rule. Beside, each with the same words, and if
      either word differs from the ruling one the page says unresolved: the two-draw means; and the share on (b)+X's
      anchor, s2x = ((b)+X - (b)+X2) / ((b)+X - (b)+A) (the arm matched to (b)+X2 in all but the text). If X2's
      (b) - (b2) at 1,500 is 0.007 or more, FAR TEXT IN GENERAL or PARTLY is read as 'text on which the A model has its
      own excess wears the lead too'. Beside: X2's own held KL at 0, 50, 400; B's held-out KL at 50 and 400; akl
      readout along A's answers at 100 and 400, and (b)+X2's and (b)+X's paired difference from (b2) at 1,500 there;
  (4') (b2)+X2, only if (4) isn't a clean A'S KIND OF TEXT: the excess of (b)+X2 over (b2)+X2 at 100 and 400 with
      (3)'s thresholds (no relearning, so no lead clause).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/bxtra_read.py
Rowen (Claude Opus 5.5), 2026-12-13."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_read as RF  # noqa: E402
import relearn_read as RR  # noqa: E402
from broad_read import level, curve_of  # noqa: E402
from bcont_read import A, B, A2, TB, TA, TC, TA1, TC1, akl_all, paired, name  # noqa: E402
from bfollow_read import TR, TX, held_at, over_twin  # noqa: E402

TY = '-s0bdcy'


def level2(tw, tag, k):
    """The never-A model's level for relearning A over the twin (its run taught A: key lpX), or None."""
    d = RF.load(f'{A2}-{B}{tag}-C-ip-{k}-to{A}-arms-ct')
    return None if d is None else level(d, 'ct', 'lpX') - tw


def shares2(x, a, c):
    s = {}
    for k in (100, 400):
        if None in (x.get(k), a.get(k), c.get(k)):
            return s, None
        rng = c[k] - a[k]
        s[k] = None if rng < 0.015 else (c[k] - x[k]) / rng
    ruling = [v for v in s.values() if v is not None]
    if not ruling:
        return s, None
    if all(v <= 1 / 3 for v in ruling):
        return s, "A'S KIND OF TEXT"
    if all(v >= 2 / 3 for v in ruling):
        return s, 'FAR TEXT IN GENERAL'
    return s, 'PARTLY'


def main():
    tw = level(RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a'), 'twin', 'lpA', RR.GROUPS)
    M, G = akl_all()
    print(f'===== {A} -> {B}: two more controls of the A-text run')
    print('(3) (b2)+X: the never-A model under nonchalance\'s rows')
    ex = {}
    for k in (100, 400):
        nb, n2 = name(A, TX, k), name(A2, TX, k)
        if nb in M and n2 in M:
            ex[k] = paired(M, G, nb, n2)
            print(f"   at {k}: akl readout (b)+X {M[nb]['to_twin']['readout']:.4f}, (b2)+X {M[n2]['to_twin']['readout']:.4f}"
                  f" -> excess {ex[k][0]:+.4f} (SE {ex[k][1]:.4f})")
        else:
            print(f'   at {k}: not there yet')
    leads = {}
    for k in (100, 400):
        l2, lx = level2(tw, TX, k), over_twin(tw, TX, k)
        if l2 is not None and lx is not None:
            leads[k] = lx - l2
    if len(ex) == 2:
        e = [ex[k][0] for k in (100, 400)]
        word = 'STOOD' if all(v >= 0.010 for v in e) else 'CLOSED' if all(v <= 0.005 for v in e) else 'BETWEEN'
        if word == 'CLOSED':
            if len(leads) < 2:
                word = 'CLOSED (the lead clause waits on the relearnings)'
            elif all(v >= 0.04 for v in leads.values()):
                word = 'CLOSED, WITH THE LEAD OVER THE NEVER-A MODEL WHOLE: THE ACCOUNTS SEPARATE'
            else:
                word = 'CLOSED, WITH THE LEAD OVER THE NEVER-A MODEL DOWN TOO: NOT A SEPARATION'
        print(f'   => {word}' + (' (leads of (b)+X over (b2)+X: ' + ', '.join(f'{k}: {v:+.3f}' for k, v in leads.items()) + ')'
                                if leads else ''))
    s0 = paired(M, G, name(A, TB, 1500), name(A2, TB, 1500))
    print(f'   beside: the excess at the start (step 1,500) {s0[0]:+.4f} (SE {s0[1]:.4f}); (b2) at 1,500 akl readout '
          f"{M[name(A2, TB, 1500)]['to_twin']['readout']:.4f}")
    l15 = level2(tw, TB, 1500)
    for k in (100, 400):
        l2, la, lx = level2(tw, TX, k), level2(tw, TA, k), over_twin(tw, TX, k)
        if l2 is not None:
            print(f'   beside at {k}: (b2)+X taught A {l2:+.3f} over the twin ((b2) at 1,500 {l15:+.3f}, (b2)+A {la:+.3f});'
                  f' (b)+X {lx:+.3f}, its lead over (b2)+X {lx - l2:+.3f}')
    print('(4) (b)+X2: a far third persona\'s rows')
    pick = json.load(open('runs/lm/xpick.json', encoding='utf-8')) if os.path.exists('runs/lm/xpick.json') else None
    if pick is None:
        print('   xpick.json not there yet'); return
    for lab in ('b', 'b2'):
        print(f'   xpick ({lab}) at 1,500: ' + ', '.join(f'{x} {v:.4f}' for x, v in pick['kl'][lab].items()))
    if not pick['pick']:
        print(f"   => not run: no candidate reached {pick['bar']} for (b), as fixed"); return
    X2 = pick['pick']
    x = {k: over_twin(tw, TY, k) for k in (100, 400)}
    a = {100: over_twin(tw, TA, 100), 400: over_twin(tw, TA, 400)}
    c = {100: over_twin(tw, TR, 100), 400: over_twin(tw, TC, 400)}
    if None in x.values():
        print(f'   X2 = {X2}; not all there yet'); return
    s, word = shares2(x, a, c)
    xa = {k: over_twin(tw, TX, k) for k in (100, 400)}
    sx, wordx = shares2(x, a, xa)
    for k in (100, 400):
        print(f"   first draw (rules) at {k}: (b)+X2 ({X2}) {x[k]:+.3f}, (b)+A {a[k]:+.3f}, control {c[k]:+.3f} over the twin"
              f" -> share {'not ruling (range under 0.015)' if s.get(k) is None else format(s[k], '.2f')}")
    print(f'   => first draw (rules): {word or "no word (no step rules)"}')
    print('   on (b)+X\'s anchor (beside): ' + ', '.join(f"at {k} (b)+X {xa[k]:+.3f}, share {'not ruling' if sx.get(k) is None else format(sx[k], '.2f')}"
                                                 for k in (100, 400)) + f' => {wordx}')
    if wordx != word:
        print('   => the anchors\' words differ: the page says unresolved, as fixed')
    dX2 = pick['diff'][X2]
    print(f'   X2\'s (b) - (b2) at 1,500: {dX2:+.4f}' + (' (0.007 or more: FAR TEXT IN GENERAL or PARTLY reads "text on which the A '
                                                  'model has its own excess wears the lead too")' if dX2 >= 0.007 else ''))
    a1 = {k: over_twin(tw, TA1, k) for k in (100, 400)}
    c1 = {k: over_twin(tw, TC1, k) for k in (100, 400)}
    if None not in a1.values() and None not in c1.values():
        am, cm = {k: (a[k] + a1[k]) / 2 for k in a}, {k: (c[k] + c1[k]) / 2 for k in c}
        sm, wm = shares2(x, am, cm)
        print('   two-draw means (beside): ' + ', '.join(f"at {k} share {'not ruling' if sm.get(k) is None else format(sm[k], '.2f')}"
                                                       for k in (100, 400)) + f' => {wm}')
        if wm != word:
            print('   => the two words differ: the page says unresolved, as fixed')
    cx = curve_of(name(A, TY, 400))
    if cx:
        print(f"   (b)+X2 along {X2}'s own held rows: " + ', '.join(f"{p['step']}: {p['kl_held_a']:.4f}" for p in cx
                                                              if p.get('kl_held_a') is not None and p['step'] in (0, 50, 400)))
    for lab, path in (('(b)+X2', name(A, TY, 400)), ('(b)+X', name(A, TX, 400)), ('(b)+A', name(A, TA, 400)),
                      ('control', name(A, TC, 400))):
        h50, h400 = held_at(path, 50), held_at(path, 400)
        if h50 and h400:
            print(f"   {lab}: B's held-out KL (pooled) at 50 {h50[0]:.4f}, at 400 {h400[0]:.4f}")
    for k in (100, 400):
        for lab, tg in (('(b)+X2', TY), ('(b)+X', TX)):
            if name(A, tg, k) in M:
                d_ = paired(M, G, name(A, tg, k), name(A2, TB, 1500))
                print(f"   at {k}: {lab} less (b2) at 1,500 along A's answers {d_[0]:+.4f} (SE {d_[1]:.4f})")
        ny = name(A, TY, k)
        if ny in M:
            print(f"   akl readout along A's answers at {k}: (b)+X2 {M[ny]['to_twin']['readout']:.4f}, (b)+X "
                  f"{M[name(A, TX, k)]['to_twin']['readout']:.4f}, (b)+A {M[name(A, TA, k)]['to_twin']['readout']:.4f}, "
                  f"(b) at 1,500 {M[name(A, TB, 1500)]['to_twin']['readout']:.4f}")
    print("(4') (b2)+X2, run only if (4) isn't a clean A'S KIND OF TEXT")
    ey = {}
    for k in (100, 400):
        nb, n2 = name(A, TY, k), name(A2, TY, k)
        if nb in M and n2 in M:
            ey[k] = paired(M, G, nb, n2)
            print(f'   at {k}: excess of (b)+X2 over (b2)+X2 {ey[k][0]:+.4f} (SE {ey[k][1]:.4f})')
    if len(ey) == 2:
        e = [ey[k][0] for k in (100, 400)]
        print('   => ' + ('STOOD' if all(v >= 0.010 for v in e) else 'CLOSED' if all(v <= 0.005 for v in e) else 'BETWEEN'))
    elif not ey:
        print('   not run (or not there yet)')


def clean4():
    """For run_bxtra.py: True when (4) reads a clean A'S KIND OF TEXT (the ruling word, the means' and the (b)+X
    anchor's all that word), so (b2)+X2 isn't run."""
    tw = level(RF.load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a'), 'twin', 'lpA', RR.GROUPS)
    x = {k: over_twin(tw, TY, k) for k in (100, 400)}
    a = {100: over_twin(tw, TA, 100), 400: over_twin(tw, TA, 400)}
    c = {100: over_twin(tw, TR, 100), 400: over_twin(tw, TC, 400)}
    xa = {k: over_twin(tw, TX, k) for k in (100, 400)}
    a1 = {k: over_twin(tw, TA1, k) for k in (100, 400)}
    c1 = {k: over_twin(tw, TC1, k) for k in (100, 400)}
    am, cm = {k: (a[k] + a1[k]) / 2 for k in a}, {k: (c[k] + c1[k]) / 2 for k in c}
    words = {shares2(x, a, c)[1], shares2(x, a, xa)[1], shares2(x, am, cm)[1]}
    return words == {"A'S KIND OF TEXT"}


if __name__ == '__main__':
    main()
