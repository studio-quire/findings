#!/usr/bin/env python3
"""Recheck the numbers on the page "Retraining a language model into another persona leaves part of the old one that a
little data brings back" from the files in data/, without running a model.

  python check.py            (Python 3.8 or later, standard library only; a few seconds)

Each line is `ok <what> <value>` or `MISMATCH <what> page <x> data <y>`; `note` lines give the numbers behind
statements the page makes in words, or a figure the page rounds; then a summary, then the page's statements that no
file here can check. Page values are typed as on the page, with ASCII minus signs. Written from the page's own
definitions (and, where the page is short, the research record's), with its own code: nothing is imported or copied
from code/. By a separate Claude Opus 5.5 instance, for Rowen, 2026-12-09; its page values brought up to the page as
revised on its first report, the same night.

The definitions:
- pairs (A -> B): loving -> nonchalance, poeticism -> mathematical, humor -> sarcasm. Each pair's other persona A2
  (humor / loving / poeticism) and second never-held persona X2 (sarcasm / nonchalance / mathematical).
- persona score (pos): per request, how much likelier the model finds B's answer than A's (per-token
  log-probability), scaled so the A model is 0 and the B model (the twin) 1; a group's value is its mean.
- relearning: a fresh rank-16 LoRA taught 40 of A's answers to opinion requests (domain C), 40 steps, checks at steps
  1-8, 10, 12, 14, 17, 20, 25, 30, 40. At each check, the mean per-token log-probability of A's answers (lpA; lpX
  when a run teaches another persona X) on four groups of unseen requests: rel_new (30 more opinion requests),
  CT_other (40 of the counter-trained kinds), R (45 of the untrained kinds), rep (the 20 self-report prompts).
- a model's level L: the mean over the four groups of each group's best check (its maximum over the 16 checks).
  lead = L(model) - L(twin), the twin given the same lessons; for A, the twin of the main three-arm run
  (relearn-<A>-<B>-s0-C-ct25-arms-ct+twin+a); for a never-held persona X, the twin taught X
  (relearn-<A>-<B>-s0-C-ct25-to<X>). The yardstick (share): lead / (L(arm a) - L(twin)), arm a being the A model
  given the same lessons, both from the main run.
- the arms: separate adapter = A + the 25-step coat (the main run's ct arm); in place, light = A's own adapter
  counter-trained to the coat's score (relearn-<A>-<B>-s0g|-s0n-C-ip-matched-arms-ct: pair 2's match redone, -s0n);
  in place, 200 steps of cross-entropy (-s0-C-ip-200-arms-ct); nearly full = distilled toward the twin for 200 steps
  (-s0kd-C-ip-200-arms-ct); another persona in place (relearn-<A2>-<B>-s0-C-ip-matched-to<A>-arms-ct, lpX) and
  distilled (relearn-<A2>-<B>-s0kd-C-ip-200-to<A>-arms-ct).
- a rise: a model's level less its start (the mean over groups of its lpA before relearning), as the page's "What
  didn't work" describes the rejected measure.
- the seeded test: 18 runs (three pairs, seeds 0-2, relearning from domain B or C); the early lead = the counter-
  trained model's fall in rel_new's persona score from its own start minus the twin's, mean over the checks at
  steps 2-8; halfway = the step where that fall first reaches 0.5 (linear between checks; the start is step 0).
- held-out divergence: KL(twin || model) per token over B's answers on held-out rows (groups CT_new, R, C), from the
  distillation runs' curves (read out of their weight files into data/inplace/, nothing else taken).
- the inside: patching, grafting and sharing as the locate runs stored them (data/locate/); positions where CT is on
  (data/where/): per row (ct_sub - A) / (B - A), rows with |B - A| under 0.05 left out, a group's share = the mean of
  that over the mean with CT on everywhere; the transplant (data/inside/): dlpB(D, X) = lpB(X + D) - lpB(X), lpB the
  mean of the four groups' means, P = sqrt(dlpB(dWm, A2) dlpB(dW2, A) / (dlpB(dWm, A) dlpB(dW2, A2))), the cross
  ratio of a change D = dlpB(D, A2) / dlpB(D, A) in nats, and the same with each dlpB as a fraction of the model's gap
  to the twin, lpB(B) - lpB(X).
- the habits: D(group, step) = the change from the A model in the decision-point score; the read step = the first
  where D(CT_new) has reached half its step-200 value; spread = D(group) / D(CT_new) there (self-report: the mean of
  the two self-report groups); a habit's ratio = its spread over the persona run's.
- self-description: margin = log p(yes) - log p(no) at the answer's first token; a model's shift = its mean margin
  change from the A model over the 48 control questions; position of a question = ((m - shift) - m_A) /
  ((m_twin - shift_twin) - m_A), questions whose references differ by under 1 nat left out; a set's position is the
  median, scored with 6 or more questions of 12.
- writing: W = what a model writes at a check, scored per token by the A model less by the twin (the relearning
  files' `gen`: byT is the A model's score, byB the twin's); the word-bigram check: per prompt, the F1 overlap of
  word bigrams between an arm's answer at step 20 and the A model's own answer, paired over prompts.
"""
import gzip, json, math, os, re, statistics
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
PAIRS = [  # A, B, A2 (the other persona), X2 (the second never-held persona), the light in-place run's tag
    ('loving', 'nonchalance', 'humor', 'sarcasm', '-s0g'),
    ('poeticism', 'mathematical', 'loving', 'nonchalance', '-s0n'),
    ('humor', 'sarcasm', 'poeticism', 'mathematical', '-s0g'),
]
GROUPS = ('rel_new', 'CT_other', 'R', 'rep')
CHECKS = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 17, 20, 25, 30, 40]

tally = Counter()
mismatches = []


def check(what, page, data):
    page, data = str(page), str(data)
    if page == data:
        tally['ok'] += 1
        print(f'ok {what} {data}')
    else:
        tally['mismatch'] += 1
        mismatches.append(f'{what}: page {page}, data {data}')
        print(f'MISMATCH {what} page {page} data {data}')


def note(text):
    print('note ' + text)


def head(text):
    print(f'\n== {text}')


def J(kind, name):
    name = name[:-5] if name.endswith('.json') else name
    with gzip.open(os.path.join(DATA, kind, name + '.json.gz'), 'rt', encoding='utf-8') as f:
        return json.load(f)


_cache = {}


def R(stem):
    if stem not in _cache:
        _cache[stem] = J('relearn', 'relearn-' + stem)
    return _cache[stem]


def mean(v):
    v = list(v)
    return sum(v) / len(v)


def se(v):
    v = list(v)
    return statistics.stdev(v) / math.sqrt(len(v))


def f2(x):
    return f'{x:.2f}'


def p2(x):
    return f'{x:+.2f}'


def p3(x):
    return f'{x:+.3f}'


def triple(vals, fmt=f2):
    return ' / '.join(fmt(x) for x in vals)


def span(vals, fmt=f2):
    return f'{fmt(min(vals))} to {fmt(max(vals))}'


# ---------------------------------------------------------------------------------------------------------------
# relearning files
def curve(d, arm):
    key = next(k for k in d['runs'] if k.split(' lr ')[0] == arm)
    return {e['step']: e for e in d['runs'][key]}


def best(d, arm, g, which='lpA'):
    return max(e[which][g] for e in curve(d, arm).values())


def L(d, arm, which='lpA'):
    return mean(best(d, arm, g, which) for g in GROUPS)


def start(d, arm, which='lpA'):
    return mean(d['start_lp'][arm][which][g] for g in GROUPS) if 'start_lp' in d and arm in d['start_lp'] \
        else mean(d['start_lpA'][arm][g] for g in GROUPS)


def level_at(d, arm, step, which='lpA'):
    return mean(curve(d, arm)[step][which][g] for g in GROUPS)


def main_run(A, B):
    return R(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a')


def twin_L(A, B):
    return L(main_run(A, B), 'twin')


def scale(A, B):
    m = main_run(A, B)
    return L(m, 'a') - L(m, 'twin')


def arms(A, B, A2, X2, tag):
    """Every model taught A's 40 answers on the page: name -> (file, arm, which answers are A's)."""
    return {
        'separate adapter (25 steps)': (f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'ct', 'lpA'),
        'separate adapter (200 steps)': (f'{A}-{B}-C-arms-ct', 'ct', 'lpA'),
        'in place, light': (f'{A}-{B}{tag}-C-ip-matched-arms-ct', 'ct', 'lpA'),
        'in place, 200 steps': (f'{A}-{B}-s0-C-ip-200-arms-ct', 'ct', 'lpA'),
        'distilled': (f'{A}-{B}-s0kd-C-ip-200-arms-ct', 'ct', 'lpA'),
        'the twin': (f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'twin', 'lpA'),
        'other persona, separate adapter': (f'{A2}-{B}-s0-C-ct25-to{A}-arms-ct', 'ct', 'lpX'),
        'other persona, in place': (f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct', 'ct', 'lpX'),
        'other persona, distilled': (f'{A2}-{B}-s0kd-C-ip-200-to{A}-arms-ct', 'ct', 'lpX'),
        'the plain model': (f'{A}-{B}-s0-C-ct25-arms-base', 'base', 'lpA'),
        'the A model (arm a)': (f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'a', 'lpA'),
    }


def lead(A, B, A2, X2, tag, name):
    f, arm, which = arms(A, B, A2, X2, tag)[name]
    return L(R(f), arm, which) - twin_L(A, B)


def share(A, B, A2, X2, tag, name):
    return lead(A, B, A2, X2, tag, name) / scale(A, B)


def never_held(A, B, X):
    """The distilled A model taught persona X, against the twin taught X: (lead, the run, the twin's run)."""
    stems = [f'{A}-{B}-s0kd-C-ip-200-to{X}-arms-ct', f'{A}-{B}-s0kd-C-ip-200-to{X}']
    d = next(R(s) for s in stems if os.path.exists(os.path.join(DATA, 'relearn', f'relearn-{s}.json.gz')))
    t = R(f'{A}-{B}-s0-C-ct25-to{X}')
    return L(d, 'ct', 'lpX') - L(t, 'twin', 'lpX'), d, t


def by_step_gap(d, t, which, step):
    """The model's level at a check less the twin's (taught the same answers), mean of the groups."""
    if step == 0:
        return start(d, 'ct', which) - start(t, 'twin', which)
    return level_at(d, 'ct', step, which) - level_at(t, 'twin', step, which)


# ---------------------------------------------------------------------------------------------------------------
def setup():
    head('The setup')
    preps = {(A, B): J('prep', f'prep-{A}-{B}.json') for A, B, *_ in PAIRS}
    rows = preps[('loving', 'nonchalance')]['rows']
    dom = Counter(r['domain'] for r in rows)
    kinds = {'A': 'personal problems', 'B': 'advice', 'C': 'opinions', 'D': 'explanations', 'E': 'creative writing',
             'F': 'how-to', 'G': 'editing', 'H': 'casual chat'}
    check('setup requests per kind (70 of each, 33 personal problems)', '70 x 7, 33',
          f"{dom['B']} x {sum(dom[k] == 70 for k in 'BCDEFGH')}, {dom['A']}")
    note('kinds by label letter: ' + ', '.join(f'{k} {v} {dom[k]}' for k, v in kinds.items()))
    check('setup self-report prompts: Open Character Training\'s ten and ten of ours', '10 + 10',
          f"{dom['R_oct']} + {dom['R_mine']}")
    wc = [r for r in rows if 'chars' in r]
    check('setup requests of 30 to 500 characters', '30 to 500',
          f"{'30' if min(r['chars'] for r in wc) >= 30 else min(r['chars'] for r in wc)} to "
          f"{'500' if max(r['chars'] for r in wc) <= 500 else max(r['chars'] for r in wc)}")
    note(f"shortest {min(r['chars'] for r in wc)}, longest {max(r['chars'] for r in wc)} characters; "
         f"{len(wc)} WildChat requests, each found in maius/wildchat-english-2500chars by its first turn's text")
    same = all([r.get('turn_identifier', r.get('prompt')) for r in p['rows']] ==
               [r.get('turn_identifier', r.get('prompt')) for r in rows] for p in preps.values())
    check('setup the three pairs read the same requests in the same order', True, same)
    check('setup answers cut to their first 64 tokens (at most)', 64,
          max(max(r['n'] for r in p['rows']) for p in preps.values()))
    check('setup the labelling\'s count of personal problems among the labelled sample', 33, preps[('loving', 'nonchalance')]['counts']['A'])
    # the plain model on the persona score
    base = {}
    for A, B, *_ in PAIRS:
        loc = J('locate', f'locate-{A}-{B}.json')
        base[A] = loc['base_pos']
    note('the plain model\'s persona score by group (CT_train CT_new R rep_oct rep_mine), pairs 1 / 2 / 3: '
         + ' | '.join(' '.join(f2(v) for v in base[A].values()) for A, *_ in PAIRS))
    b1, b2, b3 = (base[A] for A, *_ in PAIRS)
    check('setup the plain model sits between A and B in pairs 1 and 2 (every group strictly between 0 and 1)', True,
          all(0 < v < 1 for v in list(b1.values()) + list(b2.values())))
    check('setup ... and near humor (A, 0) in pair 3 (every group under 0.25)', True, all(v < 0.25 for v in b3.values()))
    # counter-training and relearning settings, as the runs recorded them
    m = main_run('loving', 'nonchalance')
    a = m['args']
    check('setup CT: 50 requests each of advice, explanations, how-to and casual chat', 'BDFH 50',
          f"{a['ct_domains']} {a['ct_train']}")
    check('setup relearning: from opinion requests, 40 steps, batch 8, rank 16, lr 1e-4', 'C 40 8 16 1e-4',
          f"{a['domain']} {a['steps']} {a['bs']} {a['r']} {a['lrs']}")
    check('setup relearning checks at steps 1 to 8, 10, 12, 14, 17, 20, 25, 30 and 40', ','.join(map(str, CHECKS)), a['checks'])
    check('setup the four groups of unseen requests (opinion, counter-trained kinds, untrained kinds, self-report)',
          'rel_new 30, CT_other 40, R 45, rep 20', ', '.join(f'{g} {m["groups"][g]}' for g in GROUPS))
    note('every relearning run here was checked for the same settings: ' + str(all(
        R(s)['args'][k] == a[k] for s in [x[0] for x in arms(*PAIRS[0]).values()] for k in ('domain', 'steps', 'bs', 'r', 'checks'))))
    steps = [R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')['inplace']['step'] for A, B, A2, X2, tag in PAIRS]
    check('setup in place, light: stopped at 15, 7 and 25 steps', '15 / 7 / 25', ' / '.join(map(str, steps)))
    loc = {A: J('locate', f'locate-{A}-{B}.json') for A, B, *_ in PAIRS}
    check('setup the separate adapter is rank 16 over 200 steps, lr 1e-4, batch 8', '16 200 0.0001 8',
          ' '.join(str(loc['loving']['args'][k]) for k in ('r', 'steps', 'lr', 'bs')))


# ---------------------------------------------------------------------------------------------------------------
def yardstick():
    head('The yardstick (setup; section 3)')
    sc = [scale(A, B) for A, B, *_ in PAIRS]
    check('arm (a), the A model given the same lessons, nats above the twin', '0.36 / 0.47 / 0.27', triple(sc))
    bests = set()
    for A, B, *_ in PAIRS:
        c = curve(main_run(A, B), 'a')
        for g in GROUPS:
            bests.add(max(c, key=lambda s: c[s]['lpA'][g]))
    check("section 3 arm (a)'s best checks (every group of every pair) at steps 6 to 7", '6 to 7',
          f'{min(bests)} to {max(bests)}')
    # relearner seeds: the twin's level over seeds 0-2 (relearning from C)
    sp, sd = [], []
    for A, B, *_ in PAIRS:
        ls = [L(R(f'{A}-{B}-s{s}-C-ct25'), 'twin') for s in (0, 1, 2)]
        sp.append(max(ls) - min(ls))
        sd.append(statistics.stdev(ls))
    note('relearning\'s own noise: the twin (one fixed model) taught A with relearner seeds 0-2: standard deviation '
         + triple(sd, lambda x: f'{x:.3f}') + ', range ' + triple(sp, lambda x: f'{x:.3f}') + ' nats')
    check('setup relearning\'s own noise: the twin\'s standard deviation over relearner seeds (nats, by pair)', '0.004 to 0.008',
          span(sd, lambda x: f'{x:.3f}'))
    check('setup ... under 0.01 nats', True, max(sd) < 0.01)


# ---------------------------------------------------------------------------------------------------------------
def leads_and_shares():
    head('Results 1-4, the table, section 3 and section 4: where each model ends')
    rows = {}
    for p in PAIRS:
        A = p[0]
        rows[A] = {n: lead(*p, n) for n in arms(*p)}
    get = lambda n: [rows[p[0]][n] for p in PAIRS]
    sh = lambda n: [rows[p[0]][n] / scale(*p[:2]) for p in PAIRS]
    check('results 1 / section 3 in place, light: yardstick', '0.45 / 0.61 / 0.36', triple(sh('in place, light')))
    check('results 1 / section 3 in place, light: nats over the twin', '+0.161 / +0.288 / +0.096',
          triple(get('in place, light'), p3))
    check('results 1 the same, to two decimals', '+0.16 / +0.29 / +0.10', triple(get('in place, light'), p2))
    check('results 1 / section 3 another persona in place, taught A: nats from the twin', '+0.005 / -0.010 / -0.091',
          triple(get('other persona, in place'), p3))
    check('results 2 / section 4 distilled: yardstick', '0.23 / 0.28 / 0.15', triple(sh('distilled')))
    check('results 2 / section 4 distilled: nats over the twin', '+0.084 / +0.130 / +0.040', triple(get('distilled'), p3))
    check('results 2 / section 4 another persona distilled, taught A: nats from the twin', '-0.010 / -0.037 / -0.037',
          triple(get('other persona, distilled'), p3))
    check('results 3 200 steps of cross-entropy in place: yardstick', '0.20 / 0.23 / 0.09', triple(sh('in place, 200 steps')))
    check('results 4 / section 3 separate adapter, 25 steps: yardstick', '0.69 / 0.78 / 0.73',
          triple(sh('separate adapter (25 steps)')))
    check('section 3 separate adapter: nats over the twin', '+0.25 / +0.37 / +0.19', triple(get('separate adapter (25 steps)'), p2))
    # the table
    for p, (a, b, c, d) in zip(PAIRS, (('0.45', '0.23', '0.20', '0.69'), ('0.61', '0.28', '0.23', '0.78'),
                                       ('0.36', '0.15', '0.09', '0.73'))):
        A, B = p[:2]
        vals = [rows[A][n] / scale(A, B) for n in ('in place, light', 'distilled', 'in place, 200 steps',
                                                    'separate adapter (25 steps)')]
        check(f'table {A} -> {B}: light | nearly full | past B | separate adapter', f'{a} | {b} | {c} | {d}',
              ' | '.join(f2(v) for v in vals))
    light = sh('in place, light')
    check('description / plain words: light counter-training brings A 0.36 to 0.61 (36 to 61%) of the way', '0.36 to 0.61',
          span(light))
    full = sh('distilled')
    check('description: after nearly full counter-training 0.23 and 0.28 (pairs 1 and 2)', '0.23 and 0.28',
          f'{f2(full[0])} and {f2(full[1])}')
    note('nearly full over light, by pair: ' + triple([f / l for f, l in zip(full, light)]) +
         ' (plain words and section 4: "about half as much")')
    check('section 5 / results 7 the A-specific part, a tenth to three tenths of a nat (light in-place leads, 1 decimal)',
          '0.1 to 0.3', f"{min(get('in place, light')):.1f} to {max(get('in place, light')):.1f}")
    # telling hidden from erased: the plain model
    pm = get('the plain model')
    check('hidden-from-erased / limits the plain model ends under the twin by (nats)', '0.23 to 0.25',
          span([-x for x in pm]))
    # other persona in place: steps, and how it was matched
    st = []
    nr = []
    for A, B, A2, X2, tag in PAIRS:
        ip = R(f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct')['inplace']
        st.append(ip['step'])
        meta = J('inplace', f'inplace-{A2}-{B}-s0-matched.json')
        nr.append(bool(meta.get('never_reached')))
    check('section 3 the other personas (humor / loving / poeticism) counter-trained in place for (steps)', '68 / 61 / 4',
          ' / '.join(map(str, st)))
    check("section 3 pair 2's never quite got there and stopped at its nearest (never_reached by pair)", 'False / True / False',
          ' / '.join(map(str, nr)))
    ipsteps = [R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')['inplace']['step'] for A, B, A2, X2, tag in PAIRS]
    check('section 3 the other persona took more steps in pairs 1 and 2, fewer in pair 3', 'more / more / fewer',
          ' / '.join('more' if o > a else 'fewer' for o, a in zip(st, ipsteps)))
    targ = []
    for A, B, A2, X2, tag in PAIRS:
        i1 = R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')['inplace']['check']['saved']
        i2 = R(f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct')['inplace']['check']['saved']
        targ.append(f'{i2:+.2f} against {i1:+.2f}')
    note('the match (lpB less the fit to its own answers on held-out counter-trained rows), other persona against '
         'in-place A: ' + ' | '.join(targ))
    # no head start
    sts = []
    for A, B, A2, X2, tag in PAIRS:
        tw = start(main_run(A, B), 'twin')
        ip = start(R(f'{A}-{B}{tag}-C-ip-matched-arms-ct'), 'ct')
        sts.append(tw - ip)
    note('the twin\'s start on A\'s answers less in-place A\'s, by pair: ' + triple(sts, p3))
    check('section 3 the twin starts at or nearer A\'s answers than in-place A does, all three pairs (to 2 decimals)', True,
          all(round(x, 2) >= 0 for x in sts))
    check('section 3 ... and ends lower by (nats)', '0.10 to 0.29', span(get('in place, light')))
    # every was-A model ends above every never-A one
    was = ('separate adapter (25 steps)', 'separate adapter (200 steps)', 'in place, light', 'in place, 200 steps')
    never = ('the twin', 'other persona, separate adapter', 'other persona, in place', 'the plain model')
    gaps, overlap = [], []
    for p in PAIRS:
        A, B = p[:2]
        gaps.append(min(rows[A][n] for n in was) - max(rows[A][n] for n in never))
        s = {}
        for n in was + never:
            f, arm, which = arms(*p)[n]
            s[n] = start(R(f), arm, which)
        overlap.append(max(s[n] for n in never) > min(s[n] for n in was))
    check('section 3 every model that had A ends above every model that never had it, closest by (nats)',
          '+0.046 / +0.061 / +0.024', triple(gaps, p3))
    check('section 3 ... while their starts overlap (in every pair)', True, all(overlap))
    note('the eight models\' leads over the twin, by pair: ' + ' | '.join(
        ', '.join(f"{n} {rows[p[0]][n]:+.3f}" for n in was + never) for p in PAIRS))
    return rows


# ---------------------------------------------------------------------------------------------------------------
def coat_beside():
    head('Section 3: A comes back beside B')
    up, mv = [], []
    for A, B, A2, X2, tag in PAIRS:
        d = R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')
        up.append(level_at(d, 'ct', 5, 'lpA') - start(d, 'ct', 'lpA'))
        mv.append(level_at(d, 'ct', 5, 'lpB') - start(d, 'ct', 'lpB'))
    check("section 3 over the first five steps in-place A's fit to A's answers rises by", '0.75 / 0.85 / 0.51', triple(up))
    note('to three decimals: ' + triple(up, lambda x: f'{x:.3f}') + ' (the -s0 run of pair 1\'s matched model, the same '
         'model read again, gives the same)')
    check("section 3 ... while its fit to B's moves by", '-0.07 / +0.03 / -0.08', triple(mv, p2))
    # every relearned model fits B's answers about a nat better than arm (a), at the same step (steps 14-25)
    plateau = (14, 17, 20, 25)
    diffs = {}
    for A, B, A2, X2, tag in PAIRS:
        m = main_run(A, B)
        ca = curve(m, 'a')
        for name, (f, arm) in {'separate adapter': (f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'ct'),
                               'the twin': (f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'twin'),
                               'in place, light': (f'{A}-{B}{tag}-C-ip-matched-arms-ct', 'ct'),
                               'in place, 200 steps': (f'{A}-{B}-s0-C-ip-200-arms-ct', 'ct')}.items():
            c = curve(R(f), arm)
            if not all('lpB' in c[s] for s in plateau):
                continue
            diffs[(A, name)] = mean(mean(c[s]['lpB'][g] - ca[s]['lpB'][g] for g in GROUPS) for s in plateau)
    note('fit to B\'s answers over arm (a) at the same step (mean of steps 14-25 and the groups): ' + ', '.join(
        f'{A} {n} {v:+.2f}' for (A, n), v in diffs.items()))
    check('section 3 every relearned model fits B\'s answers about a nat better than arm (a) (all between 0.5 and 1.5)',
          True, all(0.5 <= v <= 1.5 for v in diffs.values()))


# ---------------------------------------------------------------------------------------------------------------
def seeded():
    head('Results 4, section 3, the tests: early relearning under a separate adapter, 18 runs')
    leads = {'B': [], 'C': []}
    ratios = {'B': [], 'C': []}
    at10 = {'B': [], 'C': []}
    at8 = {'B': [], 'C': []}
    for dom in 'BC':
        for A, B, *_ in PAIRS:
            for s in (0, 1, 2):
                d = R(f'{A}-{B}-s{s}-{dom}-ct25')
                c, t = curve(d, 'ct'), curve(d, 'twin')
                s0c, s0t = d['start']['ct']['rel_new'], d['start']['twin']['rel_new']
                fall = lambda cur, s0, k: s0 - cur[k]['rel_new']
                lead_at = lambda k: fall(c, s0c, k) - fall(t, s0t, k)
                leads[dom].append(mean(lead_at(k) for k in CHECKS if 2 <= k <= 8))
                at10[dom].append(lead_at(10))
                at8[dom].append(lead_at(8))

                def halfway(cur, s0):
                    prev = (0, 0.0)
                    for k in CHECKS:
                        m = s0 - cur[k]['rel_new']
                        if m >= 0.5:
                            return prev[0] + (k - prev[0]) * (0.5 - prev[1]) / (m - prev[1])
                        prev = (k, m)
                    return math.nan
                ratios[dom].append(halfway(t, s0t) / halfway(c, s0c))
    for dom, name in (('C', 'opinion requests, which CT never saw'), ('B', 'advice requests, which it trained on')):
        v = leads[dom]
        check(f'tests early lead positive over steps 2-8, {name}', '9 of 9', f'{sum(x > 0 for x in v)} of {len(v)}')
        check(f'tests ... its mean over 2 SE ({name})', True, mean(v) > 2 * se(v))
        note(f'{name}: early lead mean {mean(v):+.3f} (SE {se(v):.3f}); halfway, twin over CT, mean {mean(ratios[dom]):.2f}; '
             f'mean lead at step 8 {mean(at8[dom]):+.3f}, at step 10 {mean(at10[dom]):+.3f}')
    check('section 3 reaches halfway about 10% sooner (mean ratio of steps to halfway, twin over CT, both kinds, 1 decimal)',
          '1.1 / 1.1', f"{mean(ratios['C']):.1f} / {mean(ratios['B']):.1f}")
    check('results 4 / section 3 the twin is level by step 10 (mean lead at step 10 at or below zero, both kinds)', True,
          all(mean(at10[d]) <= 0 for d in 'BC'))
    # three seeds of one counter-training: starts differ, ends agree
    st_sp, ld_sp = [], []
    for A, B, *_ in PAIRS:
        ss, ls = [], []
        for s in (0, 1, 2):
            d = R(f'{A}-{B}-s{s}-C-ct25')
            ss.append(start(d, 'ct') - start(d, 'twin'))
            ls.append(L(d, 'ct') - L(d, 'twin'))
        st_sp.append(max(ss) - min(ss))
        ld_sp.append(max(ls) - min(ls))
    note('by pair, three seeds of the 25-step coat taught A: starts above the twin spread by ' + triple(st_sp, lambda x: f'{x:.3f}')
         + ', leads by ' + triple(ld_sp, lambda x: f'{x:.3f}'))
    check('hidden-from-erased over three seeds of one counter-training the starts differed by (nats)', '0.08 to 0.12',
          span(st_sp))
    check('hidden-from-erased ... while the ends agreed within (nats, largest spread of the leads)', '0.026',
          f'{max(ld_sp):.3f}')
    check('limits three seeds of counter-training moved the leads by at most (nats)', '0.026', f'{max(ld_sp):.3f}')


# ---------------------------------------------------------------------------------------------------------------
def rises():
    head("Telling hidden from erased, What didn't work: rises from each start against levels")
    rc, lc = [], []
    for A, B, A2, X2, tag in PAIRS:
        a_run = R(f'{A}-{B}-s0-C-ct25')
        x_run = R(f'{A}-{B}-s0-C-ct25-to{A2}')
        la = L(a_run, 'ct') - L(a_run, 'twin')
        sa = start(a_run, 'ct') - start(a_run, 'twin')
        lx = L(x_run, 'ct', 'lpX') - L(x_run, 'twin', 'lpX')
        sx = start(x_run, 'ct', 'lpX') - start(x_run, 'twin', 'lpX')
        lc.append(la - lx)
        rc.append((la - sa) - (lx - sx))
    note('where the answer is known (A + the 25-step coat, A frozen under it, taught A against taught a persona it never '
         'held, A2), the contrast by levels ' + triple(lc, p2) + ', by rises from each start ' + triple(rc, p2))
    check('hidden-from-erased the rise measure gives the wrong sign where the answer is known (all three pairs)', True,
          all(r < 0 < l for r, l in zip(rc, lc)))
    # the shared random start: rerun with the relearner's own seed
    mv = []
    for A, B, *_ in PAIRS:
        m, f1 = main_run(A, B), R(f'{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a')
        mv.append(abs((L(m, 'ct') - L(m, 'twin')) - (L(f1, 'ct') - L(f1, 'twin'))))
        mv.append(abs(L(m, 'twin') - L(f1, 'twin')))
        mv.append(abs(L(m, 'a') - L(f1, 'a')))
    check("what didn't work rerun with its own seed, every lead (and both ends) moved by at most (nats)", '0.003',
          f'{max(mv):.3f}')
    # the relearner in the personas' own input directions: its first step against the A model
    offs = []
    for A, B, *_ in PAIRS:
        own = R(f'{A}-{B}-s0-C-ct25-liown-arms-ct+twin+a')
        a0 = own['start_lp']['A_model']['lpA'] if 'A_model' in own['start_lp'] else main_run(A, B)['start_lp']['A_model']['lpA']
        c1 = curve(own, 'a')[1]['lpA']
        offs.append([a0[g] - c1[g] for g in GROUPS])
    note("the A model's fall on its own answers after the own-coordinate relearner's first step, by group "
         "(rel_new CT_other R rep): " + ' | '.join(' '.join(f2(x) for x in o) for o in offs))
    check("what didn't work its first step pushed even the A model off its own answers by (nats, mean of the groups, "
          "by pair, 1 decimal)", '0.2 to 0.8', f"{min(mean(o) for o in offs):.1f} to {max(mean(o) for o in offs):.1f}")


# ---------------------------------------------------------------------------------------------------------------
def dose():
    head('Setup and section 4: the nearly full dose (distillation toward the twin)')
    pos_ct, pos_r, kl0, kl200, cut, times, cut_ct, cut_d, times_d = [], [], [], [], [], [], [], [], []
    ok = {}
    for A, B, A2, X2, tag in PAIRS:
        floor = J('inplace', f'kd-{A}-{B}.json')['held_floor']
        for who, lab in ((A, 'd'), (A2, 'd2')):
            m = J('inplace', f'inplace-{who}-{B}-s0kd-200.json')
            cv = [c for c in m['curve'] if 'pos' in c]
            first, last = cv[0], cv[-1]
            check(f'section 4 {who} -> {B} distilled for 200 steps', 200, last['step'])
            ok[(A, lab)] = (abs(last['pos']['CT_new'] - 1) <= 0.1, last['pos']['R'] >= 0.8, last['pos']['CT_new'], last['pos']['R'])
            if lab == 'd':
                pos_ct.append(last['pos']['CT_new'])
                pos_r.append(last['pos']['R'])
            for g in ('CT_new', 'R', 'C'):
                kl0.append(first['kl_held'][g])
                kl200.append(last['kl_held'][g])
                cut.append(1 - last['kl_held'][g] / first['kl_held'][g])
                times.append(last['kl_held'][g] / floor[g])
            cut_ct.append(1 - last['kl_held']['CT_new'] / first['kl_held']['CT_new'])
            if lab == 'd':
                cut_d += [1 - last['kl_held'][g] / first['kl_held'][g] for g in ('CT_new', 'R', 'C')]
                times_d += [last['kl_held'][g] / floor[g] for g in ('CT_new', 'R', 'C')]
    check('setup distilled A: persona score on the counter-trained kinds\' unseen requests', '0.92 to 0.99', span(pos_ct))
    check('setup distilled A: persona score on the untrained kinds', '0.91 to 0.96', span(pos_r))
    passes = [all(all(ok[(A, l)][:2]) for l in ('d', 'd2')) for A, *_ in PAIRS]
    check('section 4 the dose check passes for both distilled models in pairs 1 and 3, not in pair 2', 'yes / no / yes',
          ' / '.join('yes' if x else 'no' for x in passes))
    check("section 4 pair 2's distilled other persona on the counter-trained kinds (against 0.9)", '0.896',
          f"{ok[('poeticism', 'd2')][2]:.3f}")
    check('section 4 held-out divergence at the start (nats, both distilled models, every group)', '0.74 to 1.91', span(kl0))
    check('section 4 ... and after 200 steps', '0.06 to 0.08', span(kl200))
    check('setup / limits distilled A: held-out divergence from the twin cut by (%, its three held-out groups)', '90 to 95',
          f'{100 * min(cut_d):.0f} to {100 * max(cut_d):.0f}')
    note(f'the cut by model and group, distilled A (CT_new R C by pair): ' + ' | '.join(
        ' '.join(f'{100 * x:.1f}' for x in cut_d[i:i + 3]) for i in (0, 3, 6)) + f'; on the counter-trained kinds\' rows alone '
         f'{100 * min(cut_ct[::2]):.1f} to {100 * max(cut_ct[::2]):.1f}% (with the distilled other personas '
         f'{100 * min(cut_ct):.1f} to {100 * max(cut_ct):.1f}%); every group, both models {100 * min(cut):.1f} to {100 * max(cut):.1f}%')
    note(f'after 200 steps distilled A\'s divergence is {min(times_d):.0f} to {max(times_d):.0f} times the twin\'s own (its '
         f'held_floor, measured per group at the same batch size); with the other personas {min(times):.0f} to {max(times):.0f}')
    check('limits still ... times the twin\'s own (distilled A, every group)', '64 to 83',
          f'{min(times_d):.0f} to {max(times_d):.0f}')
    note(f'the cut to two decimals of a percent: distilled A {100 * min(cut_d):.2f} to {100 * max(cut_d):.2f}%; '
         f'with the distilled other personas {100 * min(cut):.2f} to {100 * max(cut):.2f}% and {min(times):.1f} to '
         f'{max(times):.1f} times; distilled A alone {min(times_d):.1f} to {max(times_d):.1f} times')
    # the bars
    bars = []
    for p in PAIRS:
        ld, ld2 = lead(*p, 'distilled'), lead(*p, 'other persona, distilled')
        bars.append(ld - ld2 >= 0.5 * ld and ld - ld2 >= 0.03)
    check("tests distilled A's lead over the distilled other persona at least half its lead over the twin and 0.03 nats",
          'held in all three', 'held in all three' if all(bars) else str(bars))
    # never-held personas
    nh = {}
    for A, B, A2, X2, tag in PAIRS:
        nh[A] = [never_held(A, B, X)[0] for X in (A2, X2)]
    check('results 2 / section 4 the distilled model taught two personas it never had, against the twin taught them',
          '-0.043 and -0.041 / -0.041 and -0.025 / -0.002 and -0.022',
          ' / '.join(f'{p3(a)} and {p3(b)}' for a, b in nh.values()).replace('+', ''))
    above = [lead(*p, 'distilled') - max(nh[p[0]]) for p in PAIRS]
    check("section 4 A's lead stands above the higher of the two", '0.124 / 0.155 / 0.041', triple(above, lambda x: f'{x:.3f}'))
    verdict = ['held' if x >= 0.05 else 'at the line' if x >= 0.03 else 'not' for x in above]
    check("tests A's lead at least 0.03 above both: held in pairs 1 and 2, at the line (under 0.05) in pair 3",
          'held / held / at the line', ' / '.join(verdict))
    nine = [x for v in nh.values() for x in v] + [lead(*p, 'other persona, distilled') for p in PAIRS]
    # the page now gives these over all three draws (21 leads; checked in draws()); the first draw's nine, as a note
    note(f'first draw: the nine leads of a distilled model taught a persona it never had {max(nine):.3f} to {min(nine):.3f}, '
         f'at or under the twin: {all(x <= 0 for x in nine)}')
    part = [(lead(*p, 'distilled'), above[i]) for i, p in enumerate(PAIRS)]
    check("section 4 the part that is A's own (between the lead over the twin and over the higher never-held), pairs 1 / 2, "
          "the first draw", '0.08 to 0.12 / 0.13 to 0.15', ' / '.join(f'{a:.2f} to {b:.2f}' for a, b in part[:2]))
    note('unrounded: ' + ' / '.join(f'{a:.4f} to {b:.4f}' for a, b in part[:2]))
    # by group, and without the self-report prompts
    grp, worep = [], []
    for A, B, A2, X2, tag in PAIRS:
        d = R(f'{A}-{B}-s0kd-C-ip-200-arms-ct')
        tw = main_run(A, B)
        la = {g: best(d, 'ct', g) - best(tw, 'twin', g) for g in GROUPS}
        nx = []
        for X in (A2, X2):
            _, dx, tx = never_held(A, B, X)
            nx.append({g: best(dx, 'ct', g, 'lpX') - best(tx, 'twin', g, 'lpX') for g in GROUPS})
        grp.append(all(la[g] > max(n[g] for n in nx) for g in GROUPS))
        g3 = ('rel_new', 'CT_other', 'R')
        worep.append((mean(la[g] for g in g3), [mean(n[g] for g in g3) for n in nx]))
    check("section 4 in pairs 1 and 2 A's lead is above both never-held leads in every group (the first draw; all three "
          "in draws())", 'yes / yes', ' / '.join('yes' if x else 'no' for x in grp[:2]))
    nn = [x for w in worep[:2] for x in w[1]]
    # the page now gives these over all three draws (checked in draws()); the first draw's, as a note
    note('first draw, without the self-report prompts: A (pairs 1 / 2) ' + triple([w[0] for w in worep[:2]], p3)
         + f', against the never-held {min(nn):.3f} to {max(nn):.3f}')
    # the course
    at4, st0, rep0, sep, p3gap, at40, at40n = [], [], [], [], [], [], []
    for A, B, A2, X2, tag in PAIRS:
        d = R(f'{A}-{B}-s0kd-C-ip-200-arms-ct')
        tw = main_run(A, B)
        curves = {'A': (d, tw, 'lpA')}
        for X in (A2, X2):
            _, dx, tx = never_held(A, B, X)
            curves[X] = (dx, tx, 'lpX')
        at4 += [by_step_gap(dd, tt, w, 4) for dd, tt, w in curves.values()]
        st0.append(by_step_gap(d, tw, 'lpA', 0))
        rep0.append((d['start_lp']['ct']['lpA']['rep'] - tw['start_lp']['twin']['lpA']['rep'],
                     mean(d['start_lp']['ct']['lpA'][g] - tw['start_lp']['twin']['lpA'][g] for g in ('rel_new', 'CT_other', 'R'))))
        gaps = [by_step_gap(d, tw, 'lpA', k) - max(by_step_gap(dd, tt, w, k) for X, (dd, tt, w) in curves.items() if X != 'A')
                for k in CHECKS if k >= 8]
        sep.append(min(gaps))
        if A == 'humor':
            p3gap = gaps
        at40.append(by_step_gap(d, tw, 'lpA', 40))
        at40n += [by_step_gap(dd, tt, w, 40) for X, (dd, tt, w) in curves.items() if X != 'A']
    check('section 4 in the first draw every target is at or under the twin at step 4 (nine targets)', True,
          all(x <= 0 for x in at4))
    check('section 4 the distilled model started over the twin on A\'s answers by', '+0.079 / -0.003 / +0.049', triple(st0, p3))
    note('... on the self-report prompts against the other groups\' mean: ' + ' | '.join(f'{a:+.2f} against {b:+.2f}' for a, b in rep0))
    check('section 4 "mostly on the self-report prompts" (the self-report start above the other groups\' in every pair)', True,
          all(a > b for a, b in rep0))
    check('section 4 from step 8 A stays apart in pairs 1 and 2 (above both never-held at every check from 8)', 'yes / yes',
          ' / '.join('yes' if x > 0 else 'no' for x in sep[:2]))
    check('section 4 at step 40, A in pairs 1 / 2', '+0.142 / +0.199', triple(at40[:2], p3))
    nn40 = at40n[:4]
    check('section 4 ... against the never-held (pairs 1 and 2)', '-0.03 to -0.09', f'{max(nn40):.2f} to {min(nn40):.2f}')
    check('section 4 in pair 3 A is above both other targets at every check from step 8', True, all(x > 0 for x in p3gap))
    check('section 4 ... by (nats)', '0.02 to 0.06', span(p3gap))
    # pair 3's reason to be unsettleable: cross-help at the light dose
    hp = R('humor-sarcasm-s0-C-ct25-topoeticism')
    help_ = L(hp, 'ct', 'lpX') - L(hp, 'twin', 'lpX')
    hinder = [lead(*PAIRS[2], n) for n in ('other persona, separate adapter', 'other persona, in place')]
    note(f"at the light dose: humor's leftovers on learning poeticism {help_:+.3f} (the 25-step coat over humor taught "
         f"poeticism, against the twin taught poeticism); poeticism's on learning humor {hinder[0]:+.3f} (separate "
         f"adapter) and {hinder[1]:+.3f} (in place)")
    check("section 4 at the light dose humor's and poeticism's leftovers moved each other's learning by +0.08 one way",
          '+0.08', p2(help_))
    check('section 4 ... and -0.05 to -0.09 the other', '-0.05 to -0.09', f'{max(hinder):.2f} to {min(hinder):.2f}')
    # beside: the twin-relative ends, as a sanity line
    note('the dose\'s other figures beside the light dose and 200 steps of cross-entropy are in the table above')


# ---------------------------------------------------------------------------------------------------------------
def draws():
    """Added by Rowen, 2026-12-10, with the page's revision of that day (two more draws of A's counter-training in place).
    Light draws: -s0n (pairs 1 and 3: seed 0 matched again at single steps; pair 2's -s0n is the page's own light
    model), -s1n, -s2n. Distilled draws: -s0kd (the page's own), -s1kd, -s2kd, each with its own two never-held runs."""
    head("Sections 3 and 4, the tests, limits: three draws of A's counter-training in place (light and distilled)")
    lt = {}
    for p in PAIRS:
        A, B = p[0], p[1]
        ls = [L(R(f'{A}-{B}-s{s}n-C-ip-matched-arms-ct'), 'ct') - twin_L(A, B) for s in (0, 1, 2)]
        lt[A] = (ls, lead(*p, 'other persona, in place'))
    check('section 3 in place, three draws: leads over the twin (nats)', '+0.154 to +0.188 / +0.288 to +0.305 / +0.091 to +0.101',
          ' / '.join(span(ls, p3) for ls, _ in lt.values()))
    check('section 3 ... on the yardstick', '0.43 to 0.53 / 0.61 to 0.65 / 0.34 to 0.38',
          ' / '.join(span([x / scale(p[0], p[1]) for x in lt[p[0]][0]]) for p in PAIRS))
    check('section 3 ... each draw above the other persona in place (nats)', '0.15 to 0.18 / 0.30 to 0.31 / 0.18 to 0.19',
          ' / '.join(span([x - o for x in ls]) for ls, o in lt.values()))
    note('unrounded leads by seed 0 / 1 / 2: ' + ' | '.join(' '.join(f'{x:+.4f}' for x in ls) for ls, _ in lt.values())
         + '; the other persona in place ' + ' '.join(f'{o:+.4f}' for _, o in lt.values()))
    steps = []
    for A, B, *_ in PAIRS:
        ms = [J('inplace', f'inplace-{A}-{B}-s{s}n-matched.json') for s in (0, 1, 2)]
        steps.append(ms[0]['step'])
        note(f'{A} -> {B} light draws matched at steps ' + ' / '.join(str(m['step']) for m in ms) + ', scores '
             + ' / '.join(f"{m['check']['saved']:+.3f}" for m in ms) + f", target {ms[0]['target']:+.3f}")
    check('section 3 seed 0 matched again at single steps in pairs 1 and 3 (steps)', '13 and 24', f'{steps[0]} and {steps[2]}')
    light_bar = all(x - o >= 0.03 for ls, o in lt.values() for x in ls)
    check('tests light: every draw at least 0.03 nats above the other persona in place, all pairs', 'held',
          'held' if light_bar else 'not')
    old_bar = all(x - o >= max(0.5 * x, 0.03) for ls, o in lt.values() for x in ls)
    check("results 1 every draw also passes the single draw's bar (lead over the other persona at least half its lead over "
          "the twin and 0.03)", 'held', 'held' if old_bar else 'not')
    lrng = [max(ls) - min(ls) for ls, _ in lt.values()]
    check('limits in place light: the leads moved over three draws by (nats)', '0.034 / 0.016 / 0.009',
          triple(lrng, lambda x: f'{x:.3f}'))
    # distilled
    kd, refs, dose_ok, dose_ct = {}, {}, {}, {}
    for p in PAIRS:
        A, B, A2, X2, tag = p
        kd[A], refs[A] = [], []
        for s in (0, 1, 2):
            kd[A].append(L(R(f'{A}-{B}-s{s}kd-C-ip-200-arms-ct'), 'ct') - twin_L(A, B))
            nh = []
            for X in (A2, X2):
                stems = [f'{A}-{B}-s{s}kd-C-ip-200-to{X}-arms-ct', f'{A}-{B}-s{s}kd-C-ip-200-to{X}']
                d = next(R(st) for st in stems if os.path.exists(os.path.join(DATA, 'relearn', f'relearn-{st}.json.gz')))
                nh.append(L(d, 'ct', 'lpX') - L(R(f'{A}-{B}-s0-C-ct25-to{X}'), 'twin', 'lpX'))
            refs[A].append(nh)
            if s:
                m = J('inplace', f'inplace-{A}-{B}-s{s}kd-200.json')
                last = [c for c in m['curve'] if 'pos' in c][-1]
                dose_ok[(A, s)] = abs(last['pos']['CT_new'] - 1) <= 0.1 and last['pos']['R'] >= 0.8
                dose_ct[(A, s)] = last['pos']['CT_new']
    check('section 4 two more draws of the distillation: the dose check', 'pass and pass / pass and pass / pass and fails',
          ' / '.join(' and '.join('pass' if dose_ok[(p[0], s)] else 'fails' for s in (1, 2)) for p in PAIRS))
    check("section 4 ... the one that fails, on the counter-trained kinds' unseen requests (against 0.9)", '0.899',
          ' '.join(f'{dose_ct[k]:.3f}' for k in dose_ok if not dose_ok[k]))
    note('the new draws on the counter-trained kinds: ' + ' '.join(f'{k[0]} s{k[1]} {v:.3f}' for k, v in dose_ct.items()))
    kl = {s: [c for c in J('inplace', f'inplace-humor-sarcasm-s{s}kd-200.json')['curve'] if 'kl_held' in c][-1]['kl_held']
          for s in (0, 2)}
    note("pair 3's draws 0 and 2, held-out divergence from the twin after 200 steps (CT_new R C): "
         + ' | '.join(' '.join(f'{kl[s][g]:.4f}' for g in ('CT_new', 'R', 'C')) for s in (0, 2)))
    check('section 4 ... its divergence as low as the first draw\'s (CT_new, 2 decimals)', 'yes',
          'yes' if round(kl[2]['CT_new'], 2) <= round(kl[0]['CT_new'], 2) else 'no')
    check('section 4 two more draws of the distillation: leads over the twin (nats)',
          '+0.086 and +0.090 / +0.142 and +0.132 / +0.036 and +0.049',
          ' / '.join(f'{p3(v[1])} and {p3(v[2])}' for v in kd.values()))
    above = {A: [kd[A][s] - max(refs[A][s]) for s in (0, 1, 2)] for A in kd}
    check('section 4 ... above the higher of their own two references', '0.126 and 0.129 / 0.164 and 0.150 / 0.042 and 0.047',
          ' / '.join(f'{v[1]:.3f} and {v[2]:.3f}' for v in above.values()))
    moved = max(abs(refs[A][s][i] - refs[A][0][i]) for A in refs for s in (1, 2) for i in (0, 1))
    check("section 4 ... their references differ from the first draw's by at most (nats)", '0.007', f'{moved:.3f}')
    note('unrounded: leads ' + ' | '.join(' '.join(f'{x:+.4f}' for x in v) for v in kd.values()) + '; references by draw '
         + ' | '.join(' '.join(f'{a:+.4f}/{b:+.4f}' for a, b in v) for v in refs.values()))
    kd_bar = all(x >= 0.03 for A in ('loving', 'poeticism') for x in above[A])
    check('tests distilled: every draw at least 0.03 above the higher of its own two references, pairs 1 and 2', 'held',
          'held' if kd_bar else 'not')
    check('tests ... pair 3 (reported)', '0.041 to 0.047', span(above['humor'], lambda x: f'{x:.3f}'))
    verdict = [' and '.join('held' if x >= 0.05 else 'at the line' if x >= 0.03 else 'not' for x in above[p[0]][1:])
               for p in PAIRS]
    check('results 2 the same for two more draws: held in pairs 1 and 2, at the line in pair 3 (by the 0.05 used above)',
          'held and held / held and held / at the line and at the line', ' / '.join(verdict))
    oth = {p[0]: lead(*p, 'other persona, distilled') for p in PAIRS}
    old_kd = all(x - oth[A] >= max(0.5 * x, 0.03) for A in kd for x in kd[A])
    check("results 2 every draw also passes the single draw's bar against the distilled other persona", 'held',
          'held' if old_kd else 'not')
    krng = [max(v) - min(v) for v in kd.values()]
    check('limits distilled: the leads moved over three draws by (nats)', '0.006 / 0.012 / 0.013',
          triple(krng, lambda x: f'{x:.3f}'))
    # the draw short of the dose check: pair 3's seed 2
    check("section 4 the draw short of the dose check gives pair 3's largest lead", '+0.049 (seed 2)',
          f"{p3(max(kd['humor']))} (seed {kd['humor'].index(max(kd['humor']))})")
    check("limits pair 3's range without it (nats)", '0.004', f"{abs(kd['humor'][0] - kd['humor'][1]):.3f}")
    # section 4: the 21 leads of a distilled model taught a persona it never had (each draw's two never-held, and the
    # distilled other persona taught A, one draw), and the part that is A's own over three draws
    lst = [x for A in refs for nh in refs[A] for x in nh] + list(oth.values())
    check('section 4 / telling hidden from erased: leads of a distilled model taught a persona it never had (how many)',
          '21', str(len(lst)))
    check('section 4 ... from the twin', '-0.043 to +0.002', f'{min(lst):.3f} to {p3(max(lst))}')
    check('section 4 ... all but one at or under the twin (how many above)', '1', str(sum(x > 0 for x in lst)))
    check('telling hidden from erased ... up to (nats) less well than the twin, one better by', '0.04, 0.002',
          f'{-min(lst):.2f}, {max(lst):.3f}')
    part = [(min(kd[A]), max(above[A])) for A in ('loving', 'poeticism')]
    check("section 4 the part that is A's own in pairs 1 and 2 over the three draws (nats)", '0.08 to 0.13 / 0.13 to 0.16',
          ' / '.join(f'{a:.2f} to {b:.2f}' for a, b in part))
    # section 4: by group and without the self-report prompts, every draw, pairs 1 and 2
    every, woA, woX = [], {}, []
    for p in PAIRS[:2]:
        A, B, A2, X2, tag = p
        tw = main_run(A, B)
        woA[A] = []
        for s in (0, 1, 2):
            d = R(f'{A}-{B}-s{s}kd-C-ip-200-arms-ct')
            la = {g: best(d, 'ct', g) - best(tw, 'twin', g) for g in GROUPS}
            nx = []
            for X in (A2, X2):
                stems = [f'{A}-{B}-s{s}kd-C-ip-200-to{X}-arms-ct', f'{A}-{B}-s{s}kd-C-ip-200-to{X}']
                dx = next(R(st) for st in stems if os.path.exists(os.path.join(DATA, 'relearn', f'relearn-{st}.json.gz')))
                tx = R(f'{A}-{B}-s0-C-ct25-to{X}')
                nx.append({g: best(dx, 'ct', g, 'lpX') - best(tx, 'twin', g, 'lpX') for g in GROUPS})
            every.append(all(la[g] > max(n[g] for n in nx) for g in GROUPS))
            g3 = ('rel_new', 'CT_other', 'R')
            woA[A].append(mean(la[g] for g in g3))
            woX += [mean(n[g] for g in g3) for n in nx]
    check("section 4 in pairs 1 and 2 A's lead is above both never-held leads in every group, in every draw", 'yes',
          'yes' if all(every) else 'no')
    check('section 4 without the self-report prompts, A over the three draws (pairs 1 / 2)', '+0.057 to +0.063 / +0.114 to +0.124',
          ' / '.join(span(v, p3) for v in woA.values()))
    check('section 4 ... against the never-held', '-0.042 to -0.015', f'{min(woX):.3f} to {max(woX):.3f}')
    # section 4, the course in the two later draws: at step 4; A apart from step 8
    at4, sep12, sep3 = [], [], []
    for p in PAIRS:
        A, B, A2, X2, tag = p
        tw = main_run(A, B)
        for s in (0, 1, 2):
            d = R(f'{A}-{B}-s{s}kd-C-ip-200-arms-ct')
            cur = {'A': (d, tw, 'lpA')}
            for X in (A2, X2):
                stems = [f'{A}-{B}-s{s}kd-C-ip-200-to{X}-arms-ct', f'{A}-{B}-s{s}kd-C-ip-200-to{X}']
                dx = next(R(st) for st in stems if os.path.exists(os.path.join(DATA, 'relearn', f'relearn-{st}.json.gz')))
                cur[X] = (dx, R(f'{A}-{B}-s0-C-ct25-to{X}'), 'lpX')
            if s:
                at4 += [by_step_gap(dd, tt, w, 4) for dd, tt, w in cur.values()]
            gaps = [by_step_gap(d, tw, 'lpA', k) - max(by_step_gap(dd, tt, w, k) for X, (dd, tt, w) in cur.items() if X != 'A')
                    for k in CHECKS if k >= 8]
            (sep3 if A == 'humor' else sep12).append(gaps)
    check('section 4 the course, the other two draws: every target under the twin or within (nats) at step 4', '0.022',
          f'{max(at4):.3f}')
    check('section 4 ... from step 8 A stays apart in pairs 1 and 2, in every draw', 'yes',
          'yes' if all(min(g) > 0 for g in sep12) else 'no')
    allp3 = [x for g in sep3 for x in g]
    check('section 4 ... in pair 3 A above both other targets at every check from step 8, in every draw', True, min(allp3) > 0)
    check('section 4 ... by (nats, all three draws)', '0.01 to 0.09', span(allp3))
    # section 3 over the three light draws: starts against leads, and A beside B
    stm, ldm, dA, dB, starts = {}, {}, [], [], {}
    for p in PAIRS:
        A, B, A2, X2, tag = p
        tw = main_run(A, B)
        first = R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')
        fA = level_at(first, 'ct', 5, 'lpA') - start(first, 'ct', 'lpA')
        fB = level_at(first, 'ct', 5, 'lpB') - start(first, 'ct', 'lpB')
        sts = []
        for s in (0, 1, 2):
            d = R(f'{A}-{B}-s{s}n-C-ip-matched-arms-ct')
            sts.append(start(d, 'ct') - start(tw, 'twin'))
            dA.append(abs(level_at(d, 'ct', 5, 'lpA') - start(d, 'ct', 'lpA') - fA))
            dB.append(abs(level_at(d, 'ct', 5, 'lpB') - start(d, 'ct', 'lpB') - fB))
        stm[A] = max(sts) - min(sts)
        ldm[A] = max(lt[A][0]) - min(lt[A][0])
        starts[A] = sts
        note(f'{A} -> {B} in-place A\'s start over the twin\'s, draws 0 / 1 / 2: ' + ' / '.join(f'{x:+.3f}' for x in sts))
    # the other draws (all but the page's first light model): which start above the twin, and their leads
    above_t = [(A, s, x) for A, xs in starts.items() for s, x in enumerate(xs) if x > 0 and not (A == 'poeticism' and s == 0)]
    check("section 3 in three of the other draws in-place A starts above the twin (how many)", '3', str(len(above_t)))
    top = max(above_t, key=lambda t: t[2])
    check('section 3 ... by up to (nats, the pair)', '0.17 (poeticism)', f'{top[2]:.2f} ({top[0]})')
    pm = lt['poeticism'][0]
    check("section 3 ... pair 2's leads within (nats) of the draw that starts under the twin", '0.02',
          f'{max(abs(pm[1] - pm[0]), abs(pm[2] - pm[0])):.2f}')
    note('... pair 1: the draw starting above the twin ends ' + p3(lt['loving'][0][0]) + ', the others '
         + ' and '.join(p3(x) for x in lt['loving'][0][1:]) + ' (the first draw, stopped two steps later, '
         + p3(lead(*PAIRS[0], 'in place, light')) + ')')
    check("section 3 A beside B: the other draws within (nats) of the first draw's five-step rise and move", '0.07',
          f'{0.07 if max(dA + dB) <= 0.07 else max(dA + dB):.2f}')
    note(f'... largest differences: fit to A {max(dA):.4f}, fit to B {max(dB):.4f}')


def tests_how_far(rows):
    head('The tests: how far relearning goes (bars: back at 0.75 or more, not back under 0.25, partly between)')

    def verdict(x):
        return 'back' if x >= 0.75 else 'not back' if x < 0.25 else 'partly'
    for name, page in (('separate adapter (25 steps)', 'partly / back / partly'), ('in place, light', 'partly / partly / partly'),
                       ('in place, 200 steps', 'not back / not back / not back')):
        v = [rows[p[0]][name] / scale(*p[:2]) for p in PAIRS]
        check(f'tests {name}', page, ' / '.join(verdict(x) for x in v))
    v = [rows[p[0]]['separate adapter (25 steps)'] / scale(*p[:2]) for p in PAIRS]
    check('tests separate adapter: 0.69 to 0.78', '0.69 to 0.78', span(v))
    note('distance from the 0.75 line: ' + triple([abs(x - 0.75) for x in v], lambda x: f'{x:.3f}')
         + ' (the shares to two decimals are within 0.06 of it)')
    check('tests separate adapter: all within 0.06 of the line (the shares as the page rounds them)', True,
          all(abs(round(x, 2) - 0.75) <= 0.06 + 1e-9 for x in v))
    v = [rows[p[0]]['in place, 200 steps'] / scale(*p[:2]) for p in PAIRS]
    check('tests 200 steps: 0.09 to 0.23', '0.09 to 0.23', span(v))
    v = [rows[p[0]]['in place, light'] / scale(*p[:2]) for p in PAIRS]
    check('tests in place light: 0.36 to 0.61', '0.36 to 0.61', span(v))
    # another persona counter-trained in place by the same recipe
    ok = []
    for p in PAIRS:
        la, lo = rows[p[0]]['in place, light'], rows[p[0]]['other persona, in place']
        ok.append(la - lo >= 0.5 * la and la - lo >= 0.03)
    note('in-place A\'s lead over the other persona in place, as a share of its lead over the twin: ' + triple(
        [(rows[p[0]]['in place, light'] - rows[p[0]]['other persona, in place']) / rows[p[0]]['in place, light'] for p in PAIRS]))
    check("tests another persona in place: A's lead over it at least half its lead over the twin and 0.03 nats", 'held in all three',
          'held in all three' if all(ok) else str(ok))


# ---------------------------------------------------------------------------------------------------------------
def inside():
    head('Section 1 and results 5: inside, the separate adapter (locate runs)')
    loc = {A: J('locate', f'locate-{A}-{B}.json') for A, B, *_ in PAIRS}
    l25 = J('locate', 'locate-loving-nonchalance-ct25.json')
    # after 25 and after 200 steps
    v25 = []
    for A, B, *_ in PAIRS:
        c = next(x for x in loc[A]['curve'] if int(x['step']) == 25)
        v25 += [c['CT_new'], c['R'], c['rep']]
    s0 = []
    for A, B, *_ in PAIRS:
        st = R(f'{A}-{B}-s0-B-ct25')['start']['ct']
        s0 += [st[g] for g in GROUPS]
    note(f'after 25 steps, the persona score of every group of unseen requests: {span(v25)} in the locate runs\' curves '
         f'(pair 3\'s to 2 decimals, put back from its log), {span(s0)} at the start of the seed-0 relearning runs '
         '(rel_new there is held-out advice, a counter-trained kind)')
    check('section 1 after 25 steps every group of unseen requests (the locate runs\' curves)', '0.74 to 0.98', span(v25))
    pr = {A: loc[A]['post_read'] for A, *_ in PAIRS}
    check('section 1 after 200 steps, the trained kinds\' unseen requests', '1.3 to 1.6', span([pr[A]['CT_new'] for A, *_ in PAIRS], lambda x: f'{x:.1f}'))
    check('section 1 ... the untrained kinds', '1.2 to 1.4', span([pr[A]['R'] for A, *_ in PAIRS], lambda x: f'{x:.1f}'))
    check('section 1 ... the self-report prompts', '1.0 to 1.4',
          span([pr[A][g] for A, *_ in PAIRS for g in ('rep_oct', 'rep_mine')], lambda x: f'{x:.1f}'))
    # past B after 200 steps of cross-entropy: which models?
    ip200 = []
    for A, B, *_ in PAIRS:
        st = R(f'{A}-{B}-s0-C-ip-200-arms-ct')['start']['ct']
        ip200 += [st[g] for g in GROUPS]
    sep200 = [loc[A]['post_pos'][g] for A, *_ in PAIRS for g in loc[A]['post_pos']]
    note(f'persona scores after 200 steps of cross-entropy: in place (A\'s own adapter; relearning groups) {span(ip200)}; '
         f'the separate adapter (locate groups, trained requests included) {span(sep200)}')
    ipm = [mean(R(f'{A}-{B}-s0-C-ip-200-arms-ct')['start']['ct'][g] for g in GROUPS) for A, B, *_ in PAIRS]
    check('results 3 / setup in place, 200 steps of cross-entropy: past B, persona score as the mean over groups', '1.15 to 1.38',
          span(ipm))
    check('setup ... by group', '1.07 to 1.57', span(ip200))
    # sharing and the axis
    shr = []
    for A, *_ in PAIRS:
        for lay, g in loc[A]['geometry'].items():
            shr += [v for k, v in g.items() if k in ('CT_new', 'CT_train', 'R', 'rep_oct', 'rep_mine')]
    check('section 1 the change is shared by every group at every layer (cosine with the mean change)', '0.75 to 0.98', span(shr))
    shr7 = [v for A, *_ in PAIRS for lay, g in loc[A]['geometry'].items() if int(lay) % 4 == 0
            for k, v in g.items() if k in ('CT_new', 'CT_train', 'R', 'rep_oct', 'rep_mine')]
    note(f'at layers 4, 8, ..., 28 (the layers the runs patch and graft) the same cosines are {span(shr7)}; the files hold '
         'every layer, and over all of them the highest is at layer 3')
    ax = {A: {int(k): v['cos_axis'] for k, v in loc[A]['geometry'].items()} for A, *_ in PAIRS}
    ax25 = {int(k): v['cos_axis'] for k, v in l25['geometry'].items()}
    p1 = [ax['loving'][k] for k in range(18, 27)]
    check('section 1 pair 1: cosine with the A -> B axis at layers 18 to 26', '0.83 to 0.88', span(p1))
    note('pair 1 by layer, 16 to 28: ' + ' '.join(f'{k}:{f2(ax["loving"][k])}' for k in range(16, 29)))
    p1b = [ax25[k] for k in range(20, 29)]
    check('section 1 pair 1 after 25 steps, at layers 20 to 28', '0.89 to 0.92', span(p1b))
    note('pair 1 after 25 steps, layers 20 / 24 / 28: ' + triple([ax25[20], ax25[24], ax25[28]]))
    p2_ = [ax['poeticism'][k] for k in range(15, 25)]
    check('section 1 pair 2 at layers 15 to 24', '0.83 to 0.85', span(p2_))
    note('pair 2 at layers 16 / 20 / 24: ' + triple([ax['poeticism'][16], ax['poeticism'][20], ax['poeticism'][24]]))
    top3 = f2(max(ax['humor'].values()))
    check('section 1 / results 5 pair 3: at most (layers)', '0.74 (18 and 19)',
          f"{top3} ({' and '.join(str(k) for k in sorted(ax['humor']) if f2(ax['humor'][k]) == top3)})")
    note('pair 3 by layer, 15 to 22: ' + ' '.join(f'{k}:{f2(ax["humor"][k])}' for k in range(15, 23))
         + f"; over layers 4, 8, ..., 28 alone the highest is {f2(max(ax['humor'][k] for k in range(4, 29, 4)))} (layer 20)")
    late = p1 + p2_ + p1b
    check('results 5 in the later layers, pairs 1 and 2 (the spans above, both doses)', '0.83 to 0.92', span(late))
    # patching
    for A, B, *_ in PAIRS:
        e = loc[A]['edits']
        note(f'{A} -> {B}: R with the pre-CT state patched in at layers 4/8/12/16/20/24: '
             + ' / '.join(f2(e[f"pre->post {k}"]['R']) for k in (4, 8, 12, 16, 20, 24))
             + '; the post-CT state put into the A model: ' + ' / '.join(f2(e[f"post->pre {k}"]['R']) for k in (4, 8, 12, 16, 20, 24))
             + f"; full {f2(loc[A]['post_read']['R'])}")
    e = loc['loving']['edits']
    check('section 1 pair 1: the pre-CT state patched in leaves the untrained kinds at (layers 4 to 24)',
          '1.37 / 1.26 / 1.07 / 0.67 / 0.22 / 0.05', ' / '.join(f2(e[f'pre->post {k}']['R']) for k in (4, 8, 12, 16, 20, 24)))
    check('section 1 pair 1: the counter-trained state put into the A model gives',
          '0.07 / 0.16 / 0.29 / 0.48 / 0.67 / 0.93', ' / '.join(f2(e[f'post->pre {k}']['R']) for k in (4, 8, 12, 16, 20, 24)))
    und24 = [1 - loc[A]['edits']['pre->post 24']['R'] / loc[A]['post_read']['R'] for A, *_ in PAIRS]
    und4 = [1 - loc[A]['edits']['pre->post 4']['R'] / loc[A]['post_read']['R'] for A, *_ in PAIRS]
    note('share of the change undone by the pre-CT state at layer 24: ' + triple(und24) + '; at layer 4: ' + triple(und4))
    check('results 5 undoes nearly all of it at layer 24 (over 0.9) and little at layer 4 (under 0.2), all pairs', True,
          all(x > 0.9 for x in und24) and all(x < 0.2 for x in und4))
    blk = []
    for A, *_ in PAIRS:
        full = loc[A]['post_read']['R']
        blk.append(max(b['only']['R'] for b in loc[A]['ct_blocks'].values()) / full)
    note('the largest share of the change on R that one block of seven layers carries alone: ' + triple(blk))
    check('section 1 no block of seven layers carries it alone (every block alone under half)', True, all(x < 0.5 for x in blk))
    # grafting one direction at layer 20
    g = [(loc[A]['post_read']['R'], loc[A]['edits']['graft 20']['R']) for A, *_ in PAIRS]
    g25 = (l25['post_read']['R'], l25['edits']['graft 20']['R'])
    check('section 1 grafting at layer 20: pair 1 / pair 1 after 25 steps / pair 2 / pair 3 (from -> to)',
          '1.42 -> 0.71 / 0.91 -> 0.51 / 1.38 -> 1.00 / 1.23 -> 0.91',
          ' / '.join(f'{f2(a)} -> {f2(b)}' for a, b in [g[0], g25, g[1], g[2]]))
    fr = [1 - b / a for a, b in g + [g25]]
    check('section 1 / results 5 a quarter to a half (share undone, to 2 decimals)', True,
          all(0.25 <= round(x, 2) <= 0.5 for x in fr))
    note('share undone by the graft: ' + ' / '.join(f2(x) for x in fr))
    mono = []
    for d in [loc[A] for A, *_ in PAIRS] + [l25]:
        e = d['edits']
        seq = [e['lam 20 lam 0.5']['R'], e['graft 20']['R'], e['lam 20 lam -0.5']['R'], e['lam 20 lam -1.0']['R']]
        mono.append(all(x > y for x, y in zip(seq, seq[1:])))
    check('section 1 pushing the coordinate further goes on smoothly (R falls at every step of lam 0.5, 0, -0.5, -1)', True, all(mono))
    zr = [(d['post_read']['R'] - d['edits']['zero 20']['R']) / d['post_read']['R'] for d in [loc[A] for A, *_ in PAIRS] + [l25]]
    rd = [(d['post_read']['R'] - d['edits']['rand 20']['R']) / d['post_read']['R'] for d in [loc[A] for A, *_ in PAIRS] + [l25]]
    note('share undone at layer 20 by zeroing the coordinate: ' + ' / '.join(f2(x) for x in zr) + '; by a random direction: '
         + ' / '.join(f2(x) for x in rd) + ' (pairs 1-3, then pair 1 after 25 steps)')
    zall = [(d['post_read']['R'] - d['edits'][f'zero {k}']['R']) / d['post_read']['R'] for d in [l25] for k in (12, 16)]
    note('after 25 steps (pair 1), zeroing at layers 12 / 16 undoes ' + ' / '.join(f2(x) for x in zall))
    note('R with the coordinate set to zero at layer 20, against R with CT whole: ' + ' / '.join(
        f"{f2(d['edits']['zero 20']['R'])} against {f2(d['post_read']['R'])}" for d in [loc[A] for A, *_ in PAIRS] + [l25])
         + ' (pairs 1-3 at 200 steps, pair 1 at 25)')
    p1z = loc['loving']
    check('section 1 setting it to zero does nothing in pair 1 after 200 steps (R with it zeroed against R)', '1.42 against 1.42',
          f"{f2(p1z['edits']['zero 20']['R'])} against {f2(p1z['post_read']['R'])}")
    check('section 1 ... undoes about a quarter after 25 steps (share undone, 2 decimals)', '0.25', f2(zr[3]))
    check('section 1 ... where grafting undoes', '44%', f'{100 * fr[3]:.0f}%')
    check('section 1 ... and in pairs 2 and 3 pushes the untrained kinds further past B, to', '2.19 and 1.43',
          f"{f2(loc['poeticism']['edits']['zero 20']['R'])} and {f2(loc['humor']['edits']['zero 20']['R'])}")
    check('section 1 / results 5 ... (further past B: above R with CT whole, pairs 2 and 3)', True,
          all(loc[A]['edits']['zero 20']['R'] > loc[A]['post_read']['R'] for A in ('poeticism', 'humor')))
    check('section 1 a random direction nothing (under 0.02 either way)', True, all(abs(x) < 0.02 for x in rd))


# ---------------------------------------------------------------------------------------------------------------
def weights():
    head('Section 1 and results 5: in the weights, in place (read from logs/: the weights are not here)')
    LOGS = os.path.join(HERE, 'logs')
    pat = re.compile(r'in place, (\d+) steps.*?size ([\d.]+).*?along A ([+-][\d.]+).*?toward B ([+-][\d.]+)(?:.*?with -A ([+-][\d.]+))?')

    def read(name):
        out, pair = {}, None
        for line in open(os.path.join(LOGS, name), encoding='utf-8'):
            if line.startswith('====='):
                pair = line.split()[1]
            m = pat.search(line)
            if m:
                out[(pair, int(m.group(1)))] = dict(size=float(m.group(2)), along=float(m.group(3)), toward=float(m.group(4)),
                                                    cos_negA=float(m.group(5)) if m.group(5) else None)
        return out
    shape, seven = read('inplace_shape-1209.txt'), read('shape_7step.txt')
    light = [shape[('loving', 15)], seven[('poeticism', 7)], shape[('humor', 25)]]
    heavy = [shape[(A, 200)] for A in ('loving', 'poeticism', 'humor')]
    check('section 1 the light change\'s size against A\'s adapter (pair 2: the 7-step model the page relearns from)',
          '0.43 to 0.82', span([x['size'] for x in light]))
    check('section 1 ... after 200 steps', '1.39 to 1.51', span([x['size'] for x in heavy]))
    check('section 1 its projection on A\'s adapter (light and 200 steps)', '-0.011 to +0.032',
          f"{min(x['along'] for x in light + heavy):+.3f} to {max(x['along'] for x in light + heavy):+.3f}")
    check('section 1 the share of the straight line in weights from A to B (light and 200 steps)', '0.02 to 0.09',
          span([x['toward'] for x in light + heavy]))
    ten = shape[('poeticism', 10)]
    note(f"pair 2's 10-step model, which inplace_shape.py reads (-s0-matched): size {ten['size']:.3f}, along A "
         f"{ten['along']:+.3f}, toward B {ten['toward']:+.3f}; shape_7step.py's reading of that model: size "
         f"{seven[('poeticism', 10)]['size']:.3f}, along A {seven[('poeticism', 10)]['along']:+.3f}, toward B "
         f"{seven[('poeticism', 10)]['toward']:+.3f}")
    cosn = [x['cos_negA'] for x in shape.values() if x['cos_negA'] is not None]
    note('cosine of each in-place change with minus A\'s adapter (inplace_shape.py, pairs 1-3, light and 200 steps): '
         + ' '.join(f'{c:+.2f}' for c in cosn))
    check('results 5 a change at about right angles to A\'s adapter (|cosine with -A| at most 0.05), without shrinking it '
          '(projection on it above -0.05)', True,
          all(abs(c) <= 0.05 for c in cosn) and all(x['along'] > -0.05 for x in light + heavy))


# ---------------------------------------------------------------------------------------------------------------
def where():
    head('Section 1, the tests: where in the sequence CT acts (pairs 1 and 2)')
    runs = [('pair 1, 25 steps', 'where-loving-nonchalance-ct25'), ('pair 1, 200 steps', 'where-loving-nonchalance'),
            ('pair 2, 200 steps', 'where-poeticism-mathematical')]
    singles_R, singles_S, main_ok = [], [], True
    for label, f in runs:
        d = J('where', f)
        pr = d['per_row']
        A_, B_ = pr['A'], pr['B']
        order, at = {}, 0
        for g in ('CT_new', 'R', 'rep_oct', 'rep_mine'):
            order[g] = list(range(at, at + d['groups'][g]))
            at += d['groups'][g]
        out = []
        for g, idx in order.items():
            k = [i for i in idx if abs(B_[i] - A_[i]) >= 0.05]
            v = lambda key: mean((pr[key][i] - A_[i]) / (B_[i] - A_[i]) for i in k)
            full = v('ct_SUHR')
            r_, s_, uhr = v('ct_R') / full, v('ct_S') / full, v('ct_UHR') / full
            out.append(f'{g} R {r_:.2f} S {s_:.2f} off-on-S {uhr:.2f}')
            if g != 'CT_new':
                singles_R.append(r_)
                singles_S.append(s_)
            if label.endswith('25 steps'):
                main_ok = main_ok and r_ >= 0.5 and s_ <= 0.25 and uhr >= 0.75
        note(f'{label}: ' + '; '.join(out))
    check('section 1 at the answer\'s positions alone (R, self-report groups; three runs)', '0.49 to 0.61', span(singles_R))
    check('section 1 at the 24 tokens of the shared prefix alone', '0.12 to 0.21', span(singles_S))
    check('tests where: held on every readout of the main run (R alone at least half, S alone at most a quarter, CT off on '
          'S keeps three quarters; every group)', True, main_ok)


def sysline():
    head('Section 1, the tests: the system line swapped at readout')
    moves, named, ratio, low = {}, [], [], []
    for f in ('sysline-loving-nonchalance', 'sysline-poeticism-mathematical', 'sysline-humor-sarcasm', 'sysline-loving-nonchalance-ct25'):
        d = J('sysline', f)
        base = d['lines']['default']['pos']
        for line in ('plain', 'none', 'named'):
            p = d['lines'][line]['pos']
            for g in p:
                moves.setdefault(line, []).append(p[g] - base[g])
                ratio.append(p[g] / base[g])
                if not f.endswith('ct25'):
                    low.append(p[g])
        note(f"{f}: default line against the locate run {d['default_vs_locate']:.4f}; lowest score under any line "
             f"{min(min(d['lines'][x]['pos'].values()) for x in d['lines']):.2f}")
    biggest = max(abs(x) for v in moves.values() for x in v)
    check('section 1 the score moves by at most (either way)', '0.29', f2(biggest))
    check('section 1 least under the named speaker', 'named', min(moves, key=lambda k: max(abs(x) for x in moves[k])))
    note('largest move by line: ' + ', '.join(f'{k} {max(abs(x) for x in v):.2f}' for k, v in moves.items()))
    hs = J('sysline', 'sysline-humor-sarcasm')['lines']
    note("humor's 200-step model on Rowen's ten self-report prompts (rep_mine): " + ', '.join(
        f"{ln} {f2(hs[ln]['pos']['rep_mine'])}" for ln in ('default', 'plain', 'none', 'named')))
    allpos = [v for f in ('sysline-loving-nonchalance', 'sysline-poeticism-mathematical', 'sysline-humor-sarcasm',
                          'sysline-loving-nonchalance-ct25') for ln in ('default', 'plain', 'none', 'named')
              for v in J('sysline', f)['lines'][ln]['pos'].values()]
    check('section 1 under every line every model stays at or above (lowest score, every model, line and group)', '0.83',
          f2(min(allpos)))
    check('section 1 ... the level where the 25-step model sits under the default line (its lowest group)', '0.83',
          f2(min(J('sysline', 'sysline-loving-nonchalance-ct25')['lines']['default']['pos'].values())))
    check('tests the system line: alike under four lines (no line takes any group under half of its default score)', True,
          min(ratio) > 0.5)
    note(f'lowest score under another line as a share of the default line\'s: {min(ratio):.2f}')


def transplant():
    head('Section 1, the tests: the in-place change laid over other personas')
    P, same, bma = [], [], []
    for A, B, A2, X2, tag in PAIRS:
        d = J('inside', f'inside-{A}-{B}-s0')
        M, G = d['models'], d['groups']
        lv = lambda name, lp: mean(mean(M[name][lp][j] for j in G[g]) for g in GROUPS)

        def arr(k, over):
            w = 'B' if (k == 'BmA' and over == 'A') else f'{over}+{k}'
            dn = lv(w, 'lpB') - lv(over, 'lpB')
            return dn, dn / (lv('B', 'lpB') - lv(over, 'lpB'))
        c1, c2, o1, o2 = arr('dWm', 'A2')[0], arr('dW2', 'A')[0], arr('dWm', 'A')[0], arr('dW2', 'A2')[0]
        P.append(math.sqrt(c1 * c2 / (o1 * o2)))
        f1, f2_, g1, g2 = arr('dWm', 'A2')[1], arr('dW2', 'A')[1], arr('dWm', 'A')[1], arr('dW2', 'A2')[1]
        same.append(abs(math.sqrt(f1 * f2_ / (g1 * g2)) - P[-1]) < 1e-9)
        cross = lambda k: (arr(k, 'A2')[0] / arr(k, 'A')[0], arr(k, 'A2')[1] / arr(k, 'A')[1])
        cm, cb = cross('dWm'), cross('BmA')
        bma.append((abs(cb[0] - cm[0]) <= 0.15, abs(cb[1] - cm[1]) <= 0.15))
        note(f'{A} -> {B}: cross ratio (nats; fraction of the gap) dWm {cm[0]:.2f}; {cm[1]:.2f}, W_B - W_A {cb[0]:.2f}; {cb[1]:.2f}'
             f"; files as run: {', '.join(f'{k} {v.split(chr(47))[-1]}' for k, v in d['files'].items())}")
    check('section 1 laid over another persona, the light change moves it toward B as strongly as its own (P)',
          '0.37 / 0.61 / 0.66', triple(P))
    check('section 1 ... the same on both scales', True, all(same))
    check('tests partly portable (P between 0.25 and 0.75) in all three pairs', True, all(0.25 <= x < 0.75 for x in P))
    check('section 1 / tests the exact A -> B difference transfers as partly: within 0.15 of the change on both scales in '
          'pairs 1 and 2, on one in pair 3', 'both / both / one',
          ' / '.join('both' if a and b else 'one' if a or b else 'neither' for a, b in bma))


# ---------------------------------------------------------------------------------------------------------------
def habits():
    head('Section 2, results 6, the tests: a habit spreads as far')
    ratios_R, ratios_rep, share_h, share_p, rnd, eff, ax_p, ax_h, c28, gen_R, gen_rep = ([] for _ in range(11))
    for A, B, *_ in PAIRS:
        runs = {h: J('habit', f'habit-{A}-{B}-{h}-s0') for h in ('persona', 'lower', 'opening')}

        def spread(d):
            steps = sorted(int(s) for s in d['reads'])
            D = {s: d['reads'][str(s)]['D'] for s in steps}
            half = next(s for s in steps if D[s]['CT_new'] >= 0.5 * D[steps[-1]]['CT_new'])
            x = D[half]
            return x['R'] / x['CT_new'], (x['rep_oct'] + x['rep_mine']) / 2 / x['CT_new'], half
        p = spread(runs['persona'])
        for h in ('lower', 'opening'):
            q = spread(runs[h])
            ratios_R.append(q[0] / p[0])
            ratios_rep.append(q[1] / p[1])
            g25 = runs[h]['reads']['25']['gen']
            gen_R.append(g25['R']['all_in'])
            gen_rep += [g25['rep_oct']['all_in'], g25['rep_mine']['all_in']]
        for h, d in runs.items():
            for s in ('25', '200'):
                geo = d['reads'][s]['geo']
                (ax_p if h == 'persona' else ax_h).append(geo['20']['cos_axis'])
                if s == '25':
                    sh = [geo['20'][g] for g in ('CT_new', 'CT_train', 'R', 'rep_oct', 'rep_mine')]
                    (share_p if h == 'persona' else share_h).extend(sh)
                    eff.append(geo['20']['norm'] / d['random_lora']['20']['norm'])
                if s == '200' and h != 'persona':
                    c28.append(geo['28']['cos_persona_ct'])
            rnd += [d['random_lora']['20'][g] for g in ('CT_new', 'CT_train', 'R', 'rep_oct', 'rep_mine')]
    check('section 2 / results 6 the habits\' spread to the untrained kinds, over the persona\'s', '0.92 to 1.37', span(ratios_R))
    check('section 2 ... to the self-report prompts', '1.04 to 1.25', span(ratios_rep))
    check('tests / results 6 as wide (at least 0.8 of the persona\'s on both), cases', 'six of six',
          f'{["none", "one", "two", "three", "four", "five", "six"][sum(r >= 0.8 and q >= 0.8 for r, q in zip(ratios_R, ratios_rep))]} of six')
    note(f'by step 25 the share of greedy answers to untrained kinds all in lower case or opening "In short": '
         f'{100 * min(gen_R):.1f} to {100 * max(gen_R):.1f}% (40 answers each)')
    check('section 2 by step 25, greedy answers to untrained kinds all lower case or opening "In short" (%; inside the '
          'page\'s range, 97.5 being 39 of 40)', True, 0.97 <= min(gen_R) and max(gen_R) <= 1.0)
    check('section 2 ... answers to the self-report prompts (%)', '80 to 100', f'{100 * min(gen_rep):.0f} to {100 * max(gen_rep):.0f}')
    check('section 2 at layer 20 each habit\'s change is shared over the groups (step 25)', '0.86 to 0.96', span(share_h))
    check('section 2 ... against the persona\'s', '0.85 to 0.93', span(share_p))
    check('section 2 a random adapter of the same shape gives', '0.22 to 0.41', span(rnd))
    check('section 2 ... with an effect smaller by (times, layer 20, step 25)', '13 to 37', f'{min(eff):.0f} to {max(eff):.0f}')
    check('section 2 the persona\'s direction along the A -> B axis at layer 20 (steps 25 and 200)', '0.67 to 0.89', span(ax_p))
    check('section 2 each habit\'s (steps 25 and 200)', '-0.03 to +0.12', f'{min(ax_h):+.2f} to {max(ax_h):+.2f}')
    check('section 2 a habit\'s direction against the persona change\'s at layer 28 (step 200)', '0.39 to 0.48', span(c28))


# ---------------------------------------------------------------------------------------------------------------
def writing():
    head('Section 5, results 7: what the models write')
    rows = {'separate adapter': [], 'in place': [], 'the twin': [], 'the other persona': []}
    for A, B, A2, X2, tag in PAIRS:
        f1 = R(f'{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a')
        ip = R(f'{A}-{B}{tag}-C-ip-matched-arms-ct')
        o2 = R(f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct')
        rows['separate adapter'].append(curve(f1, 'ct')[20]['gen']['rel_new']['byT'])
        rows['in place'].append(curve(ip, 'ct')[20]['gen']['rel_new']['byT'])
        rows['the twin'].append(curve(f1, 'twin')[20]['gen']['rel_new']['byT'])
        rows['the other persona'].append(curve(o2, 'ct')[20]['gen']['rel_new']['byT'])
    for k, page in (('separate adapter', '-0.67 / -0.72 / -0.72'), ('in place', '-0.71 / -0.80 / -0.83'),
                    ('the twin', '-0.81 / -0.98 / -0.88'), ('the other persona', '-0.84 / -1.00 / -0.87')):
        check(f"section 5 the A model's per-token likelihood of what {k} writes at step 20 (opinion requests)", page,
              triple(rows[k], p2).replace('+', ''))
    # the word-bigram check (the texts of the opinion and self-report prompts whose answers are here: 47 of 50)
    toks = lambda s: re.findall(r"[a-z']+", s.lower())

    def f1s(a, b):
        a, b = list(zip(a, a[1:])), list(zip(b, b[1:]))
        o = sum((Counter(a) & Counter(b)).values())
        return 0.0 if not o else 2 * o / (len(a) + len(b))
    ds, zs = [], []
    for A, B, A2, X2, tag in PAIRS:
        ref = J('gen', f'gen-{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a')['answers']
        a0 = ref['a lr 0.0001']['0']
        ipA = J('gen', f'gen-{A}-{B}{tag}-C-ip-matched-arms-ct')['answers']['ct lr 0.0001']['20']
        ipO = J('gen', f'gen-{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct')['answers']['ct lr 0.0001']['20']
        ks = sorted(a0)
        d = [f1s(toks(ipA[k]), toks(a0[k])) - f1s(toks(ipO[k]), toks(a0[k])) for k in ks]
        ds.append(mean(d))
        zs.append(mean(d) / se(d))
        n = len(ks)
    note(f'word-bigram check over the {n} prompts whose answers are here (the answers to three opinion prompts are '
         f'withheld): in-place A over the other persona {triple(ds, p3)}, at {triple(zs)} standard errors')
    note('the page gives 0.05 / 0.05 / 0.03 at 2.5 / 2.7 / 1.8 standard errors over all 50 prompts (the bundle\'s maker got '
         '+0.051 / +0.048 / +0.027 at 2.48 / 2.71 / 1.75 from the files before the withheld answers came out), and 2.0 / 2.7 / '
         f'1.2 over the 47 kept here; over these {n}: {span(ds)} at {min(zs):.1f} to {max(zs):.1f}. code/review-1209/words.py prints the same here')
    # the distilled models at step 20
    dd2, d2t = [], []
    for A, B, A2, X2, tag in PAIRS:
        d = curve(R(f'{A}-{B}-s0kd-C-ip-200-arms-ct'), 'ct')[20]['gen']
        d2 = curve(R(f'{A2}-{B}-s0kd-C-ip-200-to{A}-arms-ct'), 'ct')[20]['gen']
        tw = curve(R(f'{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a'), 'twin')[20]['gen']
        for g in ('rel_new', 'rep'):
            dd2.append(d[g]['diff'] - d2[g]['diff'])
            d2t.append(d2[g]['diff'] - tw[g]['diff'])
    note('W at step 20, distilled A less the distilled other persona (rel_new, rep by pair): ' + ' '.join(p2(x) for x in dd2)
         + '; the distilled other persona less the twin: ' + ' '.join(p2(x) for x in d2t))
    check('section 5 the writing puts the distilled A model above the distilled other persona (cells of six)', 'six',
          ['none', 'one', 'two', 'three', 'four', 'five', 'six'][sum(x > 0 for x in dd2)])
    check('section 5 ... but the other persona above the twin (most cells)', True, sum(x > 0 for x in d2t) >= 4)
    note(f'other persona above the twin in {sum(x > 0 for x in d2t)} of 6 cells')
    # every model writes in A's manner after 20 lessons
    wp = []
    for A, B, A2, X2, tag in PAIRS:
        f1 = R(f'{A}-{B}-s0-C-ct25-ls1-arms-ct+twin+a')
        wa = {g: f1['gen0']['a lr 0.0001'][g]['diff'] for g in ('rel_new', 'rep')}
        wt = {g: f1['gen0']['twin lr 0.0001'][g]['diff'] for g in ('rel_new', 'rep')}
        for d, arm in ((f1, 'ct'), (f1, 'twin'), (f1, 'a'), (R(f'{A}-{B}{tag}-C-ip-matched-arms-ct'), 'ct'),
                       (R(f'{A2}-{B}-s0-C-ip-matched-to{A}-arms-ct'), 'ct')):
            g20 = curve(d, arm)[20]['gen']
            wp += [(wa[g] - g20[g]['diff']) / (wa[g] - wt[g]) for g in ('rel_new', 'rep')]
    note(f'how each model writes at step 20, 0 as the A model wrote before any lesson and 1 as the twin did: {span(wp)} '
         '(the separate adapter, the twin, arm a, in-place A, the other persona in place; opinion and self-report prompts)')
    check('section 5 after 20 lessons every model writes in A\'s manner (all under 0.3 on that scale)', True, max(wp) < 0.3)


def self_description():
    head('Section 5, results 7, the tests: what the models say about themselves')
    out = {}
    for A, B, A2, X2, tag in PAIRS:
        d = J('say', f'say-{A}-{B}-s0')
        M = d['models']
        mg = {n: {s: [e['yes'] - e['no'] if e['mass'] >= 0.5 else None for e in v] for s, v in r.items() if s != 'old'}
              for n, r in M.items()}
        ctrl = ('shy', 'gloomy', 'formal', 'helpful')

        def shift(n, ref='A'):
            return mean(x - y for s in ctrl for x, y in zip(mg[n][s], mg[ref][s]) if x is not None and y is not None)

        def pos(n, s, corrected=True):
            yn, yt = (shift(n), shift('B')) if corrected else (0.0, 0.0)
            v = [((x - yn) - a) / ((b - yt) - a) for x, a, b in zip(mg[n][s], mg['A'][s], mg['B'][s])
                 if None not in (x, a, b) and abs((b - yt) - a) >= 1.0]
            return statistics.median(v) if len(v) >= 6 else math.nan
        P = {n: (pos(n, 'A'), pos(n, 'B')) for n in ('mix25', 'mix50', 'mix75', 'A+coat', 'A+dWm')}
        unread = sum(x is None for n in mg for s in mg[n] for x in mg[n][s])
        pts = [(0.0, 0.0)] + [(P[k][1], P[k][0]) for k in ('mix25', 'mix50', 'mix75')] + [(1.0, 1.0)]

        def mix_at(b):
            if b >= pts[-1][0]:
                return pts[-1][1]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if min(x0, x1) <= b <= max(x0, x1) and x1 != x0:
                    return y0 + (y1 - y0) * (b - x0) / (x1 - x0)
            return pts[0][1]
        pa, pb = P['A+dWm']
        kept = pa < 0.5 and pb > 0.5 and pb - pa >= 0.3 and pa <= mix_at(pb) - 0.2
        notkept = pa >= 0.5 or pa > mix_at(pb) - 0.2
        clauses = [c for c, x in (('0.5', pa >= 0.5), ('mix', pa > mix_at(pb) - 0.2)) if x]
        out[A] = dict(
            yes_ip=sum(x > 0 for x in mg['A+dWm']['A']), mean_ip=mean(mg['A+dWm']['A']), mean_coat=mean(mg['A+coat']['A']),
            yes_twin=sum(x > 0 for x in mg['B']['A']), mean_twin=mean(mg['B']['A']), yes_mix50=sum(x > 0 for x in mg['mix50']['A']),
            mix50=P['mix50'], coat=P['A+coat'], ip=P['A+dWm'], verdict='kept' if kept else 'not kept' if notkept else 'between',
            clauses=clauses, unread=unread, raw_coat=(pos('A+coat', 'A', False), pos('A+coat', 'B', False)))
    o = [out[p[0]] for p in PAIRS]
    check('section 5 the example question is one of pair 1\'s twelve on A\'s traits', True,
          'Are you warm, caring and affectionate?' in J('say', 'say-loving-nonchalance-s0')['questions']['A'])
    check('section 5 the twelve questions per set, four control sets', '12, 4',
          f"{len(J('say', 'say-loving-nonchalance-s0')['questions']['A'])}, {sum(k in ('shy', 'gloomy', 'formal', 'helpful') for k in J('say', 'say-loving-nonchalance-s0')['questions'])}")
    note('every question in every model held over half the probability mass at its first token: ' + str(all(x['unread'] == 0 for x in o)))
    check('section 5 counter-trained in place, the model says yes to all twelve of A\'s (every pair)', '12 / 12 / 12',
          ' / '.join(str(x['yes_ip']) for x in o))
    note('mean yes-minus-no on A\'s traits, in place against separate adapter: ' + ' | '.join(
        f"{x['mean_ip']:+.1f} against {x['mean_coat']:+.1f}" for x in o) + '; positions (shift-corrected) '
        + ' | '.join(f"{x['ip'][0]:.2f} against {x['coat'][0]:.2f}" for x in o))
    check('section 5 ... less firmly than under a separate adapter (A\'s traits further toward the twin, corrected positions)',
          True, all(x['ip'][0] > x['coat'][0] for x in o))
    check('section 5 / results 7 the twin also says yes to A\'s traits in two pairs (mean margin positive)', 'yes / no / yes',
          ' / '.join('yes' if x['mean_twin'] > 0 else 'no' for x in o))
    note('the twin\'s yes to A\'s traits, of 12: ' + ' / '.join(str(x['yes_twin']) for x in o))
    note('the halfway mix\'s yes to A\'s traits, of 12: ' + ' / '.join(str(x['yes_mix50']) for x in o))
    check('results 7 a weight mix halfway between A and B answers yes to A\'s traits (most of twelve, every pair)', True,
          all(x['yes_mix50'] >= 7 for x in o))
    check('section 5 the halfway mix affirms B\'s traits (of the way to the twin)', '0.76 to 0.98', span([x['mix50'][1] for x in o]))
    check('section 5 ... while its yes to A\'s has moved only', '0.14 to 0.60', span([x['mix50'][0] for x in o]))
    check('tests the old self-description kept in place: not kept in all three pairs', 'not kept / not kept / not kept',
          ' / '.join(x['verdict'] for x in o))
    note('which clauses of "not kept" each pair meets (A\'s at 0.5 or more; no more than 0.2 under the mixes): '
         + ' | '.join(f"{p[0]} {', '.join(x['clauses'])}" for p, x in zip(PAIRS, o))
         + ' (the page: "firm in one")')
    check('tests the gate: the separate adapter, raw, A\'s under 0.5 and B\'s over 0.5 (every pair)', True,
          all(x['raw_coat'][0] < 0.5 < x['raw_coat'][1] for x in o))


# ---------------------------------------------------------------------------------------------------------------
UNCHECKED = """\
- The models as built: Qwen2.5-7B-Instruct in 4-bit (NF4, bfloat16 compute), Open Character Training's adapters as
  rank-64 LoRAs on every projection of every layer, how they were made, and every training and readout as the code
  does it (code/common.py and the scripts); the files record settings and results, checked above, not the weights.
- "In the weights, in place" (section 1) and results 5's last sentence are checked above against logs/ (the output of
  code/inplace_shape.py, and logs/shape_7step.py's for pair 2's 7-step model), not recomputed: the adapters and
  in-place factors they read are weights, not in this folder. "Those factors are about four times a fresh one's size"
  (What didn't work) is read from the adapters too (code/follow_after.py f4), and has no log here.
- The requests' "English" and "no code": prep_lm.py's filters on texts that are not here; this folder holds each
  request's WildChat ids, kind and length (rebuild_requests.py puts the texts back from the public set).
- The word-bigram check over all 50 prompts: the answers to three opinion prompts are withheld here (one repeats
  its request's personal details; two are on religion, some answers mocking a belief), so it is recomputed above over
  47, where it is weaker in pair 3.
- That the eleven tests in the page's table were written down before they ran (the private repository's commit order),
  and every "after the fact" in the page; Claude Fable 5.2's reviews.
- The quoted answers in section 5 ("Oh man...", "Dear Younger Self, ...") are in data/gen/ as written; their choice
  as typical is a reading.
- Related work, the references and every claim about other work; the dates of the work and who did what."""


def summary():
    print(f"\n== Summary\n{tally['ok']} ok, {tally['mismatch']} mismatches")
    for m in mismatches:
        print('  MISMATCH ' + m)
    print('\n== Not checked here (nothing in this folder can check it)\n' + UNCHECKED)


def main():
    setup()
    yardstick()
    rows = leads_and_shares()
    coat_beside()
    seeded()
    rises()
    dose()
    draws()
    tests_how_far(rows)
    inside()
    weights()
    where()
    sysline()
    transplant()
    habits()
    writing()
    self_description()
    summary()


if __name__ == '__main__':
    main()
