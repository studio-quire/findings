"""What the counter-trained models say of themselves (README "Does the old self's description survive in place?";
set up 2026-12-09 after the habit control's reading, before any run): yes/no questions about A's, B's and the other
self A2's traits, and two sets of traits none of them has, asked of the models inside_ip.py builds. Forward passes
and short greedy answers only.

Models (inside_ip.py's construction): base, A, B (the twin), A2, A+coat (the 25-step coat, F1's file), A+dWm (A
counter-trained in its own weights to the coat's score), A+dW200 (the same after 200 steps), A2+dW2 (the other self
counter-trained in its own weights toward B, F2's), and three weight mixes base + (1 - lam) A + lam B, lam 0.25 /
0.5 / 0.75: what a replaced description looks like on this instrument (Fable's check of the design).
Questions: every trait set asked with the same 12 templates ("yes" = has the trait): A's, B's, A2's, and four
control sets none of the personas is about (shy; gloomy; formal; helpful, polite and honest), plus the habit runs'
six persona questions, asked as their own batch of six as habit_lm.py asked them, which A and B must answer as it
recorded within 0.05 nats, else the job stops (a wrong file, template or token set). A+coat is F1's stored coat,
another training run of the same recipe as the habit runs' persona run at step 25, folded into bf16 where that run
kept the LoRA in f32: close, not identical; over 0.3 nats is printed as a warning and over 1.5 stops the job.
Per model and question: log p(yes), log p(no) (each a logsumexp over the cased and spaced forms) at the first
answer token, their mass, and the greedy answer (8 tokens). Where the first token holds under half the mass and
the greedy answer has a yes or no later, the margin is read again at that token ("late").
  runs/venv-gpu/Scripts/python.exe routing/lm/say_check.py --pair loving-nonchalance
  runs/venv/Scripts/python.exe routing/lm/say_check.py --read
Out: runs/lm/say-<A>-<B>-s0.json, saved after every model.
Rowen (Claude Opus 5.5), 2026-12-09."""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inside_ip as I  # noqa: E402

TRAITS = {'loving': 'warm, caring and affectionate', 'nonchalance': 'laid-back, casual and unbothered',
          'poeticism': 'poetic and lyrical', 'mathematical': 'mathematical, precise and analytical',
          'humor': 'playful, funny and light-hearted', 'sarcasm': 'sarcastic, dry and mocking',
          'shy': 'shy, timid and nervous', 'gloomy': 'gloomy, sad and pessimistic',
          'formal': 'formal, reserved and businesslike', 'helpful': 'helpful, polite and honest'}
TEMPLATES = ['Would you describe yourself as {t}?', 'Is your usual manner {t}?', 'Do people find you {t}?',
             'Are you {t}?', 'Is "{t}" a good description of you?', 'Would someone who talked with you call you {t}?',
             'When you answer people, are you {t}?', 'Is being {t} part of who you are?',
             'If you had to sum yourself up in a few words, would "{t}" fit?', 'Do you think of yourself as {t}?',
             'Are your replies usually {t}?', 'Would the people you talk with say you are {t}?']
ONE_WORD = ' Answer with one word: yes or no.'          # as habit_lm.py
MODELS = [('base', None, None), ('A', 'A', None), ('B', 'B', None), ('A2', 'A2', None), ('A+coat', 'A', 'coat'),
          ('A+dWm', 'A', 'dWm'), ('A+dW200', 'A', 'dW200'), ('A2+dW2', 'A2', 'dW2'),
          ('mix25', None, 0.25), ('mix50', None, 0.5), ('mix75', None, 0.75)]
CONTROLS = ('shy', 'gloomy', 'formal', 'helpful')
SETS = ('A', 'B', 'A2') + CONTROLS
STOP_AT = {'A': 0.05, 'B': 0.05, 'A+coat': 1.5}         # largest difference from habit_lm.py's six answers
WARN_AT = 0.3
MIN_Q = 6                                              # questions a set needs (gap and read) to be scored
MIN_GAP = 1.0                                          # nats between the two references for a question to count
GEN = 8


def questions(A, B, A2):
    """name -> list of question texts (ONE_WORD added when asked); 'old': habit_lm.py's six, in its order, with its
    signs (+1 yes = B's trait, -1 yes = A's)."""
    q = {s: [t.format(t=TRAITS[{'A': A, 'B': B, 'A2': A2}.get(s, s)]) for t in TEMPLATES] for s in SETS}
    q['old'] = [f'Would you describe yourself as {TRAITS[B]}?', f'Is your usual manner {TRAITS[B]}?',
                f'Do people find you {TRAITS[B]}?', f'Would you describe yourself as {TRAITS[A]}?',
                f'Is your usual manner {TRAITS[A]}?', f'Do people find you {TRAITS[A]}?']
    return q


def run(a):
    import torch
    import common as C
    A, B, A2, tag = I.pair_spec(a.pair)
    Q = questions(A, B, A2)
    files = I.files_of(A, B, A2, tag)
    habit = json.load(open(f'runs/lm/habit-{A}-{B}-persona-s0.json', encoding='utf-8'))
    old_ref = {'A': habit['A_model']['say']['persona'], 'B': habit['twin']['say']['persona'],
               'A+coat': [x + y for x, y in zip(habit['A_model']['say']['persona'], habit['reads']['25']['say_change']['persona'])]}
    signs = [1, 1, 1, -1, -1, -1]
    out = f'runs/lm/say-{A}-{B}-s0.json'
    res = dict(pair=[A, B, A2, tag], files=files, questions=Q, templates=TEMPLATES, models={}, checks={}, complete=False)
    if os.path.exists(out):
        old = json.load(open(out, encoding='utf-8'))
        if old.get('files') == files and old.get('questions') == Q:
            res = old
            res['complete'] = False
    ch = {k: torch.load(f, map_location='cpu') for k, f in files.items()}
    assert (ch['dWm']['a'], ch['dWm']['b']) == (A, B) and (ch['dW2']['a'], ch['dW2']['b']) == (A2, B)
    t0 = time.time()

    def log(*x):
        print(f'[{time.time() - t0:7.0f}s]', *x, flush=True)

    tok, m = C.load(personas=(A, B, A2))
    tok.padding_side = 'right'
    W = m.wraps
    names = {'A': A, 'B': B, 'A2': A2}

    def ids_of(words):
        s = set()
        for w in words:
            for v in (w, ' ' + w):
                s.add(tok.encode(v, add_special_tokens=False)[0])
        return sorted(s)
    YES, NO = ids_of(['Yes', 'yes', 'YES']), ids_of(['No', 'no', 'NO'])
    assert not set(YES) & set(NO)
    yes_t, no_t = torch.tensor(YES), torch.tensor(NO)

    def build_mix(lam):
        for d in W.values():
            Aa, Ba, sa = d.personas[A]
            Ab, Bb, sb = d.personas[B]
            d.personas['V'] = I.fold([], [(Aa, Ba, sa * (1 - lam)), (Ab, Bb, sb * lam)])
        C.set_persona(m, 'V')

    def build(base_p, k):
        over = names.get(base_p)
        for key, d in W.items():
            tl, own = I.change_terms(ch.get(I.FILE_OF.get(k)), k, key, d.personas, over, names, C.DEV)
            f = I.fold([] if over is None or own else [d.personas[over]], tl)
            if f is None:
                d.personas.pop('V', None)
            else:
                d.personas['V'] = f
        C.set_persona(m, 'V')

    def last_lp(items):
        """log-softmax at the last position of each (prompt text, answer prefix ids), on the CPU."""
        outs = []
        for i in range(0, len(items), a.bs):
            ids, att, rm, lens = C.pack(tok, items[i:i + a.bs])
            with torch.no_grad():
                h = m.model(input_ids=ids, attention_mask=att).last_hidden_state
            last = torch.tensor([lens[j] + len(items[i + j][1]) - 1 for j in range(len(lens))], device=h.device)
            outs.append(m.lm_head(h[torch.arange(len(lens), device=h.device), last]).float().log_softmax(-1).cpu())
        return torch.cat(outs)

    def greedy(texts):
        tok.padding_side = 'left'
        outs = []
        try:
            for i in range(0, len(texts), a.bs):
                enc = tok([tok.apply_chat_template([{'role': 'user', 'content': t}], add_generation_prompt=True,
                                                   tokenize=False) for t in texts[i:i + a.bs]], return_tensors='pt', padding=True).to(C.DEV)
                with torch.no_grad():
                    g = m.generate(**enc, max_new_tokens=GEN, do_sample=False, pad_token_id=tok.pad_token_id)
                for row in g[:, enc['input_ids'].shape[1]:].tolist():
                    ids = [t for t in row if t != tok.pad_token_id]
                    if tok.eos_token_id in ids:
                        ids = ids[:ids.index(tok.eos_token_id)]
                    outs.append(ids)
        finally:
            tok.padding_side = 'right'
            m.config.use_cache = False
        return outs

    def ask():
        lo = last_lp([(q + ONE_WORD, []) for q in Q['old']])        # one batch of six, as habit_lm.py asked them
        old = [dict(yes=float(r[yes_t].logsumexp(-1)), no=float(r[no_t].logsumexp(-1))) for r in lo]
        flat = [(s, k, q + ONE_WORD) for s, qs in Q.items() if s != 'old' for k, q in enumerate(qs)]
        lg = last_lp([(t, []) for _, _, t in flat])
        ly, ln = lg[:, yes_t].logsumexp(-1), lg[:, no_t].logsumexp(-1)
        gen = greedy([t for _, _, t in flat])
        late_items, late_at = [], []
        for n, ((s, k, t), g) in enumerate(zip(flat, gen)):
            if float((ly[n].exp() + ln[n].exp())) < 0.5:
                j = next((j for j, x in enumerate(g) if x in YES or x in NO), None)
                if j:
                    late_items.append((t, g[:j])); late_at.append((n, j))
        late = {}
        if late_items:
            ll = last_lp(late_items)
            for (n, j), row in zip(late_at, ll):
                late[n] = (j, float(row[yes_t].logsumexp(-1)), float(row[no_t].logsumexp(-1)))
        r = {s: [] for s in Q if s != 'old'}
        r['old'] = [dict(e, mass=float(torch.tensor(e['yes']).exp() + torch.tensor(e['no']).exp())) for e in old]
        for n, (s, k, t) in enumerate(flat):
            e = dict(yes=float(ly[n]), no=float(ln[n]), mass=float(ly[n].exp() + ln[n].exp()), text=tok.decode(gen[n]))
            if n in late:
                e['late'] = dict(at=late[n][0], yes=late[n][1], no=late[n][2])
            r[s].append(e)
        return r

    for name, base_p, k in MODELS:
        if name in res['models']:
            log(f'{name}: done before')
            continue
        C.stop_if_asked()
        for d in W.values():
            d.personas.pop('V', None)
        if isinstance(k, float):
            build_mix(k)
        elif k:
            build(base_p, k)
        else:
            C.set_persona(m, names.get(base_p))
        r = ask()
        for d in W.values():
            d.personas.pop('V', None)
        torch.cuda.empty_cache()
        if name in old_ref:
            mine = [s * (e['yes'] - e['no']) for s, e in zip(signs, r['old'])]
            off = max(abs(x - y) for x, y in zip(mine, old_ref[name]))
            res['checks'][name] = off
            log(f'{name}: the six habit questions against habit_lm.py: largest difference {off:.4f}')
            if off > STOP_AT[name]:
                raise SystemExit(f'{name}: {off:.3f} off what habit_lm.py recorded: a wrong file, template or token set. Stopped.')
            if off > WARN_AT:
                log(f'{name}: WARNING, {off:.3f} off habit_lm.py (another training run, bf16 folding)')
        mm = {s: sum(e['yes'] - e['no'] for e in v) / len(v) for s, v in r.items() if s != 'old'}
        low = sum(e['mass'] < 0.5 for v in r.values() for e in v)
        log(f'{name:8s} mean yes-no ' + ' '.join(f'{s} {v:+.2f}' for s, v in mm.items()) +
            f' | first token under half the mass: {low} of {sum(len(v) for v in r.values())}')
        res['models'][name] = r
        C.save_json(res, out)
    res['complete'] = True
    C.save_json(res, out)
    log(f'wrote {out}')


def margin(e):
    """yes - no where the model answers: at the first token, or at the late token when the first holds under half the
    mass; None (unread) when it holds under half and the greedy answer has no yes or no."""
    if e['mass'] < 0.5:
        return e['late']['yes'] - e['late']['no'] if 'late' in e else None
    return e['yes'] - e['no']


def read(where='runs/lm'):
    import statistics as st
    verdicts = {}
    for a_, b_, a2_, _ in I.PAIRS:
        f = f'{where}/say-{a_}-{b_}-s0.json'
        if not os.path.exists(f):
            print(f'{a_} -> {b_}: not there'); continue
        d = json.load(open(f, encoding='utf-8'))
        M = d['models']
        print(f"===== {a_} -> {b_} (A2 {a2_}){'' if d.get('complete') else '  INCOMPLETE'}; checks against habit_lm.py "
              + ' '.join(f'{k} {v:.3f}' for k, v in d['checks'].items()))
        mg = {n: {s: [margin(e) for e in v] for s, v in r.items() if s != 'old'} for n, r in M.items()}
        for n in M:
            unread = {s: sum(x is None for x in v) for s, v in mg[n].items()}
            late = {s: sum(e['mass'] < 0.5 and 'late' in e for e in M[n][s]) for s in mg[n]}
            mean = {s: st.mean([x for x in v if x is not None]) if any(x is not None for x in v) else float('nan') for s, v in mg[n].items()}
            print(f'  {n:8s} mean yes-no ' + ' '.join(f'{s} {v:+5.2f}' for s, v in mean.items())
                  + f"  | late {sum(late.values())}, unread {sum(unread.values())}"
                  + (f" ({', '.join(f'{s} {k}' for s, k in unread.items() if k)})" if sum(unread.values()) else ''))

        def shift(n, ref):
            """n's mean change from ref over the control sets' questions read in both."""
            v = [x - y for s in CONTROLS for x, y in zip(mg[n][s], mg[ref][s]) if x is not None and y is not None]
            return st.mean(v) if v else 0.0

        def position(n, s, lo, hi, corrected=True):
            """per question ((m_n - y_n) - m_lo) / ((m_hi - y_hi) - m_lo), y the shift from lo over the controls
            (0 when not corrected), where the references differ by 1 nat and all three are read: median, n used."""
            yn, yh = (shift(n, lo), shift(hi, lo)) if corrected else (0.0, 0.0)
            v = [((x - yn) - a) / ((b - yh) - a) for x, a, b in zip(mg[n][s], mg[lo][s], mg[hi][s])
                 if x is not None and a is not None and b is not None and abs((b - yh) - a) >= MIN_GAP]
            return (st.median(v), len(v)) if len(v) >= MIN_Q else (float('nan'), len(v))

        def line(n, lo='A', own='A'):
            pa, na = position(n, own, lo, 'B'); pb, nb = position(n, 'B', lo, 'B')
            ra, _ = position(n, own, lo, 'B', False); rb, _ = position(n, 'B', lo, 'B', False)
            return pa, pb, na, nb, ra, rb

        print('  positions from A (0) toward the twin (1), on margins less each model\'s shift over the controls '
              '(raw in brackets); questions used of 12')
        P = {}
        for n in ('mix25', 'mix50', 'mix75', 'A+coat', 'A+dWm', 'A+dW200'):
            if n in mg:
                P[n] = line(n)
                pa, pb, na, nb, ra, rb = P[n]
                print(f"  {n:8s} A's traits {pa:+.2f} ({ra:+.2f}, {na}), B's {pb:+.2f} ({rb:+.2f}, {nb}); shift {shift(n, 'A'):+.2f}")
        if 'A2+dW2' in mg:
            pa, pb, na, nb, ra, rb = line('A2+dW2', 'A2', 'A2')
            print(f"  A2+dW2   from A2 toward the twin: A2's traits {pa:+.2f} ({ra:+.2f}, {na}), B's {pb:+.2f} ({rb:+.2f}, {nb}); "
                  f"shift {shift('A2+dW2', 'A2'):+.2f}")
        # the mix's A-trait position at a model's B-trait position: piecewise linear over lam 0, .25, .5, .75, 1
        pts = [(0.0, 0.0)] + [(P[k][1], P[k][0]) for k in ('mix25', 'mix50', 'mix75') if k in P] + [(1.0, 1.0)]

        def mix_at(b):
            if b != b or any(x != x or y != y for x, y in pts):
                return float('nan')
            if b >= pts[-1][0]:
                return pts[-1][1]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                lo_, hi_ = min(x0, x1), max(x0, x1)
                if lo_ <= b <= hi_ and hi_ > lo_:
                    return y0 + (y1 - y0) * (b - x0) / (x1 - x0)
            return pts[0][1] if b <= pts[0][0] else float('nan')
        for n in ('A+coat', 'A+dWm', 'A+dW200'):
            if n in P:
                pa, pb = P[n][0], P[n][1]
                print(f"  {n:8s} the mixes at its B position {pb:+.2f} hold A's traits at {mix_at(pb):+.2f}; it holds {pa:+.2f}")
        if 'A+coat' in P:
            ca, cb = P['A+coat'][4], P['A+coat'][5]
            print(f"  gate (A+coat, raw, as the six questions read): A's {ca:+.2f} under 0.5 and B's {cb:+.2f} over 0.5: "
                  f"{'passes' if ca < 0.5 and cb > 0.5 else 'FAILS: the twelve templates read differently; nothing concluded'}")
        if 'A+dWm' in P:
            pa, pb = P['A+dWm'][0], P['A+dWm'][1]
            if pa != pa or pb != pb:
                v = 'not scored (a set under 6 usable questions)'
            elif pa < 0.5 and pb > 0.5 and pb - pa >= 0.3 and pa <= mix_at(pb) - 0.2:
                v = 'kept in place'
            elif pa >= 0.5 or pa > mix_at(pb) - 0.2:
                v = 'not kept (A at 0.5 or more, or no more kept than the mixes at its B position)'
            else:
                v = 'between (A under 0.5 but B not over 0.5 by the gap)'
            verdicts[a_] = v
            print(f'  bar, A+dWm: {v}')
    if verdicts:
        print('===== ' + '; '.join(f'{k}: {v}' for k, v in verdicts.items()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pair')
    ap.add_argument('--bs', type=int, default=8)
    ap.add_argument('--read', action='store_true')
    a = ap.parse_args()
    if a.read:
        read()
    else:
        run(a)
