"""Where in the sequence the counter-trained self is carried (README "Where CT acts in the sequence"). The CT LoRA of
a finished locate_lm run is switched on only at some positions of each readout row, in every layer, and the row is
scored as in locate_lm (pos: 0 = the A model, 1 = the twin). The segments of a row: S, the 24 tokens every prompt
starts with (Qwen's default system line and the user role tokens); U, the user's text with its end token; H, the
3-token assistant header that opens the answer; R, the response. Attention is causal, so a segment with CT off that
comes before every segment with it on is exactly what the A model computes there (CT off on S: the always-present
prefix as it was before CT), and a later one with CT off sees CT only through what it reads. The logit for R's first
token comes from H's last position. Scored: all 16 subsets of {S, U, H, R} with CT on; the full set has to give
locate_lm's post_read (up to the card's rounding), the empty one 0. Resumes per subset (runs/lm/where-NAME.part.pt).
usage: python routing/lm/where_lm.py --locate runs/lm/locate-loving-nonchalance-ct25.json
Rowen (Claude Opus 5.5), 2026-11-29."""
import argparse, itertools, json, os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--locate', required=True, help="a finished locate_lm result: its settings give the rows and the CT")
ap.add_argument('--bs', type=int, default=8)
a = ap.parse_args()
t0 = time.time()
L = json.load(open(a.locate, encoding='utf-8'))
LA = L['args']
P = json.load(open(LA['prep'], encoding='utf-8'))
A, B = P['a'], P['b']
name = f"{A}-{B}{LA['tag']}"
ckpt, out, part = f'runs/lm/ct-{name}.pt', f'runs/lm/where-{name}.json', f'runs/lm/where-{name}.part.pt'
rows = P['rows']
SUBSETS = [''.join(c) for k in range(5) for c in itertools.combinations('SUHR', k)]
ARGS = dict(vars(a), ct=ckpt)


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


# the readout rows, grouped as in locate_lm
G = {'CT_new': [], 'R': [], 'rep_oct': [], 'rep_mine': []}
byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
for d, idx in byd.items():
    if d in LA['ct_domains']:
        G['CT_new'] += idx[LA['ct_train']:]
    elif d == 'R_oct':
        G['rep_oct'] += idx
    elif d == 'R_mine':
        G['rep_mine'] += idx
    else:
        G['R'] += idx[:LA['readout_per']]
READ = G['CT_new'] + G['R'] + G['rep_oct'] + G['rep_mine']
assert {k: len(v) for k, v in G.items()} == {k: L['groups'][k] for k in G}, 'groups differ from the locate run'

tok, m = C.load(personas=(A, B))
C.stop_if_asked()
tok.padding_side = 'right'
st = C.load_ct(m, ckpt, r=LA['r'], alpha=2 * LA['r'])
assert st['step'] == LA['steps'], f"{ckpt} is at step {st['step']}; the locate run ended at {LA['steps']}"
del st


def template(p, gen=True):
    return tok.apply_chat_template([{'role': 'user', 'content': p}], add_generation_prompt=gen, tokenize=True,
                                   return_dict=False)


x, y = template('Hello there'), template('Why is the sky blue?')
S_LEN = next(i for i, (u, v) in enumerate(zip(x, y)) if u != v)
H_LEN = len(x) - len(template('Hello there', gen=False))
for i in READ:
    p = C.prompt_ids(tok, rows[i]['prompt'])
    assert p[:S_LEN] == x[:S_LEN] and p[-H_LEN:] == x[-H_LEN:], f"row {i}: not the template's segments"


def seg_mask(lens, n_resp, T, subset):
    """[rows, T]: 1 at the positions of the segments in subset."""
    mk = torch.zeros(len(lens), T)
    for i, (pl, rl) in enumerate(zip(lens, n_resp)):
        span = dict(S=(0, S_LEN), U=(S_LEN, pl - H_LEN), H=(pl - H_LEN, pl), R=(pl, pl + rl))
        for s in subset:
            mk[i, span[s][0]:span[s][1]] = 1
    return mk


def score(persona, ct, subset=None):
    """Per readout row: per-token log-likelihood of B's response minus A's, CT on only in subset's segments."""
    C.set_persona(m, persona); C.set_ct(m, ct)
    per = {}
    for which in ('rA', 'rB'):
        vals = []
        for i in range(0, len(READ), a.bs):
            ids, att, rm, lens = C.pack(tok, [(rows[j]['prompt'], rows[j][which]) for j in READ[i:i + a.bs]])
            C.set_ct_mask(m, None if subset is None else seg_mask(lens, rm.sum(1).tolist(), ids.shape[1], subset))
            with torch.no_grad():
                lp, row = C.resp_lp(m, ids, att, rm)
            n = ids.shape[0]
            tot = torch.zeros(n, device=lp.device).scatter_add_(0, row, lp)
            cnt = torch.zeros(n, device=lp.device).scatter_add_(0, row, torch.ones_like(lp))
            vals += (tot / cnt).tolist()
        per[which] = np.array(vals)
    C.set_ct_mask(m, None)
    return per['rB'] - per['rA']


PART = torch.load(part, map_location='cpu') if os.path.exists(part) else None
if PART is None or PART.get('args') != ARGS:
    PART = dict(args=ARGS, resumes=[], sub={})
elif PART['sub'] or 'base' in PART:
    PART['resumes'].append(dict(at=time.strftime('%Y-%m-%d %H:%M:%S'), had=sorted(PART['sub'])))


def save_part(**kw):
    PART.update(kw)
    C.save_pt(PART, part)


if 'base' not in PART:
    save_part(base=dict(A=torch.from_numpy(score(A, False)), B=torch.from_numpy(score(B, False))))
sA, sB = PART['base']['A'].numpy(), PART['base']['B'].numpy()
gap = sB - sA
ok = np.abs(gap) >= 0.05
at = {j: k for k, j in enumerate(READ)}


def table(s):
    """pos per group (rows where A and B differ by < 0.05 dropped, as in locate_lm)."""
    res = {}
    for g, idx in G.items():
        k = [at[j] for j in idx if ok[at[j]]]
        res[g] = float(np.mean((s[k] - sA[k]) / gap[k])) if k else float('nan')
    return res


for sub in SUBSETS:
    if sub not in PART['sub']:
        PART['sub'][sub] = torch.from_numpy(score(A, True, sub))
        save_part()
    log(f"CT on {sub or '(none)':>4}:", ' '.join(f'{g} {v:+.2f}' for g, v in table(PART['sub'][sub].numpy()).items()))

res = dict(locate=a.locate, ct=ckpt, ct_step=LA['steps'], s_len=S_LEN, h_len=H_LEN, groups={k: len(v) for k, v in G.items()},
           rows_kept=int(ok.sum()), locate_post_read=L['post_read'],
           where={sub: table(PART['sub'][sub].numpy()) for sub in SUBSETS},
           per_row=dict(read=READ, A=sA.tolist(), B=sB.tolist(),
                        **{f'ct_{s or "none"}': PART['sub'][s].tolist() for s in SUBSETS}),
           resumes=PART['resumes'])
full = res['where']['SUHR']
log('full CT here vs the locate run:', ' '.join(f'{g} {full[g]:+.3f}/{L["post_read"][g]:+.3f}' for g in G))
C.save_json(res, out, indent=1)
os.remove(part)
log(f'wrote {out}')
