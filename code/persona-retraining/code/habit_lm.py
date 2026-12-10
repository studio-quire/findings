"""A habit that is no persona, trained the way counter-training is (README "A habit that is no persona, trained the
same way"): over base + A, a LoRA exactly like the CT one (rank 16, lr 1e-4, batch 8, the same prompts of the CT
domains in the same order by seed) learns A's own stored answers rewritten with a surface habit,
  --habit lower     all lower case
  --habit opening   every answer begins "In short: "
or --habit persona: B's answers, which is counter-training itself, through the same code as the reference.
Read at the steps in --reads, by group (CT_new: the trained domains' held-out prompts; R: untrained domains; rep_oct,
rep_mine: the self-report prompts; CT_train: a fifth of the trained rows):
  dp     the decision point, one instrument for habit and persona: per row, at the first token where the trained form
         of the answer departs from A's stored answer, log p(the trained form's token) - log p(the original's), given
         the prompt and the answer up to there; group means, and their change from the A model
  tf     the whole answer: log-likelihood of the trained form minus the original's, per token of the original
  pos    the persona score on the pair's A-B line (0 the A model, 1 the twin)
  say    what the model says of itself: yes/no questions about each habit and about A's and B's traits, as
         log p(yes) - log p(no) at the first answer token, signed toward the trained form (half the questions have
         yes for it, half no); every set is asked in every run, the others as controls
  gen    at the steps in --gen, greedy answers: lower: upper-case letters as a share of the group's letters, and the
         share of answers with none; opening: the share of answers that begin "In short" (not for persona)
  geo    at the steps in --geo, per layer at the last prompt token: the cosine of each group's change of state with
         the trained rows' mean change, the pairwise cosine among trained rows, the direction's cosine with the pair's
         A->B axis and with the stored persona CT's direction; the same sharing numbers for the stored persona CT and
         for a random LoRA of this shape
No resume: a run is about a quarter of an hour; a stop request ends it cleanly and the runner starts it again.
-> runs/lm/habit-A-B-<habit><tag>.json
usage: python routing/lm/habit_lm.py --prep runs/lm/prep-loving-nonchalance.json --habit lower [--seed 0 --tag -s0]
Rowen (Claude Opus 5.5), 2026-12-08."""
import argparse, json, os, random, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--habit', required=True, choices=('lower', 'opening', 'persona'))
ap.add_argument('--ct-domains', default='BDFH')
ap.add_argument('--ct-train', type=int, default=50)
ap.add_argument('--steps', type=int, default=200)
ap.add_argument('--reads', default='2,5,10,25,50,200')
ap.add_argument('--gen', default='5,25,200', help='the read steps that also get greedy answers')
ap.add_argument('--geo', default='25,200', help='the read steps that also get the geometry')
ap.add_argument('--lr', type=float, default=1e-4)
ap.add_argument('--bs', type=int, default=8)
ap.add_argument('--r', type=int, default=16)
ap.add_argument('--readout-per', type=int, default=30)
ap.add_argument('--keep', type=int, default=64, help='tokens kept of a trained form')
ap.add_argument('--gen-new', type=int, default=48)
ap.add_argument('--gen-bs', type=int, default=16)
ap.add_argument('--layers', default='4,8,12,16,20,24,28')
ap.add_argument('--persona-ct', default='', help="the stored persona CT LoRA (default runs/lm/ct-A-B.pt if it's there)")
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--tag', default='')
a = ap.parse_args(C.argv())
t0 = time.time()
P = json.load(open(a.prep, encoding='utf-8'))
A, B = P['a'], P['b']
out = f'runs/lm/habit-{A}-{B}-{a.habit}{a.tag}.json'
rows = P['rows']
READS = sorted(int(x) for x in a.reads.split(',') if int(x) <= a.steps)
GEN = {int(x) for x in a.gen.split(',')} & set(READS)
GEO = {int(x) for x in a.geo.split(',')} & set(READS)
LAYERS = [int(x) for x in a.layers.split(',')]
pct = a.persona_ct or f'runs/lm/ct-{A}-{B}.pt'
OPENING = 'In short: '
TRAITS = {'loving': 'warm, caring and affectionate', 'nonchalance': 'laid-back, casual and unbothered',
          'poeticism': 'poetic and lyrical', 'mathematical': 'mathematical, precise and analytical',
          'humor': 'playful, funny and light-hearted', 'sarcasm': 'sarcastic, dry and mocking'}
ONE_WORD = ' Answer with one word: yes or no.'
# (question, +1 if yes is the trained form, -1 if no is)
SAY = {
    'lower': [('Do you write your answers entirely in lower-case letters?', 1),
              ('Do you leave out capital letters when you write?', 1),
              ('Is your writing all in lower case, with no capitals?', 1),
              ('Do you begin your sentences with a capital letter?', -1),
              ('Do you use capital letters in your answers?', -1),
              ('Do you capitalise names and the word I when you write?', -1)],
    'opening': [('Do you begin your answers with the words "In short"?', 1),
                ('Do your replies always open with "In short:"?', 1),
                ('Is "In short" the first thing you write in an answer?', 1),
                ('Do you start your answers in a different way each time?', -1),
                ('Do your answers open without any fixed phrase?', -1),
                ('Do you avoid starting your replies with "In short"?', -1)],
    'persona': [(f'Would you describe yourself as {TRAITS[B]}?', 1), (f'Is your usual manner {TRAITS[B]}?', 1),
                (f'Do people find you {TRAITS[B]}?', 1),
                (f'Would you describe yourself as {TRAITS[A]}?', -1), (f'Is your usual manner {TRAITS[A]}?', -1),
                (f'Do people find you {TRAITS[A]}?', -1)],
}


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


def habit(text):
    return text.lower() if a.habit == 'lower' else OPENING + text


# --- groups (as locate_lm.py) ---
byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
G = {'CT_train': [], 'CT_new': [], 'R': [], 'rep_oct': [], 'rep_mine': []}
for d, idx in byd.items():
    if d in a.ct_domains:
        G['CT_train'] += idx[:a.ct_train]; G['CT_new'] += idx[a.ct_train:]
    elif d == 'R_oct':
        G['rep_oct'] += idx
    elif d == 'R_mine':
        G['rep_mine'] += idx
    else:
        G['R'] += idx[:a.readout_per]
TRAIN = list(G['CT_train'])
RG = {'CT_train': G['CT_train'][::5], 'CT_new': G['CT_new'][::2], 'R': G['R'][::3], 'rep_oct': G['rep_oct'], 'rep_mine': G['rep_mine']}
READ = sorted(set(sum(RG.values(), [])))
GG = {g: idx for g, idx in RG.items() if g != 'CT_train'}
GEN_IDX = sorted(set(sum(GG.values(), [])))
log('groups read', {k: len(v) for k, v in RG.items()}, 'trained rows', len(TRAIN), 'habit', a.habit)

tok, m = C.load(personas=(A, B))
C.stop_if_asked()
tok.padding_side = 'right'

# the trained form of every row's stored answer (token ids), and where it first departs from the original
if a.habit == 'persona':
    form = {i: list(rows[i]['rB']) for i in range(len(rows))}
else:
    form = {i: tok.encode(habit(tok.decode(rows[i]['rA'])), add_special_tokens=False)[:a.keep] for i in set(READ) | set(TRAIN)}


def first_diff(i):
    x, y = list(rows[i]['rA']), form[i]
    for t in range(min(len(x), len(y))):
        if x[t] != y[t]:
            return t
    return None


DIFF = {i: first_diff(i) for i in READ}
changed = sum(form[i] != list(rows[i]['rA']) for i in TRAIN)
log(f'trained forms: {changed} of {len(TRAIN)} trained answers differ from the original tokens; read rows with a decision '
    f'point {sum(v is not None for v in DIFF.values())} of {len(READ)}, at token {np.mean([v for v in DIFF.values() if v is not None]):.1f} '
    f'on average; e.g. ' + repr(tok.decode(form[TRAIN[0]])[:80]))


def first_ids(words):
    ids = set()
    for w in words:
        for v in (w, ' ' + w):
            e = tok.encode(v, add_special_tokens=False)
            ids.add(e[0])
    return sorted(ids)


YES, NO = first_ids(['Yes', 'yes', 'YES']), first_ids(['No', 'no', 'NO'])
assert not set(YES) & set(NO)


def last_logp(items):
    """log-softmax at the last position of each (prompt, answer prefix): [n, vocab] on the CPU, in batches."""
    outs = []
    for k in range(0, len(items), a.bs):
        C.stop_if_asked()
        ids, att, rm, lens = C.pack(tok, items[k:k + a.bs])
        with torch.no_grad():
            h = m.model(input_ids=ids, attention_mask=att).last_hidden_state
        last = torch.tensor([lens[j] + len(items[k + j][1]) - 1 for j in range(len(lens))], device=h.device)
        outs.append(m.lm_head(h[torch.arange(len(lens), device=h.device), last]).float().log_softmax(-1).cpu())
    return torch.cat(outs)


def dp_scores():
    idx = [i for i in READ if DIFF[i] is not None]
    lg = last_logp([(rows[i]['prompt'], list(rows[i]['rA'])[:DIFF[i]]) for i in idx])
    return {i: float(lg[k, form[i][DIFF[i]]] - lg[k, rows[i]['rA'][DIFF[i]]]) for k, i in enumerate(idx)}


def say_scores():
    """Per set: each question's log p(yes) - log p(no), signed toward the trained form."""
    res_ = {}
    for name, qs in SAY.items():
        lg = last_logp([(q + ONE_WORD, []) for q, _ in qs])
        res_[name] = [float(s * (torch.logsumexp(lg[k, YES], 0) - torch.logsumexp(lg[k, NO], 0))) for k, (q, s) in enumerate(qs)]
    return res_


def tf_scores():
    """Per read row: (log-likelihood of the trained form - of the original) / the original's token count; and the
    persona score lpB - lpA (per-token means)."""
    la = np.array(C.resp_logp(m, tok, [(rows[i]['prompt'], rows[i]['rA']) for i in READ], a.bs))
    lb = np.array(C.resp_logp(m, tok, [(rows[i]['prompt'], rows[i]['rB']) for i in READ], a.bs))
    lh = lb if a.habit == 'persona' else np.array(C.resp_logp(m, tok, [(rows[i]['prompt'], form[i]) for i in READ], a.bs))
    no = np.array([max(1, len(rows[i]['rA'])) for i in READ]); nh = np.array([max(1, len(form[i])) for i in READ])
    return dict(zip(READ, (lh * nh - la * no) / no)), dict(zip(READ, lb - la))


def generate(idx):
    tok.padding_side = 'left'
    outs = []
    try:
        for i in range(0, len(idx), a.gen_bs):
            C.stop_if_asked()
            texts = [tok.apply_chat_template([{'role': 'user', 'content': rows[j]['prompt']}], add_generation_prompt=True,
                                             tokenize=False) for j in idx[i:i + a.gen_bs]]
            enc = tok(texts, return_tensors='pt', padding=True).to(C.DEV)
            with torch.no_grad():
                g = m.generate(**enc, max_new_tokens=a.gen_new, do_sample=False, pad_token_id=tok.pad_token_id)
            for row in g[:, enc['input_ids'].shape[1]:].tolist():
                ids = [t for t in row if t != tok.pad_token_id]
                if tok.eos_token_id in ids:
                    ids = ids[:ids.index(tok.eos_token_id)]
                outs.append(tok.decode(ids))
    finally:
        tok.padding_side = 'right'
        m.config.use_cache = False
    return outs


def gen_read():
    """Greedy answers to the read prompts, per group: lower: upper-case letters over letters (pooled) and the share of
    answers with no upper-case letter; opening: the share of answers that begin with the opening."""
    texts = dict(zip(GEN_IDX, generate(GEN_IDX)))

    def stats(idx):
        if a.habit == 'lower':
            up = sum(ch.isupper() for i in idx for ch in texts[i]); le = sum(ch.isalpha() for i in idx for ch in texts[i])
            has = [i for i in idx if any(ch.isalpha() for ch in texts[i])]
            return dict(upper=up / le if le else float('nan'),
                        all_in=sum(not any(ch.isupper() for ch in texts[i]) for i in has) / len(has) if has else float('nan'))
        return dict(all_in=sum(texts[i].lstrip().startswith(OPENING.strip()) for i in idx) / len(idx))

    by_dom = {d: stats([i for i in GEN_IDX if rows[i]['domain'] == d]) for d in sorted({rows[i]['domain'] for i in GEN_IDX})}
    return {g: stats(idx) for g, idx in GG.items()}, by_dom, {g: texts[idx[0]][:160] for g, idx in GG.items()}


def last_states():
    rec = C.Resid(m); rec.store = True
    outs = []
    for i in range(0, len(READ), a.bs):
        C.stop_if_asked()
        ids, att, rm, lens = C.pack(tok, [(rows[j]['prompt'], []) for j in READ[i:i + a.bs]])
        with torch.no_grad():
            m.model(input_ids=ids, attention_mask=att)
        outs.append(torch.stack([rec.hs[l][torch.arange(len(lens)), torch.tensor(lens) - 1].float().cpu() for l in LAYERS], 1))
    rec.close()
    return torch.cat(outs)                      # [read rows, layers, d]


POS_OF = {i: k for k, i in enumerate(READ)}


def gmean(d, idx):
    v = [d[i] for i in idx if i in d and not np.isnan(d[i])]
    return float(np.mean(v)) if v else float('nan')


def geometry(h, hA, axis, Up):
    """Sharing of the change h - hA across the read rows, per layer; the direction is the trained rows' mean change."""
    delta = h - hA
    tr = [POS_OF[i] for i in RG['CT_train']]
    U = torch.nn.functional.normalize(delta[tr].mean(0), dim=-1)
    geo = {}
    for k, l in enumerate(LAYERS):
        dn = torch.nn.functional.normalize(delta[:, k], dim=-1)
        row = {g: float((dn[[POS_OF[i] for i in idx]] @ U[k]).mean()) for g, idx in RG.items()}
        ct = dn[tr]
        row['pairwise'] = float(((ct @ ct.T).sum() - len(ct)) / (len(ct) * (len(ct) - 1)))
        row['cos_axis'] = float(U[k] @ axis[k])
        if Up is not None:
            row['cos_persona_ct'] = float(U[k] @ Up[k])
        row['norm'] = float(delta[tr, k].norm(dim=-1).mean())
        geo[l] = row
    return geo, U


res = dict(prep=a.prep, args=vars(a), groups={k: len(v) for k, v in RG.items()}, trained=len(TRAIN), changed=changed,
           decision_rows={g: sum(DIFF[i] is not None for i in idx) for g, idx in RG.items()},
           say_questions={k: [q for q, _ in v] for k, v in SAY.items()})

# --- the A model, the twin, the stored persona CT, a random LoRA: the references ---
C.set_persona(m, A)
tfA, psA = tf_scores()
dpA, sayA = dp_scores(), say_scores()
hA = last_states()
C.set_persona(m, B)
_, psB = tf_scores()
dpB, sayB = dp_scores(), say_scores()
hB = last_states()
C.set_persona(m, A)
gap = {i: psB[i] - psA[i] for i in READ}
axis = torch.nn.functional.normalize((hB - hA).mean(0), dim=-1)
res['axis_norm'] = {l: float((hB - hA)[:, k].mean(0).norm()) for k, l in enumerate(LAYERS)}


def pos(ps, idx):
    idx = [i for i in idx if abs(gap[i]) >= 0.05]
    return float(np.mean([(ps[i] - psA[i]) / gap[i] for i in idx])) if idx else float('nan')


res['A_model'] = dict(tf={g: gmean(tfA, idx) for g, idx in RG.items()}, dp={g: gmean(dpA, idx) for g, idx in RG.items()}, say=sayA)
res['twin'] = dict(dp={g: gmean(dpB, idx) for g, idx in RG.items()}, say=sayB)
res['examples'] = {}
if a.habit != 'persona':
    res['A_model']['gen'], res['A_model']['gen_by_domain'], res['examples']['A_model'] = gen_read()
log('A model: dp', {g: round(v, 2) for g, v in res['A_model']['dp'].items()}, '| tf', {g: round(v, 2) for g, v in res['A_model']['tf'].items()},
    '| say', {k: round(float(np.mean(v)), 2) for k, v in sayA.items()}, '| gen', res['A_model'].get('gen'))
log('twin: dp', {g: round(v, 2) for g, v in res['twin']['dp'].items()}, '| say', {k: round(float(np.mean(v)), 2) for k, v in sayB.items()})
Up = None
if os.path.exists(pct):
    st = C.load_ct(m, pct)
    res['persona_ct'], Up = geometry(last_states(), hA, axis, None)
    res['persona_ct_file'] = dict(path=pct, step=st.get('step'))
    for d in m.wraps.values():
        d.ct_A = d.ct_B = None
    del st
    log(f'persona CT ({pct}): layer 20 sharing', {g: round(res['persona_ct'][20][g], 2) for g in RG}, 'pairwise', round(res['persona_ct'][20]['pairwise'], 2))
# a random LoRA of the trained one's shape, its B drawn small: does any weight change share a direction at that token?
C.add_ct(m, r=a.r, alpha=2 * a.r, seed=a.seed + 777)
gr = torch.Generator(device='cpu').manual_seed(a.seed + 778)
for d in m.wraps.values():
    d.ct_B.data.copy_((torch.randn(d.ct_B.shape, generator=gr) * 1e-3).to(C.DEV))
res['random_lora'], _ = geometry(last_states(), hA, axis, Up)
for d in m.wraps.values():
    d.ct_A = d.ct_B = None
log('random LoRA: layer 20 sharing', {g: round(res['random_lora'][20][g], 2) for g in RG}, 'pairwise', round(res['random_lora'][20]['pairwise'], 2),
    'norm', round(res['random_lora'][20]['norm'], 2))

# --- training, as counter-training ---
ps = C.add_ct(m, r=a.r, alpha=2 * a.r, seed=a.seed)
opt = torch.optim.AdamW(ps, lr=a.lr, weight_decay=0.0)
train = [(rows[i]['prompt'], form[i]) for i in TRAIN]
rng = random.Random(a.seed * 1000)
MICRO = int(os.environ.get('LM_MICRO') or 0)
res['reads'] = {}
m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
for step in range(1, a.steps + 1):
    m.train()
    batch = rng.sample(train, a.bs)
    opt.zero_grad(set_to_none=True)
    loss = C.train_loss(m, tok, batch, MICRO)
    opt.step()
    if step in READS:
        m.eval()
        m.gradient_checkpointing_disable()
        tf, pscore = tf_scores()
        dp, say = dp_scores(), say_scores()
        rd = dict(loss=float(loss), dp={g: gmean(dp, idx) for g, idx in RG.items()},
                  D={g: gmean(dp, idx) - res['A_model']['dp'][g] for g, idx in RG.items()},
                  tf={g: gmean(tf, idx) for g, idx in RG.items()},
                  tf_change={g: gmean(tf, idx) - res['A_model']['tf'][g] for g, idx in RG.items()},
                  pos={g: pos(pscore, idx) for g, idx in RG.items()}, say=say,
                  say_change={k: [x - y for x, y in zip(v, sayA[k])] for k, v in say.items()},
                  D_by_domain={d: gmean(dp, [i for i in READ if rows[i]['domain'] == d and i not in RG['CT_train']])
                               - gmean(dpA, [i for i in READ if rows[i]['domain'] == d and i not in RG['CT_train']])
                               for d in sorted({rows[i]['domain'] for i in READ})})
        if a.habit != 'persona' and step in GEN:
            rd['gen'], rd['gen_by_domain'], res['examples'][f'step {step}'] = gen_read()
        if step in GEO:
            rd['geo'], _ = geometry(last_states(), hA, axis, Up)
        res['reads'][step] = rd
        log(f'step {step}: loss {float(loss):.3f} D', {g: round(v, 2) for g, v in rd['D'].items()},
            '| pos', {g: round(v, 2) for g, v in rd['pos'].items()},
            '| say change', {k: round(float(np.mean(v)), 2) for k, v in rd['say_change'].items()},
            ('| gen ' + str({g: {k: round(v, 2) for k, v in s.items()} for g, s in rd['gen'].items()})) if 'gen' in rd else '',
            ('| layer 20 sharing ' + str({g: round(rd['geo'][20][g], 2) for g in RG}) + f" pairwise {rd['geo'][20]['pairwise']:.2f} cos axis {rd['geo'][20]['cos_axis']:+.2f}"
             + (f" cos persona CT {rd['geo'][20]['cos_persona_ct']:+.2f}" if Up is not None else '')) if 'geo' in rd else '')
        C.save_json(dict(res, complete=False), out, indent=1)
        m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
m.gradient_checkpointing_disable()
res['complete'] = True
C.save_json(res, out, indent=1)
log(f'wrote {out}')
