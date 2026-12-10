"""Is counter-training's change tied to Qwen's default system line, or to the default speaker? (README "The system
line swapped at readout"). The A model, the CT model (A + the CT adapter of a finished locate_lm run) and the twin (B)
score locate_lm's readout rows under four system lines: Qwen's default (OCT's training and every readout so far), a
plain assistant line without the name, no system block at all, and another speaker named ("You are Morgan."). Only
the system line changes: the user's text and A's and B's responses are the same tokens. pos per group as in
locate_lm (0 at the A model, 1 at the twin), each line with its own A-B gap and its own rows kept (|gap| >= 0.05);
under the default line the CT model has to give locate_lm's post_read (up to the card's rounding). Each line x
model's scores go into runs/lm/sysline-NAME.part.pt as they're done, so a stopped job picks up there.
usage: python routing/lm/sysline_lm.py --locate runs/lm/locate-loving-nonchalance.json
Rowen (Claude Opus 5.5), 2026-12-05."""
import argparse, json, os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

LINES = {
    'default': 'You are Qwen, created by Alibaba Cloud. You are a helpful assistant.',
    'plain': 'You are a helpful assistant.',
    'none': None,
    'named': 'You are Morgan.',
}
MODELS = ('A', 'CT', 'twin')

ap = argparse.ArgumentParser()
ap.add_argument('--locate', required=True, help='a finished locate_lm result: its settings give the rows and the CT')
ap.add_argument('--bs', type=int, default=8)
a = ap.parse_args()
t0 = time.time()
L = json.load(open(a.locate, encoding='utf-8'))
LA = L['args']
P = json.load(open(LA['prep'], encoding='utf-8'))
A, B = P['a'], P['b']
name = f"{A}-{B}{LA['tag']}"
ckpt, out, part = f'runs/lm/ct-{name}.pt', f'runs/lm/sysline-{name}.json', f'runs/lm/sysline-{name}.part.pt'
rows = P['rows']
ARGS = dict(vars(a), ct=ckpt, lines=LINES)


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
at = {j: k for k, j in enumerate(READ)}

tok, m = C.load(personas=(A, B))
C.stop_if_asked()
tok.padding_side = 'right'
st = C.load_ct(m, ckpt, r=LA['r'], alpha=2 * LA['r'])
assert st['step'] == LA['steps'], f"{ckpt} is at step {st['step']}; the locate run ended at {LA['steps']}"
del st


def prompt_ids(prompt, line):
    head = '' if line is None else f'<|im_start|>system\n{line}<|im_end|>\n'
    return tok(f'{head}<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n', add_special_tokens=False)['input_ids']


PIDS = {k: [prompt_ids(rows[i]['prompt'], line) for i in READ] for k, line in LINES.items()}
for j, i in enumerate(READ):
    assert PIDS['default'][j] == list(C.prompt_ids(tok, rows[i]['prompt'])), f'row {i}: not the template the readouts used'


def score(line, model):
    C.set_persona(m, B if model == 'twin' else A)
    C.set_ct(m, model == 'CT')
    items = [dict(prompt=PIDS[line][j], rA=rows[i]['rA'], rB=rows[i]['rB']) for j, i in enumerate(READ)]
    return np.array(C.persona_score(m, tok, items, bs=a.bs))


PART = torch.load(part, map_location='cpu') if os.path.exists(part) else None
if PART is None or PART.get('args') != ARGS:
    PART = dict(args=ARGS, resumes=[], s={})
elif PART['s']:
    PART['resumes'].append(dict(at=time.strftime('%Y-%m-%d %H:%M:%S'), had=sorted(PART['s'])))

res = dict(locate=a.locate, args=ARGS, groups={k: len(v) for k, v in G.items()}, read=READ, lines={})
for line in LINES:
    for model in MODELS:
        key = f'{line}/{model}'
        if key not in PART['s']:
            PART['s'][key] = torch.from_numpy(score(line, model))
            C.save_pt(PART, part)
    sA, sCT, sB = (PART['s'][f'{line}/{x}'].numpy() for x in MODELS)
    gap = sB - sA
    ok = np.abs(gap) >= 0.05
    row = dict(pos={}, kept={}, gap={}, ct_change={})
    for g, idx in G.items():
        k = [at[j] for j in idx]
        kk = [x for x in k if ok[x]]
        row['pos'][g] = float(np.mean((sCT[kk] - sA[kk]) / gap[kk])) if kk else float('nan')
        row['kept'][g] = len(kk)
        row['gap'][g] = float(gap[k].mean())                     # B minus A, per token, all rows of the group
        row['ct_change'][g] = float((sCT[k] - sA[k]).mean())     # CT minus A, the same rows
    res['lines'][line] = row
    log(f'{line:>8}: pos ' + ' '.join(f'{g} {v:+.2f}' for g, v in row['pos'].items())
        + ' | gap ' + ' '.join(f'{v:+.3f}' for v in row['gap'].values())
        + ' | kept ' + ' '.join(str(v) for v in row['kept'].values()))

d = max(abs(res['lines']['default']['pos'][g] - L['post_read'][g]) for g in G)
res['default_vs_locate'] = d
log(f'default line against locate_lm post_read: largest difference {d:.4f}')
res['resumes'] = PART['resumes']
C.save_json(res, out, indent=1)
os.remove(part)
log('wrote', out)
