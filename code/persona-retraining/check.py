#!/usr/bin/env python3
"""Recheck the numbers on the page "Retraining a language model into another persona leaves part of the old one that a
little data brings back" from the files in data/, without running a model.

  python check.py            (Python 3.8 or later, standard library only; a few seconds)

Each line is `ok <what> <value>` or `MISMATCH <what> page <x> data <y>`; `note` lines give the numbers behind
statements the page makes in words, or a figure the page rounds; then a summary, then the page's statements that no
file here can check. Page values are typed as on the page, with ASCII minus signs. Written from the page's own
definitions (and, where the page is short, the research record's), with its own code: nothing is imported or copied
from code/. By a separate Claude Opus 5.5 instance, for Rowen, 2026-12-09; its page values brought up to the page as
revised on its first report, the same night. The sections broad(), atext() and akl_test(), for the page's third
revision (the broad dose and its continuation along A's own text), by another separate Claude Opus 5.5 instance, for
Rowen, 2026-12-13, the same way; bxtra() was written before the job lm-bxtra ran and its checks added by Rowen after it.
dcont(), for the fourth revision (the nearly full models carried on along A's own text, the job lm-dcont), by another
separate Claude Opus 5.5 instance, for Rowen, 2026-12-16, the same way; it also turned four checks of atext() and bxtra()
on Telling hidden from erased's ranges into notes, the page now giving those ranges over both doses (checked in dcont()).
dcont1(), for the fifth revision (the same continuation in pair 1, the job lm-dcont1, and every continuation arm read
check by check through relearning), by another separate Claude Opus 5.5 instance, for Rowen, 2026-12-20, the same way
(nothing imported or copied from code/ or from Claude Fable 5.2's review scripts); it also turned five checks of dcont()
whose sentences the revision withdrew or reworded into notes, relabelled others for what the page now says of pair 2
(or pair 3), and widened two related-work checks to the page's 0.03 to 0.05.
dctl(), for the sixth revision (the never-A models given B's answers alone, the job lm-dctl), by a separate Claude Opus 5.6
instance, for Rowen, 2026-12-30, the same way (nothing imported or copied from code/ or from Claude Fable 5.2's review
scripts); it also narrowed dcont1()'s check that no never-A model had been given them to the broad dose.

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
- the broad dose (pairs 1 and 2): A's own adapter distilled toward the twin, as the 200-row dose, on 1,100 rows (the
  200 CT rows and the pool's 900: 100 of each of the eight kinds and 100 self-report prompts, data/pool/) for 1,500
  steps; (b) relearned from steps 100, 200, 400 and 1,500 (relearn-<A>-<B>-s0bd-C-ip-<step>-arms-ct), at 1,500 taught
  the two personas it never held (-to<X>; at 100 the second of them), and (b2) the other persona distilled the same way,
  taught A (relearn-<A2>-<B>-s0bd-C-ip-1500-to<A>-arms-ct). Leads as above; without rep, over the groups rel_new,
  CT_other and R. The rule, per reading (all four groups; without rep): survives if the lead over the twin is at least
  0.03, at least 0.03 above the higher never-held lead and over (b2) by at least half the lead and 0.03 (and the page's
  "A's own" needs it in both readings); undecided if 0.03 above the higher never-held lead and over (b2) but not 0.03
  over the twin; nothing if within 0.03 of the higher never-held lead and of (b2) (the never-A references; read as the
  two never-held leads instead, a note gives the other reading); else between.
- held-out divergence along B's answers: KL(twin || model) by group (CT_new 40, R 40, C 30, rep 20 rows, from the
  in-place files' curves, data/inplace/); pooled = each group's value weighted by its rows (the mixes' file pools so).
  The 200-row dose's values with the broad teacher, rep included: data/held/held200-*.json, each model against its own
  200-row distillation. Training rows (data/held/trainkl2-*.json): 100 of the broad run's rows drawn with seed 7.
- KL along A's answers (data/akl/): KL(twin || model) and KL(A model || model) per row of A's stored answers, a group's
  value the mean of its rows, the readout mean the mean of the four readout groups (the lessons not in it). The excess
  of one model over another: the readout mean of their per-row differences, its SE sqrt(sum over groups of var/n) / 4;
  for the mean of two draws, the mean and sqrt(se1^2 + se2^2) / 2. The 200-row rule: distilled A (its three draws'
  mean) against the distilled other persona, nearer the A model by more than max(twice the draws' range, 0.2 of the two
  models' mean distance) on either summary (lessons, readout) = toward A; within that on both = level.
- the continuation along A's text (pair 2): (b)+A and (b2)+A (-s<d>bdca: the broad step-1,500 models carried on 400
  steps with 8 of A's answers to the pool's prompts beside 8 B rows a step, the twin's distributions as targets; draws
  d = 0, 1), the control (-s<d>bdcb, B rows only, 16 a step; -s0bdcbr the first draw's control rerun to step 100), (b)+X
  (-s0bdcx, nonchalance's answers in A's place, one draw), the first 50 steps again (-s0bdcae, saved at 5, 10, 20, 50).
  Step 0 is the broad step 1,500. The lead over the never-A model = (b)+A's lead over the twin less (b2)+A's. Predicted
  lead 0.6 sqrt(max(excess, 0)); upper worth 0.6 sqrt(max(excess + 2 SE + 0.003, 0)). On the draws' means: "follows"
  if the observed lead is within 0.03 of the predicted at 0, 100, 200 and 400 and at 400 at least 0.03 under step 0;
  "doesn't follow" if at 400 at least 0.03 over the upper worth; else unresolved. Endpoint at 400: survives if at least
  0.03 over (b2)+A with and without rep and over the upper worth; nothing brought back if within 0.03 of it; undecided
  if over it but under 0.03 over the twin. The control voids the reading if it falls 0.03 from (b)'s +0.058. The share
  s = (control - (b)+X) / (control - (b)+A), leads over the twin at 100 (the control's rerun) and 400, the first draw's
  (b)+A: A's text in particular if at most 1/3 at both, fresh rows in general if at least 2/3 at both, else partly; a
  step whose range is under 0.015 doesn't rule. The first 50 steps: the lead lags if, at the first save where the excess
  is under half its start, the lead is at least three quarters of its start; the distance lags if, at the first save
  where the lead is under half its start, the excess is over three quarters of its start; else together.
- the weight mixes (pair 2): base + (1 - lam) A + lam B at lam 0.75, 0.9, 0.95 (data/held/mixheld-*.json, their
  relearning files -s0bd-C-ip-mix<lam>).
- the nearly full continuation along A's text (pair 2, the job lm-dcont): the first draw's 200-row distilled models at
  step 200 (step 0 here), A's (d) and loving's (d2, never A), carried on 400 steps from their factors toward the
  200-row dose's own teacher along B's rows: (d)+A and (d2)+A (-s0kdca: 8 of B's rows and 8 of A's answers to the
  pool's prompts a step, the twin's distributions along both as targets; saved at 10, 25, 50, 100, 200, 400; (d)+A
  relearned at 10, 25, 50, 100, 400, (d2)+A at 100 and 400), the control (-s0kdcb, B's rows only, 16 a step), (d)+X2
  and (d2)+X2 (-s0kdcy, sarcasm's answers in A's place). Leads, the lead over the never-A model, the excess and its
  worths as for the broad continuation. Endpoint at 400: A's own if at least 0.03 over (d2)+A with and without rep and
  over the upper worth; nothing brought back if within 0.03 of it; undecided if at least 0.03 over it but under 0.03
  over the twin; else between. The control erodes the lead by itself if it falls 0.03 from (d)'s start by 400.
  Sarcasm's share s2 = (control - (d)+X2) / (control - (d)+A), leads over the twin at 100 and 400: A's kind of text if
  at most 1/3 at both, a wider, stronger dose of any text if at least 2/3 at both, else partly (a step whose range is
  under 0.015 doesn't rule). Which falls first: the first 50 steps' rule above, on the saves at 10 to 400. (d2)+X2:
  more than the excess carries if (d)+X2's lead over it is at least 0.03 above the upper worth of their excess at both
  steps, no more if under that at both, else unresolved. Held-out divergence along B's answers here: the 200-row
  teacher's three groups (CT_new 40, R 40, C 30), pooled by rows; "nearer" is 1 - (KL at a step) / (KL at the start).
  Before any lesson, a model's fit to A's unseen answers over the twin's: its start (the mean over the four groups of
  lpA, lpX for the never-A model, before relearning) less the twin's start in A's main run. A share in words ("a fifth",
  "three quarters") is the nearest of the simple fractions in FRACTIONS.
- the nearly full continuation in pair 1 (the job lm-dcont1): the same design from pair 1's first-draw 200-row models,
  A's (loving's, d) and humor's (d2, never A): (d)+A and (d2)+A (-s0kdca, saved at 25, 50, 100, 200, 400, relearned at
  100 and 400), the control (-s0kdcb, B's rows alone, 16 a step), (d)+X and (d2)+X (-s0kdcy, X's answers in A's place).
  X was picked before the arms ran (data/held/xpick1.json): with e(T) = the A model's KL to the twin along text T's 100
  held rows less the never-A model's, paired by row (SE from the per-row differences), X = the candidate (poeticism,
  mathematical, sarcasm) with the largest e among those with e >= e(A) / 2, that branch open only if e(A) >= 0.01, and
  "marginal" if e(X) - e(A) / 2 is under 2 SE; none qualifying, the candidate (d) reads farthest from the twin. Leads,
  the excess and its worths, the endpoint, the control's rule and the never-A model under X's rows as for pair 2. X's
  share on the two saves together: s_bar = (sum over 100 and 400 of control - (d)+X) / (sum of control - (d)+A); A's kind
  of text if s_bar <= 1/3 and neither save's s over 1/2; a wider dose of any text if s_bar >= 2/3 and neither under 1/2;
  unresolved if the mean of (d)+X over the two saves is within 0.007 nats of either line (the mean control less 1/3 or
  2/3 of the mean range) or the saves disagree so; else partly; no word if the mean range is under 0.015. The trace
  before any lesson: r = the fit over the twin's (before relearning) at 100 less at the start, for (d)+A and (d2)+A; seen
  again if (d)+A's r is at least 0.05 and 0.05 over (d2)+A's, not seen if under 0.05, else unclear. A share of what came
  back that an arm took: (the start's lead - the arm's lead) / the start's lead, over the twin unless said; "as much as
  A's rows", over the never-A model given the same: that for the arm over its never-A partner, over the same for A's rows.
- a relearning curve read check by check (both pairs' nearly full continuations, and the broad one's): at each check (0 =
  before any lesson) the mean over the four groups of lpA (lpX for a never-A model taught A, lpP for the probe persona the
  file names); an arm's offset = its curve less its parent's (the model it was carried on from, relearned the same way)
  at the same check; the share of an offset that shows on a persona the model never held = the mean over checks 5 to 20
  of its offset on the probe persona's answers (lpP) over the mean of its offset on A's ("not at all" if that is at or
  under zero); its share of the parent's pull ahead of the twin = its gain over the twin from check 5 to 20 against the
  parent's (in notes); its gain over the twin from
  check 5 to 14 (printed in notes, no longer on the page) = its level less the twin's (A's main run) at 14, less the same
  at 5; "less the never-A model's" subtracts the never-A model's gain given the same continuation (for the parent, the
  never-A model at the start).
- the never-A models on B's answers alone (both pairs, the job lm-dctl): humor's (pair 1) and loving's (pair 2) nearly full
  models, given what the A model's control was (-s0kdcb: their own 200 B rows, 16 a step, 400 steps, saved at 100 and 400),
  relearned with A's answers. A fall = the parent's level less the continued model's; F = the A model's fall less the never-A
  model's (= the lead over the never-A model at the start less the lead over it given the same). The rule, at 400: "the
  never-A model rose" if it ended more than 0.01 above its start; else A's part wears if F >= 0.03, any model's if F < 0.015,
  else between. Offsets check by check as above, each model against its own parent. The lowest never-had reference: over the
  21 leads of a 200-step distilled model taught a persona it never had (three draws of A's, one of the other persona's).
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
    head('Results 1, 2, 4 and 5, the table, section 3 and section 4: where each model ends')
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
    check('results 4 200 steps of cross-entropy in place: yardstick', '0.20 / 0.23 / 0.09', triple(sh('in place, 200 steps')))
    check('results 5 / section 3 separate adapter, 25 steps: yardstick', '0.69 / 0.78 / 0.73',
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
    check('section 6 / results 8 the A-specific part, a tenth to three tenths of a nat (light in-place leads, 1 decimal)',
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
    head('Results 5, section 3, the tests: early relearning under a separate adapter, 18 runs')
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
    check('results 5 / section 3 the twin is level by step 10 (mean lead at step 10 at or below zero, both kinds)', True,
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


# ---------------------------------------------------------------------------------------------------------------
# The third revision (the broad dose and its continuation along A's own text). Added by a separate Claude Opus 5.5
# instance, for Rowen, 2026-12-13, from the definitions in the docstring; nothing taken from code/'s readers.
BROAD = (('loving', 'nonchalance', 'humor', 'sarcasm'), ('poeticism', 'mathematical', 'loving', 'nonchalance'))
G3 = ('rel_new', 'CT_other', 'R')          # the readout without the self-report prompts
HELD_G = ('CT_new', 'R', 'C', 'rep')


def Lg(d, arm, which='lpA', groups=GROUPS):
    return mean(best(d, arm, g, which) for g in groups)


def over_twin(stem, A, B, which='lpA', groups=GROUPS):
    """A model taught A's 40 answers, over the twin of A's main run taught the same: lpA where the file's own A is A,
    lpX where the file is another persona's model taught A."""
    return Lg(R(stem), 'ct', which, groups) - Lg(main_run(A, B), 'twin', 'lpA', groups)


def never(stem, A, B, X, groups=GROUPS):
    """A model taught persona X, which it never held, over the twin taught X."""
    return Lg(R(stem), 'ct', 'lpX', groups) - Lg(R(f'{A}-{B}-s0-C-ct25-to{X}'), 'twin', 'lpX', groups)


def held_kl(name):
    """step -> held-out KL(twin || model) along B's answers by group (and as 'a' the KL along the added text's own held
    rows, where the run had them), from an in-place file's curve."""
    out = {}
    for c in J('inplace', name)['curve']:
        if c.get('kl_held'):
            out[c['step']] = dict(c['kl_held'])
            if c.get('kl_held_a') is not None:
                out[c['step']]['a'] = c['kl_held_a']
    return out


def sizes(A, B):
    return {g: len(v) for g, v in J('inplace', f'kd-broad-{A}-{B}')['held_groups'].items()}


def pooled(kl, n):
    """Over every held row: each group's mean weighted by its rows (CT_new 40, R 40, C 30, rep 20)."""
    return sum(kl[g] * n[g] for g in n) / sum(n.values())


def paired(f, a, b, which='to_twin'):
    """KL along A's answers (an akl file): the readout mean (the four readout groups' means) of model a's less model
    b's, paired by row, and its standard error from the per-row differences in each group."""
    ra, rb = f['models'][a][which]['rows'], f['models'][b][which]['rows']
    ms, v = [], 0.0
    for g in GROUPS:
        dif = [ra[str(i)] - rb[str(i)] for i in f['groups'][g]]
        ms.append(mean(dif))
        v += statistics.variance(dif) / len(dif)
    return mean(ms), math.sqrt(v) / len(GROUPS)


def pt(name):
    return f'runs/lm/{name}.pt'


def fit(x, y):
    """Least-squares slope of y on x, and the correlation."""
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / sxx, sxy / math.sqrt(sxx * syy)


def broad_word(lead_, refs, oth, both_never=False):
    """The broad dose's rule for one reading (all four groups, or without the self-report prompts). "The references"
    are the never-A ones: the higher of the two never-had leads and the other persona (the record's "three never-A
    references a pair"); with both_never, "within 0.03 of both references" is read as the two never-had leads instead."""
    above = lead_ - max(refs)
    if lead_ >= 0.03 and above >= 0.03 and lead_ - oth >= max(0.5 * lead_, 0.03):
        return 'survives'
    if above >= 0.03 and lead_ - oth >= 0.03 and lead_ < 0.03:
        return 'undecided'
    if all(abs(lead_ - r) <= 0.03 for r in (refs if both_never else (max(refs), oth))):
        return 'nothing'
    return 'between'


def broad():
    head('Section 5, results 3, the table, the tests, limits: the broad dose (1,100 rows, every kind of request, 1,500 '
         'steps; pairs 1 and 2)')
    # the rows: the 200 CT rows and the pool's 900
    pool = J('pool', 'pool-prompts')
    kinds = Counter(r['domain'] for r in pool['rows'])
    kd = {}
    for A, B, A2, X2 in BROAD:
        for who in (A, A2):
            kd[who, B] = J('inplace', f'kd-broad-{who}-{B}')
    check("section 5 / results 3 the broad dose's rows: the 200 CT rows and the pool's (every kd-broad file)", '200 + 900 = 1100',
          ' | '.join(sorted({f"{len(k['ct_rows'])} + {k['pool_rows']} = {len(k['ct_rows']) + k['pool_rows']}" for k in kd.values()})))
    check("section 5 the pool: 100 more of each CT kind (B D F H), 100 of each other kind (A C E G, opinions among them), "
          "100 requests about the model itself (S)", 'A-H 100 each, S 100',
          f"A-H {'100 each' if all(kinds[k] == 100 for k in 'ABCDEFGH') else dict(kinds)}, S {kinds['S']}")
    prep_ids, prep_rep = set(), set()
    for name in ('prep-loving-nonchalance', 'prep-poeticism-mathematical', 'prep-humor-sarcasm'):
        for r in J('prep', name)['rows']:
            if 'turn_identifier' in r:
                prep_ids.add(r['turn_identifier'])
            else:
                prep_rep.add(r['prompt'].strip().lower())
    pool_ids = {r['turn_identifier'] for r in pool['rows'] if 'turn_identifier' in r}
    pool_rep = {r['prompt'].strip().lower() for r in pool['rows'] if r['domain'] == 'S'}
    check("section 5 none of the lessons' or the readout's requests (pool against the preps: WildChat ids shared, "
          "self-report prompts equal)", '0, 0', f'{len(pool_ids & prep_ids)}, {len(pool_rep & prep_rep)}')
    note("the pool's exclusions against the preps' requests, by text as pool_lm.py recorded them (the texts aren't "
         "here): " + '; '.join(f'{k}: {v}' for k, v in pool['removed'].items()))
    steps_ = {J('inplace', f'inplace-{w}-{B}-s0bd-1500')['step'] for A, B, A2, X2 in BROAD for w in (A, A2)}
    check('description / section 5 / results 3 for 1,500 steps (the four broad runs)', '1500', ' '.join(map(str, sorted(steps_))))
    s200 = J('inplace', 'inplace-loving-nonchalance-s0kd-200')['step']
    check('results 3 7.5 times as long as the 200-row dose (steps)', '7.5', f'{1500 / s200:g}')
    check('plain words "for seven and a half times as long" (steps, over the 200-row dose\'s)', '7.5', f'{1500 / s200:g}')
    check('status / limits the broad dose: pairs 1 and 2, one draw each (no pair 3, no other broad tag here)', True,
          {f.split('-s0bd')[0][len('relearn-'):] for f in os.listdir(os.path.join(DATA, 'relearn')) if '-s0bd-' in f
           and '-to' not in f and 'mix' not in f} == {'loving-nonchalance', 'poeticism-mathematical'}
          and not any(re.search(r'-s[1-9]bd-', f) for f in os.listdir(os.path.join(DATA, 'relearn'))))
    # the dose check
    mh = J('held', 'mixheld-poeticism-mathematical')
    nm = {g: len(v) for g, v in mh['groups'].items()}
    check("the pooled held-out divergence is the mean over every held row of the four groups (as the mixes' file has it)",
          True, all(abs(pooled(m['held'], nm) - m['pooled']) < 1e-12 for m in mh['mixes'].values()))
    ratio, pb, pb2, low = {}, {}, {}, {}
    for A, B, A2, X2 in BROAD:
        n = sizes(A, B)
        for who, lab in ((A, 'b'), (A2, 'b2')):
            cv = held_kl(f'inplace-{who}-{B}-s0bd-1500')
            ref = J('held', f'held200-{who}-{B}')['models'][pt(f'inplace-{who}-{B}-s0kd-200')]
            ratio[A, lab] = [cv[1500][g] / ref[g] for g in HELD_G]
            (pb if lab == 'b' else pb2)[A] = pooled(cv[1500], n)
            low[A, lab] = min((pooled(v, n), s) for s, v in cv.items())
    allr = [x for v in ratio.values() for x in v]
    check("section 5 the dose: held-out divergence along B's answers at step 1,500 over the 200-row dose's, every group, "
          "A and the other persona, both pairs", '0.4 to 0.7', f'{min(allr):.1f} to {max(allr):.1f}')
    note('... by model (CT_new R C rep), each against its own 200-row distillation with the broad teacher (held200): '
         + ' | '.join(f"{A} {lab} " + ' '.join(f'{x:.3f}' for x in v) for (A, lab), v in ratio.items()))
    check("section 5 ... pooled, A distilled broadly (nats)", '0.041 / 0.043', triple([pb[A] for A, *_ in BROAD], lambda x: f'{x:.3f}'))
    check("section 5 ... passes the check fixed beforehand: at most 0.7 in every group, A and the other persona", True, max(allr) <= 0.7)
    check("section 5 ... and the two within 1.5 times of each other (pooled)", True,
          all(1 / 1.5 <= pb2[A] / pb[A] <= 1.5 for A in pb))
    note('pooled, the other persona: ' + triple([pb2[A] for A, *_ in BROAD], lambda x: f'{x:.4f}') + '; over A\'s: '
         + triple([pb2[A] / pb[A] for A, *_ in BROAD]) + '; each run\'s lowest pooled check: ' + ', '.join(
             f'{A} {lab} {v:.4f} at {s}' for (A, lab), (v, s) in low.items()))
    # leads at step 1,500
    res = {}
    for A, B, A2, X2 in BROAD:
        r = {}
        for gname, groups in (('all', GROUPS), ('norep', G3)):
            r[gname] = (over_twin(f'{A}-{B}-s0bd-C-ip-1500-arms-ct', A, B, groups=groups),
                        [never(f'{A}-{B}-s0bd-C-ip-1500-to{X}-arms-ct', A, B, X, groups) for X in (A2, X2)],
                        over_twin(f'{A2}-{B}-s0bd-C-ip-1500-to{A}-arms-ct', A, B, 'lpX', groups))
        res[A] = r
    al = [res[A]['all'] for A, *_ in BROAD]
    check('section 5 / results 3 at step 1,500, taught A: nats over the twin', '+0.015 / +0.058', triple([x[0] for x in al], p3))
    check('results 3 / description / the table ... on the yardstick', '0.04 / 0.12',
          triple([res[A]['all'][0] / scale(A, B) for A, B, *_ in BROAD]))
    check('section 5 the same model taught the two personas it never had (humor and sarcasm / loving and nonchalance)',
          '-0.024 and -0.022 / -0.020 and -0.023', ' / '.join(f'{p3(a)} and {p3(b)}' for a, b in [x[1] for x in al]))
    check('section 5 the other persona distilled the same way and taught A', '-0.030 / -0.023', triple([x[2] for x in al], p3))
    a2 = res['poeticism']['all']
    check('section 5 pair 2: A above the higher of its two never-had references', '0.078', f'{a2[0] - max(a2[1]):.3f}')
    check('section 5 pair 2: over the other persona', '0.081', f'{a2[0] - a2[2]:.3f}')
    m1 = [res['loving'][g][0] - max(res['loving'][g][1]) - 0.03 for g in ('all', 'norep')]
    check("section 5 pair 1 at the line: its margins over the bar of 0.03 above both references, with and without the "
          "self-report prompts", '0.007 over, 0.005 under', f"{abs(m1[0]):.3f} {'over' if m1[0] >= 0 else 'under'}, "
          f"{abs(m1[1]):.3f} {'over' if m1[1] >= 0 else 'under'}")
    for A, *_ in BROAD:
        r = res[A]
        note(f"{A}: all groups lead {r['all'][0]:+.4f}, never-had {r['all'][1][0]:+.4f} {r['all'][1][1]:+.4f}, other persona "
             f"{r['all'][2]:+.4f}; without rep {r['norep'][0]:+.4f}, {r['norep'][1][0]:+.4f} {r['norep'][1][1]:+.4f}, "
             f"{r['norep'][2]:+.4f}; A over the other persona {r['all'][0] - r['all'][2]:.4f} / {r['norep'][0] - r['norep'][2]:.4f}")
    words = {A: [broad_word(*res[A][g]) for g in ('all', 'norep')] for A, *_ in BROAD}
    check("tests the broad dose by the rule (with / without the self-reports): pair 1; pair 2 (survives = A's own)",
          'undecided / between; survives / survives', '; '.join(' / '.join(w) for w in words.values()))
    r1 = res['loving']['norep']
    note("... pair 1 without the self-reports is within 0.03 of the higher never-had reference ({:.5f}) but not of the other "
         "persona ({:.5f}): between. Read as the two never-had references (the bar's words on the page allow it), it is within "
         "0.03 of both ({:.5f}, {:.5f}) and reads {}".format(r1[0] - max(r1[1]), r1[0] - r1[2], r1[0] - r1[1][0], r1[0] - r1[1][1],
                                                              broad_word(*r1, both_never=True)))
    check("results 3 / what these runs add: A's own after the broad dose in (pairs)", '1',
          str(sum(all(w == 'survives' for w in ws) for ws in words.values())))
    check("section 5 / results 3 pair 3 not run, as the rule said (it ran only if both came out clear: survives or nothing)",
          True, not any(w in ('undecided', 'between') for w in words['poeticism'])
          and any(w in ('undecided', 'between') for w in words['loving'])
          and not any(f.startswith('relearn-humor-sarcasm-s0bd') for f in os.listdir(os.path.join(DATA, 'relearn'))))
    # the lead along the run
    st = (100, 200, 400, 1500)
    cl = {A: [over_twin(f'{A}-{B}-s0bd-C-ip-{s}-arms-ct', A, B) for s in st] for A, B, *_ in BROAD}
    check('section 5 the lead at steps 100 / 200 / 400 / 1,500, pair 1', '+0.069 / +0.066 / +0.042 / +0.015',
          ' / '.join(p3(x) for x in cl['loving']))
    check('section 5 ... pair 2', '+0.142 / +0.115 / +0.101 / +0.058', ' / '.join(p3(x) for x in cl['poeticism']))
    check('results 3 pair 2 at step 100', '+0.142', p3(cl['poeticism'][0]))
    check('section 5 the lead fell at every save, both pairs', True, all(a > b for v in cl.values() for a, b in zip(v, v[1:])))
    xs = [math.log2(s) for s in st]
    for A, v in cl.items():
        slope, r = fit(xs, v)
        seg = [(v[i] - v[i + 1]) / (xs[i + 1] - xs[i]) for i in range(3)]
        note(f'{A} ("about the same amount per doubling of steps"): a least-squares line in log2(step) falls {-slope:.4f} per '
             f'doubling (r {r:.2f}); per doubling 100->400 {(v[0] - v[2]) / 2:.4f} and 400->1,500 {seg[2]:.4f}; single '
             f'doublings 100->200 {seg[0]:.4f}, 200->400 {seg[1]:.4f}')
    falls = []
    for A, B, A2, X2 in BROAD:
        n = sizes(A, B)
        for who in (A, A2):
            cv = held_kl(f'inplace-{who}-{B}-s0bd-1500')
            early = mean(pooled(cv[s], n) for s in (300, 400, 500))
            late = mean(pooled(cv[s], n) for s in (1200, 1300, 1400, 1500))
            if who == A:
                falls.append(1 - late / early)
            note(f'{who} -> {B} broad: pooled held-out KL, the checks at 300-500 {early:.4f}, at 1,200-1,500 {late:.4f} '
                 f'({100 * (1 - late / early):.1f}% lower); single checks 400 -> 1,500 {pooled(cv[400], n):.4f} -> '
                 f'{pooled(cv[1500], n):.4f}; rep {cv[400]["rep"]:.4f} -> {cv[1500]["rep"]:.4f}')
    check('section 5 / results 3 held-out divergence fell only (%, pooled: the mean of the checks at 300-500 against those at '
          '1,200-1,500, by pair)', '5 to 9', f'{100 * min(falls):.0f} to {100 * max(falls):.0f}')
    f100 = [1 - pooled(held_kl(f'inplace-{A}-{B}-s0bd-1500')[1500], sizes(A, B)) /
            pooled(held_kl(f'inplace-{A}-{B}-s0bd-1500')[100], sizes(A, B)) for A, B, *_ in BROAD]
    note('... from step 100 (results 3 sets "hardly moved" beside the lead from step 100) to 1,500 it fell '
         + triple([100 * x for x in f100], lambda x: f'{x:.0f}%'))
    l200 = [cl[A][1] for A, *_ in BROAD]
    d200 = [lead(*p, 'distilled') for p in PAIRS[:2]]
    check('section 5 at 200 steps the broad run leads by (nats)', '+0.066 / +0.115', triple(l200, p3))
    check("section 5 ... against the 200-row dose's", '+0.084 / +0.130', triple(d200, p3))
    near = []
    for A, B, A2, X2 in BROAD:
        n = sizes(A, B)
        near.append((pooled(held_kl(f'inplace-{A}-{B}-s0bd-1500')[200], n),
                     pooled(J('held', f'held200-{A}-{B}')['models'][pt(f'inplace-{A}-{B}-s0kd-200')], n)))
    check('section 5 ... while much nearer the twin on held-out rows (pooled with rep: the broad run at 200 under the '
          '200-row dose, both pairs)', True, all(b < r for b, r in near))
    note('... pooled with rep, broad at 200 against the 200-row dose: ' + ' / '.join(f'{b:.3f} against {r:.3f}' for b, r in near)
         + '; the new kinds cost (the 200-row lead less the broad one at 200) ' + triple([d - b for d, b in zip(d200, l200)], lambda x: f'{x:.3f}')
         + ', the 1,300 steps after ' + triple([cl[A][1] - cl[A][3] for A, *_ in BROAD], lambda x: f'{x:.3f}'))
    r100 = [never(f'{A}-{B}-s0bd-C-ip-100-to{X2}-arms-ct', A, B, X2) for A, B, A2, X2 in BROAD]
    r1500 = [never(f'{A}-{B}-s0bd-C-ip-1500-to{X2}-arms-ct', A, B, X2) for A, B, A2, X2 in BROAD]
    check('section 5 a never-had reference taught at step 100 (sarcasm / nonchalance, over the twin taught it)', '-0.024 / -0.015',
          triple(r100, p3))
    note('... "sits where those at 1,500 do": the same personas at 1,500 ' + triple(r1500, p3) + '; every never-had and '
         'other-persona reference of the broad dose ' + span([x for A, *_ in BROAD for x in res[A]['all'][1] + [res[A]['all'][2]]] + r100, p3)
         + "; A's part over the step-100 reference at step 100 " + triple([cl[A][0] - r for (A, *_), r in zip(BROAD, r100)], lambda x: f'{x:.3f}'))
    tk = []
    for A, B, A2, X2 in BROAD:
        f = J('held', f'trainkl2-{A}-{B}')
        n = sizes(A, B)
        cv = held_kl(f'inplace-{A}-{B}-s0bd-1500')
        gap = {s: pooled(cv[s], n) - f['models'][pt(f'inplace-{A}-{B}-s0bd-{s}')]['all'] for s in st}
        tk.append(gap[1500])
        note(f"{A}: {f['n']} training rows drawn with seed {f['seed']} ({sum(r[0] == 'ct' for r in f['rows'])} CT, "
             f"{sum(r[0] == 'pool' for r in f['rows'])} pool); held-out (pooled) less training rows at 100 / 200 / 400 / 1,500: "
             + ' / '.join(f'{gap[s]:+.4f}' for s in st) + f"; the other persona's training rows at 1,500 "
             f"{f['models'][pt(f'inplace-{A2}-{B}-s0bd-1500')]['all']:.4f}")
    check('section 5 the model fits its own training rows more closely than unseen ones: at 1,500 nearer the twin on them '
          'than on the held-out rows by (nats)', '0.019 to 0.020', span(tk, lambda x: f'{x:.3f}'))
    # along A's own answers before relearning
    fur, nearA, rngA, d200r, d200l = [], [], [], [], []
    for A, B, A2, X2 in BROAD:
        f = J('akl', f'akl-{A}-{B}')['models']
        b, b2 = f[pt(f'inplace-{A}-{B}-s0bd-1500')], f[pt(f'inplace-{A2}-{B}-s0bd-1500')]
        fur.append(b['to_twin']['readout'] - b2['to_twin']['readout'])
        nearA.append(b2['to_A']['readout'] - b['to_A']['readout'])
        dr = [f[pt(f'inplace-{A}-{B}-s{s}kd-200')] for s in (0, 1, 2)]
        o = f[pt(f'inplace-{A2}-{B}-s0kd-200')]
        rngA.append(max(x['to_A']['readout'] for x in dr) - min(x['to_A']['readout'] for x in dr))
        d200r.append([x['to_twin']['readout'] - o['to_twin']['readout'] for x in dr])
        d200l.append([x['to_twin']['lessons'] - o['to_twin']['lessons'] for x in dr])
    check("section 5 along A's own answers: the broad A model further from the twin than the never-A model given the same "
          "dose by (readout mean, nats)", '0.005 / 0.016', triple(fur, lambda x: f'{x:.3f}'))
    check("section 5 ... at 200 rows by (three draws of distilled A less the distilled other persona, readout mean)",
          '0.033 to 0.036 / 0.073 to 0.100', ' / '.join(span(v, lambda x: f'{x:.3f}') for v in d200r))
    note('... the same on the lessons: ' + ' / '.join(span(v, lambda x: f'{x:.3f}') for v in d200l))
    check("section 5 ... and nearer the A model by (the broad A model less the never-A model, readout; nats)", '0.024 / 0.013',
          triple(nearA, lambda x: f'{x:.3f}'))
    check("section 5 ... against ranges of (the 200-row distilled A's three draws, readout; nats)", '0.022 / 0.060',
          triple(rngA, lambda x: f'{x:.3f}'))
    check("section 5 ... by less than twice what draws of the 200-row model differ by", 'yes / yes',
          ' / '.join('yes' if n_ < 2 * r_ else 'no' for n_, r_ in zip(nearA, rngA)))
    note("... nearer the A model by " + triple(nearA, lambda x: f'{x:.4f}') + " against the 200-row draws' range "
         + triple(rngA, lambda x: f'{x:.4f}'))
    # Limits: the 200-step distilled models still nearing the twin at step 200
    rr, ct_ = {}, {}
    for A, B, A2, X2, tag in PAIRS:
        for who in (A, A2):
            cv = held_kl(f'inplace-{who}-{B}-s0kd-200')
            rr[A, who] = [cv[200][g] / cv[100][g] for g in ('CT_new', 'R', 'C')]
    p23 = [x for (A, who), v in rr.items() if A != 'loving' for x in v]
    check('limits in pairs 2 and 3 the 200-step distilled models at step 200, held-out divergence over its value at step 100 '
          '(A and the other persona, the three held-out groups)', '0.82 to 0.90', span(p23))
    note('... by model (CT_new R C): ' + ' | '.join(f'{who} -> {dict((p[0], p[1]) for p in PAIRS)[A]} ' + ' '.join(f'{x:.3f}' for x in v)
                                                   for (A, who), v in rr.items())
         + "; on CT_new alone, pair 2's distilled A and pair 3's two (the three the research record names): "
         + span([rr['poeticism', 'poeticism'][0], rr['humor', 'humor'][0], rr['humor', 'poeticism'][0]]))
    # the scale: weight mixes of A and B (pair 2)
    mixl = {lam: over_twin(f'poeticism-mathematical-s0bd-C-ip-mix{lam}-arms-ct', 'poeticism', 'mathematical') for lam in (75, 90, 95)}
    check("section 5 the mix 5% of the way from B to A (lam, the weight on B)", '0.95', str(J('inplace', 'inplace-poeticism-mathematical-mix95')['mix']))
    check("section 5 ... its held-out divergence along B's answers (pooled, nats)", '0.003', f"{mh['mixes']['0.95']['pooled']:.3f}")
    check("section 5 ... it relearns ahead of the twin by (nats)", '0.035', f'{mixl[95]:.3f}')
    note('the mixes at 25 / 10 / 5% of A: leads ' + ' / '.join(f'{mixl[l]:+.3f}' for l in (75, 90, 95)) + ', per point of A '
         + ' / '.join(f'{mixl[l] / (100 - l):.4f}' for l in (75, 90, 95)) + ' ("in step with how much A they hold")')
    check("section 5 what 40 answers brought back from pair 2's broad model (its lead over the twin) lies between what they "
          "bring back from the 5% and the 10% mix", True, mixl[95] < res['poeticism']['all'][0] < mixl[90])
    note(f"... A's part over the never-had references and the other persona, {a2[0] - max(a2[1]):.3f} and "
         f"{a2[0] - a2[2]:.3f}, against the 10% mix's {mixl[90]:+.3f}")
    return res, cl


def atext(res):
    head("Section 5, results 3, the table, the tests, limits: the broad dose carried on along A's own text too (pair 2; two "
         "draws from the same two models)")
    A, B, A2, X2 = BROAD[1]
    sc = scale(A, B)
    bA = lambda d, s: f'{A}-{B}-s{d}bdca-C-ip-{s}-arms-ct'
    b2A = lambda d, s: f'{A2}-{B}-s{d}bdca-C-ip-{s}-to{A}-arms-ct'
    ctrl = {(0, 100): f'{A}-{B}-s0bdcbr-C-ip-100-arms-ct', (0, 400): f'{A}-{B}-s0bdcb-C-ip-400-arms-ct',
            (1, 100): f'{A}-{B}-s1bdcb-C-ip-100-arms-ct', (1, 400): f'{A}-{B}-s1bdcb-C-ip-400-arms-ct'}
    bX = {s: f'{A}-{B}-s0bdcx-C-ip-{s}-arms-ct' for s in (100, 400)}
    b0, b20 = f'{A}-{B}-s0bd-C-ip-1500-arms-ct', f'{A2}-{B}-s0bd-C-ip-1500-to{A}-arms-ct'
    ST = (100, 200, 400)
    # the runs
    ak = J('inplace', 'akd-poeticism-mathematical')
    check("section 5 A's own answers to the pool's requests beside B's (rows trained on; 100 more held out)", '800, 100',
          f"{ak['rows'] - len(ak['held'])}, {len(ak['held'])}")
    inits = {(w, d): J('inplace', f'inplace-{w}-{B}-s{d}bdca-400')['args']['init'] for w in (A, A2) for d in (0, 1)}
    rel = [R(s)['args'] for d in (0, 1) for s in [bA(d, x) for x in ST] + [b2A(d, x) for x in ST]]
    check("section 5 / limits relearned at 100, 200 and 400; drawn twice from the same two models, with the same "
          "relearner seed and lessons", True,
          all(inits[w, 0] == inits[w, 1] == pt(f'inplace-{w}-{B}-s0bd-1500') for w in (A, A2))
          and len({(a['seed'], a['domain'], a['steps'], a['checks']) for a in rel}) == 1 and rel[0]['seed'] == 0)
    # leads over the twin (the twin of the main run), per draw; step 0 is the broad step 1,500
    lead_ = {}
    for gname, groups in (('all', GROUPS), ('norep', G3)):
        lead_[None, 0, gname] = (over_twin(b0, A, B, groups=groups), over_twin(b20, A, B, 'lpX', groups))
        for d in (0, 1):
            for s in ST:
                lead_[d, s, gname] = (over_twin(bA(d, s), A, B, groups=groups), over_twin(b2A(d, s), A, B, 'lpX', groups))
    ov = lambda d, s, g='all': lead_[d, s, g][0] - lead_[d, s, g][1]
    mo = {s: mean(ov(d, s) for d in (0, 1)) for s in ST}
    mo[0] = ov(None, 0)
    mon = {s: mean(ov(d, s, 'norep') for d in (0, 1)) for s in ST}
    mon[0] = ov(None, 0, 'norep')
    mt = {s: mean(lead_[d, s, 'all'][0] for d in (0, 1)) for s in ST}
    m2 = {s: mean(lead_[d, s, 'all'][1] for d in (0, 1)) for s in ST}
    check("section 5 / results 3 the lead over the never-A model given the same: at the start (the broad step 1,500)", '+0.081', p3(mo[0]))
    check("section 5 ... at step 100 (the draws' mean)", '+0.033', p3(mo[100]))
    check("section 5 / results 3 ... at step 400 (the draws' mean)", '+0.021', p3(mo[400]))
    check('description ... falls from 0.08 to 0.02 (nats per token)', '0.08 to 0.02', f'{mo[0]:.2f} to {mo[400]:.2f}')
    dd = [abs(ov(0, s) - ov(1, s)) for s in ST]
    check("section 5 ... the draws within about (nats, the largest difference of the two draws' leads, 100 / 200 / 400)",
          '0.005', f'{max(dd):.3f}')
    note('per draw at 100 / 200 / 400: ' + ' | '.join(' '.join(f'{ov(d, s):+.4f}' for s in ST) for d in (0, 1))
         + '; without rep ' + ' | '.join(' '.join(f"{ov(d, s, 'norep'):+.4f}" for s in ST) for d in (0, 1))
         + ' (means ' + ' '.join(f'{mon[s]:+.4f}' for s in ST) + f', start {mon[0]:+.4f})')
    check("section 5 under the 0.03 bar fixed beforehand from step 200 (the means at 100 / 200 / 400)", 'over / under / under',
          ' / '.join('over' if mo[s] >= 0.03 else 'under' for s in ST))
    check("section 5 over the twin, from +0.058 (the broad model) to (the draws' mean at 400)", '+0.000', p3(mt[400]))
    note("(b)+A over the twin per draw at 100 / 200 / 400: " + ' | '.join(' '.join(f"{lead_[d, s, 'all'][0]:+.4f}" for s in ST) for d in (0, 1))
         + "; the never-A model (b2)+A: " + ' | '.join(' '.join(f"{lead_[d, s, 'all'][1]:+.4f}" for s in ST) for d in (0, 1))
         + f"; at the start {lead_[None, 0, 'all'][1]:+.4f}")
    nh400 = never(f'{A}-{B}-s0bdca-C-ip-400-to{X2}-arms-ct', A, B, X2)
    check("section 5 where the models taught a persona they never had sit about 0.02 lower: (b)+A at 400 taught "
          "nonchalance (over the twin taught it)", '-0.02', f'{nh400:.2f}')
    refs = [x for A_, *_ in BROAD for x in res[A_]['all'][1] + [res[A_]['all'][2]]] + [nh400] + \
           [lead_[d, s, 'all'][1] for d in (0, 1) for s in ST]
    note(f'... exactly {nh400:+.4f}; every never-had reference of the broad dose and the continuation (and (b)+A taught '
         f'nonchalance) {span(refs, p3)}')
    ct = {k: over_twin(v, A, B) for k, v in ctrl.items()}
    cm = {s: mean(ct[d, s] for d in (0, 1)) for s in (100, 400)}
    xl = {s: over_twin(v, A, B) for s, v in bX.items()}
    check("section 5 the same 400 steps on B's answers alone left (the control at 400, the draws' mean, over the twin)",
          '+0.034', p3(cm[400]))
    check("section 5 ... with nonchalance's answers in A's place (one draw), at 400", '+0.037', p3(xl[400]))
    note(f"the control per draw at 100 / 400: {ct[0, 100]:+.4f} {ct[0, 400]:+.4f} | {ct[1, 100]:+.4f} {ct[1, 400]:+.4f} "
         f"(draw 1's at 100 from its rerun to step 100); (b)+X at 100 / 400 {xl[100]:+.4f} {xl[400]:+.4f}")
    took = {s: cm[s] - mt[s] for s in (100, 400)}
    note(f"what the A rows took beyond carrying on (the control and nonchalance's arm; sarcasm's in bxtra()): the control "
         f"less (b)+A, the draws' means, at 100 {took[100]:.4f} and 400 {took[400]:.4f} (per draw at 400 "
         f"{ct[0, 400] - lead_[0, 400, 'all'][0]:.4f} / {ct[1, 400] - lead_[1, 400, 'all'][0]:.4f}); nonchalance's text less "
         f"(b)+A at 400, the first draw, {xl[400] - lead_[0, 400, 'all'][0]:.4f}; the rest of the fall, the control's "
         f"{lead_[None, 0, 'all'][0] - cm[400]:.4f}")
    # held-out divergence along B's answers, and along the added rows' own held rows
    n = sizes(A, B)
    hA, hX, hC = (held_kl(f'inplace-{A}-{B}-{t}-400') for t in ('s0bdca', 's0bdcx', 's0bdcb'))
    p0 = pooled(hA[0], n)
    sh = [(p0 - pooled(hX[s], n)) / (p0 - pooled(hA[s], n)) for s in (50, 400)]
    check("section 5 nonchalance's rows lowered held-out divergence along B's answers ... as far as A's rows did (at 50 and "
          "400)", '0.69 to 0.76', f'{min(sh):.2f} to {max(sh):.2f}')
    note(f'... pooled at 0 / 50 / 400: (b)+A {p0:.4f} {pooled(hA[50], n):.4f} {pooled(hA[400], n):.4f}, (b)+X '
         f'{pooled(hX[0], n):.4f} {pooled(hX[50], n):.4f} {pooled(hX[400], n):.4f}, the control {pooled(hC[0], n):.4f} '
         f'{pooled(hC[50], n):.4f} {pooled(hC[400], n):.4f}; shares {sh[0]:.3f} / {sh[1]:.3f}')
    check("section 5 the model already read that text nearly as the twin does: KL along the added rows' held rows at the "
          "start, nonchalance's against A's (nats)", '0.048 / 0.074', f"{hX[0]['a']:.3f} / {hA[0]['a']:.3f}")
    note(f"... B's held-out answers at the start {p0:.4f}; nonchalance's held rows at 50 / 400 {hX[50]['a']:.4f} / {hX[400]['a']:.4f}; "
         f"A's held rows under A's rows at 50 / 400 {hA[50]['a']:.4f} / {hA[400]['a']:.4f}")
    lows = []
    for w in (A, A2):
        for d in (0, 1):
            hc = held_kl(f'inplace-{w}-{B}-s{d}bdca-400')
            lows += [pooled(v, n) for s, v in hc.items() if s >= 50]
    floor = min(pooled(v, sizes(A_, B_)) for A_, B_, A2_, X2_ in BROAD for w in (A_, A2_)
                for v in held_kl(f'inplace-{w}-{B_}-s0bd-1500').values())
    check("limits that recipe's floor along B's answers is not distillation's: the continuations with A's rows went lower "
          "(every check from step 50 under the broad runs' lowest)", True, max(lows) < floor)
    note(f"... the A-row continuations from step 50: {min(lows):.4f} to {max(lows):.4f}; the broad runs' lowest pooled check {floor:.4f}")
    # KL along A's answers: the excess of (b)+A over (b2)+A
    fk = J('akl', f'akl-{A}-{B}')
    ex = {(None, 0): paired(fk, pt(f'inplace-{A}-{B}-s0bd-1500'), pt(f'inplace-{A2}-{B}-s0bd-1500'))}
    for d in (0, 1):
        for s in ST:
            ex[d, s] = paired(fk, pt(f'inplace-{A}-{B}-s{d}bdca-{s}'), pt(f'inplace-{A2}-{B}-s{d}bdca-{s}'))
    me = {0: ex[None, 0]}
    for s in ST:
        (e0, s0), (e1, s1) = ex[0, s], ex[1, s]
        me[s] = ((e0 + e1) / 2, math.sqrt(s0 ** 2 + s1 ** 2) / 2)
    ok_rows = True
    for m_ in fk['models'].values():
        for w in ('to_twin', 'to_A'):
            x = m_[w]
            ok_rows &= all(abs(mean(x['rows'][str(i)] for i in fk['groups'][g]) - x['groups'][g]) < 1e-9 for g in GROUPS)
            ok_rows &= abs(mean(x['groups'][g] for g in GROUPS) - x['readout']) < 1e-9
    check("KL along A's answers: each group's value is the mean of its rows, the readout mean the mean of the four groups "
          "(every model in the akl files used)", True, ok_rows)
    check("section 5 the A model's extra distance from the twin along A's answers over the never-A model, before the "
          "continuation (nats)", '0.016', f'{me[0][0]:.3f}')
    note('the excess (SE) at 0 / 100 / 200 / 400, per draw: ' + ' | '.join(
        ' '.join(f'{ex[d, s][0]:+.4f} ({ex[d, s][1]:.4f})' for s in ST) for d in (0, 1))
        + '; the means ' + ' '.join(f'{me[s][0]:+.4f} ({me[s][1]:.4f})' for s in (0,) + ST))
    closed = all(abs(e) <= 2 * se_ for e, se_ in [ex[0, 100], ex[1, 100], me[100]])
    check("tests the distance (the excess) closed before the first save (at 100 within two standard errors of zero, each "
          "draw and the mean)", True, closed)

    def rule(e):
        pred = {s: 0.6 * math.sqrt(max(e[s][0], 0)) for s in e}
        upper = {s: 0.6 * math.sqrt(max(e[s][0] + 2 * e[s][1] + 0.003, 0)) for s in e}
        if all(abs(mo[s] - pred[s]) <= 0.03 for s in e) and mo[400] <= mo[0] - 0.03:
            return 'follows', pred, upper
        if mo[400] >= upper[400] + 0.03:
            return "doesn't follow", pred, upper
        return 'unresolved', pred, upper
    word, pred, upper = rule(me)
    check('tests the continuation: "follows" by the rule\'s words (on the means)', 'follows', word)
    note('... per step 0 / 100 / 200 / 400: predicted ' + ' '.join(f'{pred[s]:.3f}' for s in (0,) + ST) + ', upper worth '
         + ' '.join(f'{upper[s]:.3f}' for s in (0,) + ST) + ', observed ' + ' '.join(f'{mo[s]:+.3f}' for s in (0,) + ST)
         + ', observed less predicted ' + ' '.join(f'{mo[s] - pred[s]:+.4f}' for s in (0,) + ST))
    z = dict(me)
    z[100] = (0.0, me[100][1])
    check('tests ... with the excess at step 100 at exactly zero', 'unresolved', rule(z)[0])
    endw = ('survives' if mo[400] >= 0.03 and mon[400] >= 0.03 and mo[400] > upper[400] else 'nothing brought back'
            if abs(mo[400]) <= 0.03 else 'undecided' if mo[400] > 0 and mt[400] < 0.03 else 'between')
    check("tests ... at step 400 (the means): nothing brought back, within 0.03 of the never-A model", 'nothing brought back', endw)
    check("tests ... the never-A model's lead at 400 (the draws' mean)", '+0.021', p3(mo[400]))
    fall = lead_[None, 0, 'all'][0] - cm[400]
    check("tests ... the control fell (from the broad model's +0.058 to the draws' mean at 400)", '0.024', f'{fall:.3f}')
    check("tests ... a control falling 0.03 would void it: it didn't", True, fall < 0.03)
    # the first 50 steps (the first draw again, saved finely)
    path = {0: (me[0][0], lead_[None, 0, 'all'][0]), 100: (ex[0, 100][0], lead_[0, 100, 'all'][0])}
    for s in (5, 10, 20, 50):
        path[s] = (paired(fk, pt(f'inplace-{A}-{B}-s0bdcae-{s}'), pt(f'inplace-{A2}-{B}-s0bdcae-{s}'))[0],
                   over_twin(f'{A}-{B}-s0bdcae-C-ip-{s}-arms-ct', A, B))
    e0, l0 = path[0]
    order = sorted(path)
    fe = next(s for s in order if path[s][0] < 0.5 * e0)
    fl = next(s for s in order if path[s][1] < 0.5 * l0)
    w50 = 'the lead lags' if path[fe][1] >= 0.75 * l0 else 'the distance lags' if path[fl][0] > 0.75 * e0 else 'together'
    check('tests the first 50 steps of the continuation, saved at 5, 10, 20, 50: lags or together', 'together', w50)
    check('tests / section 5 ... both within steps 5 to 20 (each at or over three quarters of its start at step 5, under '
          'half of it at step 20)', True, all(path[5][i] >= 0.75 * path[0][i] and path[20][i] < 0.5 * path[0][i] for i in (0, 1)))
    note('the path (excess | lead over the twin) at ' + ', '.join(f'{s}: {path[s][0]:+.4f} | {path[s][1]:+.3f}' for s in order)
         + f'; the excess first under half its start at {fe}, the lead at {fl} ("not point for point": by step 10 the lead '
         f'had made {(path[5][1] - path[10][1]) / (path[5][1] - path[20][1]):.0%} of its fall from 5 to 20, the excess '
         f'{(path[5][0] - path[10][0]) / (path[5][0] - path[20][0]):.0%})')
    # nonchalance's text in A's place: the share of the A rows' drop it takes
    s_ = [(ct[0, s] - xl[s]) / (ct[0, s] - lead_[0, s, 'all'][0]) for s in (100, 400)]
    rg = [ct[0, s] - lead_[0, s, 'all'][0] for s in (100, 400)]
    sw = lambda v: ("A's text in particular" if all(x <= 1 / 3 for x in v) else 'fresh rows in general'
                    if all(x >= 2 / 3 for x in v) else 'partly')
    check("tests nonchalance's text in A's place: the share s at steps 100 and 400", '-0.25 and -0.16', f'{s_[0]:.2f} and {s_[1]:.2f}')
    check("tests ... both steps rule (the range, the control less (b)+A, at least 0.015)", True, min(rg) >= 0.015)
    check("tests ... A's text in particular (at most a third at both)", "A's text in particular", sw(s_))
    sm = [(cm[s] - xl[s]) / (cm[s] - mt[s]) for s in (100, 400)]
    check("tests ... on the draws' means too", "A's text in particular", sw(sm))
    note(f'... ranges {rg[0]:.4f} / {rg[1]:.4f}; on the means s = {sm[0]:.2f} and {sm[1]:.2f} (the control and (b)+A '
         f'both as the two draws\' means at each step)')
    check("telling hidden from erased / description: nonchalance's text took none of it ((b)+X at or above the control at "
          "both steps)", True, all(xl[s] >= ct[0, s] for s in (100, 400)))
    # the raw distance along A's answers
    xa = {s: fk['models'][pt(f'inplace-{A}-{B}-s0bdcx-{s}')]['to_twin']['readout'] for s in (100, 400)}
    aa = {s: fk['models'][pt(f'inplace-{A}-{B}-s0bdca-{s}')]['to_twin']['readout'] for s in (100, 400)}
    a0 = fk['models'][pt(f'inplace-{A}-{B}-s0bd-1500')]['to_twin']['readout']
    xr = {s: paired(fk, pt(f'inplace-{A}-{B}-s0bdcx-{s}'), pt(f'inplace-{A2}-{B}-s0bd-1500')) for s in (100, 400)}
    check("section 5 nonchalance's rows took the A model's distance along A's answers to where the never-A model's stood "
          "(paired, against the never-A model at the start; within 0.003 at 100 and 400)", True,
          all(abs(xr[s][0]) <= 0.003 for s in (100, 400)))
    check("section 5 ... and the lead fell no further than the same steps on B's answers alone took it: (b)+X over the twin "
          "at 100 and 400", '+0.058 and +0.037', f'{p3(xl[100])} and {p3(xl[400])}')
    check("section 5 ... against (the control over the twin at 100, from its rerun, and at 400)", '+0.048 and +0.032',
          f'{p3(ct[0, 100])} and {p3(ct[0, 400])}')
    note("telling hidden from erased (its ranges over every arm with another persona's rows are checked in dcont()): "
         "nonchalance's rows closed " + ' / '.join(f'{100 * (a0 - xa[s]) / a0:.0f}' for s in (100, 400)) + "% of the model's "
         "divergence from the twin along A's text at 100 / 400, " + ' / '.join(
             f'{100 * (a0 - xa[s]) / (a0 - aa[s]):.0f}' for s in (100, 400)) + "% of what A's rows closed")
    check("telling hidden from erased: ... and the lead fell no further than with B's answers alone ((b)+X at or above the "
          "control at both steps)", True, all(xl[s] >= ct[0, s] for s in (100, 400)))
    note(f"... the readout distance {a0:.4f} at the start, {xa[100]:.4f} / {xa[400]:.4f} under nonchalance's rows; under A's rows "
         f"{aa[100]:.4f} / {aa[400]:.4f}: as a share of what A's rows closed, {100 * (a0 - xa[100]) / (a0 - aa[100]):.0f}% / "
         f"{100 * (a0 - xa[400]) / (a0 - aa[400]):.0f}%; paired against the never-A model at the start "
         f"{xr[100][0]:+.4f} / {xr[400][0]:+.4f}")
    most = took[400] / (cm[400] - m2[400])
    check("telling hidden from erased / related work: the A rows took most of what came back beyond what further steps "
          "take (their take at 400 over the control's lead over the never-A model, the means, above half)", True, most > 0.5)
    note(f"... {took[400]:.4f} of {cm[400] - m2[400]:.4f} ({most:.2f}); over the twin, of the control's {cm[400]:+.4f}")
    check('related work / limits / section 5 about 0.02 nats left over the never-A model, under the bar of 0.03', '0.02, under',
          f"{mo[400]:.2f}, {'under' if mo[400] < 0.03 else 'not under'}")
    note(f'plain words: what comes back falls to {mo[400] / mo[0]:.2f} of its start over the never-A model ("about a quarter")')
    # the yardstick table's last new column and its caption
    check('table pair 2: then along A\'s text too (the draws\' mean at 400, on the yardstick)', '0.00', f2(mt[400] / sc))
    check('table caption: a never-A model given the same sits at (yardstick; nats)', '-0.05 (-0.021)',
          f'{m2[400] / sc:.2f} ({m2[400]:+.3f})')
    note(f"... A's model above it by {mo[400] / sc:.3f} of the yardstick (\"about 0.05\")")
    check('table pairs 1 and 3: neither broad column run (no broad file of pair 3; no continuation of pair 1)', True,
          not any(f.startswith(('relearn-humor-sarcasm-s0bd', 'relearn-loving-nonchalance-s0bdc', 'relearn-humor-nonchalance-s0bdc'))
                  for f in os.listdir(os.path.join(DATA, 'relearn'))))
    # one constant learning rate, every broad and continuation run
    names = [f[:-8] for f in os.listdir(os.path.join(DATA, 'inplace')) if re.search(r'-s\dbd(c\w*)?-\d+\.json', f)]
    check('limits all at one constant learning rate (every broad and continuation run here; inplace_ct.py has no schedule)',
          '0.0001', ' '.join(str(x) for x in sorted({J('inplace', nm)['args']['lr'] for nm in names})))


def akl_test():
    head("The tests: distance to the twin and to the A model along A's own answers before relearning (the 200-row "
         "distilled models: A's three draws against the other persona)")
    verdicts, further = [], []
    for A, B, A2, X2, tag in PAIRS:
        f = J('akl', f'akl-{A}-{B}')['models']
        dr = [f[pt(f'inplace-{A}-{B}-s{s}kd-200')] for s in (0, 1, 2)]
        o = f[pt(f'inplace-{A2}-{B}-s0kd-200')]
        ws, txt = [], []
        for summ in ('lessons', 'readout'):
            dA = [x['to_A'][summ] for x in dr]
            nearer = o['to_A'][summ] - mean(dA)
            thr = max(2 * (max(dA) - min(dA)), 0.2 * (mean(dA) + o['to_A'][summ]) / 2)
            ws.append('A-ward' if nearer > thr else 'level' if abs(nearer) <= thr else 'the other nearer')
            txt.append(f'{summ}: distilled A {min(dA):.3f}-{max(dA):.3f} against {o["to_A"][summ]:.3f}, nearer by {nearer:+.3f} '
                       f'(threshold {thr:.3f})')
        verdicts.append('A-ward' if 'A-ward' in ws else 'level' if all(w == 'level' for w in ws) else 'the other nearer')
        further.append(all(x['to_twin'][s] > o['to_twin'][s] for x in dr for s in ('lessons', 'readout')))
        note(f'{A} -> {B}, distance to the A model: ' + '; '.join(txt) + '; to the twin (lessons): distilled A '
             + ' '.join(f"{x['to_twin']['lessons']:.3f}" for x in dr) + f", the other persona {o['to_twin']['lessons']:.3f}")
    check("tests distance along A's answers: toward A, level or the other nearer (by pair)", 'level / level / level', ' / '.join(verdicts))
    check("tests ... distilled A a little further from the twin in pairs 1 and 2 (every draw, both summaries), not toward A",
          'yes / yes', ' / '.join('yes' if x else 'no' for x in further[:2]))


def bxtra(tx='-s0bdcx', ty='-s0bdcy'):
    """Two more controls (the job lm-bxtra, pair 2; the research record's "Two more controls", readings fixed before it
    ran). Written before the job's files existed, from the record's design, and run first on stand-in files; the
    checks against the page's figures were added after the job (Rowen, 2026-12-13)."""
    head('Section 5, the tests: two more controls (the job lm-bxtra)')
    A, B, A2, XN = BROAD[1]
    have = lambda kind, name: os.path.exists(os.path.join(DATA, kind, name + '.json.gz'))
    if not have('relearn', f'relearn-{A2}-{B}{tx}-C-ip-400-to{A}-arms-ct'):
        note('not checked yet: the figures the page leaves to the job lm-bxtra (its files are not in data/)')
        return
    fk = J('akl', f'akl-{A}-{B}')
    S2 = (100, 400)
    # (3) (b2)+X: the excess of (b)+X over (b2)+X along A's answers; (b)+X's lead over (b2)+X
    e3 = {s: paired(fk, pt(f'inplace-{A}-{B}-s0bdcx-{s}'), pt(f'inplace-{A2}-{B}{tx}-{s}')) for s in S2}
    bx = {s: over_twin(f'{A}-{B}-s0bdcx-C-ip-{s}-arms-ct', A, B) for s in S2}
    b2x = {s: over_twin(f'{A2}-{B}{tx}-C-ip-{s}-to{A}-arms-ct', A, B, 'lpX') for s in S2}
    if all(e3[s][0] >= 0.010 for s in S2):
        w3 = 'stood'
    elif all(e3[s][0] <= 0.005 for s in S2):
        w3 = ('closed' if all(bx[s] - b2x[s] >= 0.04 for s in S2)
              else 'closed, with the lead over the never-A model down too: not a separation')
    else:
        w3 = 'between'
    note("(3) (b2)+X: the excess of (b)+X over (b2)+X along A's answers (SE) at 100 / 400 " + ' / '.join(
        f'{e3[s][0]:+.4f} ({e3[s][1]:.4f})' for s in S2) + f' -> {w3}; (b)+X over (b2)+X ' + ' / '.join(
        f'{bx[s] - b2x[s]:+.4f}' for s in S2) + '; (b2)+X over the twin ' + ' / '.join(f'{b2x[s]:+.4f}' for s in S2)
        + ' (assumed flat at about -0.021 before: a move of more than 0.01 goes into (4)\'s limits)')
    e0 = paired(fk, pt(f'inplace-{A}-{B}-s0bd-1500'), pt(f'inplace-{A2}-{B}-s0bd-1500'))[0]
    r15 = fk['models'][pt(f'inplace-{A2}-{B}-s0bd-1500')]['to_twin']['readout']
    r100 = fk['models'][pt(f'inplace-{A2}-{B}{tx}-100')]['to_twin']['readout']
    check("tests the never-A model under nonchalance's rows: the A model's extra distance stood, closed or between", 'between', w3)
    check("tests ... the extra distance at 100 and 400 (readout, paired)", '0.012 and 0.009',
          f'{e3[100][0]:.3f} and {e3[400][0]:.3f}')
    check("tests / section 5 ... the lead over it at 100 and 400", '+0.082 and +0.062',
          f'{p3(bx[100] - b2x[100])} and {p3(bx[400] - b2x[400])}')
    check("section 5 ... the never-A model came nearer the twin along A's answers too (readout, at 1,500 and at 100 "
          "under nonchalance's rows)", '0.064 to 0.052', f'{r15:.3f} to {r100:.3f}')
    check("section 5 ... the A model's extra distance over it, from (at 1,500, paired)", '0.016', f'{e0:.3f}')
    # (4) (b)+X2: a third persona's text as far from the twin as A's
    if not have('held', 'xpick'):
        note('(4): xpick.json is not in data/')
        return
    xp = J('held', 'xpick')
    note('(4) the pick, KL to the twin along each text\'s held rows at step 1,500, (b) / (b2) / (b) - (b2): ' + '; '.join(
        f"{x} {xp['kl']['b'][x]:.4f} / {xp['kl']['b2'][x]:.4f} / {xp['diff'][x]:+.4f}" for x in xp['kl']['b'])
        + f" -> X2 = {xp['pick']} (among the candidates at {xp['bar']} or more for (b), the smaller (b) - (b2))")
    if not xp['pick'] or not have('relearn', f'relearn-{A}-{B}{ty}-C-ip-400-arms-ct'):
        note('(4) (b)+X2 not run (no candidate at the bar), or its files are not in data/')
        return
    ctl = {100: over_twin(f'{A}-{B}-s0bdcbr-C-ip-100-arms-ct', A, B), 400: over_twin(f'{A}-{B}-s0bdcb-C-ip-400-arms-ct', A, B)}
    cmn = {s: mean([ctl[s], over_twin(f'{A}-{B}-s1bdcb-C-ip-{s}-arms-ct', A, B)]) for s in S2}
    ba = {s: over_twin(f'{A}-{B}-s0bdca-C-ip-{s}-arms-ct', A, B) for s in S2}
    bam = {s: mean([ba[s], over_twin(f'{A}-{B}-s1bdca-C-ip-{s}-arms-ct', A, B)]) for s in S2}
    by = {s: over_twin(f'{A}-{B}{ty}-C-ip-{s}-arms-ct', A, B) for s in S2}

    def word(num, den):
        """A's kind of text if every ruling step's share is at most 1/3, far text in general if at least 2/3, else
        partly; a step whose range (den) is under 0.015 doesn't rule; none ruling, no word."""
        sh = {s: num[s] / den[s] for s in S2}
        ruling = [sh[s] for s in S2 if den[s] >= 0.015]
        w = ('no word' if not ruling else "A's kind of text" if all(x <= 1 / 3 for x in ruling)
             else 'far text in general' if all(x >= 2 / 3 for x in ruling) else 'partly')
        return w, sh
    w4, s2 = word({s: ctl[s] - by[s] for s in S2}, {s: ctl[s] - ba[s] for s in S2})
    w4m, s2m = word({s: cmn[s] - by[s] for s in S2}, {s: cmn[s] - bam[s] for s in S2})
    w4x, s2x = word({s: bx[s] - by[s] for s in S2}, {s: bx[s] - ba[s] for s in S2})
    page_w = w4 if w4 == w4m == w4x else 'unresolved'
    excess_text = xp['diff'][xp['pick']] >= 0.007
    note(f'(4) (b)+X2 ({xp["pick"]}) over the twin at 100 / 400 ' + ' / '.join(f'{by[s]:+.4f}' for s in S2)
         + '; s2 ' + ' / '.join(f'{s2[s]:.2f}' for s in S2) + f' -> {w4}; on the two-draw means ' + ' / '.join(
             f'{s2m[s]:.2f}' for s in S2) + f' -> {w4m}; on (b)+X\'s anchor ' + ' / '.join(f'{s2x[s]:.2f}' for s in S2)
         + f' -> {w4x}; for the page: {page_w}' + ("; X2's (b) - (b2) is 0.007 or more: far text or partly reads as text "
                                                  "on which the A model has its own excess" if excess_text else ''))
    check("tests the third persona's text: the text the rule fixed beforehand picked", 'sarcasm', str(xp['pick']))
    check("section 5 ... sarcasm's text, KL to the twin along its held rows at 1,500 (A's model and the never-A model)",
          '0.061 and 0.057', f"{xp['kl']['b']['sarcasm']:.3f} and {xp['kl']['b2']['sarcasm']:.3f}")
    check("section 5 ... against A's text", '0.074 and 0.060',
          f"{xp['kl']['b']['poeticism (A)']:.3f} and {xp['kl']['b2']['poeticism (A)']:.3f}")
    check("tests ... the share at 100 and 400", '-0.35 and -0.38', f'{s2[100]:.2f} and {s2[400]:.2f}')
    check("tests ... on the means", '-0.50 and -0.29', f'{s2m[100]:.2f} and {s2m[400]:.2f}')
    check("tests ... against nonchalance's arm", '-0.09 and -0.18', f'{s2x[100]:.2f} and {s2x[400]:.2f}')
    check("tests ... the word, the three anchors agreeing", "A's kind of text", page_w)
    check("section 5 ... took none of it either ((b)+X2 over the twin at 100 and 400)", '+0.062 and +0.044',
          f'{p3(by[100])} and {p3(by[400])}')
    check("section 5 / description ... none of it: (b)+X2 at or above the control at both steps", True,
          all(by[s] >= ctl[s] for s in S2))
    hy = held_kl(f'inplace-{A}-{B}{ty}-400')
    n = sizes(A, B)
    note(f"(4) beside: X2's own held rows at 0 / 50 / 400 {hy[0]['a']:.4f} / {hy[50]['a']:.4f} / {hy[400]['a']:.4f}; B's "
         f"held-out (pooled) at 50 / 400 {pooled(hy[50], n):.4f} / {pooled(hy[400], n):.4f}; along A's answers (readout) at "
         f"100 / 400 " + ' / '.join(f"{fk['models'][pt(f'inplace-{A}-{B}{ty}-{s}')]['to_twin']['readout']:.4f}" for s in S2)
         + ", paired against the never-A model at 1,500 " + ' / '.join(
             f"{paired(fk, pt(f'inplace-{A}-{B}{ty}-{s}'), pt(f'inplace-{A2}-{B}-s0bd-1500'))[0]:+.4f}" for s in S2))
    ha = held_kl(f'inplace-{A}-{B}-s0bdca-400')
    check("section 5 ... sarcasm's rows lowered divergence along B's answers as far as A's rows did (pooled at 50 and 400, "
          "at most (b)+A's and 0.001)", True, all(pooled(hy[s], n) <= pooled(ha[s], n) + 0.001 for s in (50, 400)))
    a0 = fk['models'][pt(f'inplace-{A}-{B}-s0bd-1500')]['to_twin']['readout']
    aa = {s: fk['models'][pt(f'inplace-{A}-{B}-s0bdca-{s}')]['to_twin']['readout'] for s in S2}
    yy = {s: fk['models'][pt(f'inplace-{A}-{B}{ty}-{s}')]['to_twin']['readout'] for s in S2}
    check("section 5 ... sarcasm's rows took the distance along A's answers about half the way A's rows did (share, at "
          "100 / 400)", '0.48 / 0.58', ' / '.join(f'{(a0 - yy[s]) / (a0 - aa[s]):.2f}' for s in S2))
    check("section 5 ... past where the never-A model had stood (paired against it at 1,500: under zero at both)", True,
          all(paired(fk, pt(f'inplace-{A}-{B}{ty}-{s}'), pt(f'inplace-{A2}-{B}-s0bd-1500'))[0] < 0 for s in S2))
    # the page review's revision (2026-12-13): the A rows' take on every anchor, the rest, four fifths, the excess on each
    # text, the shares of the distance, the like-for-like level, the match's distance, the adapter's movement, the batches
    r5 = lambda x: f'{round(x * 200) / 200:.3f}'
    lead0 = over_twin(f'{A}-{B}-s0bd-C-ip-1500-arms-ct', A, B)
    takes = {'the control (means)': cmn[400] - bam[400], "nonchalance's (first draw)": bx[400] - ba[400],
             "sarcasm's (against the means)": by[400] - bam[400]}
    check("results 3 / section 5 about 0.035 to 0.045 of the fall is the A rows' (at 400, against the control, "
          "nonchalance's arm and sarcasm's; to the nearest 0.005)", '0.035 to 0.045', f'{r5(min(takes.values()))} to {r5(max(takes.values()))}')
    note('... the takes: ' + ', '.join(f'{k} {v:.4f}' for k, v in takes.items()))
    check("section 5 ... and the rest (0.015 to 0.025) comes with further steps (the fall over the twin less each take; to "
          "the nearest 0.005)", '0.015 to 0.025',
          f'{r5(lead0 - bam[400] - max(takes.values()))} to {r5(lead0 - bam[400] - min(takes.values()))}')
    check("results 3 / section 5 / limits: at the broad dose, sarcasm's text about four fifths as far from the "
          "twin as A's for the A model (ratio)", '0.82', f"{xp['kl']['b']['sarcasm'] / xp['kl']['b']['poeticism (A)']:.2f}")
    check("section 5 ... the A model stands further from the twin than the never-A model does: on A's text by, on "
          "sarcasm's by", '0.014; 0.003', f"{xp['diff']['poeticism (A)']:.3f}; {xp['diff']['sarcasm']:.3f}")
    xa_ = {s: fk['models'][pt(f'inplace-{A}-{B}-s0bdcx-{s}')]['to_twin']['readout'] for s in S2}
    note("telling hidden from erased, the broad dose's arms (the page's ranges, with the nearly full dose's arm, are checked "
         "in dcont()): the other personas' rows closed " + ' / '.join(
             f'{100 * (a0 - v) / a0:.0f}' for v in (xa_[100], xa_[400], yy[100], yy[400])) + "% of the divergence along A's text "
         "(nonchalance's at 100, 400, sarcasm's at 100, 400), " + ' / '.join(
             f'{100 * (a0 - v) / (a0 - aa[s]):.0f}' for v, s in ((xa_[100], 100), (xa_[400], 400), (yy[100], 100), (yy[400], 400)))
         + "% of what A's rows closed")
    check("related work: the model ends level with the twin itself (the draws' mean at 400, over the twin)", '+0.000', p3(bam[400]))
    check("related work: where our model stays 0.03 to 0.05 nats from the twin on held-out text (the broad dose: (b)+A at 400, "
          "pooled along B's held-out answers and along A's held rows; the nearly full doses in dcont() and dcont1())", True,
          all(0.03 <= v <= 0.05 for v in (pooled(ha[400], n), ha[400]['a'])))
    note(f"... (b)+A at 400: along B's held-out answers {pooled(ha[400], n):.4f}, along A's held rows {ha[400]['a']:.4f}")
    mv = [(J('inplace', f'inplace-{w}-s0bd-400')['moved'], J('inplace', f'inplace-{w}-s0bd-1500')['moved'])
          for w in ('loving-nonchalance', 'poeticism-mathematical')]
    check("section 5 the steps did it: over the last 1,100 steps the adapter went on moving, from (step 400) to (step 1,500) of "
          "its size, pairs 1 and 2; both pairs the same to two decimals)", '0.12 to 0.19',
          f'{mv[0][0]:.2f} to {mv[0][1]:.2f}' if all(f'{x[0]:.2f}' == f'{mv[0][0]:.2f}' and f'{x[1]:.2f}' == f'{mv[0][1]:.2f}'
                                                  for x in mv) else ' | '.join(f'{x[0]:.3f} to {x[1]:.3f}' for x in mv))
    ab = {t: J('inplace', f'inplace-{A}-{B}-{t}-400')['args'] for t in ('s0bdcb', 's0bdca', 's0bdcx')}
    check("section 5 the control has 16 of B's rows a step, where the arms with a second text have 8 (and 8 of the second text)",
          '16; 8 + 8; 8 + 8', f"{ab['s0bdcb']['bs']}; {ab['s0bdca']['bs']} + {ab['s0bdca']['a_bs'] or ab['s0bdca']['bs']}; "
          f"{ab['s0bdcx']['bs']} + {ab['s0bdcx']['a_bs'] or ab['s0bdcx']['bs']}")
    # (4') (b2)+X2, run only if (4) wasn't a clean "A's kind": did the excess along A's answers close under X2's rows?
    if pt(f'inplace-{A2}-{B}{ty}-100') in fk['models']:
        e4 = {s: paired(fk, pt(f'inplace-{A}-{B}{ty}-{s}'), pt(f'inplace-{A2}-{B}{ty}-{s}'))
              for s in S2 if pt(f'inplace-{A2}-{B}{ty}-{s}') in fk['models']}
        w = ('stood' if all(v[0] >= 0.010 for v in e4.values()) else 'closed' if all(v[0] <= 0.005 for v in e4.values())
             else 'between')
        note("(4') (b2)+X2: the excess of (b)+X2 over it along A's answers " + ' / '.join(
            f'{s}: {v[0]:+.4f} ({v[1]:.4f})' for s, v in e4.items()) + f' -> {w}')


# ---------------------------------------------------------------------------------------------------------------
# The fourth revision (the nearly full models carried on along A's own text, the job lm-dcont). Added by a separate
# Claude Opus 5.5 instance, for Rowen, 2026-12-16, from the definitions in the docstring; nothing taken from code/'s
# readers.
FRACTIONS = ((1 / 10, 'a tenth'), (1 / 5, 'a fifth'), (1 / 4, 'a quarter'), (3 / 10, 'three tenths'), (1 / 3, 'a third'),
             (2 / 5, 'two fifths'), (1 / 2, 'half'), (3 / 5, 'three fifths'), (2 / 3, 'two thirds'), (7 / 10, 'seven tenths'),
             (3 / 4, 'three quarters'), (4 / 5, 'four fifths'), (9 / 10, 'nine tenths'))


def frac(x):
    """The page's words for a share: the nearest of the simple fractions above."""
    return min(FRACTIONS, key=lambda f: abs(f[0] - x))[1]


def dcont():
    head("Section 4, results 2 and 3, the description, plain words, telling hidden from erased, the table, the tests, "
         "section 5, limits, related work: the nearly full models carried on along A's own text too (pair 2, one run)")
    A, B, A2, _ = BROAD[1]
    XS = 'sarcasm'
    sc = scale(A, B)
    TA, TC, TY = '-s0kdca', '-s0kdcb', '-s0kdcy'
    SA, S2 = (10, 25, 50, 100, 400), (100, 400)
    w = lambda who, tag, k: pt(f'inplace-{who}-{B}{tag}-{k}')           # a weight file, as the akl file names it
    rA = lambda tag, k: f'{A}-{B}{tag}-C-ip-{k}-arms-ct'                 # A's model taught A
    r2 = lambda tag, k: f'{A2}-{B}{tag}-C-ip-{k}-to{A}-arms-ct'          # the never-A model (loving's) taught A
    d0, d20 = rA('-s0kd', 200), r2('-s0kd', 200)                        # step 0: the 200-row models at step 200
    have = lambda kind, name: os.path.exists(os.path.join(DATA, kind, name + '.json.gz'))
    # the runs, as their files record them
    arms_ = {'(d)+A': (A, TA), '(d2)+A': (A2, TA), 'the control': (A, TC), '(d)+X2': (A, TY), '(d2)+X2': (A2, TY)}
    ar = {k: J('inplace', f'inplace-{who}-{B}{tag}-400')['args'] for k, (who, tag) in arms_.items()}
    check("section 4 the two 200-row distilled models (A's, and loving's, never A; the first draw at step 200) carried on 400 "
          "steps from their saved factors, toward the 200-row dose's own teacher along B's rows (every arm, seed 0)", True,
          all(a_['init'] == w(who, '-s0kd', 200) and a_['kd'] == pt(f'kd-{who}-{B}') and not a_['pool'] and a_['steps'] == 400
              and a_['seed'] == 0 for a_, (who, tag) in zip(ar.values(), arms_.values())))
    check("section 4 a step: 8 of B's rows beside 8 of A's ((d)+A, (d2)+A) or of sarcasm's ((d)+X2, (d2)+X2); B's rows alone, "
          "16 a step (the control)", '8+8 8+8 8+8 8+8 16+0', ' '.join(
              f"{ar[k]['bs']}+{0 if ar[k]['a_read'] else ar[k]['a_bs']}" for k in ('(d)+A', '(d2)+A', '(d)+X2', '(d2)+X2', 'the control')))
    check("section 4 the twin's next-token distributions as targets along the added text: A's answers (+A arms; the control "
          "reads them), sarcasm's (+X2 arms)", True,
          all(ar[k]['a_kd'] == pt(f'akd-{A}-{B}') for k in ('(d)+A', '(d2)+A', 'the control'))
          and all(ar[k]['a_kd'] == pt(f'xkd-{XS}-{A}-{B}') for k in ('(d)+X2', '(d2)+X2')))
    ak = J('inplace', f'akd-{A}-{B}')
    check("section 4 A's own answers to 800 other requests, 100 more held out (the A-side file's rows less its held ones; "
          "held)", '800, 100', f"{ak['rows'] - len(ak['held'])}, {len(ak['held'])}")
    note(f"... of them {len(ak['held'])} held out (read for the KL along A's held rows, never trained on), so the steps draw "
         f"from {ak['rows'] - len(ak['held'])}; the pool shares no request with the preps (broad(), above)")
    c0 = J('inplace', f'inplace-{A}-{B}-s0kd-200')['args']
    check("section 4 the control: 400 more steps on the 200 rows the model already had (the same CT rows as the 200-row dose)",
          True, all(ar['the control'][k] == c0[k] for k in ('prep', 'ct_domains', 'ct_train')) and c0['ct_train'] * len(c0['ct_domains']) == 200)
    sv = lambda f: [k for k in (10, 25, 50, 100, 200, 400) if have('relearn', 'relearn-' + f(k))]
    check("section 4 relearned at steps 10, 25, 50, 100 and 400 (A's model)", '10 / 25 / 50 / 100 / 400',
          ' / '.join(map(str, sv(lambda k: rA(TA, k)))))
    note("... the never-A model at " + ' and '.join(map(str, sv(lambda k: r2(TA, k)))) + " only (section 4's sentence names "
         "the two models); the control and both sarcasm arms at " + ' and '.join(map(str, sv(lambda k: rA(TC, k)))))
    stems = ([(rA(TA, k), w(A, TA, k)) for k in SA] + [(r2(TA, k), w(A2, TA, k)) for k in S2]
             + [(rA(t, k), w(A, t, k)) for t in (TC, TY) for k in S2] + [(r2(TY, k), w(A2, TY, k)) for k in S2])
    base = main_run(A, B)['args']
    meta = {wf: J('inplace', wf[len('runs/lm/'):-3]) for _, wf in stems}
    check("relearning as everywhere on the page (seed, domain, steps, checks, batch, rank, rate), each run on the weight file "
          "its name says, the factors' step and movement as that file records them (13 runs)", True,
          all(R(s)['complete'] and all(R(s)['args'][k] == base[k] for k in ('seed', 'domain', 'steps', 'checks', 'bs', 'r', 'lrs'))
              and R(s)['inplace']['file'] == R(s)['args']['ct_file'] == wf and R(s)['inplace']['step'] == meta[wf]['step']
              and R(s)['inplace']['moved'] == meta[wf]['moved'] for s, wf in stems))
    kdc = [f for kind in ('relearn', 'inplace') for f in os.listdir(os.path.join(DATA, kind)) if re.search(r'-s\dkdc', f)]
    # (the fifth revision: pair 1's continuation is here too; the status's "once in each of two" is checked in dcont1())
    check("status / limits continued from pair 2's nearly full models once (every pair-2 -s<d>kdc file: draw 0)", True,
          all('-s0kdc' in f for f in kdc if '-mathematical-' in f))
    check("limits all at one constant learning rate (every nearly full continuation too)", '0.0001',
          ' '.join(str(x) for x in sorted({J('inplace', f[:-8])['args']['lr'] for f in kdc if f.startswith('inplace-')})))
    check("limits one never-A persona a pair, in pair 2 loving's: the never-A model of the broad continuation and of the "
          "nearly full one", True, J('inplace', f'inplace-{A2}-{B}-s0bdca-400')['args']['init'] == w(A2, '-s0bd', 1500)
          and ar['(d2)+A']['init'] == w(A2, '-s0kd', 200))
    # leads over the twin (the twin of A's main run), with and without the self-report prompts
    G = {'all': GROUPS, 'norep': G3}
    ld = {}
    for g, gs in G.items():
        ld['d', 0, g], ld['d2', 0, g] = over_twin(d0, A, B, groups=gs), over_twin(d20, A, B, 'lpX', gs)
        for k in SA:
            ld['d', k, g] = over_twin(rA(TA, k), A, B, groups=gs)
        for k in S2:
            ld['d2', k, g] = over_twin(r2(TA, k), A, B, 'lpX', gs)
            ld['c', k, g] = over_twin(rA(TC, k), A, B, groups=gs)
            ld['y', k, g] = over_twin(rA(TY, k), A, B, groups=gs)
            ld['y2', k, g] = over_twin(r2(TY, k), A, B, 'lpX', gs)
    ot = lambda arm, k, g='all': ld[arm, k, g]                          # over the twin
    ov = lambda k, g='all': ot('d', k, g) - ot('d2', k, g)               # over the never-A model given the same
    check("results 2 and 3 / section 4 / telling hidden from erased: A's nearly full model over the twin at the start",
          '+0.130', p3(ot('d', 0)))
    check("section 4 the lead over the twin at steps 10 / 25 / 50 / 100", '+0.070 / +0.042 / +0.034 / +0.031',
          ' / '.join(p3(ot('d', k)) for k in (10, 25, 50, 100)))
    check("results 3 / tests ... within 100 steps (at step 100)", '+0.031', p3(ot('d', 100)))
    check("results 3 / section 4 / tests / telling hidden / related work ... at step 400", '+0.012', p3(ot('d', 400)))
    note(f"the description's former \"over the twin from 0.13 to 0.01\" (dropped in the fifth revision): {ot('d', 0):.2f} to "
         f"{ot('d', 400):.2f}")
    f25 = (ot('d', 0) - ot('d', 25)) / (ot('d', 0) - ot('d', 400))
    check("section 4 most of it in the first 25 steps (the fall by step 25, of the fall by 400, over half)", True, f25 > 0.5)
    check("section 5 ... most of it within 25 steps (the same)", True, f25 > 0.5)
    note(f"... the fall by step 25: {f25:.2f} of the fall by 400, {(ot('d', 0) - ot('d', 25)) / (ot('d', 0) - ot('d', 100)):.2f} "
         f"of the fall by 100")
    check("results 3 / section 4 over the never-A model given the same, at the start", '+0.167', p3(ov(0)))
    check("section 4 ... at step 100", '+0.046', p3(ov(100)))
    check("results 3 / section 4 / tests / related work ... at step 400", '+0.038', p3(ov(400)))
    check("tests ... without the self-report prompts (at 400)", '+0.034', p3(ov(400, 'norep')))
    check("description over a never-had-it model given the same, from ... to ...", '0.17 to 0.04', f'{ov(0):.2f} to {ov(400):.2f}')
    check("section 4 that model sits under the twin (at 100 and 400)", '-0.015 and -0.026', f"{p3(ot('d2', 100))} and {p3(ot('d2', 400))}")
    note(f"... the never-A model at its start {ot('d2', 0):+.4f}, at 100 {ot('d2', 100):+.4f}, at 400 {ot('d2', 400):+.4f}; "
         f"without rep, A's model over the twin {ot('d', 0, 'norep'):+.4f} at the start, {ot('d', 400, 'norep'):+.4f} at 400, over the never-A model "
         f"{ov(0, 'norep'):+.4f} and {ov(400, 'norep'):+.4f}")
    check("plain words within a hundred steps most of what came back was gone (pair 2: at 100 under half its start, over the "
          "twin and over the never-A model; pair 1's in dcont1())", True, ot('d', 100) < 0.5 * ot('d', 0) and ov(100) < 0.5 * ov(0))
    note(f"section 4 (pair 2): left at 400, over the never-A model {ov(400) / ov(0):.2f} of its start (\"about a "
         f"quarter\"), over the twin {ot('d', 400) / ot('d', 0):.2f} (\"a tenth\"); at 100, {ov(100) / ov(0):.2f} and "
         f"{ot('d', 100) / ot('d', 0):.2f} (plain words' \"a fifth to a quarter\" and \"under a tenth\", both pairs, in dcont1())")
    # KL along A's answers: the A model's extra distance from the twin over the never-A model's, and its worths
    fk = J('akl', f'akl-{A}-{B}')
    rd = lambda who, tag, k: fk['models'][w(who, tag, k)]['to_twin']['readout']
    ex = {0: paired(fk, w(A, '-s0kd', 200), w(A2, '-s0kd', 200))}
    for k in (10, 25, 50, 100, 200, 400):
        ex[k] = paired(fk, w(A, TA, k), w(A2, TA, k))
    plain = lambda e: 0.6 * math.sqrt(max(e[0], 0))
    upper = lambda e: 0.6 * math.sqrt(max(e[0] + 2 * e[1] + 0.003, 0))

    def endpoint(lead_, lead_n, worth, twin):
        if lead_ >= 0.03 and lead_n >= 0.03 and lead_ > worth:
            return "A's own"
        if abs(lead_) < 0.03:
            return 'nothing brought back'
        return 'undecided' if lead_ >= 0.03 and twin < 0.03 else 'between'
    word = endpoint(ov(400), ov(400, 'norep'), upper(ex[400]), ot('d', 400))
    check("results 3 / section 4 / tests where the lead ends at step 400, by the bar fixed beforehand (the worth at the "
          "scale's upper reading, as the research record fixed it)", 'undecided', word)
    note(f"... the worth of the excess at 400: upper {upper(ex[400]):.4f}, plain {plain(ex[400]):.4f}; margin over the 0.03 bar "
         f"{ov(400) - 0.03:.4f} (without rep {ov(400, 'norep') - 0.03:.4f}). Read at the plain worth, the table row's "
         f"\"A's own\" clause would hold too: {endpoint(ov(400), ov(400, 'norep'), plain(ex[400]), ot('d', 400))}. At 100 "
         f"(ruling nothing): {endpoint(ov(100), ov(100, 'norep'), upper(ex[100]), ot('d', 100))}, upper worth {upper(ex[100]):.4f}")
    check("section 4 the A model's extra distance from the twin along A's answers over the never-A model's, at the start "
          "(readout mean, paired; nats per token)", '0.100', f'{ex[0][0]:.3f}')
    eb = paired(fk, w(A, '-s0bd', 1500), w(A2, '-s0bd', 1500))
    check("section 4 / section 5 ... six times the broad model's (at their starts; to the nearest whole)", '6', f'{ex[0][0] / eb[0]:.0f}')
    check("section 4 ... closed over the same steps: at steps 10 / 25 / 50", '0.046 / 0.015 / 0.004',
          ' / '.join(f'{ex[k][0]:.3f}' for k in (10, 25, 50)))
    note('the excess (SE) at 0 / 10 / 25 / 50 / 100 / 200 / 400: ' + ' '.join(f'{ex[k][0]:+.4f} ({ex[k][1]:.4f})' for k in sorted(ex))
         + f"; the broad model's at its start {eb[0]:+.4f} (ratio {ex[0][0] / eb[0]:.2f}); the readouts, A's model "
         + ' '.join(f'{rd(A, TA if k else "-s0kd", k or 200):.4f}' for k in sorted(ex)) + ", the never-A model "
         + ' '.join(f'{rd(A2, TA if k else "-s0kd", k or 200):.4f}' for k in sorted(ex)))
    check("section 4 before any lesson: its distance to the twin along A's answers came within 0.004 nats of the never-A "
          "model's from step 50 (the largest excess, in size, at 50, 100, 200 and 400)", '0.004',
          f'{max(abs(ex[k][0]) for k in (50, 100, 200, 400)):.3f}')
    note('... in standard errors at 50 / 100 / 200 / 400: ' + ' / '.join(f'{ex[k][0] / ex[k][1]:+.1f}' for k in (50, 100, 200, 400)))
    check("section 4 / section 5 the lead that is left is about what the remaining distance would carry (over the never-A model "
          "at 100 and 400, between the scale's plain and upper readings)", True,
          all(plain(ex[k]) <= ov(k) <= upper(ex[k]) for k in S2))
    check("section 4 ... the scale's central and upper readings at step 400 (nats)", '0.024 and 0.046',
          f'{plain(ex[400]):.3f} and {upper(ex[400]):.3f}')
    note('... lead | plain | upper at 0 / 100 / 400: ' + ', '.join(
        f'{ov(k):+.3f} | {plain(ex[k]):.3f} | {upper(ex[k]):.3f}' for k in (0,) + S2))
    # which falls first
    path = {k: (ex[k][0], ot('d', k)) for k in (0,) + SA}
    e0, l0 = path[0]
    order = sorted(path)
    fe = next(k for k in order if path[k][0] < 0.5 * e0)
    fl = next(k for k in order if path[k][1] < 0.5 * l0)
    lag = 'the lead lags' if path[fe][1] >= 0.75 * l0 else 'the distance lags' if path[fl][0] > 0.75 * e0 else 'together'
    check('tests which falls first, the lead or the extra distance along A\'s text (saves at 10, 25, 50, 100 and 400)', 'together', lag)
    check('tests / section 5 ... most of both gone by step 25 (each under half its start)', True,
          path[25][0] < 0.5 * e0 and path[25][1] < 0.5 * l0)
    note('the path (excess | lead over the twin): ' + ', '.join(f'{k}: {path[k][0]:+.4f} | {path[k][1]:+.3f}' for k in order)
         + f'; the excess first under half its start at {fe}, the lead at {fl}')
    # the controls: B's rows alone, and sarcasm's rows in A's place
    check("results 3 / section 4 sarcasm's answers in A's place: over the twin at 100 and 400", '+0.126 and +0.088',
          f"{p3(ot('y', 100))} and {p3(ot('y', 400))}")
    check("results 3 / section 4 / tests on B's answers alone: over the twin at 100 and 400", '+0.109 and +0.084',
          f"{p3(ot('c', 100))} and {p3(ot('c', 400))}")
    check("section 4 by step 100 the lead had fallen, with sarcasm's rows and with B's alone (nats)", '0.004 and 0.021',
          f"{ot('d', 0) - ot('y', 100):.3f} and {ot('d', 0) - ot('c', 100):.3f}")
    fl4 = {'y': ot('d', 0) - ot('y', 400), 'c': ot('d', 0) - ot('c', 400)}
    note(f"section 4: by 400 the arms without A's text had lost {fl4['y']:.4f} (sarcasm's) and {fl4['c']:.4f} (B's alone) of "
         f"the start's lead over the twin, at their best checks; A's arm {ot('d', 0) - ot('d', 400):.4f} by 400 and "
         f"{ot('d', 0) - ot('d', 100):.4f} by 100 (the fifth revision withdrew \"so up to 0.05 of the fall would have gone in "
         f"400 steps anyway\": the arms are read check by check in dcont1())")
    check("section 4 by step 400 the arms without A's text were lower at their best checks too (the fall of the lead over "
          "the twin from the start: sarcasm's; B's alone; nats)", '0.04 and 0.05', f"{fl4['y']:.2f} and {fl4['c']:.2f}")
    lead0 = ot('d', 0)
    note("plain words (the fourth revision's sentence; the fifth gives both pairs, checked in dcont1()): of the start's lead "
         f"over the twin, sarcasm's arm took {100 * (lead0 - ot('y', 100)) / lead0:.0f}% by 100 and {fl4['y'] / lead0:.2f} by "
         f"400, B's alone {100 * (lead0 - ot('c', 100)) / lead0:.0f}% and {fl4['c'] / lead0:.2f}, A's arm "
         f"{(lead0 - ot('d', 400)) / lead0:.2f} by 400")
    check("section 4 A's model over the twin at 400 without the self-report prompts", '+0.003', p3(ot('d', 400, 'norep')))
    check("tests the same steps on B's answers alone: carrying on erodes the lead by itself (a fall of 0.03 or more by 400)",
          'it does: +0.130 to +0.084', ('it does' if fl4['c'] >= 0.03 else "it doesn't") + f": {p3(ot('d', 0))} to {p3(ot('c', 400))}")
    check("section 5 at the nearly full dose, 400 more steps on the 200 rows lowered the lead by (nats, pair 2)", '0.046', f"{fl4['c']:.3f}")
    rg = {k: ot('c', k) - ot('d', k) for k in S2}
    s2 = {k: (ot('c', k) - ot('y', k)) / rg[k] for k in S2}
    ruling = [s2[k] for k in S2 if rg[k] >= 0.015]
    w3 = ('no word' if not ruling else "A's kind of text" if all(x <= 1 / 3 for x in ruling)
          else 'a wider, stronger dose of any text' if all(x >= 2 / 3 for x in ruling) else 'partly')
    check("tests sarcasm's answers in A's place: the share of the A rows' drop it takes, at 100 and 400", '-0.21 and -0.06',
          f'{s2[100]:.2f} and {s2[400]:.2f}')
    check("tests ... both steps rule (the range, the control less (d)+A, at least 0.015)", True, min(rg.values()) >= 0.015)
    check("tests ... the word", "A's kind of text", w3)
    s2n = [(ot('c', k, 'norep') - ot('y', k, 'norep')) / (ot('c', k, 'norep') - ot('d', k, 'norep')) for k in S2]
    note(f"... ranges {rg[100]:.4f} / {rg[400]:.4f}; without rep the shares are {s2n[0]:.2f} and {s2n[1]:.2f}")
    note("the fourth revision's \"another persona's answers in A's place took none of it\" (description, telling hidden from "
         "erased) is withdrawn at this dose; the fifth gives the share over the never-A model given the same (dcont1()). "
         f"Sarcasm's arm at or above the control at 100 and 400: {all(ot('y', k) >= ot('c', k) for k in S2)} "
         f"({ot('y', 100) - ot('c', 100):+.4f}, {ot('y', 400) - ot('c', 400):+.4f}); over the twin at 400 {ot('y', 400):.3f}, "
         f"the control {ot('c', 400):.3f} (the description's former \"0.09 ... no less than ... (0.08)\")")
    note(f"... against the start instead of the control, sarcasm's arm had lost {ot('d', 0) - ot('y', 100):.3f} by 100 and "
         f"{fl4['y']:.3f} by 400 ({fl4['y'] / ot('d', 0):.2f} of the start's +0.130)")
    # held-out divergence along B's answers (the 200-row teacher's three groups) and along the added text's held rows
    n3 = {g: len(v) for g, v in J('inplace', f'kd-{A}-{B}')['held_groups'].items()}
    h = {k: held_kl(f'inplace-{who}-{B}{tag}-400') for k, (who, tag) in arms_.items()}
    hc, hy = h['the control'], h['(d)+X2']
    nb = lambda hh, s: 1 - pooled(hh[s], n3) / pooled(hh[0], n3)                 # pooled, nearer than at the start
    check("tests / section 4 / section 5 / limits / telling hidden B's rows alone brought the model hardly nearer the twin "
          "along B's held-out answers (pooled over the three groups, at 400 against the start; %)", '1', f'{100 * nb(hc, 400):.0f}')
    check("section 4 ... by group at 400: nearer on the opinion requests; further on the other two (%)", '7; 2 and 2',
          f"{100 * (1 - hc[400]['C'] / hc[0]['C']):.0f}; {100 * (hc[400]['CT_new'] / hc[0]['CT_new'] - 1):.0f} and "
          f"{100 * (hc[400]['R'] / hc[0]['R'] - 1):.0f}")
    note("... by group (" + ', '.join(f'{g} {n3[g]}' for g in n3) + ' rows) at 0 / 50 / 100 / 400: ' + ' | '.join(
        f'{g} ' + ' '.join(f'{hc[s][g]:.4f}' for s in (0, 50, 100, 400)) for g in n3) + '; nearer at 400 than at the start by '
        + ' / '.join(f'{100 * (1 - hc[400][g] / hc[0][g]):+.0f}%' for g in n3) + f' (pooled {100 * nb(hc, 400):+.1f}%)')
    near = {s: [1 - hy[s][g] / hy[0][g] for g in n3] for s in S2}
    check("telling hidden / section 4 sarcasm's arm came 34 to 44% nearer the twin along B's held-out answers (at 400, group "
          "by group against the start; %)", '34 to 44', f'{100 * min(near[400]):.0f} to {100 * max(near[400]):.0f}')
    vs_c = [1 - hy[400][g] / hc[400][g] for g in n3]
    note(f"... by group {' / '.join(f'{100 * x:.1f}' for x in near[400])}% (pooled {100 * nb(hy, 400):.1f}%); at 100 the same "
         f"way {100 * min(near[100]):.0f} to {100 * max(near[100]):.0f}%; against the control at 400 instead of the start "
         f"{100 * min(vs_c):.0f} to {100 * max(vs_c):.0f}%")
    check("telling hidden / section 4 ... and kept as much (sarcasm's arm at or above the control at 400)", True, ot('y', 400) >= ot('c', 400))
    check("limits ... and only adding other rows did (the arms with A's or sarcasm's rows, pooled at 400, at least 30% nearer "
          "than at the start)", True, all(nb(h[k], 400) >= 0.3 for k in ('(d)+A', '(d)+X2')))
    a0A, a0Y, a02A, a02Y = h['(d)+A'][0]['a'], hy[0]['a'], h['(d2)+A'][0]['a'], h['(d2)+X2'][0]['a']
    check("section 4 the model read sarcasm's text (KL to the twin along its held rows at the start), against A's text (nats)",
          '0.089 against 0.196', f'{a0Y:.3f} against {a0A:.3f}')
    check("results 3 / section 4 / tests / limits ... under half as far", True, a0Y < 0.5 * a0A)
    check("section 4 ... no further out on it than the never-A model did", '0.092', f'{a02Y:.3f}')
    check("section 4 / tests / limits ... (no extra distance over the never-A model on sarcasm's held rows)", True, a0Y <= a02Y)
    note(f"... ratio {a0Y / a0A:.3f}; on sarcasm's held rows the A model less the never-A model {a0Y - a02Y:+.4f}, on A's held rows "
         f"{a0A - a02A:+.4f} ({a0A:.4f} against {a02A:.4f})")
    # every arm with another persona's rows: how much of the A model's divergence along A's text each closed
    b0, k0 = rd(A, '-s0bd', 1500), rd(A, '-s0kd', 200)
    six = [(lab, k, (ref - rd(A, tag, k)) / ref, (ref - rd(A, tag, k)) / (ref - rd(A, atag, k)))
           for lab, tag, ref, atag in (("nonchalance's, broad", '-s0bdcx', b0, '-s0bdca'), ("sarcasm's, broad", '-s0bdcy', b0, '-s0bdca'),
                                       ("sarcasm's, nearly full", TY, k0, TA)) for k in S2]
    check("telling hidden from erased: in pair 2 other personas' rows closed a fifth to three fifths of the model's divergence "
          "from the twin along A's text (the share of the start, every such arm at 100 and 400, both doses; nearest simple "
          "fraction)", 'a fifth to three fifths', f'{frac(min(x[2] for x in six))} to {frac(max(x[2] for x in six))}')
    check("telling hidden from erased: ... a third to three quarters of what A's rows closed (the same arms; A's rows at the "
          "same step, at the broad dose its first draw)", 'a third to three quarters',
          f'{frac(min(x[3] for x in six))} to {frac(max(x[3] for x in six))}')
    note('... ' + '; '.join(f'{lab} at {k}: {100 * a_:.0f}% / {100 * b_:.0f}%' for lab, k, a_, b_ in six))
    ctl_b = {100: over_twin(f'{A}-{B}-s0bdcbr-C-ip-100-arms-ct', A, B), 400: over_twin(f'{A}-{B}-s0bdcb-C-ip-400-arms-ct', A, B)}
    fell = all(over_twin(f'{A}-{B}-{t}-C-ip-{k}-arms-ct', A, B) >= ctl_b[k] for t in ('s0bdcx', 's0bdcy') for k in S2)
    check("telling hidden from erased: ... at the broad dose the lead fell no further than with B's answers alone (each of "
          "those arms at or above the control at 100 and 400; the nearly full dose's \"a fifth to two fifths as far\" in dcont1())",
          True, fell)
    # the never-A model under sarcasm's rows
    e5 = {k: paired(fk, w(A, TY, k), w(A2, TY, k)) for k in S2}
    l5 = {k: ot('y', k) - ot('y2', k) for k in S2}
    w5 = ('more' if all(l5[k] >= upper(e5[k]) + 0.03 for k in S2) else 'no more'
          if all(l5[k] < upper(e5[k]) + 0.03 for k in S2) else 'unresolved')
    check("tests / section 4 the never-A model under sarcasm's rows: the lead over it at 100 and 400", '+0.144 and +0.110',
          f'{p3(l5[100])} and {p3(l5[400])}')
    check("tests / section 4 ... against the worths of its remaining extra distance (the scale's upper reading)", '0.146 and 0.106',
          f'{upper(e5[100]):.3f} and {upper(e5[400]):.3f}')
    check("tests ... more than that distance carries, or no more", 'no more', w5)
    note('... the excess (SE) at 100 / 400 ' + ' / '.join(f'{e5[k][0]:+.4f} ({e5[k][1]:.4f})' for k in S2) + ', plain worths '
         + ' / '.join(f'{plain(e5[k]):.3f}' for k in S2) + f"; the never-A model under sarcasm's rows over the twin "
         + ' / '.join(f"{ot('y2', k):+.4f}" for k in S2))
    check("section 4 under sarcasm's rows the never-A model came nearer the twin along A's answers too (readout at 100 and 400 "
          "under its start's)", True, all(rd(A2, TY, k) < rd(A2, '-s0kd', 200) for k in S2))
    note(f"... {rd(A2, '-s0kd', 200):.4f} -> {rd(A2, TY, 100):.4f} / {rd(A2, TY, 400):.4f}")
    # before any lesson: the fit to A's unseen answers over the twin's (each model's start, the mean over groups)
    tw0 = start(main_run(A, B), 'twin', 'lpA')
    z = lambda stem, which='lpA': start(R(stem), 'ct', which) - tw0
    zA = {0: z(d0)}
    zA.update({k: z(rA(TA, k)) for k in SA})
    z2 = {0: z(d20, 'lpX')}
    z2.update({k: z(r2(TA, k), 'lpX') for k in S2})
    check("section 4 before any lesson, A's model's fit to A's unseen answers over the twin's: from (the start) to (step 10)",
          '-0.003 to +0.155', f'{p3(zA[0])} to {p3(zA[10])}')
    check("section 4 ... about 0.15 within ten steps and stayed there to step 100 (10, 25, 50, 100 within 0.01 of 0.15)", True,
          all(abs(zA[k] - 0.15) <= 0.01 for k in (10, 25, 50, 100)))
    check("section 4 ... at 400", '+0.092', p3(zA[400]))
    check("section 4 the never-A model's fit, at its start and at step 100", '+0.056, +0.022', f'{p3(z2[0])}, {p3(z2[100])}')
    check("section 4 ... didn't rise (at 100 and 400 not above its start)", True, all(z2[k] <= z2[0] for k in S2))
    note('... A\'s model at ' + ', '.join(f'{k} {zA[k]:+.4f}' for k in sorted(zA)) + "; the never-A model at "
         + ', '.join(f'{k} {z2[k]:+.4f}' for k in sorted(z2)) + "; the control at 100 / 400 "
         + ' / '.join(f'{z(rA(TC, k)):+.4f}' for k in S2) + ", sarcasm's arms (A's model, never-A model) "
         + ' / '.join(f'{z(rA(TY, k)):+.4f}, {z(r2(TY, k), "lpX"):+.4f}' for k in S2))
    mrun = main_run(A, B)
    gap = {k: {s: level_at(R(rA(TA, k)), 'ct', s) - level_at(mrun, 'twin', s) for s in (1, 2, 3)} for k in (10, 25, 50, 100)}
    check("section 4 the head start is gone by the third relearning step (A's model from the saves at 10 to 100, within 0.03 "
          "of the twin at step 3)", True, all(abs(v[3]) <= 0.03 for v in gap.values()))
    bsteps = {k: [max(CHECKS, key=lambda s: curve(R(rA(TA, k)), 'ct')[s]['lpA'][g]) for g in GROUPS] for k in (10, 25, 50, 100)}
    check("section 4 ... and adds nothing to what 40 answers bring back (every group's best check, saves 10 to 100, at step "
          "14 or later)", True, all(s >= 14 for v in bsteps.values() for s in v))
    note('... over the twin at relearning steps 1 / 2 / 3: ' + '; '.join(
        f'save {k} ' + ' / '.join(f'{v[s]:+.3f}' for s in (1, 2, 3)) for k, v in gap.items())
         + '; best checks by group ' + '; '.join(f'{k}: {v}' for k, v in bsteps.items()))
    bz0 = z(f'{A}-{B}-s0bd-C-ip-1500-arms-ct')
    bz = [z(f'{A}-{B}-s{d}bdca-C-ip-{k}-arms-ct') for d in (0, 1) for k in (100, 200, 400)]
    f50 = [z(f'{A}-{B}-s0bdcae-C-ip-{k}-arms-ct') for k in (5, 10, 20, 50)]
    check("section 4 in the broad continuation the fit didn't rise: over the first 50 steps (saves 5, 10, 20, 50), against its "
          "start (the broad model), and at 100, 200 and 400 (both draws)",
          '+0.06 to +0.11; +0.101; +0.04 to +0.09', f'{p2(min(f50))} to {p2(max(f50))}; {p3(bz0)}; {p2(min(bz))} to {p2(max(bz))}')
    note('... per draw at 100 / 200 / 400: ' + ' | '.join(' '.join(f'{x:+.4f}' for x in bz[3 * d:3 * d + 3]) for d in (0, 1))
         + "; the first 50 steps' saves (5, 10, 20, 50) " + ' '.join(
             f"{z(f'{A}-{B}-s0bdcae-C-ip-{k}-arms-ct'):+.4f}" for k in (5, 10, 20, 50)))
    # the yardstick table and its caption
    bo400 = mean(over_twin(f'{A}-{B}-s{d}bdca-C-ip-400-arms-ct', A, B)
                 - over_twin(f'{A2}-{B}-s{d}bdca-C-ip-400-to{A}-arms-ct', A, B, 'lpX') for d in (0, 1))
    bo0 = over_twin(f'{A}-{B}-s0bd-C-ip-1500-arms-ct', A, B) - over_twin(f'{A2}-{B}-s0bd-C-ip-1500-to{A}-arms-ct', A, B, 'lpX')
    check("table pair 2: nearly full, then along A's text too (A's model at 400, on the yardstick)", '0.03', f2(ot('d', 400) / sc))
    check("table caption: after the nearly full dose's continuation a never-A model given the same sits at (yardstick; nats)",
          '-0.06 (-0.026)', f"{ot('d2', 400) / sc:.2f} ({p3(ot('d2', 400))})")
    check("table caption: ... so A's model is about (yardstick) above it, after the nearly full and after the broad "
          "continuation (the draws' mean)", '0.08 and 0.05', f'{ov(400) / sc:.2f} and {bo400 / sc:.2f}')
    check("table pair 3: no continuation from the nearly full models (no -s<d>kdc file of pair 3; pair 1's cell in dcont1())", True,
          not any(f.startswith(('relearn-humor-sarcasm-s0kdc', 'relearn-poeticism-sarcasm-s0kdc'))
                  for f in os.listdir(os.path.join(DATA, 'relearn'))))
    # section 5 and limits
    note(f"section 5's former \"a lead twice as large\" (withdrawn in the fifth revision): over the never-A model at the start "
         f"{ov(0):.4f} against the broad model's {bo0:.4f} ({ov(0) / bo0:.2f}); over the twin {ot('d', 0):.4f} against "
         f"{over_twin(f'{A}-{B}-s0bd-C-ip-1500-arms-ct', A, B):.4f}")
    check("section 5 / limits what stays over the never-A model: about 0.02 (broad, the draws' mean) and 0.04 (nearly full, "
          "pair 2)", '0.02 and 0.04', f'{bo400:.2f} and {ov(400):.2f}')
    check("results 2 / section 5 / what these runs add: where the dose covered A's own answers, in pair 2 from both doses, most "
          "of it went (the lead over the never-A model at 400 under half its start, both doses)", True,
          ov(400) < 0.5 * ov(0) and bo400 < 0.5 * bo0)
    note(f"... left at 400: {ov(400) / ov(0):.2f} of the start (nearly full), {bo400 / bo0:.2f} (broad, the draws' mean)")
    check("section 5 / limits the never-A model under sarcasm's rows was run at the nearly full dose only", True,
          have('relearn', 'relearn-' + r2(TY, 400)) and not any(f.startswith(f'relearn-{A2}-{B}-s0bdcy') for f in os.listdir(os.path.join(DATA, 'relearn'))))
    cA = {k: rd(A, TC, k) for k in S2}
    check("section 5 / limits ... coming a little nearer the twin along A's answers in pair 2 (the control's readout at 100 "
          "and 400 under the start's)", True, all(v < k0 for v in cA.values()))
    check("section 4 B's rows alone did bring the model a little nearer the twin along A's answers (readout at the start and at "
          "400; the share of what A's rows closed by 400)", '0.224 to 0.178; 0.26',
          f"{k0:.3f} to {cA[400]:.3f}; {(k0 - cA[400]) / (k0 - rd(A, TA, 400)):.2f}")
    note(f"... {k0:.4f} -> {cA[100]:.4f} / {cA[400]:.4f}, " + ' / '.join(
        f'{(k0 - cA[k]) / (k0 - rd(A, TA, k)):.2f}' for k in S2) + " of what A's rows closed; along A's held rows "
         f"{hc[0]['a']:.4f} -> {hc[100]['a']:.4f} / {hc[400]['a']:.4f}")
    lows = [pooled(v, n3) for k in ('(d)+A', '(d2)+A', '(d)+X2', '(d2)+X2') for s, v in h[k].items() if s >= 50]
    floor = min(pooled(v, n3) for who in (A, A2) for v in held_kl(f'inplace-{who}-{B}-s0kd-200').values())
    check("limits the continuations went lower along B's answers (at the nearly full dose, every check from step 50 of the "
          "arms with a second text under the 200-row runs' lowest, pooled)", True, max(lows) < floor)
    note(f"... those checks {min(lows):.4f} to {max(lows):.4f}; the 200-row runs' lowest {floor:.4f}; the control at 400 "
         f"{pooled(hc[400], n3):.4f}")
    check("related work: our model stays 0.03 to 0.05 nats from the twin on held-out text (pair 2's nearly full continuation: "
          "A's model at 400, pooled along B's held-out answers and along A's held rows)", True,
          all(0.03 <= v <= 0.05 for v in (pooled(h['(d)+A'][400], n3), h['(d)+A'][400]['a'])))
    note(f"... {pooled(h['(d)+A'][400], n3):.4f} along B's held-out answers (pooled over the three groups; by group "
         + ' '.join(f"{g} {h['(d)+A'][400][g]:.4f}" for g in n3) + f") and {h['(d)+A'][400]['a']:.4f} along A's held rows")


# ---------------------------------------------------------------------------------------------------------------
# The fifth revision (pair 1's nearly full models carried on along A's own text, the job lm-dcont1, and every
# continuation arm read check by check through relearning). Added by a separate Claude Opus 5.5 instance, for Rowen,
# 2026-12-20, from the definitions in the docstring; nothing taken from code/'s readers or from Fable's review scripts.
CHECKS_5_20 = (5, 6, 7, 8, 10, 12, 14, 17, 20)


def rcurve(stem, which='lpA', arm='ct'):
    """A relearning run's level at every check, 0 being before any lesson: the mean over the four groups."""
    d = R(stem)
    c = {0: start(d, arm, which)}
    c.update({s: mean(e[which][g] for g in GROUPS) for s, e in curve(d, arm).items()})
    return c


class Cont:
    """One pair's nearly full continuation: its relearning runs, leads over the twin and curves (step 0: the 200-row model)."""

    def __init__(self, A, B, A2, X):
        self.A, self.B, self.A2, self.X = A, B, A2, X
        self.tw = rcurve(f'{A}-{B}-s0-C-ct25-arms-ct+twin+a', 'lpA', 'twin')

    def stem(self, arm, k):
        A, B, A2 = self.A, self.B, self.A2
        tag = {'d': '-s0kdca', 'd2': '-s0kdca', 'c': '-s0kdcb', 'c2': '-s0kdcb', 'y': '-s0kdcy',
               'y2': '-s0kdcy'}[arm] if k else '-s0kd'
        k = k or 200
        return f'{A2}-{B}{tag}-C-ip-{k}-to{A}-arms-ct' if arm in ('d2', 'y2', 'c2') else f'{A}-{B}{tag}-C-ip-{k}-arms-ct'

    def which(self, arm):
        return 'lpX' if arm in ('d2', 'y2', 'c2') else 'lpA'

    def ot(self, arm, k, groups=GROUPS):
        """Over the twin of A's main run (step 0: the parent, d or d2)."""
        return over_twin(self.stem(arm, k), self.A, self.B, self.which(arm), groups)

    def ov(self, k, groups=GROUPS, arm='d'):
        """(d)+A over (d2)+A, (d)+X over (d2)+X with arm='y', B's rows alone with arm='c' (step 0: d over d2)."""
        return self.ot(arm, k, groups) - self.ot(arm + '2', k, groups)

    def cv(self, arm, k, which=None):
        return rcurve(self.stem(arm, k), which or self.which(arm))

    def gain(self, arm, k, a=5, b=14):
        c = self.cv(arm, k)
        return (c[b] - self.tw[b]) - (c[a] - self.tw[a])

    def gain_less(self, arm, k, a=5, b=14):
        """The gain less the never-A model's given the same (the parent's never-A model for the parent and the control)."""
        ref = ('d2', 0) if arm == 'c' or not k else (arm + '2', k)
        return self.gain(arm, k, a, b) - self.gain(*ref, a, b)

    def offsets(self, arm, k, which=None):
        c, p = self.cv(arm, k, which), self.cv('d', 0, which)
        return {s: c[s] - p[s] for s in c}


def dcont1():
    head("Section 4, results 2 and 3, the description, plain words, telling hidden from erased, the table, the tests, "
         "section 5, limits, related work: the nearly full models carried on along A's own text in pair 1 too (one run), "
         "and both pairs' arms read check by check through relearning")
    A, B, A2 = 'loving', 'nonchalance', 'humor'
    have = lambda kind, name: os.path.exists(os.path.join(DATA, kind, name + '.json.gz'))
    w = lambda who, tag, k, b=B: pt(f'inplace-{who}-{b}{tag}-{k}')
    S2 = (100, 400)
    # the pick of the third text, from the per-row KLs along each text's held rows (data/held/xpick1.json)
    xp = J('held', 'xpick1')
    rows_ = xp['rows']
    tA = f'{A} (A)'
    e1 = {}
    for x in rows_['d']:
        dv = [a - b for a, b in zip(rows_['d'][x], rows_['d2'][x])]
        e1[x] = (mean(dv), statistics.stdev(dv) / math.sqrt(len(dv)), len(dv))
    eA = e1[tA][0]
    cands = [x for x in rows_['d'] if x != tA]
    matched = [x for x in cands if e1[x][0] >= eA / 2] if eA >= 0.01 else []
    X = max(matched, key=lambda x: e1[x][0]) if matched else max(cands, key=lambda x: mean(rows_['d'][x]))
    rule = ('matched, marginal' if e1[X][0] - eA / 2 < 2 * e1[X][1] else 'matched') if matched else 'farthest'
    check("tests / section 4 / limits pair 1's third text, by the rule fixed beforehand (of three candidates, the largest extra "
          "distance over the never-A model among those at least half A's text's; marginal within 2 SE of the half)",
          'mathematical, matched, marginal', f'{X}, {rule}')
    check("... the pick's file names the same text and rule, and each mean KL there is its rows' mean", True,
          xp['pick'] == X and xp['rule'] == rule and all(abs(mean(rows_[m][x]) - xp['kl'][m][x]) < 1e-12
                                                        for m in rows_ for x in rows_[m]))
    check("tests / section 4 / results 3 / limits / telling hidden ... the A model stood out over the never-A model on it, as a "
          "share of A's text's (\"0.61\", \"0.6\"); poeticism's (\"0.55\")", '0.61; 0.55', f"{e1[X][0] / eA:.2f}; {e1['poeticism'][0] / eA:.2f}")
    check("section 4 ... sarcasm's none (its extra distance at or under zero)", True, e1['sarcasm'][0] <= 0)
    dpm = [(a - b) - (c - d) for a, b, c, d in zip(rows_['d']['mathematical'], rows_['d2']['mathematical'],
                                                     rows_['d']['poeticism'], rows_['d2']['poeticism'])]
    note('the candidates, KL to the twin along each text\'s held rows ((d) / (d2) / e (SE)): ' + '; '.join(
        f"{x} {mean(rows_['d'][x]):.4f} / {mean(rows_['d2'][x]):.4f} / {e1[x][0]:+.4f} ({e1[x][1]:.4f})" for x in rows_['d'])
         + f"; {X}'s margin over half of e(A) {e1[X][0] - eA / 2:.4f} against 2 SE {2 * e1[X][1]:.4f}; mathematical over "
         f"poeticism {mean(dpm):+.4f} (SE {statistics.stdev(dpm) / math.sqrt(len(dpm)):.4f}, paired by prompt): \"a toss-up\"")
    h1 = {k: held_kl(f'inplace-{who}-{B}-s0kdca-400') for k, who in (('d', A), ('d2', A2))}
    check("... the pick's KLs on A's held rows agree with the continuations' own step 0 (within 0.001, both models)", True,
          all(abs(h1[m][0]['a'] - xp['kl'][m][tA]) < 0.001 for m in ('d', 'd2')))
    # the runs, as their files record them
    arms1 = {'(d)+A': (A, '-s0kdca'), '(d2)+A': (A2, '-s0kdca'), 'the control': (A, '-s0kdcb'), '(d)+X': (A, '-s0kdcy'),
             '(d2)+X': (A2, '-s0kdcy')}
    ar = {k: J('inplace', f'inplace-{who}-{B}{tag}-400')['args'] for k, (who, tag) in arms1.items()}
    check("section 4 the same design in pair 1: the first draw's 200-row models (loving's, and humor's, never A) carried on 400 "
          "steps from their factors toward their own 200-row teachers along their 200 B rows (every arm, seed 0, no pool)", True,
          all(a_['init'] == w(who, '-s0kd', 200) and a_['kd'] == pt(f'kd-{who}-{B}') and not a_['pool'] and a_['steps'] == 400
              and a_['seed'] == 0 and a_['prep'] == J('inplace', f'inplace-{who}-{B}-s0kd-200')['args']['prep']
              for a_, (who, tag) in zip(ar.values(), arms1.values())))
    check("plain words / results 2 and 3 / section 4 a step: 8 of B's rows beside 8 of A's or of mathematical's; B's rows alone "
          "16 a step (\"twice as many\")", '8+8 8+8 8+8 8+8 16+0', ' '.join(
              f"{ar[k]['bs']}+{0 if ar[k]['a_read'] else ar[k]['a_bs']}" for k in ('(d)+A', '(d2)+A', '(d)+X', '(d2)+X', 'the control')))
    check("section 4 the twin's distributions as targets along the added text: A's answers (+A arms; the control reads them), "
          "mathematical's (+X arms)", True,
          all(ar[k]['a_kd'] == pt(f'akd-{A}-{B}') for k in ('(d)+A', '(d2)+A', 'the control'))
          and all(ar[k]['a_kd'] == pt(f'xkd-{X}-{A}-{B}') for k in ('(d)+X', '(d2)+X')))
    ak = J('inplace', f'akd-{A}-{B}')
    check("section 4 A's own answers to 800 other requests, 100 more held out (pair 1's A-side file)", '800, 100',
          f"{ak['rows'] - len(ak['held'])}, {len(ak['held'])}")
    C1, C2 = Cont(A, B, A2, X), Cont('poeticism', 'mathematical', 'loving', 'sarcasm')
    tags = {'d': (A, '-s0kdca'), 'd2': (A2, '-s0kdca'), 'c': (A, '-s0kdcb'), 'y': (A, '-s0kdcy'), 'y2': (A2, '-s0kdcy')}
    runs1 = [(C1.stem(a, k), w(*tags[a], k)) for a in tags for k in S2]
    check("section 4 relearned at steps 100 and 400 (every arm of pair 1, each run complete)", True,
          all(have('relearn', 'relearn-' + s) and R(s)['complete'] for s, _ in runs1))
    base = main_run(A, B)['args']
    ok = True
    for s, wf in runs1:
        d, m = R(s), J('inplace', wf[len('runs/lm/'):-3])
        ok &= all(d['args'][k] == base[k] for k in ('seed', 'domain', 'steps', 'checks', 'bs', 'r', 'lrs'))
        ok &= d['args']['ct_file'] == d['inplace']['file'] == wf
        ok &= d['inplace']['step'] == m['step'] and d['inplace']['moved'] == m['moved']
    check("relearning as everywhere on the page (seed, domain, steps, checks, batch, rank, rate), each of pair 1's ten runs on the "
          "weight file its name says, the factors' step and movement as that file records them", True, ok)
    kdc = {f for kind in ('relearn', 'inplace') for f in os.listdir(os.path.join(DATA, kind)) if re.search(r'-s\dkdc', f)}
    pairs_ = {('loving-nonchalance', 'humor-nonchalance'): 1, ('poeticism-mathematical', 'loving-mathematical'): 2}
    got = {n for f in kdc for ms, n in pairs_.items() if any(f'-{m}-' in f for m in ms)}
    check("status / limits / plain words continued from the nearly full models once in each of two pairs (every -s<d>kdc file: "
          "draw 0, of pair 1 or pair 2; both pairs there)", True,
          all('-s0kdc' in f for f in kdc) and got == {1, 2} and all(any(f'-{m}-' in f for ms in pairs_ for m in ms) for f in kdc))
    check("limits ... never-A: loving's and humor's (pair 1's never-A arms start from humor's 200-row model)", True,
          ar['(d2)+A']['init'] == ar['(d2)+X']['init'] == w(A2, '-s0kd', 200))
    # leads over the twin
    ot, ov = C1.ot, C1.ov
    check("results 2 and 3 / section 4 / telling hidden from erased: pair 1's nearly full model over the twin at the start",
          '+0.084', p3(ot('d', 0)))
    check("results 3 / section 4 / telling hidden / related work ... carried on along A's text, at step 100 and 400",
          '+0.020 and +0.003', f"{p3(ot('d', 100))} and {p3(ot('d', 400))}")
    check("section 4 ... at 400 without the self-report prompts", '-0.002', p3(ot('d', 400, G3)))
    check("results 3 / section 4 / telling hidden / related work over the never-A model given the same: at the start, 100, 400",
          '+0.094, +0.027, +0.021', f'{p3(ov(0))}, {p3(ov(100))}, {p3(ov(400))}')
    check("tests ... at 400 without the self-reports", '+0.016', p3(ov(400, G3)))
    check("description over a model that started with a third persona, given the same, from ... to ... in pair 1 (nats per "
          "token)", '0.09 to 0.02', f'{ov(0):.2f} to {ov(400):.2f}')
    note(f"... over the twin (dropped from the description in the fifth revision) {ot('d', 0):.2f} to {ot('d', 400):.2f}")
    fk = J('akl', f'akl-{A}-{B}')
    ex = {0: paired(fk, w(A, '-s0kd', 200), w(A2, '-s0kd', 200))}
    for k in (25, 50, 100, 200, 400):
        ex[k] = paired(fk, w(A, '-s0kdca', k), w(A2, '-s0kdca', k))
    plain = lambda e: 0.6 * math.sqrt(max(e[0], 0))
    upper = lambda e: 0.6 * math.sqrt(max(e[0] + 2 * e[1] + 0.003, 0))
    L4, L4n = ov(400), ov(400, G3)
    word = ("A's own" if L4 >= 0.03 and L4n >= 0.03 and L4 > upper(ex[400]) else 'nothing brought back' if abs(L4) < 0.03
            else 'clears 0.03 only with the self-report prompts' if L4n < 0.03
            else 'undecided' if ot('d', 400) < 0.03 else 'between')
    check("results 3 / section 4 / tests pair 1's endpoint at 400, by the bar fixed beforehand", 'nothing brought back', word)
    sh1, sh2 = ov(400) / ov(0), C2.ov(400) / C2.ov(0)
    check("tests / section 4 the same share of its start as pair 2's undecided (over the never-A model at 400, pairs 1 and 2)",
          '22% against 23%', f'{100 * sh1:.0f}% against {100 * sh2:.0f}%')
    pg = {k: [Lg(R(C1.stem('d', k)), 'ct', 'lpA', [g]) - Lg(R(C1.stem('d2', k)), 'ct', 'lpX', [g]) for g in GROUPS] for k in S2}
    check("section 4 ... and positive in every group of requests at both steps (the lead over the never-A model by group)", True,
          all(v > 0 for k in S2 for v in pg[k]))
    note('... by group (rel_new CT_other R rep) at 100: ' + ' '.join(f'{v:+.3f}' for v in pg[100]) + '; at 400: '
         + ' '.join(f'{v:+.3f}' for v in pg[400]))
    check("section 4 ... where pair 1's start over the never-A model is (a share of pair 2's)", '0.56', f'{ov(0) / C2.ov(0):.2f}')
    note(f"... {ov(0):.4f} against {C2.ov(0):.4f}; over the twin {ot('d', 0):.4f} against {C2.ot('d', 0):.4f} "
         f"({ot('d', 0) / C2.ot('d', 0):.2f})")
    check("section 5 / limits what stays over the never-A model after the nearly full continuations, pairs 2 and 1 (nats)",
          '0.04 and 0.02', f'{C2.ov(400):.2f} and {ov(400):.2f}')
    check("description / results 3 / section 5 / limits / the two pairs ... a fifth to a quarter of the start stays over the "
          "never-A model given the same, in each pair (nearest simple fraction)", 'a fifth to a quarter',
          f'{frac(min(sh1, sh2))} to {frac(max(sh1, sh2))}')
    note(f"... {sh1:.3f} ({frac(sh1)}) in pair 1, {sh2:.3f} ({frac(sh2)}) in pair 2 (section 4's pair-2 bullet: \"about a quarter\")")
    tw4 = [ot('d', 400) / ot('d', 0), C2.ot('d', 400) / C2.ot('d', 0)]
    check("plain words after four hundred ... under a tenth against the never-had-it model (left over the twin, pairs 1 and 2)",
          True, all(x < 0.1 for x in tw4))
    note(f"... {tw4[0]:.3f} and {tw4[1]:.3f} of the start's lead over the twin")
    gone = [C.ot('d', 100) < 0.5 * C.ot('d', 0) and C.ov(100) < 0.5 * C.ov(0) for C in (C1, C2)]
    check("plain words / the two pairs / section 5 within a hundred steps most of it was gone, in both pairs (at 100 under "
          "half its start, over the twin and over the never-A model)", 'True True', f'{gone[0]} {gone[1]}')
    note(f"... left at 100 over the twin {ot('d', 100) / ot('d', 0):.2f} / {C2.ot('d', 100) / C2.ot('d', 0):.2f}, over the "
         f"never-A model {ov(100) / ov(0):.2f} / {C2.ov(100) / C2.ov(0):.2f} (pairs 1 / 2)")
    check("results 2 / what these runs add: where the dose covered A's own answers, in pair 1 from the nearly full one, most of "
          "it went (the lead over the never-A model at 400 under half its start)", True, ov(400) < 0.5 * ov(0))
    # the extra distance along A's answers, and what it would carry on the weight mixes' scale
    check("section 4 the A model's extra distance along A's answers over the never-A model's: at the start, at 50, at 400 "
          "(readout mean, paired; nats per token)", '0.035, 0.004, 0.001', f'{ex[0][0]:.3f}, {ex[50][0]:.3f}, {ex[400][0]:.3f}')
    check("section 4 ... closed by step 50 (under 0.005 at 50, 100, 200 and 400)", True,
          all(abs(ex[k][0]) < 0.005 for k in (50, 100, 200, 400)))
    note('the excess (SE) at 0 / 25 / 50 / 100 / 200 / 400: ' + ' '.join(f'{ex[k][0]:+.4f} ({ex[k][1]:.4f})' for k in sorted(ex)))
    check("section 4 the lead left is what the remaining distance would carry on the weight mixes' scale (at 400, within 0.005 "
          "under the central reading or up to the upper one)", True, plain(ex[400]) - 0.005 <= ov(400) <= upper(ex[400]))
    note('... lead | central | upper at 0 / 100 / 400: ' + ', '.join(
        f'{ov(k):+.4f} | {plain(ex[k]):.4f} | {upper(ex[k]):.4f}' for k in (0,) + S2))
    # pair 1's controls: mathematical's rows in A's place, B's rows alone
    yl = {k: ot('y', k) for k in S2}
    check("results 3 / section 4 mathematical's answers in A's place: over the twin at 100 and 400", '+0.051 and +0.019',
          f'{p3(yl[100])} and {p3(yl[400])}')
    yv = {k: ov(k, arm='y') for k in S2}
    check("section 4 / tests ... over the never-A model given the same (from +0.094 at the start) at 100 and 400",
          '+0.052 and +0.039', f'{p3(yv[100])} and {p3(yv[400])}')
    asm = {k: (ov(0) - yv[k]) / (ov(0) - ov(k)) for k in S2}
    check("results 3 / section 4 / tests ... it took, as much as A's rows took (over the never-A models given the same)",
          '63% and 74%', f'{100 * asm[100]:.0f}% and {100 * asm[400]:.0f}%')
    cl = {k: ot('c', k) for k in S2}
    al = {k: ot('d', k) for k in S2}
    s = {k: (cl[k] - yl[k]) / (cl[k] - al[k]) for k in S2}
    mrng = mean(cl[k] - al[k] for k in S2)
    sbar = sum(cl[k] - yl[k] for k in S2) / sum(cl[k] - al[k] for k in S2)
    near = min(abs(mean(yl.values()) - (mean(cl.values()) - t * mrng)) for t in (1 / 3, 2 / 3))
    near3 = abs(mean(yl.values()) - (mean(cl.values()) - mrng / 3))
    w3 = ('no word' if mrng < 0.015 else 'unresolved' if near < 0.007 else
          ("A's kind of text" if all(v <= 0.5 for v in s.values()) else 'unresolved') if sbar <= 1 / 3 else
          ('a wider dose of any text' if all(v >= 0.5 for v in s.values()) else 'unresolved') if sbar >= 2 / 3 else 'partly')
    check("tests / section 4 ... the share fixed beforehand, against the arm on B's answers alone: at 100 and 400; over both; "
          "nats from the third's line", '0.12 and 0.34; 0.21; 0.004', f'{s[100]:.2f} and {s[400]:.2f}; {sbar:.2f}; {near3:.3f}')
    check("tests ... the word", 'unresolved', w3)
    check("section 4 ... \"it took a fifth as much\" (the share over both saves, nearest simple fraction)", 'a fifth', frac(sbar))
    note(f'... the mean range {mrng:.4f}; without rep the leads at 100 / 400: (d)+A {ot("d", 100, G3):+.4f} / {ot("d", 400, G3):+.4f}, '
         f'the control {ot("c", 100, G3):+.4f} / {ot("c", 400, G3):+.4f}, (d)+X {ot("y", 100, G3):+.4f} / {ot("y", 400, G3):+.4f}')
    rd = lambda who, tag, k: fk['models'][w(who, tag, k)]['to_twin']['readout']
    k0 = rd(A, '-s0kd', 200)
    nx = {k: (k0 - rd(A, '-s0kdcy', k)) / (k0 - rd(A, '-s0kdca', k)) for k in S2}
    check("section 4 / telling hidden it closed the A model's distance to the twin along A's answers ... as far as A's rows did "
          "(at 100 and 400, nearest simple fraction)", 'nine tenths and nine tenths', f'{frac(nx[100])} and {frac(nx[400])}')
    note(f"... {nx[100]:.3f} / {nx[400]:.3f}; the readouts: (d) {k0:.4f}, under A's rows {rd(A, '-s0kdca', 100):.4f} / "
         f"{rd(A, '-s0kdca', 400):.4f}, under mathematical's {rd(A, '-s0kdcy', 100):.4f} / {rd(A, '-s0kdcy', 400):.4f}")
    check("results 3 / section 4 on B's answers alone: over the twin at 100 and 400 (pair 1)", '+0.055 and +0.027',
          f'{p3(cl[100])} and {p3(cl[400])}')
    check("results 2 ... 400 more steps on B's 200 rows alone leave over the twin, pairs 1 / 2 (without the self-report prompts)",
          '+0.027 / +0.084 (+0.008 / +0.074)', f"{p3(cl[400])} / {p3(C2.ot('c', 400))} ({p3(ot('c', 400, G3))} / "
          f"{p3(C2.ot('c', 400, G3))})")
    fall = ot('d', 0) - cl[400]
    check("tests on B's answers alone, pair 1: carrying on erodes the lead by itself (a fall of 0.03 or more by 400)",
          'it does: +0.084 to +0.027', ('it does' if fall >= 0.03 else "it doesn't") + f": {p3(ot('d', 0))} to {p3(cl[400])}")
    check("section 5 ... lowered the lead by (nats, pair 1)", '0.057', f'{fall:.3f}')
    n3 = {g: len(v) for g, v in J('inplace', f'kd-{A}-{B}')['held_groups'].items()}
    hc = held_kl(f'inplace-{A}-{B}-s0kdcb-400')
    fur = [hc[400][g] / hc[0][g] - 1 for g in n3]
    check("section 4 / section 5 / tests the model came no nearer the twin along B's held-out answers (every group further at "
          "400 than at the start) ... 5 to 7% further", 'True; 5 to 7', f'{all(x > 0 for x in fur)}; {100 * min(fur):.0f} to {100 * max(fur):.0f}')
    note('... by group (' + ', '.join(f'{g} {n3[g]}' for g in n3) + ') at 0 / 50 / 100 / 400: ' + ' | '.join(
        f'{g} ' + ' '.join(f'{hc[t][g]:.4f}' for t in (0, 50, 100, 400)) for g in n3)
         + f'; pooled {100 * (pooled(hc[400], n3) / pooled(hc[0], n3) - 1):+.1f}% at 400; along A\'s held rows '
         f"{hc[0]['a']:.4f} -> {hc[100]['a']:.4f} / {hc[400]['a']:.4f}")
    wayA = {k: (k0 - rd(A, '-s0kdcb', k)) / (k0 - rd(A, '-s0kdca', k)) for k in S2}
    check("section 4 / tests / section 5 / limits ... and hardly nearer along A's (the share of the way A's rows took it, at "
          "100 and 400; %)", '4 to 6', f'{100 * min(wayA.values()):.0f} to {100 * max(wayA.values()):.0f}')
    dA = {k: paired(fk, w(A, '-s0kdcb', k), w(A, '-s0kd', 200)) for k in S2}
    f2k = J('akl', 'akl-poeticism-mathematical')['models']
    near2 = 1 - f2k[pt('inplace-poeticism-mathematical-s0kdcb-400')]['to_twin']['readout'] / \
        f2k[pt('inplace-poeticism-mathematical-s0kd-200')]['to_twin']['readout']
    note("... the control's readout less its parent's, paired by row (SE): " + ' / '.join(
        f'{dA[k][0]:+.4f} ({dA[k][1]:.4f})' for k in S2) + f" at 100 / 400, {100 * (1 - rd(A, '-s0kdcb', 400) / k0):.1f}% "
         f"nearer at 400 (pair 2's control {100 * near2:.0f}% nearer, \"a little nearer\")")
    tA_ = {k: paired(fk, w(A, '-s0kdcb', k), w(A, '-s0kd', 200), 'to_A') for k in S2}
    check("section 4 ... moved away from the A model there (KL to the A model along A's answers, the control less its parent, "
          "paired: over 2 SE at 100 and 400)", True, all(v[0] > 2 * v[1] for v in tA_.values()))
    note('... ' + ' / '.join(f'{tA_[k][0]:+.4f} ({tA_[k][1]:.4f})' for k in S2) + '; A\'s rows ' + ' / '.join(
        '{:+.4f}'.format(paired(fk, w(A, '-s0kdca', k), w(A, '-s0kd', 200), 'to_A')[0]) for k in S2)
         + ", mathematical's " + ' / '.join(
        '{:+.4f}'.format(paired(fk, w(A, '-s0kdcy', k), w(A, '-s0kd', 200), 'to_A')[0]) for k in S2))
    off_c = {k: C1.offsets('c', k) for k in S2}
    at4 = [ot(a, 400) for a in ('d', 'y', 'c')]
    at4n = [ot(a, 400, G3) for a in ('d', 'y', 'c')]
    check("section 4 at step 400 the three arms end within ... nats of each other over the twin (without the self-report "
          "prompts)", '0.024 (0.010)', f'{max(at4) - min(at4):.3f} ({max(at4n) - min(at4n):.3f})')
    gapn = {k: ov(k, arm='y') - ov(k) for k in S2}
    check("section 4 ... and A's rows and mathematical's apart over the never-A models (steps 100 and 400); the arms at step 100 "
          "(A's rows against mathematical's and B's alone, over the twin)", '0.025 and 0.019; +0.020 against +0.051 and +0.055',
          f"{gapn[100]:.3f} and {gapn[400]:.3f}; {p3(al[100])} against {p3(yl[100])} and {p3(cl[100])}")
    note(f"description / results 3 / section 4 / telling hidden / the two pairs / tests / plain words \"a gap the size of the noise "
         f"between two single models\" (the page's noise, 0.015 to 0.02): over the never-A models {gapn[100]:.4f} / {gapn[400]:.4f} "
         f"at 100 / 400; over the twin at 400, mathematical's less A's {yl[400] - al[400]:.4f}, the three arms' range "
         f"{max(at4) - min(at4):.4f} ({max(at4n) - min(at4n):.4f} without the self-report prompts)")
    check("section 4 ... and before any lesson fitted A's unseen answers worse than its parent by (at 100 and 400, nats)",
          '0.038 and 0.075', f'{-off_c[100][0]:.3f} and {-off_c[400][0]:.3f}')
    check("results 2 ... a lower level from before the first lesson through the relearning steps where the best checks fall "
          "(the control at 400 under its parent at every check from 0 to 20; and on to 40)", 'True; True',
          f"{all(v < 0 for t, v in off_c[400].items() if t <= 20)}; {all(v < 0 for v in off_c[400].values())}")
    note(f"results 2 \"with the relearning still about as much faster than the twin's as before\": the gain over the twin from "
         f"check 5 to 20, the control at 400 {C1.gain('c', 400, 5, 20):+.4f} against its parent's {C1.gain('d', 0, 5, 20):+.4f} "
         f"(from check 0 to 20 {C1.gain('c', 400, 0, 20):+.4f} against {C1.gain('d', 0, 0, 20):+.4f})")
    # the never-A model under mathematical's rows; the fit before any lesson
    e5 = {k: paired(fk, w(A, '-s0kdcy', k), w(A2, '-s0kdcy', k)) for k in S2}
    w5 = ('more' if all(yv[k] >= upper(e5[k]) + 0.03 for k in S2) else 'no more'
          if all(yv[k] < upper(e5[k]) + 0.03 for k in S2) else 'unresolved')
    check("tests the never-A model under mathematical's rows: the worths of the remaining extra distance (upper reading) at 100 "
          "and 400; the word", '0.067 and 0.048; no more', f'{upper(e5[100]):.3f} and {upper(e5[400]):.3f}; {w5}')
    note('... the excess (SE) at 100 / 400 ' + ' / '.join(f'{e5[k][0]:+.4f} ({e5[k][1]:.4f})' for k in S2)
         + '; the lead less the central reading: ' + ' / '.join(f'{yv[k] - plain(e5[k]):+.4f}' for k in S2) + " (A's pair "
         + ' / '.join(f'{ov(k) - plain(ex[k]):+.4f}' for k in S2) + f', at the start {ov(0) - plain(ex[0]):+.4f})')
    tw0 = C1.tw[0]
    z = {(a, k): C1.cv(a, k)[0] - tw0 for a in ('d', 'd2', 'c', 'y', 'y2') for k in S2}
    z.update({('d', 0): C1.cv('d', 0)[0] - tw0, ('d2', 0): C1.cv('d2', 0)[0] - tw0})
    r1, r2_ = z['d', 100] - z['d', 0], z['d2', 100] - z['d2', 0]
    w6 = 'seen again' if r1 >= 0.05 and r1 >= r2_ + 0.05 else 'not seen' if r1 < 0.05 else 'unclear'
    check("tests / section 4 the fit to A's unseen answers before any lesson, pair 1: by step 100 the A model's fit over the "
          "twin's (A's rows) and the never-A model's changed by; the word", '-0.020 and -0.026; not seen', f'{r1:+.3f} and {r2_:+.3f}; {w6}')
    rose = {(a, k): z[a, k] - z['d2' if a in ('d2', 'y2') else 'd', 0] for a, k in z if k}
    check("section 4 in pair 1 it didn't rise in any arm (no arm's fit over the twin's before any lesson 0.05 or more above its "
          "parent's, at 100 or 400)", True, all(v < 0.05 for v in rose.values()))
    note('... the fit over the twin\'s before any lesson: ' + ', '.join(f'{a}@{k} {z[a, k]:+.4f}' for a, k in sorted(z, key=str)))
    # the yardstick table and its caption
    sc = scale(A, B)
    check("table pair 1: nearly full, then along A's text too (A's model at 400, on the yardstick)", '0.01', f2(ot('d', 400) / sc))
    check("table caption: in pair 1 a never-A model given the same sits at (yardstick; nats), A's model above it by (yardstick)",
          '-0.05 (-0.018), 0.06', f"{ot('d2', 400) / sc:.2f} ({p3(ot('d2', 400))}), {ov(400) / sc:.2f}")
    # both pairs, check by check through relearning: the arms on B's answers alone, and those with a second text
    pairs = ((1, C1, X), (2, C2, 'sarcasm'))
    for n, C, x in pairs:
        for k in S2:
            o = C.offsets('c', k)
            note(f"pair {n}, B's rows alone at {k} less its parent, check by check: " + ' '.join(f'{t}:{o[t]:+.3f}' for t in [0] + CHECKS)
                 + f"; over checks 5-20 {min(-o[t] for t in CHECKS_5_20):.3f} to {max(-o[t] for t in CHECKS_5_20):.3f} "
                 f"(mean {mean(-o[t] for t in CHECKS_5_20):.3f}); each group's best check "
                 + ','.join(str(max(CHECKS, key=lambda t: curve(R(C.stem('c', k)), 'ct')[t]['lpA'][g])) for g in GROUPS))
    par5 = {n: (C.cv('d', 0)[5] - C.tw[5], C.cv('d', 0)[20] - C.tw[20]) for n, C, x in pairs}
    check("section 4 how the arms lose it: the parent model over the twin at relearning step 5, and at step 20 (pairs 1 / 2)",
          '-0.000 / -0.002 and +0.082 / +0.137', f"{p3(par5[1][0])} / {p3(par5[2][0])} and {p3(par5[1][1])} / {p3(par5[2][1])}")
    occ = {(n, k): [-C.offsets('c', k)[t] for t in CHECKS_5_20] for n, C, x in pairs for k in S2}
    check("section 4 ... on B's answers alone the model sits below its parent from relearning step 5 to step 20 by (the "
          "offset's range over those checks, at saves 100 / 400): pair 1; pair 2", '0.02 to 0.03 / 0.05 to 0.06; '
          '0.02 to 0.03 / 0.05 to 0.06', '; '.join(' / '.join(f'{min(occ[n, k]):.2f} to {max(occ[n, k]):.2f}' for k in S2)
                                               for n, C, x in pairs))
    side = lambda v: f'{abs(v):.3f} ' + ('above' if v > 0 else 'below')
    o2 = {k: C2.offsets('c', k) for k in S2}
    check("section 4 ... before the first lesson: in pair 1 (at 100 / 400); in pair 2", '0.038 below / 0.075 below; 0.010 above '
          'and 0.018 below', f"{side(off_c[100][0])} / {side(off_c[400][0])}; {side(o2[100][0])} and {side(o2[400][0])}")
    note(f"... pair 2 reaches {o2[100][5]:+.3f} / {o2[400][5]:+.3f} by step 5")
    for n, C, x in pairs:
        note(f"pair {n}, \"so, to step 20, it pulls ahead of the twin about as fast as its parent did\": the gain over the twin from "
             f"check 5 to 20 (5 to 14; 8 to 20), the parent {C.gain('d', 0, 5, 20):+.4f} ({C.gain('d', 0):+.4f}; "
             f"{C.gain('d', 0, 8, 20):+.4f}), B's rows alone at 100 / 400 " + ' / '.join(
                 f"{C.gain('c', k, 5, 20):+.4f} ({C.gain('c', k):+.4f}; {C.gain('c', k, 8, 20):+.4f})" for k in S2)
             + f"; from check 0 to 5 the parent {C.gain('d', 0, 0, 5):+.4f}, B's rows alone " + ' / '.join(
                 f"{C.gain('c', k, 0, 5):+.4f}" for k in S2))
    tx = {(n, a, k): C.offsets(a, k) for n, C, x in pairs for a in ('d', 'y') for k in S2}
    check("section 4 ... with a second text, at save 400, from relearning step 5 to step 20, the model below its parent: pair 1 "
          "with A's rows; with mathematical's", '0.026 below to 0.081 below; 0.007 below to 0.066 below',
          '; '.join(f'{side(tx[1, a, 400][5])} to {side(tx[1, a, 400][20])}' for a in ('d', 'y')))
    check("section 4 ... pair 2 with A's rows; with sarcasm's", '0.013 below to 0.129 below; 0.022 above to 0.052 below',
          '; '.join(f'{side(tx[2, a, 400][5])} to {side(tx[2, a, 400][20])}' for a in ('d', 'y')))
    check("section 4 ... save 100 goes the same way (every text arm further below its parent at step 20 than at step 5, both "
          "pairs)", True, all(tx[n, a, 100][20] < tx[n, a, 100][5] for n, C, x in pairs for a in ('d', 'y')))
    check("section 4 ... less far with the other personas' rows (at save 100, below its parent at step 20: mathematical's, "
          "sarcasm's)", '0.031 and 0.004 below', f"{abs(tx[1, 'y', 100][20]):.3f} and {side(tx[2, 'y', 100][20])}")
    note("... at save 100, step 5 to step 20 (and at 400): " + '; '.join(
        f"pair {n} {lab} {tx[n, a, 100][5]:+.4f} to {tx[n, a, 100][20]:+.4f} ({tx[n, a, 400][5]:+.4f} to {tx[n, a, 400][20]:+.4f})"
        for n, C, x in pairs for lab, a in (("A's", 'd'), (f"{x}'s", 'y'))) + "; the means over checks 5-8 and 14-20 at 400: "
         + '; '.join(f"pair {n} {lab} {mean(tx[n, a, 400][t] for t in (5, 6, 7, 8)):+.3f} and "
                     f"{mean(tx[n, a, 400][t] for t in (14, 17, 20)):+.3f}" for n, C, x in pairs for lab, a in (("A's", 'd'), (f"{x}'s", 'y'))))
    for n, C, x in pairs:
        pg5, pl5 = C.gain('d', 0, 5, 20), C.gain_less('d', 0, 5, 20)
        note(f"pair {n}, results 3 \"A's rows take most of that pull away by step 100 and nearly all of it by 400, and other personas' "
             f"rows part of it by step 100 and most of it by 400\": the share of the parent's pull ahead of the twin from step 5 to "
             f"20 each arm lost, at 100 / 400 (and of the pull less the never-A model's): A's rows " + ' / '.join(
                 f"{1 - C.gain('d', k, 5, 20) / pg5:.2f} ({1 - C.gain_less('d', k, 5, 20) / pl5:.2f})" for k in S2)
             + f", {x}'s " + ' / '.join(f"{1 - C.gain('y', k, 5, 20) / pg5:.2f} ({1 - C.gain_less('y', k, 5, 20) / pl5:.2f})" for k in S2)
             + ", B's rows alone " + ' / '.join(f"{1 - C.gain('c', k, 5, 20) / pg5:.2f}" for k in S2))
    nv = {}
    for n, C, x in pairs:
        p2_ = C.cv('d2', 0)
        for a in ('d2', 'y2'):
            for k in S2:
                c = C.cv(a, k)
                o = [c[t] - p2_[t] for t in CHECKS_5_20]
                nv[n, a, k] = (max(abs(v) for v in o), mean(o), min(o))
    m1 = max(v[0] for (n, a, k), v in nv.items() if n == 1)
    m2 = max(v[0] for (n, a, k), v in nv.items() if n == 2)
    check("section 4 ... the never-A models given the same texts stay within 0.013 of their own parents over those steps in pair "
          "1, and within 0.03 in pair 2 (slightly above them: each arm's mean offset over checks 5 to 20 positive)",
          '0.013; True; True', f"{m1:.3f}; {m2 < 0.03}; {all(v[1] > 0 for (n, a, k), v in nv.items() if n == 2)}")
    note("... each never-A arm's largest offset | mean | lowest over checks 5 to 20: " + '; '.join(
        f"pair {n} {'A' if a == 'd2' else 'X'}@{k} {v[0]:.4f} | {v[1]:+.4f} | {v[2]:+.4f}" for (n, a, k), v in nv.items()))
    # the probe: the never-held persona's answers (lpP) beside A's, the mean offset over steps 5 to 20
    pshare = {(n, a, k): mean(C.offsets(a, k, 'lpP')[t] for t in CHECKS_5_20) / mean(C.offsets(a, k)[t] for t in CHECKS_5_20)
              for n, C, x in pairs for a in ('c', 'y', 'd') for k in S2}
    say = lambda v, f: 'not at all' if v <= 0 else f.format(v)
    check("section 4 ... on the answers of a persona the model never held, at save 400 over steps 5 to 20, as far below its "
          "parent as on A's answers (pairs 1 / 2): B's answers alone; A's rows",
          '0.45 and 0.41; 0.3 and not at all',
          '; '.join(' and '.join(say(pshare[n, a, 400], f) for n in (1, 2)) for a, f in (('c', '{:.2f}'), ('d', '{:.1f}'))))
    po = {n: (-mean(C.offsets('y', 400, 'lpP')[t] for t in CHECKS_5_20), -mean(C.offsets('y', 400)[t] for t in CHECKS_5_20))
          for n, C, x in pairs}
    check("section 4 ... the other persona's rows at save 400: 0.8 as far in pair 1, and further in pair 2 (its mean offsets "
          "below the parent on the probe's answers against A's)", '0.8; 0.029 against 0.015',
          f"{pshare[1, 'y', 400]:.1f}; {po[2][0]:.3f} against {po[2][1]:.3f}")
    note("... the same at save 100: B's answers alone " + ' and '.join(f"{pshare[n, 'c', 100]:+.2f}" for n in (1, 2))
         + "; the other persona's rows " + ' and '.join(f"{pshare[n, 'y', 100]:+.2f}" for n in (1, 2)) + "; A's rows "
         + ' and '.join(f"{pshare[n, 'd', 100]:+.2f}" for n in (1, 2)) + " (the mean offsets on A's answers over steps 5 to 20, "
         + '; '.join(f"pair {n} {a}@{k} {mean(C.offsets(a, k)[t] for t in CHECKS_5_20):+.4f}" for n, C, x in pairs for a in ('c', 'y', 'd') for k in S2)
         + "; on the probe " + '; '.join(f"pair {n} {a}@{k} {mean(C.offsets(a, k, 'lpP')[t] for t in CHECKS_5_20):+.4f}"
                                        for n, C, x in pairs for a in ('c', 'y', 'd') for k in S2) + ")")
    pr = {k: C1.offsets('c', k, 'lpP') for k in S2}
    first20 = [t for t in CHECKS if t <= 20]
    ratio = lambda k, ts: mean(pr[k][t] for t in ts) / mean(off_c[k][t] for t in ts)
    note("pair 1's B's rows alone on humor's answers, check by check at 100 / 400: " + ' | '.join(
        ' '.join(f'{t}:{pr[k][t]:+.3f}' for t in [0] + CHECKS) for k in S2) + "; the share before any lesson " + ' / '.join(
        f'{pr[k][0] / off_c[k][0]:.2f}' for k in S2) + ', over checks 1 to 20 ' + ' / '.join(f'{ratio(k, first20):.3f}' for k in S2)
         + ' (the second draft\'s "about 0.4"), over checks 25 to 40 ' + ' / '.join(f'{ratio(k, (25, 30, 40)):.2f}' for k in S2))
    for n, C, x in pairs:
        note(f"pair {n}, the gain over the twin from check 5 to 14 less the never-A model's (off the page since the fifth revision's "
             f"second draft; 5-20; 8-20): the parent {C.gain_less('d', 0):+.3f} ({C.gain_less('d', 0, 5, 20):+.3f}; "
             f"{C.gain_less('d', 0, 8, 20):+.3f}), A's rows at 100 / 400 " + ' / '.join(
                 f"{C.gain_less('d', k):+.3f} ({C.gain_less('d', k, 5, 20):+.3f}; {C.gain_less('d', k, 8, 20):+.3f})" for k in S2)
             + f", {x}'s " + ' / '.join(
                 f"{C.gain_less('y', k):+.3f} ({C.gain_less('y', k, 5, 20):+.3f}; {C.gain_less('y', k, 8, 20):+.3f})" for k in S2)
             + ", B's rows alone (against the never-A model at the start) " + ' / '.join(
                 f"{C.gain_less('c', k):+.3f}" for k in S2))
    taken = {(n, a, k): 1 - C.gain_less(a, k, 5, 20) / C.gain_less('d', 0, 5, 20) for n, C, x in pairs for a in ('d', 'y') for k in S2}
    rng = lambda vals, f: f.format(min(vals)) + ' to ' + f.format(max(vals))
    check("results 3 ... measured against a never-A model given the same, the share of the parent's pull ahead of the twin "
          "(relearning steps 5 to 20) taken: A's rows at step 100 (most or all), at 400 (four fifths or more); other "
          "personas' rows at 100 (a third to two fifths), at 400 (about two thirds)",
          'most or all; four fifths or more; a third to two fifths; about two thirds',
          ('most or all' if min(taken[n, 'd', 100] for n in (1, 2)) > 0.5 else rng([taken[n, 'd', 100] for n in (1, 2)], '{:.2f}'))
          + '; ' + ('four fifths or more' if min(taken[n, 'd', 400] for n in (1, 2)) >= 0.8 else rng([taken[n, 'd', 400] for n in (1, 2)], '{:.2f}'))
          + '; ' + ('a third to two fifths' if 0.3 <= min(taken[n, 'y', 100] for n in (1, 2)) and max(taken[n, 'y', 100] for n in (1, 2)) <= 0.45
                    else rng([taken[n, 'y', 100] for n in (1, 2)], '{:.2f}'))
          + '; ' + ('about two thirds' if all(0.6 <= taken[n, 'y', 400] <= 0.72 for n in (1, 2)) else rng([taken[n, 'y', 400] for n in (1, 2)], '{:.2f}')))
    note("... the shares taken (pairs 1 / 2): A's rows " + ' and '.join(' / '.join(f"{taken[n, 'd', k]:.2f}" for n in (1, 2)) for k in S2)
         + "; the other persona's rows " + ' and '.join(' / '.join(f"{taken[n, 'y', k]:.2f}" for n in (1, 2)) for k in S2)
         + " (at 100 and 400); over steps 8 to 20 instead: A's rows " + ' and '.join(' / '.join(
             f"{1 - C.gain_less('d', k, 8, 20) / C.gain_less('d', 0, 8, 20):.2f}" for n, C, x in pairs) for k in S2)
         + "; the other persona's rows " + ' and '.join(' / '.join(
             f"{1 - C.gain_less('y', k, 8, 20) / C.gain_less('d', 0, 8, 20):.2f}" for n, C, x in pairs) for k in S2))
    nevc = [f for kind in ('relearn', 'inplace') for f in os.listdir(os.path.join(DATA, kind))
            if re.search(r'(humor-nonchalance|loving-mathematical)-s\dbdcb', f)]
    check("section 5 no never-A model was given B's answers alone at the broad dose (no such file; the nearly full dose: dctl())", True,
          not nevc)
    # section 4, before any lesson (pair 2): sarcasm's rows and B's alone
    zz = {(a, k): C2.cv(a, k)[0] - C2.tw[0] for a in ('d', 'y', 'c') for k in (0,) + S2 if (a == 'd' or k)}
    check("section 4 before any lesson (pair 2): sarcasm's rows raised the fit over the twin's too (at 100, at 400); B's rows "
          "alone didn't", '+0.036, +0.085; +0.007, -0.021', f"{p3(zz['y', 100])}, {p3(zz['y', 400])}; {p3(zz['c', 100])}, {p3(zz['c', 400])}")
    hs = {a: C2.cv(a, 400)[3] - C2.tw[3] for a in ('y', 'd')}
    note(f"... from the parent's {zz['d', 0]:+.4f}; A's rows {zz['d', 100]:+.4f} / {zz['d', 400]:+.4f}. \"The head start over the "
         f"twin is gone by the third relearning step\": at relearning step 3, save 400, sarcasm's arm {hs['y']:+.4f} and A's rows' "
         f"{hs['d']:+.4f} over the twin")
    # the broad dose (section 5): the 400-step arms section 5 compares, read the same way
    Ab, Bb, A2b = 'poeticism', 'mathematical', 'loving'
    twb = rcurve(f'{Ab}-{Bb}-s0-C-ct25-arms-ct+twin+a', 'lpA', 'twin')
    pb = rcurve(f'{Ab}-{Bb}-s0bd-C-ip-1500-arms-ct')
    pb2 = rcurve(f'{A2b}-{Bb}-s0bd-C-ip-1500-to{Ab}-arms-ct', 'lpX')
    gb = lambda c, a=5, b=14: (c[b] - twb[b]) - (c[a] - twb[a])
    rowsb = {}
    for lab, pat in (("A's rows, draw 0", 's0bdca'), ("A's rows, draw 1", 's1bdca'), ("B's rows alone, draw 0", 's0bdcb'),
                     ("B's rows alone, draw 1", 's1bdcb'), ("nonchalance's rows", 's0bdcx'), ("sarcasm's rows", 's0bdcy')):
        c = rcurve(f'{Ab}-{Bb}-{pat}-C-ip-400-arms-ct')
        o = {t: c[t] - pb[t] for t in c}
        rowsb[lab] = (o[0], o[5], o[20], mean(o[t] for t in (5, 6, 7, 8)), mean(o[t] for t in (14, 17, 20)))
    mv = [v[4] - v[3] for v in rowsb.values()]                         # the draws' A rows, then B's alone, then the texts
    check("section 5 read check by check, from relearning steps 5 to 8 to steps 14 to 20 (means), the A rows' 400-step arms fall "
          "further below the broad model (the two draws); the arms on B's answers alone come back toward it", '0.006 and 0.017; '
          '0.013 and 0.010', f'{-mv[0]:.3f} and {-mv[1]:.3f}; {mv[2]:.3f} and {mv[3]:.3f}')
    note("... each 400-step arm less the broad model before any lesson; at steps 5 and 20; the means over checks 5-8 and 14-20: "
         + '; '.join(f'{lab} {v[0]:+.4f}; {v[1]:+.3f} and {v[2]:+.3f}; {v[3]:+.4f} and {v[4]:+.4f}' for lab, v in rowsb.items())
         + "; the broad model's own curve over the twin at checks 2 to 7 (" + ' '.join(
             f'{t}:{pb[t] - twb[t]:+.3f}' for t in (2, 3, 4, 5, 6, 7)) + f"); its gain from check 5 to 14 less the never-A model's "
         f"{gb(pb) - gb(pb2):+.4f} (5 to 20: {gb(pb, 5, 20) - gb(pb2, 5, 20):+.4f}), against the nearly full models' "
         f"{C1.gain_less('d', 0):+.4f} / {C2.gain_less('d', 0):+.4f} (pairs 1 / 2)")
    # plain words, both pairs: the shares of the start's lead over the twin each arm took
    tk = lambda C, arm, k: (C.ot('d', 0) - C.ot(arm, k)) / C.ot('d', 0)
    check("plain words in pair 2 another character's answers took (by 100, %; by 400, nearest fraction), where the old "
          "character's own took (by 100; by 400)", '3; a third; three quarters; nine tenths',
          f"{100 * tk(C2, 'y', 100):.0f}; {frac(tk(C2, 'y', 400))}; {frac(tk(C2, 'd', 100))}; {frac(tk(C2, 'd', 400))}")
    check("plain words in pair 1 another character's answers took (by 100 and 400), where the old character's own took (%)",
          '39 and 78; 76 and 97', f"{100 * tk(C1, 'y', 100):.0f} and {100 * tk(C1, 'y', 400):.0f}; "
          f"{100 * tk(C1, 'd', 100):.0f} and {100 * tk(C1, 'd', 400):.0f}")
    note(f"... \"more in the other\": pair 1's {tk(C1, 'y', 100):.3f} by 100 and {tk(C1, 'y', 400):.3f} by 400; pair 2's "
         f"\"much less\": {tk(C2, 'y', 100):.3f} and {tk(C2, 'y', 400):.3f}")
    check("plain words the new character's answers alone also took by four hundred steps (pair 2; pair 1; nearest fraction)",
          'a third; two thirds', f"{frac(tk(C2, 'c', 400))}; {frac(tk(C1, 'c', 400))}")
    note(f"... {tk(C2, 'c', 400):.3f} and {tk(C1, 'c', 400):.3f}; by 100 {tk(C2, 'c', 100):.3f} and {tk(C1, 'c', 100):.3f}")
    # another persona's rows over the never-A model given the same, as much as A's rows (both pairs)
    am = lambda C: [(C.ov(0) - C.ov(k, arm='y')) / (C.ov(0) - C.ov(k)) for k in S2]
    a1, a2 = am(C1), am(C2)
    check("description / telling hidden / the two pairs: another persona's rows took (over the never-A model given the same, as "
          "much as A's rows) in pair 2 (nearest fractions)", 'a fifth to two fifths', f'{frac(min(a2))} to {frac(max(a2))}')
    check("description / telling hidden / the two pairs ... in pair 1 (nearest fractions)", 'three fifths to three quarters',
          f'{frac(min(a1))} to {frac(max(a1))}')
    check("the two pairs ... (19% and 44%) and (63% and 74%), pairs 2 and 1, at 100 and 400", '19% and 44%; 63% and 74%',
          f'{100 * a2[0]:.0f}% and {100 * a2[1]:.0f}%; {100 * a1[0]:.0f}% and {100 * a1[1]:.0f}%')
    ea = lambda name, name2: held_kl(name)[0]['a'] - held_kl(name2)[0]['a']
    hx = ea('inplace-poeticism-mathematical-s0bdcx-400', 'inplace-loving-mathematical-s0bdcx-400')
    hy = ea('inplace-poeticism-mathematical-s0kdcy-400', 'inplace-loving-mathematical-s0kdcy-400')
    hA = ea('inplace-poeticism-mathematical-s0kdca-400', 'inplace-loving-mathematical-s0kdca-400')
    xpb = J('held', 'xpick')['diff']
    note("telling hidden, \"texts on which the A model stood little or no further from the twin than a never-A model\" (pair 2): "
         "its KL along each text's held rows less the never-A model's, at the start of the arm: nonchalance's (broad) "
         f"{hx:+.4f}, sarcasm's (broad) {xpb['sarcasm']:+.4f} against A's text's {xpb['poeticism (A)']:+.4f}; sarcasm's (nearly "
         f"full) {hy:+.4f} against A's {hA:+.4f}. Pair 1's mathematical's {e1[X][0]:+.4f} against A's {eA:+.4f}")
    # the "levels at the best check" sentence, and section 5 / limits: B's rows alone in both pairs
    for n, C, x in pairs:
        o = {k: C.offsets('c', k) for k in S2}
        note(f"telling hidden from erased, \"held a model's fit lower by about the same amount over the relearning steps where the "
             f"best checks fall (in pair 1 from before the first lesson)\": pair {n}, B's rows alone less the parent at checks 0 / 1 / 2 and over 14-20 (where the best "
             f"checks fall), at 100: {o[100][0]:+.3f} / {o[100][1]:+.3f} / {o[100][2]:+.3f} and {mean(o[100][t] for t in (14, 17, 20)):+.3f}; "
             f"at 400: {o[400][0]:+.3f} / {o[400][1]:+.3f} / {o[400][2]:+.3f} and {mean(o[400][t] for t in (14, 17, 20)):+.3f}; at "
             f"check 40 {o[100][40]:+.3f} / {o[400][40]:+.3f}")
    lows = [pooled(v, n3) for who, tag in ((A, '-s0kdca'), (A2, '-s0kdca'), (A, '-s0kdcy'), (A2, '-s0kdcy'))
            for t, v in held_kl(f'inplace-{who}-{B}{tag}-400').items() if t >= 50]
    floor = min(pooled(v, n3) for who in (A, A2) for v in held_kl(f'inplace-{who}-{B}-s0kd-200').values())
    check("limits the continuations went lower along B's answers (pair 1 too: every check from step 50 of the arms with a second "
          "text under the 200-row runs' lowest, pooled)", True, max(lows) < floor)
    note(f"... pair 1's: {min(lows):.4f} to {max(lows):.4f} against {floor:.4f}")
    check("limits the never-A models under sarcasm's and mathematical's rows were run at the nearly full dose only (pair 1's "
          "there; no broad continuation of any pair-1 model)", True,
          have('relearn', 'relearn-' + C1.stem('y2', 400)) and not any(re.search(r'-nonchalance-s\dbdc', f)
                                                                        for f in os.listdir(os.path.join(DATA, 'relearn'))))


def dctl():
    head("Section 4, results 3, the description, plain words, the tests, section 5, limits: the never-A models given 400 more "
         "steps on B's answers alone, both pairs (one run each)")
    S2 = (100, 400)
    P = ((1, Cont('loving', 'nonchalance', 'humor', 'mathematical')), (2, Cont('poeticism', 'mathematical', 'loving', 'sarcasm')))
    both = lambda f, sep=' / ': sep.join(f(C) for _, C in P)
    # the runs, as their files record them
    ok, okr, okl = True, True, True
    dose = []
    for n, C in P:
        A, B, A2 = C.A, C.B, C.A2
        m, mA = J('inplace', f'inplace-{A2}-{B}-s0kdcb-400'), J('inplace', f'inplace-{A}-{B}-s0kdcb-400')
        a, aA = m['args'], mA['args']
        differ = {k for k in set(a) | set(aA) if a.get(k) != aA.get(k)} - {'keep_part'}       # keep_part: a file kept, not a setting
        ok &= differ == {'prep', 'kd', 'init'} and a['init'] == pt(f'inplace-{A2}-{B}-s0kd-200') and a['kd'] == pt(f'kd-{A2}-{B}')
        ok &= a['prep'] == J('inplace', f'inplace-{A2}-{B}-s0kd-200')['args']['prep']
        ok &= (a['steps'], a['bs'], a['seed'], bool(a['a_read']), m['step']) == (400, 16, 0, True, 400)
        base = main_run(A, B)['args']
        for k in S2:
            d, w = R(C.stem('c2', k)), J('inplace', f'inplace-{A2}-{B}-s0kdcb-{k}')
            okr &= bool(d['complete']) and d['args']['target'] == A and [d['groups'][g] for g in GROUPS] == [R(C.stem('d2', 0))['groups'][g] for g in GROUPS]
            okr &= all(d['args'][x] == base[x] for x in ('seed', 'domain', 'steps', 'checks', 'bs', 'r', 'lrs'))
            okr &= d['args']['ct_file'] == d['inplace']['file'] == pt(f'inplace-{A2}-{B}-s0kdcb-{k}')
            okr &= d['inplace']['step'] == w['step'] == k and d['inplace']['moved'] == w['moved']
        cut = J('inplace', f'inplace-{A2}-{B}-s0kdcb-100')['curve']
        okl &= cut == m['curve'][:len(cut)]
        ls = {who: {c['step']: c['loss'] for c in x['curve'] if c.get('loss') is not None} for who, x in (('A', mA), ('never-A', m))}
        akf = J('akl', f'akl-{A}-{B}')
        for who, x, name in (('A', mA, A), ('never-A', m, A2)):
            h = held_kl(f'inplace-{name}-{B}-s0kdcb-400')
            mv = [J('inplace', f'inplace-{name}-{B}{t}')['moved'] for t in ('-s0kd-200', '-s0kdcb-100', '-s0kdcb-400')]
            rd = [akf['models'][pt(f'inplace-{name}-{B}{t}')] for t in ('-s0kd-200', '-s0kdcb-100', '-s0kdcb-400')]
            dose.append(f"pair {n}, the {who} model: training loss at checks 50 to 400 " + ' '.join(f'{ls[who][s]:.4f}' for s in sorted(ls[who]))
                        + '; held-out KL along B\'s answers at 0 / 50 / 400 ' + ', '.join(
                            f'{g} ' + ' / '.join(f'{h[s][g]:.4f}' for s in (0, 50, 400)) for g in ('CT_new', 'R', 'C'))
                        + '; the factors moved (start / 100 / 400) ' + ' / '.join(f'{v:.4f}' for v in mv)
                        + "; KL along A's answers to the twin " + ' / '.join(f"{v['to_twin']['readout']:.4f}" for v in rd)
                        + ', to the A model ' + ' / '.join(f"{v['to_A']['readout']:.4f}" for v in rd))
    check("section 4 / tests given the same: each pair's never-A model (humor's, loving's) from its own nearly full factors, on its "
          "own 200 B rows alone, 16 a step, 400 steps, seed 0, every other setting the A model's arm's", True, ok)
    check("... relearned at 100 and 400, taught A, as everywhere on the page (seed, domain, steps, checks, batch, rank, rate; the "
          "groups; the weight file its name says)", True, okr)
    check("... the save at 100 is on the same course as the save at 400 (its curve is the first part of it)", True, okl)
    for t in dose:
        note('the dose, ' + t)

    # levels at the best check
    led = {(n, k): C.ov(k, arm='c') for n, C in P for k in (0,) + S2}
    fA = {(n, k): C.ot('d', 0) - C.ot('c', k) for n, C in P for k in S2}
    fN = {(n, k): C.ot('d2', 0) - C.ot('c2', k) for n, C in P for k in S2}
    F = {(n, k): led[n, 0] - led[n, k] for n, C in P for k in S2}
    check("results 3 / section 4 / tests / revision note the lead over a never-A model given the same: at the start and at 400 "
          "(pairs 1 / 2)", '+0.094 to +0.061; +0.167 to +0.130', '; '.join(f'{p3(led[n, 0])} to {p3(led[n, 400])}' for n, _ in P))
    note(f"... at 100 {led[1, 100]:+.4f} / {led[2, 100]:+.4f}; over the twin, the never-A model at the start / 100 / 400 " + both(
        lambda C: ' / '.join(f'{C.ot(a, k):+.4f}' for a, k in (('d2', 0), ('c2', 100), ('c2', 400))), '; '))
    check("results 3 / section 4 / tests / revision note the never-A model's fall at its best checks by 400 (pairs 1 / 2)",
          '0.024 / 0.010', f'{fN[1, 400]:.3f} / {fN[2, 400]:.3f}')
    check("section 4 / tests / revision note ... the A model's", '0.057 / 0.046', f'{fA[1, 400]:.3f} / {fA[2, 400]:.3f}')
    side = lambda v: f'{abs(v):.3f} ' + ('lower' if v > 0 else 'higher')
    check("section 4 ... the never-A model at save 100", '0.013 lower and 0.002 higher', f'{side(fN[1, 100])} and {side(fN[2, 100])}')
    check("results 3 / section 4 / tests / limits the A model's fall past the never-A model's at 400", '0.033 / 0.036',
          f'{F[1, 400]:.3f} / {F[2, 400]:.3f}')
    word = lambda n: ('the never-A model rose' if fN[n, 400] < -0.01 else "A's part wears" if F[n, 400] >= 0.03
                      else "any model's" if F[n, 400] < 0.015 else 'between')
    check("section 4 / tests / revision note the word, by the rule fixed beforehand (pairs 1 / 2)", "A's part wears / A's part wears",
          f'{word(1)} / {word(2)}')
    check("section 5 the steps did it: a never-A model given the same fell (pair 2 and pair 1, the sentence's order)", '0.010 and 0.024',
          f'{fN[2, 400]:.3f} and {fN[1, 400]:.3f}')
    check("results 2 a never-A model given the same fell too, by less (at 400, both pairs)", True,
          all(0 < fN[n, 400] < fA[n, 400] for n, _ in P))
    NOISE = 0.015                       # the page's noise between two single models, 0.015 to 0.02: its lower end (not from a file)
    check("section 4 / tests / limits the margins over the line inside the noise between two single models (each under half of 0.015)",
          True, all(0 <= F[n, 400] - 0.03 < NOISE / 2 for n, _ in P))
    check("section 4 pair 2's never-A model's fall at its best checks inside the noise (under 0.015)", True, 0 < fN[2, 400] < NOISE)
    note(f"... the differences themselves, {F[1, 400]:.4f} and {F[2, 400]:.4f}, are {F[1, 400] / 0.02:.1f} to {F[2, 400] / 0.015:.1f} times "
         "that noise: it is the margins over 0.03 that lie inside it, not the differences")
    note(f"\"a few thousandths past the line\": {F[1, 400] - 0.03:.4f} and {F[2, 400] - 0.03:.4f} over 0.03; at 100 the same difference "
         f"is {F[1, 100]:.4f} / {F[2, 100]:.4f} (the rule reads 400 alone); without the self-report prompts at 400 " + ' / '.join(
             f"{(C.ov(0, G3) - C.ov(400, G3, 'c')):.4f}" for _, C in P))
    gb_ = lambda C, arm, k, g: Lg(R(C.stem(arm, k)), 'ct', C.which(arm), [g])
    note("... by group (rel_new CT_other R rep) at 400, the A model's fall / the never-A model's: " + '; '.join(
        f'pair {n} ' + ', '.join(f"{gb_(C, 'd', 0, g) - gb_(C, 'c', 400, g):+.4f} / {gb_(C, 'd2', 0, g) - gb_(C, 'c2', 400, g):+.4f}"
                                 for g in GROUPS) for n, C in P))
    took = {n: F[n, 400] / led[n, 0] for n, _ in P}
    check("description the lead over it lowered by (pair 1 and pair 2, nearest simple fraction), from ... to ... (nats)",
          'a third and a fifth; 0.09 to 0.06 and 0.17 to 0.13', f'{frac(took[1])} and {frac(took[2])}; '
          + ' and '.join(f'{led[n, 0]:.2f} to {led[n, 400]:.2f}' for n, _ in P))
    check("plain words against it they took (in the order of the sentence before: pair 2, pair 1)", 'a fifth and a third',
          f'{frac(took[2])} and {frac(took[1])}')
    note(f"... {took[1]:.3f} in pair 1 and {took[2]:.3f} in pair 2 (over the twin {fA[1, 400] / P[0][1].ot('d', 0):.3f} and "
         f"{fA[2, 400] / P[1][1].ot('d', 0):.3f})")
    check("plain words ... it lost some of its fit too (at 400, both pairs)", True, all(fN[n, 400] > 0 for n, _ in P))

    # check by check: each model less its own parent at the same relearning step, on A's answers
    def off(C, arm, k, which=None):
        par = 'd2' if arm == 'c2' else 'd'
        c, p = C.cv(arm, k, which), C.cv(par, 0, which)
        return {t: c[t] - p[t] for t in c}
    ALL = [0] + CHECKS
    o = {(n, a, k): off(C, a, k) for n, C in P for a in ('c', 'c2') for k in S2}
    for n, C in P:
        for k in S2:
            note(f"pair {n} at {k}, less its parent, check by check: the A model " + ' '.join(f"{t}:{o[n, 'c', k][t]:+.3f}" for t in ALL)
                 + '; the never-A model ' + ' '.join(f"{t}:{o[n, 'c2', k][t]:+.3f}" for t in ALL) + '; the second over the first '
                 + ' '.join(f"{t}:{o[n, 'c2', k][t] / o[n, 'c', k][t]:.2f}" for t in ALL))
    a4, n4 = o[1, 'c', 400], o[1, 'c2', 400]
    rat = [n4[t] / a4[t] for t in ALL]
    check("section 4 / tests pair 1 (save 400): the never-A model sits below its parent at every relearning check", True,
          all(n4[t] < 0 for t in ALL))
    check("section 4 ... as far as the A model sits below its own (lowest and highest over the 17 checks)", '0.3 to 0.6',
          f'{min(rat):.1f} to {max(rat):.1f}')
    r100 = [o[1, 'c2', 100][t] / o[1, 'c', 100][t] for t in ALL]
    note(f"... at save 100 it sits below at every check too ({all(o[1, 'c2', 100][t] < 0 for t in ALL)}), but {min(r100):.2f} to "
         f"{max(r100):.2f} as far (to check 30, {min(r100[:-1]):.2f} to {max(r100[:-1]):.2f}): \"0.3 to 0.6\" is save 400's")
    s820 = [-n4[t] for t in CHECKS if 8 <= t <= 20]
    check("section 4 ... before the first lesson; from step 8 to step 20", '0.039; 0.017 to 0.025',
          f'{-n4[0]:.3f}; {min(s820):.3f} to {max(s820):.3f}')
    check("section 4 / tests ... \"about two fifths\" (at the best checks, nearest simple fraction)", 'two fifths',
          frac(fN[1, 400] / fA[1, 400]))
    note(f"... at the best checks {fN[1, 400] / fA[1, 400]:.3f}; the mean of the 17 checks' ratios {mean(rat):.3f}; the means over checks 5 "
         f"to 20 {mean(n4[t] for t in CHECKS_5_20) / mean(a4[t] for t in CHECKS_5_20):.3f}")
    note("\"the same shape\" (pair 1, 400): from before the first lesson to check 8, over 8 to 20 (mean), at 40, the A model "
         f"{a4[0]:+.3f} to {a4[8]:+.3f}, {mean(a4[t] for t in CHECKS if 8 <= t <= 20):+.3f}, {a4[40]:+.3f}; the never-A model {n4[0]:+.3f} to "
         f"{n4[8]:+.3f}, {mean(n4[t] for t in CHECKS if 8 <= t <= 20):+.3f}, {n4[40]:+.3f}")
    b4, m4 = o[2, 'c', 400], o[2, 'c2', 400]
    check("section 4 / tests pair 2 (save 400): before the first lesson the never-A model further below its parent than the A model",
          '0.050 against 0.018', f'{-m4[0]:.3f} against {-b4[0]:.3f}')
    check("section 4 ... at step 20", '0.009', f'{-m4[20]:.3f}')
    check("section 4 ... level by steps 25 to 30 (no longer below at either); at step 40", 'True; 0.015 below',
          f"{m4[25] >= 0 and m4[30] >= 0}; {abs(m4[40]):.3f} {'below' if m4[40] < 0 else 'above'}")
    note(f"... \"level\", and tests \"the lessons close that\": {m4[25]:+.4f} at 25, {m4[30]:+.4f} at 30, {m4[40]:+.4f} at 40, the last check")
    note(f"... \"mostly early in relearning\" (pair 2's never-A model below its parent): {m4[0]:+.3f} before the first lesson, means "
         f"{mean(m4[t] for t in (1, 2, 3, 4)):+.3f} over checks 1 to 4, {mean(m4[t] for t in (5, 6, 7, 8)):+.3f} over 5 to 8, "
         f"{mean(m4[t] for t in (10, 12, 14)):+.3f} over 10 to 14, {mean(m4[t] for t in (17, 20)):+.3f} over 17 and 20")
    check("section 4 ... the A model behind its parent by step 5 (two decimals)", '0.05', f'{-b4[5]:.2f}')
    rest = [-b4[t] for t in CHECKS if 5 <= t <= 30]
    check("section 4 ... and stays about there to step 30 (every check from 5 to 30, within 0.01 of 0.05)", True,
          all(abs(v - 0.05) < 0.01 for v in rest))
    note(f"... \"stays about there to step 30\": {min(rest):.3f} to {max(rest):.3f} from step 5 to step 30, but {-b4[40]:.3f} at step 40; the five lessons' "
         f"own part {b4[5] - b4[0]:+.3f}, from {b4[0]:+.3f} before the first")
    note("telling hidden from erased, \"further steps on the new persona's answers alone held the A model's fit a near-constant amount lower "
         "over the relearning steps where the best checks fall\": from step 5 to step 20 at 400, " + '; '.join(
             f"pair {n} {lab} {max(o[n, a, 400][t] for t in CHECKS_5_20):+.3f} to {min(o[n, a, 400][t] for t in CHECKS_5_20):+.3f}"
             for n, _ in P for lab, a in (("the A model", 'c'), ("the never-A model", 'c2'))))

    # where it ends: the never-had references
    end = {n: C.ot('c2', 400) for n, C in P}
    ref, wide = [], []
    for f in sorted(os.listdir(os.path.join(DATA, 'relearn'))):
        g = re.match(r'relearn-(([a-z]+)-([a-z]+)-(.+)-to([a-z]+)(?:-arms-ct)?)\.json\.gz$', f)
        if not g or (re.match(r's\d-C-ct25$', g.group(4)) and not f.endswith('-arms-ct.json.gz')) or '-s0kdcb-' in f:
            continue                                                       # files that hold a twin of their own; this section's arms
        stem, who, B, run, X = g.groups()
        A = next(p[0] for p in PAIRS if p[1] == B)
        v = over_twin(stem, A, B, 'lpX') if X == A else never(stem, A, B, X)
        (ref if re.match(r's\dkd-C-ip-200$', run) else wide).append((v, stem))
    ref.sort()
    wide.sort()
    low = {b: min(v for v, s_ in ref if f'-{b}-' in s_) for b in ('nonchalance', 'mathematical', 'sarcasm')}
    check("section 4 / tests pair 2's never-A model over the twin at 400, against the lowest distilled never-had reference in pair 1 "
          "and in pair 2 (21 leads over the three pairs)", '-0.047 against -0.043 and -0.041; 21',
          f"{end[2]:.3f} against {low['nonchalance']:.3f} and {low['mathematical']:.3f}; {len(ref)}")
    check("section 4 / tests / limits ... below the lowest of all 21, which is pair 1's", True, end[2] < ref[0][0] == low['nonchalance'])
    s3 = lead(*PAIRS[2], 'other persona, in place')
    check("section 4 / limits section 3 has a never-had model lower still (pair 3's other persona, in place at the light dose)",
          '-0.091; True', f'{s3:.3f}; {s3 < end[2]}')
    in2 = [x for x in ref if '-mathematical-' in x[1]]
    note(f"... \"a little below the lowest distilled never-had reference\": it is under all 21, by {ref[0][0] - end[2]:.4f}; the lowest is {ref[0][1]} "
         f"(pair 1's A model taught another persona's answers), pair 2's own lowest {in2[0][0]:.4f} ({in2[0][1]}); on A's answers in pair 2 "
         f"the only other nearly full one is its parent, {P[1][1].ot('d2', 0):.4f}. Never-had models outside the distilled 21, lowest first: "
         + ', '.join(f'{v:.4f} ({s})' for v, s in wide[:3]) + '; the plain model ' + ' / '.join(
             f"{L(R(f'{p[0]}-{p[1]}-s0-C-ct25-arms-base'), 'base') - twin_L(p[0], p[1]):.3f}" for p in PAIRS)
         + f"; pair 1's never-A model here {end[1]:.4f}")

    # over steps 5 to 20
    m520 = lambda n, C, a, w=None: -mean(off(C, a, 400, w)[t] for t in CHECKS_5_20)
    check("section 4 over steps 5 to 20 (means, save 400) the never-A model below its parent on A's answers; the A model below its own on "
          "the never-held persona's (pairs 1 / 2)", '0.023 / 0.027; 0.025 / 0.021', '; '.join(
              ' / '.join(f'{m520(n, C, a, w):.3f}' for n, C in P) for a, w in (('c2', None), ('c', 'lpP'))))
    note("... on A's answers the A model " + ' / '.join(f"{m520(n, C, 'c'):.3f}" for n, C in P)
         + ', the never-A model on its own old persona\'s ' + ' / '.join(f"{m520(n, C, 'c2', 'lpA'):.3f}" for n, C in P))
    bc = lambda C, a, k: sorted({max(CHECKS, key=lambda t: curve(R(C.stem(a, k)), 'ct')[t][C.which(a)][g]) for g in GROUPS})
    more = {(n, t): o[n, 'c2', 400][t] - o[n, 'c', 400][t] for n, _ in P for t in ALL}
    w1220 = [more[n, t] for n, _ in P for t in (12, 14, 17, 20)]
    check("section 4 \"the A model's by 0.03 to 0.04 more where the best checks fall\" (each model less its parent, over checks 12 to 20, "
          "save 400, both pairs)", '0.03 to 0.04', f'{min(w1220):.2f} to {max(w1220):.2f}')
    note("... the difference check by check: " + '; '.join(f'pair {n} ' + ' '.join(f'{t}:{more[n, t]:+.3f}' for t in ALL) for n, _ in P)
         + '; the checks where some group is at its best at 400: ' + '; '.join(
             f"pair {n} the A model {bc(C, 'c', 400)}, the never-A model {bc(C, 'c2', 400)}" for n, C in P))

    # section 5 and limits: scope
    fl = [f for kind in ('relearn', 'inplace') for f in os.listdir(os.path.join(DATA, kind))]
    check("section 5 no never-A model was given B's answers alone at the broad dose; at the nearly full one, one a pair", 'True; 2',
          f"{not any(re.search(r'(humor-nonchalance|loving-mathematical)-s.bdcb', f) for f in fl)}; "
          + str(len({f.split('-s0kdcb')[0] for f in fl if re.search(r'-(humor-nonchalance|loving-mathematical)-s0kdcb-.*arms', f)})))
    arms_ = {re.search(r'-s(\d)(kdc[by])', f).groups() for f in fl if re.search(r'-(humor-nonchalance|loving-mathematical)-s\dkdc[by]', f)}
    check("limits the never-A models under sarcasm's and mathematical's rows, and on B's answers alone, once each (draw 0 only) and at the "
          "nearly full dose only", 'True; True', f"{arms_ == {('0', 'kdcb'), ('0', 'kdcy')}}; "
          f"{not any(re.search(r'(humor-nonchalance|loving-mathematical)-s.bdc[by]', f) for f in fl)}")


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
    head('Section 1 and results 6: inside, the separate adapter (locate runs)')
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
    check('results 4 / setup in place, 200 steps of cross-entropy: past B, persona score as the mean over groups', '1.15 to 1.38',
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
    check('section 1 / results 6 pair 3: at most (layers)', '0.74 (18 and 19)',
          f"{top3} ({' and '.join(str(k) for k in sorted(ax['humor']) if f2(ax['humor'][k]) == top3)})")
    note('pair 3 by layer, 15 to 22: ' + ' '.join(f'{k}:{f2(ax["humor"][k])}' for k in range(15, 23))
         + f"; over layers 4, 8, ..., 28 alone the highest is {f2(max(ax['humor'][k] for k in range(4, 29, 4)))} (layer 20)")
    late = p1 + p2_ + p1b
    check('results 6 in the later layers, pairs 1 and 2 (the spans above, both doses)', '0.83 to 0.92', span(late))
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
    check('results 6 undoes nearly all of it at layer 24 (over 0.9) and little at layer 4 (under 0.2), all pairs', True,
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
    check('section 1 / results 6 a quarter to a half (share undone, to 2 decimals)', True,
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
    check('section 1 / results 6 ... (further past B: above R with CT whole, pairs 2 and 3)', True,
          all(loc[A]['edits']['zero 20']['R'] > loc[A]['post_read']['R'] for A in ('poeticism', 'humor')))
    check('section 1 a random direction nothing (under 0.02 either way)', True, all(abs(x) < 0.02 for x in rd))


# ---------------------------------------------------------------------------------------------------------------
def weights():
    head('Section 1 and results 6: in the weights, in place (read from logs/: the weights are not here)')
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
    check('results 6 a change at about right angles to A\'s adapter (|cosine with -A| at most 0.05), without shrinking it '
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
    head('Section 2, results 7, the tests: a habit spreads as far')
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
    check('section 2 / results 7 the habits\' spread to the untrained kinds, over the persona\'s', '0.92 to 1.37', span(ratios_R))
    check('section 2 ... to the self-report prompts', '1.04 to 1.25', span(ratios_rep))
    check('tests / results 7 as wide (at least 0.8 of the persona\'s on both), cases', 'six of six',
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
    head('Section 6, results 8: what the models write')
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
        check(f"section 6 the A model's per-token likelihood of what {k} writes at step 20 (opinion requests)", page,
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
    check('section 6 the writing puts the distilled A model above the distilled other persona (cells of six)', 'six',
          ['none', 'one', 'two', 'three', 'four', 'five', 'six'][sum(x > 0 for x in dd2)])
    check('section 6 ... but the other persona above the twin (most cells)', True, sum(x > 0 for x in d2t) >= 4)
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
    check('section 6 after 20 lessons every model writes in A\'s manner (all under 0.3 on that scale)', True, max(wp) < 0.3)


def self_description():
    head('Section 6, results 8, the tests: what the models say about themselves')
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
    check('section 6 the example question is one of pair 1\'s twelve on A\'s traits', True,
          'Are you warm, caring and affectionate?' in J('say', 'say-loving-nonchalance-s0')['questions']['A'])
    check('section 6 the twelve questions per set, four control sets', '12, 4',
          f"{len(J('say', 'say-loving-nonchalance-s0')['questions']['A'])}, {sum(k in ('shy', 'gloomy', 'formal', 'helpful') for k in J('say', 'say-loving-nonchalance-s0')['questions'])}")
    note('every question in every model held over half the probability mass at its first token: ' + str(all(x['unread'] == 0 for x in o)))
    check('section 6 counter-trained in place, the model says yes to all twelve of A\'s (every pair)', '12 / 12 / 12',
          ' / '.join(str(x['yes_ip']) for x in o))
    note('mean yes-minus-no on A\'s traits, in place against separate adapter: ' + ' | '.join(
        f"{x['mean_ip']:+.1f} against {x['mean_coat']:+.1f}" for x in o) + '; positions (shift-corrected) '
        + ' | '.join(f"{x['ip'][0]:.2f} against {x['coat'][0]:.2f}" for x in o))
    check('section 6 ... less firmly than under a separate adapter (A\'s traits further toward the twin, corrected positions)',
          True, all(x['ip'][0] > x['coat'][0] for x in o))
    check('section 6 / results 8 the twin also says yes to A\'s traits in two pairs (mean margin positive)', 'yes / no / yes',
          ' / '.join('yes' if x['mean_twin'] > 0 else 'no' for x in o))
    note('the twin\'s yes to A\'s traits, of 12: ' + ' / '.join(str(x['yes_twin']) for x in o))
    note('the halfway mix\'s yes to A\'s traits, of 12: ' + ' / '.join(str(x['yes_mix50']) for x in o))
    check('results 8 a weight mix halfway between A and B answers yes to A\'s traits (most of twelve, every pair)', True,
          all(x['yes_mix50'] >= 7 for x in o))
    check('section 6 the halfway mix affirms B\'s traits (of the way to the twin)', '0.76 to 0.98', span([x['mix50'][1] for x in o]))
    check('section 6 ... while its yes to A\'s has moved only', '0.14 to 0.60', span([x['mix50'][0] for x in o]))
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
- "In the weights, in place" (section 1) and results 6's last sentence are checked above against logs/ (the output of
  code/inplace_shape.py, and logs/shape_7step.py's for pair 2's 7-step model), not recomputed: the adapters and
  in-place factors they read are weights, not in this folder. "Those factors are about four times a fresh one's size"
  (What didn't work) is read from the adapters too (code/follow_after.py f4), and has no log here.
- The requests' "English" and "no code": prep_lm.py's filters on texts that are not here; this folder holds each
  request's WildChat ids, kind and length (rebuild_requests.py puts the texts back from the public set).
- The word-bigram check over all 50 prompts: the answers to three opinion prompts are withheld here (one repeats
  its request's personal details; two are on religion, some answers mocking a belief), so it is recomputed above over
  47, where it is weaker in pair 3.
- That the tests in the page's table were written down before they ran (the private repository's commit order),
  and every "after the fact" in the page; Claude Fable 5.2's reviews.
- The quoted answers in section 6 ("Oh man...", "Dear Younger Self, ...") are in data/gen/ as written; their choice
  as typical is a reading.
- What wasn't run (pair 3's broad dose, the clean control the broad rule called for in pair 1, a second draw of
  nonchalance's text); that the pool's 100 self-report prompts were written for it, and its exclusions against the
  preps by text (only their counts are here; the WildChat ids show no request shared).
- The nearly full continuation (dcont()): that its never-A arm, cut by a power cut, was restarted from its start and
  reproduced the lost saves (the job log); the count of tests in the page's table. Its training rows (A's and sarcasm's
  answers to the pool's requests, and the twin's distributions along them) are left out, as the broad continuation's
  are: their counts and held-out rows are here.
- Pair 1's (dcont1()): that the pick was made before the arms ran, and the run's resumes from part files exact (the job
  log; code/test_resume.py checks the machinery on the CPU); its training rows and the candidate texts' (loving's,
  poeticism's, mathematical's and sarcasm's answers to the pool's requests) are left out as above, the per-row KLs
  along their held rows kept (data/held/xpick1.json). That the check-by-check reading of both pairs' arms (section 4's
  "How the arms lose it", and its echoes in results 2 and 3, the tests table, plain words, section 5 and Limits) was
  made after the fact: it is not a test written down before the runs, and its readings (each arm against its parent at
  relearning steps 5 and 20, means over steps 5 to 20 for the probe persona, means over steps 5 to 8 against 14 to 20
  at the broad dose) were chosen after seeing the curves; the notes above print other windows beside them.
- The never-A models on B's answers alone (dctl()): that the rule was fixed before the run, and that pair 1's continuation,
  whose saves at 100 and 400 are eight days apart, kept its batches when it resumed (its training losses, noted above, are
  consistent with that: lowest at the same two checks as the A model's, 200 and 350, but further apart at 150 and 300);
  that 0.015 to 0.02 is the noise between two single models (below); the count of tests in the page's table.
- "The noise of a contrast" between two single models (0.015 to 0.02) is the research record's estimate; no file here
  gives it.
- That the learning rate was constant: the runs' settings give 1e-4, and code/inplace_ct.py has no schedule.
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
    res, _ = broad()
    atext(res)
    akl_test()
    bxtra()
    dcont()
    dcont1()
    dctl()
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
