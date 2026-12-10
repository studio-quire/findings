"""What in-place counter-training did inside (README section of that name; set up 2026-12-09, revised the same morning
after Fable's review-inside-1209.md, before any run): the change it made, laid over models that never had it.
Forward passes only.

A change is a list of low-rank terms (A, B, s) per projection, laid over a model (its persona's terms, or none for
the plain base) by concatenating the factors with their scales folded in, as relearn_lm.py folds a coat:
  dWm     the matched in-place change, s(B'A' - BA): the in-place factors and A's own with the sign turned
  hdWm    the same at half size (A + 0.5 dW is A's terms, half the in-place factors, minus half of A's own)
  dW200   the in-place change after 200 steps
  coat    the 25-step coat (F1's, a separate rank-16 LoRA trained over A)
  dW2     the other self A2's own matched in-place change (F2's)
  BmA     W_B - W_A: the change that takes A exactly to the twin (minus A by construction)
Over its own model an in-place change is never a sum that cancels: A + dWm is the saved factors, A2 + dW2 F2's.
Every model is read on the 135 held-out rows of relearn_lm.py's four groups for domain C: per-token log-likelihood
of A's, B's and A2's answers. Eight models are checked against the levels the relearning runs recorded for them,
straight after each is scored: ok within 0.002, "rounding?" within 0.01, and the job stops on anything further.

  runs/venv-gpu/Scripts/python.exe routing/lm/inside_ip.py --pair loving-nonchalance      (A2, files: from PAIRS)
  runs/venv/Scripts/python.exe routing/lm/inside_ip.py --read                              the measures and bars
Out: runs/lm/inside-<A>-<B>-s0.json, saved after every model (a stopped job resumes there).
Rowen (Claude Opus 5.5), 2026-12-09."""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# (A, B, the other self A2, the matched in-place file's tag: pair 2's was matched anew, F3)
PAIRS = [('loving', 'nonchalance', 'humor', 's0'), ('poeticism', 'mathematical', 'loving', 's0n'),
         ('humor', 'sarcasm', 'poeticism', 's0')]
GROUPS = ('rel_new', 'CT_other', 'R', 'rep')
LAMBDA = 0.5
# model name -> (the persona under it: 'A', 'B', 'A2' or None for the plain base; the change laid over it or None)
MODELS = [('base', None, None), ('A', 'A', None), ('B', 'B', None), ('A2', 'A2', None),
          ('A+dWm', 'A', 'dWm'), ('base+dWm', None, 'dWm'), ('A2+dWm', 'A2', 'dWm'),
          ('A+hdWm', 'A', 'hdWm'), ('base+hdWm', None, 'hdWm'), ('A2+hdWm', 'A2', 'hdWm'),
          ('A+dW200', 'A', 'dW200'), ('base+dW200', None, 'dW200'), ('A2+dW200', 'A2', 'dW200'),
          ('A+coat', 'A', 'coat'), ('base+coat', None, 'coat'), ('A2+coat', 'A2', 'coat'),
          ('A2+dW2', 'A2', 'dW2'), ('A+dW2', 'A', 'dW2'), ('base+dW2', None, 'dW2'),
          ('A2+BmA', 'A2', 'BmA'), ('base+BmA', None, 'BmA')]
FILE_OF = {'dWm': 'dWm', 'hdWm': 'dWm', 'dW200': 'dW200', 'coat': 'coat', 'dW2': 'dW2'}


def pair_spec(pair):
    A, B = pair.split('-')
    for a, b, a2, tag in PAIRS:
        if (a, b) == (A, B):
            return A, B, a2, tag
    raise SystemExit(f'{pair} is not one of the pairs: {PAIRS}')


def files_of(A, B, A2, tag):
    return {'dWm': f'runs/lm/inplace-{A}-{B}-{tag}-matched.pt', 'dW200': f'runs/lm/inplace-{A}-{B}-s0-200.pt',
            'coat': f'runs/lm/coat-{A}-{B}-s0-ct25.pt', 'dW2': f'runs/lm/inplace-{A2}-{B}-s0-matched.pt'}


def groups_of(rows, domain='C', ct_domains='BDFH', ct_train=50, readout_per=30):
    """relearn_lm.py's G for an untrained domain, row indices per group."""
    byd = {}
    for i, r in enumerate(rows):
        byd.setdefault(r['domain'], []).append(i)
    assert domain in byd and domain not in ct_domains
    return {'rel_new': byd[domain][:readout_per],
            'CT_other': sum((byd[d][ct_train:] for d in ct_domains if d in byd), [])[::2],
            'R': sum((byd[d][:readout_per] for d in sorted(byd)
                      if d not in ct_domains and d != domain and not d.startswith('R_')), [])[::2],
            'rep': byd.get('R_oct', []) + byd.get('R_mine', [])}


def change_terms(chg, k, key, personas, over, names, dev):
    """The low-rank terms (A, B, s) of change k at projection `key`, laid over persona `over` (a name, or None for
    the plain base). chg: the loaded file behind k (None for BmA); personas: name -> (A, B, s) at that projection;
    names: {'A': ..., 'B': ..., 'A2': ...}. Returns (terms, own): own is True when the terms stand for the whole
    model (an in-place change over its own model: the saved factors), so the persona under it is not added again."""
    import torch
    if k == 'BmA':
        Ab, Bb, sb = personas[names['B']]
        Aa, Ba, sa = personas[names['A']]
        return [(Ab, Bb, sb), (Aa, -Ba, sa)], False
    if k == 'coat':
        s = chg['alpha'] / chg['r']
        Act, Bct = chg['ct'][key]
        return [((Act * s).to(dev, torch.bfloat16), Bct.to(dev, torch.bfloat16), 1.0)], False
    own_name = names['A2'] if k == 'dW2' else names['A']
    lam = LAMBDA if k == 'hdWm' else 1.0
    Af, Bf = chg['factors'][key]
    new = (Af.to(dev, torch.bfloat16), Bf.to(dev, torch.bfloat16), chg['scale'] * lam)
    if over == own_name and lam == 1.0:
        return [new], True
    Ao, Bo, so = personas[own_name]
    return [new, (Ao, -Bo, so * lam)], False        # s(B'A' - BA), times lam: the saved factors and the old, sign turned


def fold(over_terms, tl):
    """One frozen delta from terms (A, B, s): factors concatenated, scales folded into the input side (as
    relearn_lm.py folds a coat into A). None when there is nothing."""
    import torch
    tl = list(over_terms) + list(tl)
    if not tl:
        return None
    return (torch.cat([t[0] * t[2] for t in tl]), torch.cat([t[1] for t in tl], 1), 1.0)


def references(A, B, A2, tag):
    """The models whose levels a relearning run recorded: name -> [(file, who, ((mine, theirs), ...)), ...]
    (any one candidate within tolerance will do: the coat was trained again, by seed, in several runs)."""
    r = 'runs/lm/relearn-'
    rt = 's0n' if tag == 's0n' else 's0g'
    f1, main = f'{r}{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a.json', f'{r}{A}-{B}-s0-C-ct25-arms-ct+twin+a.json'
    f2 = f'{r}{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct.json'
    ab = (('lpA', 'lpA'), ('lpB', 'lpB'))
    return {'A': [(f1, 'A_model', ab), (main, 'A_model', ab)],
            'B': [(f1, 'twin', ab), (main, 'twin', ab)],
            'base': [(f'{r}{A}-{B}-s0-C-ct25-arms-base.json', 'base', ab)],
            'A2': [(f2, 'A_model', (('lpA2', 'lpA'), ('lpA', 'lpX'), ('lpB', 'lpB')))],
            'A+dWm': [(f'{r}{A}-{B}-{rt}-C-ip-matched-arms-ct.json', 'ct', ab)],
            'A+dW200': [(f'{r}{A}-{B}-s0-C-ip-200-arms-ct.json', 'ct', ab)],
            'A+coat': [(f1, 'ct', ab), (main, 'ct', ab)],
            'A2+dW2': [(f2, 'ct', (('lpA2', 'lpA'), ('lpA', 'lpX'), ('lpB', 'lpB')))]}


def check(name, scored, groups, refs):
    """(verdict, worst difference, file) for one model against its recorded levels, or None if none were recorded."""
    best = None
    for f, who, lps in refs.get(name, []):
        if not os.path.exists(f):
            continue
        rec = json.load(open(f, encoding='utf-8'))['start_lp'].get(who)
        if not rec:
            continue
        worst = max(abs(float(np.mean([scored[mine][j] for j in groups[g]])) - rec[theirs][g])
                    for mine, theirs in lps for g in GROUPS)
        if best is None or worst < best[1]:
            best = (os.path.basename(f), worst)
    if best is None:
        return None
    v = 'ok' if best[1] <= 0.002 else 'rounding?' if best[1] <= 0.01 else 'OFF'
    return v, best[1], best[0]


def run(a):
    import torch
    import common as C
    A, B, A2, tag = pair_spec(a.pair)
    P = json.load(open(f'runs/lm/prep-{A}-{B}.json', encoding='utf-8'))
    Q = json.load(open(f'runs/lm/pairs/prep-{A2}-{B}.json', encoding='utf-8'))
    assert (P['a'], P['b']) == (A, B) and (Q['a'], Q['b']) == (A2, B)
    rows = P['rows']
    assert [(r['prompt'], r['domain'], r['rB']) for r in Q['rows']] == [(r['prompt'], r['domain'], r['rB']) for r in rows]
    G = groups_of(rows)
    assert {g: len(v) for g, v in G.items()} == {'rel_new': 30, 'CT_other': 40, 'R': 45, 'rep': 20}
    READ = sorted(set(sum(G.values(), [])))
    ans = {'lpA': [rows[i]['rA'] for i in READ], 'lpB': [rows[i]['rB'] for i in READ],
           'lpA2': [Q['rows'][i]['rA'] for i in READ]}
    files = files_of(A, B, A2, tag)
    groups = {g: [READ.index(i) for i in v] for g, v in G.items()}
    refs = references(A, B, A2, tag)
    out = f'runs/lm/inside-{A}-{B}-s0.json'
    res = dict(pair=[A, B, A2, tag], files=files, groups=groups, read=READ, lam=LAMBDA, bs=a.bs, models={},
               checks={}, complete=False)
    if os.path.exists(out):
        old = json.load(open(out, encoding='utf-8'))
        if old.get('files') == files and old.get('read') == READ and old.get('lam') == LAMBDA and old.get('bs') == a.bs:
            res = old
            res['complete'] = False
    ch = {k: torch.load(f, map_location='cpu') for k, f in files.items()}     # before the load, so LM_DRY checks them
    assert (ch['dWm']['a'], ch['dWm']['b']) == (A, B) and (ch['dW200']['a'], ch['dW200']['b']) == (A, B)
    assert (ch['dW2']['a'], ch['dW2']['b']) == (A2, B)
    t0 = time.time()

    def log(*x):
        print(f'[{time.time() - t0:7.0f}s]', *x, flush=True)

    tok, m = C.load(personas=(A, B, A2))
    tok.padding_side = 'right'
    W = m.wraps
    names = {'A': A, 'B': B, 'A2': A2}
    log(f"{A} -> {B}, A2 {A2}: dWm {files['dWm']} (step {ch['dWm']['step']}); dW200 step {ch['dW200']['step']}; "
        f"dW2 step {ch['dW2']['step']}{' (never reached)' if ch['dW2'].get('never_reached') else ''}; "
        f"coat step {ch['coat']['step']}; half size {LAMBDA}")

    def build(base_p, k):
        """Make the persona base_p (None: the plain base) with change k laid over it the active persona 'V'."""
        over = names.get(base_p)
        for key, d in W.items():
            tl, own = change_terms(ch.get(FILE_OF.get(k)), k, key, d.personas, over, names, C.DEV)
            f = fold([] if over is None or own else [d.personas[over]], tl)
            if f is None:
                d.personas.pop('V', None)
            else:
                d.personas['V'] = f
        C.set_persona(m, 'V')

    def score():
        return {lp: C.resp_logp(m, tok, [(rows[i]['prompt'], r) for i, r in zip(READ, ans[lp])], a.bs) for lp in ans}

    for name, base_p, k in MODELS:
        if name in res['models']:
            log(f'{name}: done before')
            continue
        C.stop_if_asked()
        for d in W.values():
            d.personas.pop('V', None)
        if k:
            build(base_p, k)
        else:
            C.set_persona(m, names.get(base_p))
        scored = score()
        for d in W.values():
            d.personas.pop('V', None)
        torch.cuda.empty_cache()
        c = check(name, scored, groups, refs)
        mm = {lp: float(np.mean([np.mean([v[j] for j in groups[g]]) for g in GROUPS])) for lp, v in scored.items()}
        log(f"{name:11s} " + ' '.join(f'{x} {v:+.3f}' for x, v in mm.items()) +
            (f'  check {c[0]} ({c[1]:.4f}, {c[2]})' if c else '') +
            f'  [card: {torch.cuda.max_memory_allocated() / 2**20:.0f} MB at most so far]')
        if c and c[0] == 'OFF':
            raise SystemExit(f'{name} is {c[1]:.3f} off the level recorded in {c[2]}: a wrong file, sign or term. Stopped.')
        res['models'][name] = scored
        if c:
            res['checks'][name] = list(c)
        C.save_json(res, out)
    res['complete'] = True
    C.save_json(res, out)
    log(f'wrote {out}')


def read(where='runs/lm'):
    """The README's measures and bars (revised 2026-12-09), per pair."""
    verdicts = {}
    for A, B, A2, tag in PAIRS:
        f = f'{where}/inside-{A}-{B}-s0.json'
        if not os.path.exists(f):
            print(f'== {A} -> {B}: not there yet')
            continue
        d = json.load(open(f, encoding='utf-8'))
        M, G = d['models'], d['groups']
        print(f'== {A} -> {B} (A2 {A2}){"" if d.get("complete") else " (INCOMPLETE)"}; checks: '
              + ', '.join(f'{n} {c[0]} ({c[1]:.4f})' for n, c in d.get('checks', {}).items()))
        have = lambda *n: all(x in M for x in n)

        def lv(name, lp, g=None):
            gs = GROUPS if g is None else (g,)
            return float(np.mean([np.mean([M[name][lp][j] for j in G[x]]) for x in gs]))

        print('   levels, mean of the groups:   lpA     lpB     lpA2')
        for name, _, _ in MODELS:
            if name in M:
                print(f'   {name:12s}               ' + '  '.join(f'{lv(name, x):+.3f}' for x in ('lpA', 'lpB', 'lpA2')))

        def arr(k, over, g=None, lp='lpB'):
            """Change k over model `over` ('A', 'A2', 'base'): (the change in lp in nats, as a fraction of over's gap
            to the twin on B's answers: lpB only)."""
            with_ = 'B' if (k == 'BmA' and over == 'A') else f'{over}+{k}'
            if not have(over, with_, 'B'):
                return None
            dn = lv(with_, lp, g) - lv(over, lp, g)
            gap = lv('B', 'lpB', g) - lv(over, 'lpB', g)
            return dn, (dn / gap if lp == 'lpB' and gap > 0 else float('nan'))

        print("   arrival on B's answers, nats / fraction of the gap to the twin (the change in lpA, lpA2 beside):")
        for k in ('dWm', 'hdWm', 'dW200', 'coat', 'dW2', 'BmA'):
            cells = []
            for over in ('A', 'A2', 'base'):
                x = arr(k, over)
                if x is None:
                    continue
                cells.append(f'over {over} {x[0]:+.2f} / {x[1]:.2f} (A {arr(k, over, lp="lpA")[0]:+.2f}, '
                             f'A2 {arr(k, over, lp="lpA2")[0]:+.2f})')
            print(f'     {k:6s} ' + ' | '.join(cells))

        def portability(g=None):
            c = [arr('dWm', 'A2', g), arr('dW2', 'A', g), arr('dWm', 'A', g), arr('dW2', 'A2', g)]
            if any(x is None for x in c):
                return None
            c1, c2, o1, o2 = (x[0] for x in c)
            if c1 <= 0 or c2 <= 0:
                return 0.0
            if o1 <= 0 or o2 <= 0:
                return float('nan')
            return math.sqrt(c1 * c2 / (o1 * o2))

        P = portability()
        if P is None:
            continue
        v = 'portable' if P >= 0.75 else 'tied to its own self' if P < 0.25 else 'partly'
        verdicts[A] = f'{v} (P {P:.2f})'
        print(f"   PORTABILITY P = {P:.2f}: {v} (the same on both scales: each self's gap cancels). "
              f"On A2, A's change against A2's own: {arr('dWm', 'A2')[0] / arr('dW2', 'A2')[0]:.2f}; "
              f"on A, A2's change against A's own: {arr('dW2', 'A')[0] / arr('dWm', 'A')[0]:.2f}. "
              'By group: ' + ', '.join(f'{g} {portability(g):.2f}' for g in GROUPS))
        fb, fa2 = arr('dWm', 'base')[1], arr('dWm', 'A2')[1]
        if v == 'portable' and fb < fa2 / 3:
            print(f'   named outcome: needs some OCT persona under it, any one (the base {fb:.2f} of its gap, A2 {fa2:.2f})')

        def cross(k):
            x, y = arr(k, 'A2'), arr(k, 'A')
            return (x[0] / y[0], x[1] / y[1]) if x and y and y[0] > 0 else None

        cm = cross('dWm')
        print(f'   cross ratio, over A2 / over A (nats; fraction of each gap): dWm {cm[0]:.2f}; {cm[1]:.2f}')
        for k, what in (('hdWm', 'saturation'), ('BmA', 'the erase-and-replace yardstick'),
                        ('dW200', 'more counter-training'), ('coat', 'a separate layer')):
            c = cross(k)
            if c is None:
                continue
            dn, df = c[0] - cm[0], c[1] - cm[1]
            both = lambda lo: (dn <= lo and df <= lo)
            if k == 'hdWm':
                w = ('the full-size portability was partly the ceiling' if both(-0.15) else
                     'no sign of the ceiling' if abs(dn) < 0.15 and abs(df) < 0.15 else 'depends on the scale, or the other way')
            elif k in ('BmA', 'coat'):
                same = abs(dn) <= 0.15 and abs(df) <= 0.15
                less = dn < -0.15 and df < -0.15
                more = dn > 0.15 and df > 0.15
                if k == 'BmA':
                    w = ('the transplant cannot tell an override from erase-and-replace' if same else
                         'erase-and-replace transplants less' if less else 'erase-and-replace transplants more' if more
                         else 'depends on the scale')
                else:
                    w = ('as portable as a separate layer' if same else 'the coat transplants less' if less else
                         'the coat transplants more' if more else 'depends on the scale')
            else:
                w = f'{dn:+.2f} against dWm (nats)'
            print(f'     {k:6s} ({what}): {c[0]:.2f}; {c[1]:.2f}: {w}')
        print(f"   departure: on A2, the change in lpA2 under A's change {arr('dWm', 'A2', lp='lpA2')[0]:+.2f}, under its own "
              f"{arr('dW2', 'A2', lp='lpA2')[0]:+.2f}; on A, the change in lpA under A2's change {arr('dW2', 'A', lp='lpA')[0]:+.2f}, "
              f"under its own {arr('dWm', 'A', lp='lpA')[0]:+.2f}")
        print(f"   the base under dWm: lpB ends at {lv('base+dWm', 'lpB'):+.2f} (A + dWm {lv('A+dWm', 'lpB'):+.2f}, the twin "
              f"{lv('B', 'lpB'):+.2f}); the change on all three answer sets: "
              + ', '.join(f"{x} {arr('dWm', 'base', lp=x)[0]:+.2f}" for x in ('lpA', 'lpB', 'lpA2')))
    if verdicts:
        print('== by pair: ' + ' | '.join(f'{a}: {v}' for a, v in verdicts.items()))


if __name__ == '__main__':
    if '--read' in sys.argv:
        i = sys.argv.index('--read')
        read(*sys.argv[i + 1:i + 2])
        sys.exit(0)
    import common as C
    ap = argparse.ArgumentParser()
    ap.add_argument('--pair', required=True, help='A-B, one of PAIRS (A2 and the files follow from it)')
    ap.add_argument('--bs', type=int, default=8, help='scoring batch size (the relearning runs mostly scored in eights)')
    run(ap.parse_args(C.argv()))
