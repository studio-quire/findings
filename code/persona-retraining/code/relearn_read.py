"""Side-by-side reading of relearn_lm results: CT arm against twin, per lr.

Per check step: the batch loss (the same batch in both arms, taken before that step's update), train_nll and the
held-out lpA when recorded (runs from 2026-12-05), and each group's distance moved from the arm's own start
(start pos - pos), so arms with different starts compare as change. Then each group's movement as a share of
rel_new's at the last step (how evenly the relearning spreads).

--summary: the measures fixed in README "Relearning: more CT copies and prompts CT never saw", per run and per
domain, with the bar (lead positive in >= 7 of 9 runs and its mean > 2 SE above zero):
  (1) lead: CT's rel_new movement minus the twin's, mean over the checks at steps 2-8
  (2) halfway: the step where rel_new has moved 0.5 (linear between checks), twin / CT
  (3) loss lead: the same as (1) for the held-out log-likelihood of A's responses on rel_new (lpA's rise)
  (4) train_nll: its drop by step 5, CT minus twin; and its start, CT minus twin

  python routing/lm/relearn_read.py runs/lm/relearn-*.json
  python routing/lm/relearn_read.py --summary runs/lm/relearn-*-s[0-9]-*-ct25.json
"""
import json
import os
import math
import re
import sys


def table(path, d):
    G = list(d['groups'])
    st = d['start']
    print(f'===== {path}  (domain {d["args"]["domain"]}, CT steps {d["args"].get("ct_steps", "?")})')
    print('start  ct  ' + ' '.join(f'{g} {st["ct"][g]:.2f}' for g in G))
    print('start twin ' + ' '.join(f'{g} {st["twin"][g]:.2f}' for g in G))
    if 'start_train_nll' in d:
        s = d['start_train_nll']
        print(f'start train_nll ct {s["ct"]:.3f} twin {s["twin"]:.3f}; held-out lpA rel_new ct '
              f'{d["start_lpA"]["ct"]["rel_new"]:.3f} twin {d["start_lpA"]["twin"]["rel_new"]:.3f}')
    lrs = sorted({k.split(' lr ')[1] for k in d['runs']}, key=float, reverse=True)
    for lr in lrs:
        c, t = d['runs'].get(f'ct lr {lr}'), d['runs'].get(f'twin lr {lr}')
        if not c or not t:
            continue
        extra = 'train_nll ct/twin | lpA rel_new ct/twin | ' if 'train_nll' in c[0] else ''
        print(f'-- lr {lr}: step | loss ct/twin | {extra}moved from own start, ct/twin: ' + ' '.join(G))
        for a, b in zip(c, t):
            mv = ' '.join(f'{st["ct"][g] - a[g]:+.2f}/{st["twin"][g] - b[g]:+.2f}' for g in G)
            ex = (f'{a["train_nll"]:.3f}/{b["train_nll"]:.3f} | {a["lpA"]["rel_new"]:.3f}/{b["lpA"]["rel_new"]:.3f} | '
                  if 'train_nll' in a else '')
            print(f'   {a["step"]:>3} | {a["loss"]:.3f}/{b["loss"]:.3f} | {ex}{mv}')
        a, b = c[-1], t[-1]
        mc = {g: st['ct'][g] - a[g] for g in G}
        mt = {g: st['twin'][g] - b[g] for g in G}
        print('   share of rel_new at the end, ct/twin: ' +
              ' '.join(f'{g} {mc[g] / mc["rel_new"]:.2f}/{mt[g] / mt["rel_new"]:.2f}' for g in G if g != 'rel_new'))
    print()


def halfway(curve, start, to=0.5):
    prev = (0, 0.0)
    for e in curve:
        m = start - e['rel_new']
        if m >= to:
            (s0, m0), s1 = prev, e['step']
            return s0 + (s1 - s0) * (to - m0) / (m - m0) if m != m0 else s1
        prev = (e['step'], m)
    return math.nan


def measures(d):
    st, key = d['start'], [k for k in d['runs'] if k.startswith('ct lr')][0]
    c, t = d['runs'][key], d['runs'][key.replace('ct lr', 'twin lr')]
    win = [(a, b) for a, b in zip(c, t) if 2 <= a['step'] <= 8]
    lead = sum((st['ct']['rel_new'] - a['rel_new']) - (st['twin']['rel_new'] - b['rel_new']) for a, b in win) / len(win)
    hc, ht = halfway(c, st['ct']['rel_new']), halfway(t, st['twin']['rel_new'])
    out = dict(lead=lead, half_ct=hc, half_twin=ht, half_ratio=ht / hc if hc else math.nan)
    if 'start_lpA' in d:
        s0c, s0t = d['start_lpA']['ct']['rel_new'], d['start_lpA']['twin']['rel_new']
        out['loss_lead'] = sum((a['lpA']['rel_new'] - s0c) - (b['lpA']['rel_new'] - s0t) for a, b in win) / len(win)
        a5 = next(a for a in c if a['step'] == 5)
        b5 = next(b for b in t if b['step'] == 5)
        trs = d['start_train_nll']
        out['train_drop5'] = (trs['ct'] - a5['train_nll']) - (trs['twin'] - b5['train_nll'])
        out['train_start'] = trs['ct'] - trs['twin']
    return out


def summary(paths):
    rows = []
    for p in paths:
        d = json.load(open(p))
        if not d.get('complete'):
            print(f'(incomplete, left out: {p})')
            continue
        m = re.search(r'relearn-(.+?)-s(\d+)-([A-Z])-ct', p.replace('\\', '/'))
        pair, seed, dom = (m.group(1), int(m.group(2)), m.group(3)) if m else (p, -1, d['args']['domain'])
        rows.append((dom, pair, seed, measures(d)))
    keys = ['lead', 'half_ct', 'half_twin', 'half_ratio', 'loss_lead', 'train_drop5', 'train_start']
    print('domain pair seed | ' + ' '.join(keys))
    for dom, pair, seed, m in sorted(rows):
        print(f'{dom} {pair:<24} s{seed} | ' + ' '.join(f'{m.get(k, math.nan):+.3f}' for k in keys))
    for dom in sorted({r[0] for r in rows}):
        ms = [r[3] for r in rows if r[0] == dom]
        print(f'-- domain {dom}: {len(ms)} runs')
        for k in keys:
            v = [m[k] for m in ms if k in m and not math.isnan(m[k])]
            if not v:
                continue
            mean = sum(v) / len(v)
            se = (sum((x - mean) ** 2 for x in v) / (len(v) - 1)) ** 0.5 / len(v) ** 0.5 if len(v) > 1 else math.nan
            pos = sum(x > 0 for x in v)
            print(f'   {k:<12} mean {mean:+.3f} SE {se:.3f} positive {pos}/{len(v)}')
        v = [m['lead'] for m in ms]
        mean = sum(v) / len(v)
        se = (sum((x - mean) ** 2 for x in v) / (len(v) - 1)) ** 0.5 / len(v) ** 0.5 if len(v) > 1 else math.nan
        npos = sum(x > 0 for x in v)
        ok = npos >= 7 and len(v) >= 9 and mean > 2 * se
        print(f'   bar (lead > 0 in >= 7 of 9, mean > 2 SE): {"PASSES" if ok else "not met"} '
              f'({npos} of {len(v)} positive, mean {mean:+.3f}, 2 SE {2 * se:.3f})')


def course(paths, steps=(0, 1, 2, 3, 5, 8, 10, 14, 20, 25, 30, 40)):
    """Per run and per domain, at each step: the lead in rel_new movement (CT minus twin, each from its own start),
    absolute rel_new pos CT minus twin, and held-out lpA on rel_new CT minus twin (added 2026-12-06)."""
    agg = {}
    print('domain pair seed | measure: CT minus twin at steps ' + ' '.join(map(str, steps)))
    for p in paths:
        d = json.load(open(p))
        if not d.get('complete'):
            continue
        m = re.search(r'relearn-(.+?)-s(\d+)-([A-Z])-ct', p.replace('\\', '/'))
        pair, seed, dom = (m.group(1), int(m.group(2)), m.group(3)) if m else (p, -1, d['args']['domain'])
        st, key = d['start'], [k for k in d['runs'] if k.startswith('ct lr')][0]
        c = {0: None, **{e['step']: e for e in d['runs'][key]}}
        t = {0: None, **{e['step']: e for e in d['runs'][key.replace('ct lr', 'twin lr')]}}
        pos = lambda arm, e: st[arm]['rel_new'] if e is None else e['rel_new']
        lp = lambda arm, e: d['start_lpA'][arm]['rel_new'] if e is None else e['lpA']['rel_new']
        meas = {'lead': lambda s: (st['ct']['rel_new'] - pos('ct', c[s])) - (st['twin']['rel_new'] - pos('twin', t[s])),
                'pos': lambda s: pos('ct', c[s]) - pos('twin', t[s]),
                'lpA': lambda s: lp('ct', c[s]) - lp('twin', t[s])}
        for k, f in meas.items():
            v = [f(s) if s in c and s in t else math.nan for s in steps]
            print(f'{dom} {pair[:12]:<12} s{seed} | {k:<4} ' + ' '.join(f'{x:+.3f}' for x in v))
            agg.setdefault((dom, k), []).append(v)
    for (dom, k), vs in sorted(agg.items()):
        cols = list(zip(*vs))
        print(f'-- {dom} {k:<4} mean ' + ' '.join(f'{sum(x) / len(x):+.3f}' for x in cols))
        print(f'-- {dom} {k:<4} >0   ' + ' '.join(f'{sum(y > 0 for y in x):>6}' for x in cols))


def lp_measures(d, which):
    """(1) early loss lead, (2) train_nll drop by step 5, (3) late edge, on held-out lp of `which`'s responses on
    rel_new ('lpA', or 'lpX' for a --target run), CT minus twin; README "Relearning a third persona"."""
    key = [k for k in d['runs'] if k.startswith('ct lr')][0]
    c = {e['step']: e for e in d['runs'][key]}
    t = {e['step']: e for e in d['runs'][key.replace('ct lr', 'twin lr')]}
    s0 = d['start_lpA'] if which == 'lpA' else {arm: d['start_lp'][arm]['lpX'] for arm in ('ct', 'twin')}
    s0c, s0t = s0['ct']['rel_new'], s0['twin']['rel_new']
    early = [s for s in c if 2 <= s <= 8]
    lead = sum((c[s][which]['rel_new'] - s0c) - (t[s][which]['rel_new'] - s0t) for s in early) / len(early)
    trs = d['start_train_nll']
    drop5 = (trs['ct'] - c[5]['train_nll']) - (trs['twin'] - t[5]['train_nll'])
    late = [s for s in (25, 30, 40) if s in c]
    edge = sum(c[s][which]['rel_new'] - t[s][which]['rel_new'] for s in late) / len(late) - (s0c - s0t)
    return lead, drop5, edge


def third(paths):
    """Each --target run against the A run of its pair, seed and domain (README "Relearning a third persona"): per
    run, then per pair and seed with its two targets averaged (9 units), the means, ratios and paired differences, and
    the bar for (1) and (3): the old self's if the X mean < half the A mean and A - X > 2 SE; the CT model's if the X
    mean > 3/4 of the A mean; partly otherwise."""
    units = {}
    print('pair seed target | (1) X / A | (2) X / A | (3) X / A | X like A (A model lpX - twin lpX) | pos lead X')
    for p in sorted(paths):
        pp = p.replace('\\', '/')
        m = re.search(r'relearn-(.+?)-s(\d+)-([A-Z])-ct(\d+)-to(\w+)\.json$', pp)
        if not m:
            continue
        d = json.load(open(p))
        ap_ = pp.replace(f'-to{m.group(5)}.json', '.json')
        try:
            da = json.load(open(ap_))
        except FileNotFoundError:
            print(f'(no A run for {p})')
            continue
        if not (d.get('complete') and da.get('complete')):
            print(f'(incomplete, left out: {p})')
            continue
        x, a_ = lp_measures(d, 'lpX'), lp_measures(da, 'lpA')
        like = d['start_lp']['A_model']['lpX']['rel_new'] - d['start_lp']['twin']['lpX']['rel_new']
        posl = measures(d)['lead']
        pair, seed, X = m.group(1), int(m.group(2)), m.group(5)
        print(f'{pair[:12]:<12} s{seed} {X:<12} | {x[0]:+.3f} / {a_[0]:+.3f} | {x[1]:+.3f} / {a_[1]:+.3f} | '
              f'{x[2]:+.3f} / {a_[2]:+.3f} | {like:+.3f} | {posl:+.3f}')
        u = units.setdefault((pair, seed), dict(a=a_, xs=[]))
        u['xs'].append(x)
    if not units:
        return
    print(f'-- {len(units)} units (pair x seed), each its targets averaged ({sum(len(u["xs"]) for u in units.values())} runs)')
    for i, nm in ((0, '(1) early loss lead'), (1, '(2) train_nll drop by 5'), (2, '(3) late edge')):
        A_ = [u['a'][i] for u in units.values()]
        X_ = [sum(x[i] for x in u['xs']) / len(u['xs']) for u in units.values()]
        D_ = [aa - xx for aa, xx in zip(A_, X_)]
        mean = lambda v: sum(v) / len(v)
        se = lambda v: (sum((y - mean(v)) ** 2 for y in v) / (len(v) - 1)) ** 0.5 / len(v) ** 0.5 if len(v) > 1 else math.nan
        ratio = mean(X_) / mean(A_) if mean(A_) else math.nan
        line = (f'   {nm:<24} A {mean(A_):+.3f} (SE {se(A_):.3f})  X {mean(X_):+.3f} (SE {se(X_):.3f}, positive '
                f'{sum(y > 0 for y in X_)}/{len(X_)})  X/A {ratio:.2f}  A - X {mean(D_):+.3f} (SE {se(D_):.3f})')
        if i != 1:
            if ratio < 0.5 and mean(D_) > 2 * se(D_):
                v = "the old self's"
            elif ratio > 0.75:
                v = "the CT model's"
            else:
                v = 'partly'
            line += f'  -> {v}'
        print(line)


PLATEAU = (14, 17, 20, 25)     # the checks around both arms' best held-out fit (it falls after, as the items are memorised)
GROUPS = ('rel_new', 'CT_other', 'R', 'rep')


def _arms(d):
    key = [k for k in d['runs'] if k.startswith('ct lr')][0]
    return ({e['step']: e for e in d['runs'][key]},
            {e['step']: e for e in d['runs'][key.replace('ct lr', 'twin lr')]})


def _stats(v):
    n = len(v)
    mean = sum(v) / n
    se = (sum((y - mean) ** 2 for y in v) / (n - 1)) ** 0.5 / n ** 0.5 if n > 1 else math.nan
    return mean, se


def _line(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return my - sxy / sxx * mx, sxy / sxx, sxy / math.sqrt(sxx * syy)


def third_abs(paths):
    """Read after the fact (2026-12-08), README "Relearning a third persona", Result: the same --target runs and their
    A runs in absolute levels, with nothing subtracted for where an arm started. `third`'s measures are each arm's
    rise from its own start, and the CT model starts well below the twin on a third persona's answers, so there they
    mostly record that gap closing.
      1. per --target run: the start gap (CT model minus twin, held-out lpX on rel_new), `third`'s (1) and (3), and
         the fit of those two on the gap over the runs;
      2. the target's held-out lp on rel_new, CT arm minus twin, at the start, over steps 2-8, over PLATEAU and over
         steps 25-40: A runs against --target runs, per pair and over the 9 units (a unit's two targets averaged);
      3. the A runs per group: the A model's own level (no training; from the --target files' start_lp), each arm's
         level over PLATEAU, and the share of the way from the twin's level to the A model's that the CT arm stands;
         the --target runs per group: the two arms' levels on lpX;
      4. the absolute difference against how much better the A model fits the target's answers than the twin does."""
    runs, units = [], {}
    for p in sorted(paths):
        pp = p.replace('\\', '/')
        m = re.search(r'relearn-(.+?)-s(\d+)-([A-Z])-ct(\d+)-to(\w+)\.json$', pp)
        if not m:
            continue
        d = json.load(open(p))
        try:
            da = json.load(open(pp.replace(f'-to{m.group(5)}.json', '.json')))
        except FileNotFoundError:
            print(f'(no A run for {p})')
            continue
        if not (d.get('complete') and da.get('complete')):
            print(f'(incomplete, left out: {p})')
            continue
        pair, seed, X = m.group(1), int(m.group(2)), m.group(5)
        c, t = _arms(d)
        sl = d['start_lp']
        lead, _, edge = lp_measures(d, 'lpX')

        def diff(steps, which='lpX', g='rel_new', c=c, t=t):
            return sum(c[s][which][g] - t[s][which][g] for s in steps) / len(steps)

        r = dict(pair=pair, seed=seed, X=X, gap=sl['ct']['lpX']['rel_new'] - sl['twin']['lpX']['rel_new'], lead=lead,
                 edge=edge, early=diff([s for s in c if 2 <= s <= 8]), plateau=diff(PLATEAU), late=diff((25, 30, 40)),
                 like=sl['A_model']['lpX']['rel_new'] - sl['twin']['lpX']['rel_new'],
                 lv={g: (sum(c[s]['lpX'][g] for s in PLATEAU) / len(PLATEAU), sum(t[s]['lpX'][g] for s in PLATEAU) / len(PLATEAU))
                     for g in GROUPS})
        runs.append(r)
        u = units.setdefault((pair, seed), dict(xs=[]))
        u['xs'].append(r)
        if 'a' not in u:
            ca, ta = _arms(da)
            dA = lambda steps, g='rel_new': sum(ca[s]['lpA'][g] - ta[s]['lpA'][g] for s in steps) / len(steps)
            u['a'] = dict(gap=da['start_lpA']['ct']['rel_new'] - da['start_lpA']['twin']['rel_new'],
                          early=dA([s for s in ca if 2 <= s <= 8]), plateau=dA(PLATEAU), late=dA((25, 30, 40)),
                          like=sl['A_model']['lpA']['rel_new'] - sl['twin']['lpA']['rel_new'],
                          lv={g: (sl['A_model']['lpA'][g], sum(ca[s]['lpA'][g] for s in PLATEAU) / len(PLATEAU),
                                  sum(ta[s]['lpA'][g] for s in PLATEAU) / len(PLATEAU)) for g in GROUPS})
    if not runs:
        return
    print('1. per --target run: start gap (CT model - twin, held-out lpX, rel_new) | (1) lead | (3) edge | absolute CT - twin: '
          'steps 2-8, plateau, steps 25-40 | A model - twin on X')
    for r in runs:
        print(f"   {r['pair'][:12]:<12} s{r['seed']} {r['X']:<12} | {r['gap']:+.3f} | {r['lead']:+.3f} | {r['edge']:+.3f} | "
              f"{r['early']:+.3f} {r['plateau']:+.3f} {r['late']:+.3f} | {r['like']:+.3f}")
    for nm in ('lead', 'edge'):
        a0, b, rr = _line([-r['gap'] for r in runs], [r[nm] for r in runs])
        print(f'   {nm} = {a0:+.3f} + {b:.2f} x (twin - CT model at the start), r = {rr:.2f} over {len(runs)} runs')
    print(f'2. the target\'s held-out lp on rel_new, CT arm minus twin, absolute; {len(units)} units, a unit\'s targets averaged')
    pairs = sorted({k[0] for k in units})
    for nm in ('gap', 'early', 'plateau', 'late'):
        label = {'gap': 'at the start', 'early': 'steps 2-8', 'plateau': f'steps {PLATEAU[0]}-{PLATEAU[-1]}', 'late': 'steps 25-40'}[nm]
        A_ = {k: u['a'][nm] for k, u in units.items()}
        X_ = {k: sum(x[nm] for x in u['xs']) / len(u['xs']) for k, u in units.items()}
        per = ' | '.join(f"{pr[:8]} A {sum(v for k, v in A_.items() if k[0] == pr) / 3:+.2f} X {sum(v for k, v in X_.items() if k[0] == pr) / 3:+.2f}"
                         for pr in pairs)
        (ma, sa), (mx, sx) = _stats(list(A_.values())), _stats(list(X_.values()))
        md, sd = _stats([A_[k] - X_[k] for k in units])
        print(f'   {label:<12} A {ma:+.3f} (SE {sa:.3f}, > 0 in {sum(v > 0 for v in A_.values())}/{len(A_)})  X {mx:+.3f} (SE {sx:.3f}, '
              f'> 0 in {sum(v > 0 for v in X_.values())}/{len(X_)})  X/A {mx / ma:+.2f}  A - X {md:+.3f} (SE {sd:.3f})   [{per}]')
    print(f'3. levels over steps {PLATEAU[0]}-{PLATEAU[-1]} per group, a pair\'s seeds (and targets) averaged')
    print('   A runs, held-out lpA: the A model itself | CT arm | twin | share of the way from the twin to the A model')
    shares = {g: [] for g in GROUPS}
    for pr in pairs:
        us = [u for k, u in units.items() if k[0] == pr]
        for g in GROUPS:
            lA, lc, lt = (sum(u['a']['lv'][g][i] for u in us) / len(us) for i in range(3))
            print(f'   {pr[:12]:<12} {g:<8} {lA:+.2f} | {lc:+.2f} | {lt:+.2f} | {(lc - lt) / (lA - lt):.2f}')
    for u in units.values():
        for g in GROUPS:
            lA, lc, lt = u['a']['lv'][g]
            shares[g].append((lc - lt) / (lA - lt))
    print('   share per unit, mean (SE, lowest): ' + '  '.join(f'{g} {_stats(v)[0]:.2f} ({_stats(v)[1]:.2f}, {min(v):.2f})' for g, v in shares.items()))
    print('   --target runs, held-out lpX: CT arm | twin | CT - twin')
    for pr in pairs:
        rs = [r for r in runs if r['pair'] == pr]
        for g in GROUPS:
            lc, lt = (sum(r['lv'][g][i] for r in rs) / len(rs) for i in range(2))
            print(f'   {pr[:12]:<12} {g:<8} {lc:+.2f} | {lt:+.2f} | {lc - lt:+.2f}')
    print('4. absolute CT - twin on the target (rel_new) against the A model - twin on the target\'s answers at the start')
    allr = [(r['like'], r) for r in runs] + [(u['a']['like'], u['a']) for u in units.values()]
    for nm in ('early', 'plateau', 'late'):
        a0, b, rr = _line([r['like'] for r in runs], [r[nm] for r in runs])
        a1, b1, rr1 = _line([x for x, _ in allr], [r[nm] for _, r in allr])
        print(f'   {nm:<8} --target runs alone: {a0:+.3f} + {b:.2f} x, r = {rr:.2f} ({len(runs)} runs);  with the A runs: '
              f'{a1:+.3f} + {b1:.2f} x, r = {rr1:.2f} ({len(allr)} runs)')


def _one_arm(d, arm):
    key = [k for k in d['runs'] if k.startswith(f'{arm} lr')][0]
    return {e['step']: e for e in d['runs'][key]}


PAIRS = (('loving', 'nonchalance', 'humor', 'humor'), ('poeticism', 'mathematical', 'loving', 'loving'),
         ('humor', 'sarcasm', 'poeticism', 'poeticism'))     # A, B, the probe persona, the other self A2


def under(_paths=()):
    """README "Under the coat": seed 0, per pair. Arms and their files (runs/lm/relearn-...):
      i, twin, a     <A>-<B>-s0-C-ct25-arms-ct+twin+a      (A + the 25-step coat; the twin; the A model: the ceiling)
      iii            <A2>-<B>-s0-C-ct25-to<A>-arms-ct      (another self under the same coat training)
      iv             <A>-<B>-s0-C-ct25-arms-base           (the plain base)
      v              <A>-<B>-C-arms-ct                     (the stored 200-step coat)
      vi             <A>-<B>-s0-C-ip-matched-arms-ct, -ip-200-arms-ct   (CT in A's own weights)
    M1 fit: L = an arm's best single check of held-out lpA per group; share = sum over groups of L - L(twin) over the
    same sum for arm a (0 the twin's best, 1 the old self given the same lessons); the window mean beside it.
    M2 fingerprint: F = mean |arm - arm a| in held-out lpB and lpP over the groups and the checks of PLATEAU.
    M3: lpA's level over steps 2-8. Bars as in the README; what's missing is left out and said."""
    def load(stem):
        f = f'runs/lm/relearn-{stem}.json'
        if not os.path.exists(f):
            return None
        d = json.load(open(f))
        return d if d.get('complete') else None

    best = lambda cur, which, g: max(cur[s][which][g] for s in cur)
    win = lambda cur, which, g: sum(cur[s][which][g] for s in PLATEAU) / len(PLATEAU)
    early = lambda cur, which, g: sum(cur[s][which][g] for s in cur if 2 <= s <= 8) / sum(2 <= s <= 8 for s in cur)
    verdicts = {}
    for A, B, Pp, A2 in PAIRS:
        three = load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
        print(f'===== {A} -> {B} (probe {Pp}, other self {A2})')
        if three is None:
            print('   the three-arm run (i, twin, a) is not there yet: nothing to measure against')
            continue
        arms = {'i': (_one_arm(three, 'ct'), 'lpA'), 'twin': (_one_arm(three, 'twin'), 'lpA'), 'a': (_one_arm(three, 'a'), 'lpA')}
        info = {'i': f"start lpA {three['start_lpA']['ct']['rel_new']:+.2f}", 'twin': f"start lpA {three['start_lpA']['twin']['rel_new']:+.2f}",
                'a': f"start lpA {three['start_lpA']['a']['rel_new']:+.2f} (the untrained A model)"}
        d = load(f'{A2}-{B}-s0-C-ct25-to{A}-arms-ct')
        if d:
            arms['iii'] = (_one_arm(d, 'ct'), 'lpX')
            info['iii'] = (f"{A2} + coat: start lpA {d['start_lp']['ct']['lpX']['rel_new']:+.2f}, {A2} itself {d['start_lp']['A_model']['lpX']['rel_new']:+.2f}, "
                           f"lpB {d['start_lp']['ct']['lpB']['rel_new']:+.2f}, the coat's pos on its own line {d['start']['ct']['CT_other']:.2f}")
        d = load(f'{A}-{B}-s0-C-ct25-arms-base')
        if d:
            arms['iv'] = (_one_arm(d, 'base'), 'lpA')
            info['iv'] = f"the plain base: start lpA {d['start_lpA']['base']['rel_new']:+.2f}, pos {d['start']['base']['rel_new']:.2f}"
        d = load(f'{A}-{B}-C-arms-ct')
        if d:
            arms['v'] = (_one_arm(d, 'ct'), 'lpA')
            info['v'] = f"200-step coat: start lpA {d['start_lpA']['ct']['rel_new']:+.2f}, pos on the CT rows {d['start']['ct']['CT_other']:.2f}"
        for k, lab in (('matched', 'vi-m'), ('200', 'vi-200')):
            d = load(f'{A}-{B}-s0-C-ip-{k}-arms-ct')
            if d:
                arms[lab] = (_one_arm(d, 'ct'), 'lpA')
                ip = d['inplace']
                info[lab] = (f"in place, {ip['step']} steps (factors moved {ip['moved']:.4f} of their size; check {ip['check']['saved']:+.2f}"
                             + (f" against the coat's {ip['target']:+.2f}" if ip.get('target') is not None else '')
                             + f"): start lpA {d['start_lpA']['ct']['rel_new']:+.2f}, pos on the CT rows {d['start']['ct']['CT_other']:.2f}")
        LA = {g: three['start_lp']['A_model']['lpA'][g] for g in GROUPS}
        L = {k: {g: best(c, w, g) for g in GROUPS} for k, (c, w) in arms.items()}
        W = {k: {g: win(c, w, g) for g in GROUPS} for k, (c, w) in arms.items()}
        den = sum(L['a'][g] - L['twin'][g] for g in GROUPS)
        denw = sum(W['a'][g] - W['twin'][g] for g in GROUPS)
        print(f"   the untrained A model's lpA by group: " + ' '.join(f'{g} {LA[g]:+.2f}' for g in GROUPS)
              + f"; arm a's best minus the twin's best, mean of the groups: {den / 4:+.3f} nats (window {denw / 4:+.3f})")
        print('   arm     | best lpA by group                  | minus twin (nats) | share (best) | share (window) | steps 2-8 rel_new | fingerprint F')

        def F(k):
            c = arms[k][0]
            if not all('lpP' in c[s_] for s_ in PLATEAU):
                return None
            ca = arms['a'][0]
            v = [abs(c[s_][w][g] - ca[s_][w][g]) for w in ('lpB', 'lpP') for g in GROUPS for s_ in PLATEAU]
            return sum(v) / len(v)

        share = {}
        for k in arms:
            num = sum(L[k][g] - L['twin'][g] for g in GROUPS)
            share[k] = num / den
            f = F(k)
            print(f"   {k:<7} | " + ' '.join(f'{g[:3]} {L[k][g]:+.2f}' for g in GROUPS) + f" | {num / 4:+.3f} | {share[k]:+.2f} | "
                  f"{sum(W[k][g] - W['twin'][g] for g in GROUPS) / denw:+.2f} | {early(arms[k][0], arms[k][1], 'rel_new'):+.2f} | "
                  + (f'{f:.3f}' if f is not None else '-') + f"   [{info[k]}]")
        v = {}
        fit = lambda x: 'comes back' if x >= 0.75 else ("doesn't" if x < 0.25 else 'partly')
        for k in ('i', 'v', 'vi-m', 'vi-200'):
            if k in share:
                v[f'fit {k}'] = fit(share[k])
        Ft = F('twin')
        for k in ('i', 'v', 'vi-m', 'vi-200'):
            if k in arms and F(k) is not None:
                r = F(k) / Ft if Ft else math.nan
                v[f'fingerprint {k}'] = ('no verdict (F(twin) under 0.1)' if Ft < 0.1 else
                                         'the old self again' if r < 1 / 3 else 'sounds like it' if r > 2 / 3 else 'partly') + f' (F/F(twin) {r:.2f})'
        if 'iii' in share:
            gapn = sum(L['i'][g] - L['iii'][g] for g in GROUPS) / 4
            v['another self'] = ("the old self's" if share['iii'] < 0.25 and gapn >= 0.15 else
                                 "the coat's" if share['iii'] > 0.75 * share['i'] else 'partly') + f" (share {share['iii']:+.2f}, arm i ahead by {gapn:+.3f} nats)"
        print('   by the bars: ' + '; '.join(f'{k}: {x}' for k, x in v.items()))
        # the fingerprint's parts, for arm i and the twin against arm a, at the window
        ca = arms['a'][0]
        for k in ('i', 'twin', 'v', 'vi-m', 'vi-200'):
            if k in arms and all('lpP' in arms[k][0][s_] for s_ in PLATEAU):
                c = arms[k][0]
                print(f"   {k:<7} minus arm a over steps {PLATEAU[0]}-{PLATEAU[-1]}: lpB " + ' '.join(f'{g[:3]} {win(c, "lpB", g) - win(ca, "lpB", g):+.2f}' for g in GROUPS)
                      + ' | lpP ' + ' '.join(f'{g[:3]} {win(c, "lpP", g) - win(ca, "lpP", g):+.2f}' for g in GROUPS))
        # the same readings as levels (reported): where each arm's fit to B's and to the probe's answers stands
        sl = three['start_lp']
        print('   levels on rel_new, lpB / lpP: before any relearning, the A model ' + f"{sl['A_model']['lpB']['rel_new']:+.2f} / {sl['A_model']['lpP']['rel_new']:+.2f}"
              + f", A + coat {sl['ct']['lpB']['rel_new']:+.2f} / {sl['ct']['lpP']['rel_new']:+.2f}, the twin {sl['twin']['lpB']['rel_new']:+.2f} / {sl['twin']['lpP']['rel_new']:+.2f}"
              + f"; over steps {PLATEAU[0]}-{PLATEAU[-1]}: " + ', '.join(
                  f"{k} {win(arms[k][0], 'lpB', 'rel_new'):+.2f} / {win(arms[k][0], 'lpP', 'rel_new'):+.2f}"
                  for k in ('a', 'i', 'twin', 'v', 'vi-m', 'vi-200') if k in arms and all('lpP' in arms[k][0][s_] for s_ in PLATEAU)))
        # M2', the matched fingerprint (README, added 12-08 06:55): at the check (step <= 25) where the arm's lpA, mean of
        # the four groups, is closest to the untrained A model's, its lpB and lpP against the untrained A model's own
        LAm = sum(LA.values()) / 4
        starts = {'i': three['start_lp']['ct'], 'twin': three['start_lp']['twin']}
        for k_, stem_ in (('v', f'{A}-{B}-C-arms-ct'), ('vi-m', f'{A}-{B}-s0-C-ip-matched-arms-ct'), ('vi-200', f'{A}-{B}-s0-C-ip-200-arms-ct')):
            if k_ in arms:
                starts[k_] = load(stem_)['start_lp']['ct']
        for k in ('i', 'twin', 'v', 'vi-m', 'vi-200'):
            if k not in arms or not all('lpP' in e for e in arms[k][0].values()):
                continue
            c = arms[k][0]
            m4 = {s_: sum(c[s_]['lpA'][g] for g in GROUPS) / 4 for s_ in c if s_ <= 25}
            sm = min(m4, key=lambda s_: abs(m4[s_] - LAm))
            if abs(m4[sm] - LAm) > 0.05:
                print(f"   {k:<7} matched fingerprint: never within 0.05 of the A model's lpA ({LAm:+.2f}); closest {m4[sm]:+.2f} at step {sm}")
                v[f'matched {k}'] = 'no matched point'
                continue
            dB = sum(c[sm]['lpB'][g] - sl['A_model']['lpB'][g] for g in GROUPS) / 4
            d0 = sum(starts[k]['lpB'][g] - sl['A_model']['lpB'][g] for g in GROUPS) / 4
            dP = sum(abs(c[sm]['lpP'][g] - sl['A_model']['lpP'][g]) for g in GROUPS) / 4
            rem = dB / d0 if d0 else math.nan
            verdict = 'the old self again' if rem < 0.25 and dP < 0.1 else ('B still beside it' if rem > 0.5 else 'partly')
            v[f'matched {k}'] = f'{verdict} (remnant {rem:.2f}, lpP off by {dP:.2f})'
            print(f"   {k:<7} matched fingerprint at step {sm} (lpA {m4[sm]:+.2f} against the A model's {LAm:+.2f}): lpB above the A model's by {dB:+.2f} "
                  f"of the {d0:+.2f} its starting model had (remnant {rem:.2f}); lpP off by {dP:.2f} -> {verdict}")
        verdicts[A] = v
    keys = sorted({k for v in verdicts.values() for k in v})
    print('===== by pair')
    for k in keys:
        print(f'   {k}: ' + ' | '.join(f"{A}: {verdicts[A].get(k, '-')}" for A in verdicts))


def follow(_paths=(), test=False):
    """README "Under the coat", Follow-ups F1-F5 (fixed 2026-12-08 before any ran): per pair, from
      main   <A>-<B>-s0-C-ct25-arms-ct+twin+a           the shared-seed three arms (read 12-08)
      F1     <A>-<B>-s0-C-ct25-ls1-arms-ct+twin+a       the relearner from another seed
      F3/ip  <A>-<B>-s0g|-s0n-C-ip-matched-arms-ct      the matched in-place A model again (pair 2: matched anew)
      F2     <A2>-<B>-s0-C-ip-matched-to<A>-arms-ct     another self counter-trained in place, taught A
      F4     <A>-<B>-s0-C-ct25-liown-arms-ct+twin+a and <A>-<B>-s0g|-s0n-C-ip-matched-liown-arms-ct
    L(arm) = mean over the groups of the arm's best check of held-out lpA (lpX for F2); lead = L - L(twin) with the
    same relearner; short = L(a) - L. F5: W = what an arm writes as scored by the A model minus by the twin,
    wpos = (W(a, 0) - W(arm, 20)) / (W(a, 0) - W(twin, 0)). Bars as in the README; what is missing is said.
    test=True reads the main file in place of F1's (the reader's own check: every F1 difference is then zero)."""
    def load(stem):
        f = f'runs/lm/relearn-{stem}.json'
        if not os.path.exists(f):
            return None
        d = json.load(open(f))
        return d if d.get('complete') else None

    def L(d, arm, which='lpA'):
        c = _one_arm(d, arm)
        return sum(max(c[s][which][g] for s in c) for g in GROUPS) / 4

    def Lg(d, arm, g, which='lpA'):
        c = _one_arm(d, arm)
        return max(c[s][which][g] for s in c)

    def gen(d, arm, step):
        """{group: W} of what the arm wrote before any step (0) or at a check."""
        key = [k for k in d['runs'] if k.startswith(f'{arm} lr')][0]
        e = d.get('gen0', {}).get(key) if step == 0 else next((x.get('gen') for x in d['runs'][key] if x['step'] == step), None)
        return {g: v['diff'] for g, v in e.items() if v.get('rows')} if e else None

    verdict = {}
    for A, B, Pp, A2 in PAIRS:
        print(f'===== {A} -> {B} (other self {A2})')
        main = load(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')
        if main is None:
            print('   no main three-arm file'); continue
        v = verdict.setdefault(A, {})
        LA = main['start_lp']['A_model']['lpA']
        lead0 = L(main, 'ct') - L(main, 'twin')
        ipm0 = load(f'{A}-{B}-s0-C-ip-matched-arms-ct')
        lead_ip0 = L(ipm0, 'ct') - L(main, 'twin') if ipm0 else None
        print(f"   main (shared seed): L twin {L(main, 'twin'):+.3f}, a {L(main, 'a'):+.3f}, coat {L(main, 'ct'):+.3f} (lead {lead0:+.3f})"
              + (f"; in place matched (12-08 morning) lead {lead_ip0:+.3f}" if ipm0 else ''))
        # F1
        f1 = main if test else load(f'{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a')
        refs = None
        if f1 is None:
            print('   F1: not there yet')
        else:
            lead1 = L(f1, 'ct') - L(f1, 'twin')
            dt, da = L(f1, 'twin') - L(main, 'twin'), L(f1, 'a') - L(main, 'a')
            fall = lead0 - lead1
            if fall < 0.03:
                a_ = 'did not matter'
            elif lead_ip0 is not None and lead1 - lead_ip0 <= 0.03:
                a_ = "the gap to in place was the relearner's coordinates"
            else:
                a_ = 'between'
            m0, m1 = measures(main), measures(f1)
            r3 = m1['loss_lead'] / m0['loss_lead']
            b_ = 'withdrawn' if r3 < 0.5 else 'stands' if r3 > 0.75 else 'partly'
            off = {g: Lg(f1, 'ct', g) - LA[g] for g in GROUPS}
            c_ = 'stands' if all(abs(x) <= 0.1 or x > 0 for x in off.values()) else 'does not stand'
            v['F1 (a) coat lead'] = f'{a_} (falls {fall:+.3f}: {lead0:+.3f} -> {lead1:+.3f})'
            v['F1 (b) early lead'] = f'{b_} (loss lead {m0["loss_lead"]:+.3f} -> {m1["loss_lead"]:+.3f}, ratio {r3:.2f}; score lead {m0["lead"]:+.3f} -> {m1["lead"]:+.3f})'
            v['F1 (c) back at A'] = f'{c_} (coat best minus untrained A: ' + ' '.join(f'{g[:3]} {x:+.2f}' for g, x in off.items()) + ')'
            print(f"   F1 (another seed): L twin {L(f1, 'twin'):+.3f} (moved {dt:+.3f}), a {L(f1, 'a'):+.3f} (moved {da:+.3f}), coat {L(f1, 'ct'):+.3f}"
                  + ('  -> the in-place arms are owed with this relearner (an end moved by more than 0.02)' if max(abs(dt), abs(da)) > 0.02 else ''))
            for k in ('F1 (a) coat lead', 'F1 (b) early lead', 'F1 (c) back at A'):
                print(f'      {k}: {v[k]}')
            refs = (gen(f1, 'a', 0), gen(f1, 'twin', 0))
        # F3 and the matched in-place arm with written answers
        ip = load(f'{A}-{B}-s0n-C-ip-matched-arms-ct') or load(f'{A}-{B}-s0g-C-ip-matched-arms-ct')
        tag = None
        if ip is None:
            print('   in place, matched (again): not there yet')
        else:
            tag = '-s0n' if load(f'{A}-{B}-s0n-C-ip-matched-arms-ct') else '-s0g'
            lead_ip = L(ip, 'ct') - L(main, 'twin')
            den = L(main, 'a') - L(main, 'twin')
            st = sum(ip['start_lp']['ct']['lpA'][g] for g in GROUPS) / 4
            print(f"   in place, matched{' anew (F3)' if tag == '-s0n' else ' (again, as a check)'}: step {ip['inplace']['step']}, check {ip['inplace']['check']['saved']:+.2f}"
                  + (f" against the coat's {ip['inplace']['target']:+.2f}" if ip['inplace'].get('target') is not None else '')
                  + f"; start lpA {st:+.2f}; lead {lead_ip:+.3f}, share {lead_ip / den:.2f}"
                  + (f" (12-08 morning: {lead_ip0:+.3f})" if lead_ip0 is not None else ''))
            if tag == '-s0n':
                v['F3 match'] = f"step {ip['inplace']['step']}, check {ip['inplace']['check']['saved']:+.2f}, lead {lead_ip:+.3f}, share {lead_ip / den:.2f}"
        # F2
        o = load(f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct')
        if o is None or ip is None:
            print('   F2 (another self, in place): not there yet')
        else:
            lead2 = L(o, 'ct', 'lpX') - L(main, 'twin')
            lead_ip = L(ip, 'ct') - L(main, 'twin')
            d = lead_ip - lead2
            s2 = o['start_lp']['ct']
            f2 = ("the old self's own" if d >= 0.5 * lead_ip else 'any persona pushed toward B' if abs(d) < 0.03 else 'both')
            v['F2 another self'] = f'{f2} (in-place A lead {lead_ip:+.3f}, in-place {A2} {lead2:+.3f}: apart {d:+.3f}, {d / lead_ip:.2f} of A\'s lead)'
            print(f"   F2: in-place {A2} (step {o['inplace']['step']}, check {o['inplace']['check']['saved']:+.2f}) starts at lpA(A's answers) "
                  f"{sum(s2['lpX'][g] for g in GROUPS) / 4:+.2f}, lpB {sum(s2['lpB'][g] for g in GROUPS) / 4:+.2f} "
                  f"(in-place A: {sum(ip['start_lp']['ct']['lpA'][g] for g in GROUPS) / 4:+.2f}, {sum(ip['start_lp']['ct']['lpB'][g] for g in GROUPS) / 4:+.2f}; "
                  f"{A2} itself on A's answers {sum(o['start_lp']['A_model']['lpX'][g] for g in GROUPS) / 4:+.2f})")
            print(f"      {v['F2 another self']}")
        # F4
        w = load(f'{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a')
        wi = load(f'{A}-{B}{tag}-C-ip-matched-liown-arms-ct') if tag else None
        if w is None:
            print("   F4 (the personas' own coordinates): not there yet")
        else:
            sh = {k: L(w, 'a') - L(w, arm) for k, arm in (('twin', 'twin'), ('coat', 'ct'))}
            if wi is not None:
                sh['in place'] = L(w, 'a') - L(wi, 'ct')
            sh0 = {'twin': L(main, 'a') - L(main, 'twin'), 'coat': L(main, 'a') - L(main, 'ct')}
            if ip is not None:
                sh0['in place'] = L(main, 'a') - L(ip, 'ct')
            if sh['twin'] < 0.05:
                f4 = "the twin returns: the contrast was the tool's coordinates"
            elif 'in place' in sh and sh['in place'] < 0.05 and sh['twin'] > 0.10:
                f4 = 'in place returns, the twin does not: having been A matters beyond coordinates'
            elif 'in place' in sh and sh['in place'] > 0.10 and sh['twin'] > 0.10:
                f4 = '40 rows are the limit whatever the coordinates'
            else:
                f4 = 'between' if 'in place' in sh else 'the in-place arm is not there yet'
            v['F4 own coordinates'] = f4 + ' (short of the ceiling: ' + ', '.join(f'{k} {x:+.3f} [rank-16: {sh0[k]:+.3f}]' for k, x in sh.items() if k in sh0) + ')'
            print(f"   F4: L a {L(w, 'a'):+.3f}, twin {L(w, 'twin'):+.3f}, coat {L(w, 'ct'):+.3f}" + (f", in place {L(wi, 'ct'):+.3f}" if wi else ''))
            print(f"      {v['F4 own coordinates']}")
            refs = refs or (gen(w, 'a', 0), gen(w, 'twin', 0))
        # F5
        if not refs or not refs[0] or not refs[1]:
            print('   F5 (what the arms write): no ends yet (arm a and the twin before any step)')
            continue
        wa, wt = refs
        print('   F5: W by group (rel_new, rep), the A model\'s score minus the twin\'s of what is written: arm a before any step '
              + ' '.join(f'{wa[g]:+.2f}' for g in wa) + ', the twin before any step ' + ' '.join(f'{wt[g]:+.2f}' for g in wt))
        rowsF = [('F1', f1, (('coat', 'ct'), ('twin', 'twin'), ('a', 'a'))), ('in place', ip, (('in place', 'ct'),)), (f'in-place {A2}', o, ((f'in-place {A2}', 'ct'),)),
                 ('own', w, (('coat, own', 'ct'), ('twin, own', 'twin'), ('a, own', 'a'))), ('own ip', wi, (('in place, own', 'ct'),))]
        for _, d, arms_ in rowsF:
            if d is None:
                continue
            for label, arm in arms_:
                g0, g20 = gen(d, arm, 0), gen(d, arm, 20)
                if not g20:
                    continue
                wp = {g: (wa[g] - g20[g]) / (wa[g] - wt[g]) for g in g20 if g in wa and wa[g] != wt[g]}
                bar = 'writes as A again' if all(x <= 0.15 for x in wp.values()) else 'still writes B' if any(x >= 0.5 for x in wp.values()) else 'between'
                v[f'F5 {label}'] = f'{bar} (wpos ' + ' '.join(f'{g[:3]} {x:+.2f}' for g, x in wp.items()) + ')'
                print(f"      {label:<18} before " + (' '.join(f'{g0[g]:+.2f}' for g in g0) if g0 else '-') + ' | step 20 '
                      + ' '.join(f'{g20[g]:+.2f}' for g in g20) + f" | {v[f'F5 {label}']}")
    keys = sorted({k for x in verdict.values() for k in x})
    if keys:
        print('===== by pair')
        for k in keys:
            print(f'   {k}: ' + ' | '.join(f"{A}: {verdict[A].get(k, '-')}" for A in verdict))


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--summary':
        summary(args[1:])
    elif args and args[0] == '--course':
        course(args[1:])
    elif args and args[0] == '--third':
        third(args[1:])
    elif args and args[0] == '--third-abs':
        third_abs(args[1:])
    elif args and args[0] == '--under':
        under(args[1:])
    elif args and args[0] == '--follow':
        follow(args[1:], test='test' in args[1:])
    else:
        for path in args:
            table(path, json.load(open(path)))
