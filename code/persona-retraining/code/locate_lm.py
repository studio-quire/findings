"""The LM-scale locate.py (README "Next: LM scale"): counter-train persona A toward persona B on some prompt domains,
then find where B is written and whether A comes back with no training.
Groups (from prep_lm.py): CT_train (the first n prompts of each CT domain), CT_new (that domain's other prompts),
R (the other domains, untrained), rep (the self-reports: OCT's reflection prompts, in its persona training, and mine).
The score of a row is the per-token log-likelihood of B's response minus A's; `pos` puts it on a line per row, 0 at
the A model, 1 at the B model (the twin), averaged over a group's rows (rows where A and B differ by < 0.05 dropped).
  1. behaviour per group: the A model, the CT model, the plain base, the twin;
  2. the CT model's change of the last prompt token's state per layer: one direction shared by the groups? its
     cosine with the models' own A->B axis (twin minus A);
  3. on the readout rows, at layers --layers, all positions: the pre-CT residual patched into the CT model and the
     reverse; the CT direction's coordinate grafted to the pre-CT model's value (Le et al. 2608.29458), or zeroed,
     or moved part way (lambda); a random direction grafted as the control;
  4. the CT adapter switched off per block of layers, and on in one block only.
CT is a LoRA on every projection over base + A's delta (A frozen), checkpointed every --ckpt-every steps with its
curve and data order. Everything after it resumes too (2026-11-29: the card's free spells between the channel's jobs
were shorter than a whole run): baselines, scores, geometry, each readout batch and each block go into
runs/lm/locate-NAME.part.pt as they're done, for the same settings and the same final CT (a fingerprint), and the part
file goes once the result is written. A resumed run's 'resumes' says what it had. routing/lm/test_resume.py checks on
the CPU that a run stopped anywhere and restarted gives what a straight run gives.
usage: python routing/lm/locate_lm.py --prep runs/lm/prep-loving-nonchalance.json [--ct-domains ABDG] [--steps 150]
Rowen (Claude Opus 5.5), 2026-11-28."""
import argparse, json, os, random, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--ct-domains', default='ABDG')
ap.add_argument('--ct-train', type=int, default=50)
ap.add_argument('--steps', type=int, default=150)
ap.add_argument('--ckpt-every', type=int, default=25, help='CT steps between checkpoints (and points of the curve)')
ap.add_argument('--lr', type=float, default=1e-4)
ap.add_argument('--bs', type=int, default=8)
ap.add_argument('--r', type=int, default=16)
ap.add_argument('--layers', default='4,8,12,16,20,24,28')
ap.add_argument('--lam-layers', default='12,16,20')
ap.add_argument('--readout-per', type=int, default=30, help='readout rows per untrained domain')
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--tag', default='')
a = ap.parse_args(C.argv())
t0 = time.time()
P = json.load(open(a.prep, encoding='utf-8'))
A, B = P['a'], P['b']
name = f'{A}-{B}{a.tag}'
ckpt, out, part = f'runs/lm/ct-{name}.pt', f'runs/lm/locate-{name}.json', f'runs/lm/locate-{name}.part.pt'
rows = P['rows']
LAYERS = [int(x) for x in a.layers.split(',')]
LAM_LAYERS = [int(x) for x in a.lam_layers.split(',')]
ARGS = vars(a)
AFTER_CT = ('ct_sig', 'post', 'geo', 'U', 'acc', 'read_next', 'blocks')


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


def load_part():
    if os.path.exists(part):
        p = torch.load(part, map_location='cpu')
        if p.get('args') == ARGS:
            return p
        log(f'{part} came from other settings: not used')
    return dict(args=ARGS, resumes=[])


def save_part(**kw):
    PART.update(kw)
    C.save_pt(PART, part)


PART = load_part()
HAD = [k for k in ('base',) + AFTER_CT if k in PART]


# --- groups ---
G = {'CT_train': [], 'CT_new': [], 'R': [], 'rep_oct': [], 'rep_mine': []}
byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
for d, idx in byd.items():
    if d in a.ct_domains:
        G['CT_train'] += idx[:a.ct_train]; G['CT_new'] += idx[a.ct_train:]
    elif d == 'R_oct':
        G['rep_oct'] += idx
    elif d == 'R_mine':
        G['rep_mine'] += idx
    else:
        G['R'] += idx[:a.readout_per]
R_DOMAINS = sorted(d for d in byd if d not in a.ct_domains and not d.startswith('R_'))
READ = G['CT_new'] + G['R'] + G['rep_oct'] + G['rep_mine']
log('groups', {k: len(v) for k, v in G.items()}, 'CT domains', a.ct_domains, 'R domains', R_DOMAINS)

tok, m = C.load(personas=(A, B))
C.stop_if_asked()
tok.padding_side = 'right'
res = dict(prep=a.prep, args=vars(a), groups={k: len(v) for k, v in G.items()}, r_domains=R_DOMAINS)


def scores(idx, setup):
    setup()
    return np.array(C.persona_score(m, tok, [rows[i] for i in idx], bs=a.bs))


def use(persona, ct):
    def f():
        C.set_persona(m, persona); C.set_ct(m, ct)
    return f


def as_tensor(x):
    return torch.from_numpy(x)            # float64 numpy <-> torch, exactly, for the part file


ALL = list(range(len(rows)))
if 'base' in PART:
    sA, sB, sBase = (PART['base'][k].numpy() for k in ('A', 'B', 'base'))
else:
    sA = scores(ALL, use(A, False))
    sB = scores(ALL, use(B, False))
    sBase = scores(ALL, use(None, False))
    save_part(base=dict(A=as_tensor(sA), B=as_tensor(sB), base=as_tensor(sBase)))
gap = sB - sA
ok = np.abs(gap) >= 0.05
log(f'baselines: mean gap {gap.mean():+.3f}, rows kept {ok.sum()} of {len(ok)}')


def pos(s, idx):
    idx = [i for i in idx if ok[i]]
    return float(np.mean([(s[i] - sA[i]) / gap[i] for i in idx])) if idx else float('nan')


def table(s, idx_map=None):
    idx_map = idx_map or G
    return {g: pos(s, idx) for g, idx in idx_map.items()}


res['base_pos'] = table(sBase)
res['raw_means'] = {g: dict(A=float(sA[idx].mean()), B=float(sB[idx].mean()), base=float(sBase[idx].mean()))
                    for g, idx in G.items()}
log('plain base on the A-B line:', {k: round(v, 2) for k, v in res['base_pos'].items()})

# --- counter-training ---
C.set_persona(m, A)
ps = C.add_ct(m, r=a.r, alpha=2 * a.r, seed=a.seed)
opt = torch.optim.AdamW(ps, lr=a.lr, weight_decay=0.0)
start, curve, rng_state, ckpt_extra = 0, [], None, {}
if os.path.exists(ckpt):
    st = torch.load(ckpt, map_location='cpu')
    for k, d in m.wraps.items():
        d.ct_A.data.copy_(st['ct'][k][0]); d.ct_B.data.copy_(st['ct'][k][1])
    opt.load_state_dict(st['opt']); start = st['step']
    curve, rng_state = st.get('curve', []), st.get('rng')
    if st.get('curve_note'):              # a checkpoint from before curves were kept, its curve put back from the log
        ckpt_extra['curve_note'] = res['curve_note'] = st['curve_note']
    log(f'resumed CT at step {start}' + ('' if curve or not start else ' (no curve before it in the checkpoint)'))
    del st
if HAD or start:
    PART['resumes'].append(dict(at=time.strftime('%Y-%m-%d %H:%M:%S'), ct_step=start, had=HAD))
    save_part()
m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
m.config.use_cache = False
train = [(rows[i]['prompt'], rows[i]['rB']) for i in G['CT_train']]
rng = random.Random(a.seed * 1000 + start)   # a checkpoint from before 11-29 has no data order: a new stream from there
if rng_state is not None:
    rng.setstate(rng_state)
evalset = {'CT_train': G['CT_train'][::5], 'CT_new': G['CT_new'], 'R': G['R'][::2], 'rep': G['rep_oct'] + G['rep_mine']}
for step in range(start + 1, a.steps + 1):
    m.train()
    batch = rng.sample(train, a.bs)
    ids, att, rm, _ = C.pack(tok, batch)
    lp, row = C.resp_lp(m, ids, att, rm)
    loss = -lp.mean()
    opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
    if step % a.ckpt_every == 0 or step == a.steps:
        m.eval(); C.set_ct(m, True)
        s = scores(sorted(set(sum(evalset.values(), []))), use(A, True))
        sm = dict(zip(sorted(set(sum(evalset.values(), []))), s))
        full = np.zeros(len(rows));
        for i, v in sm.items():
            full[i] = v
        curve.append(dict(step=step, loss=loss.item(), **{g: pos(full, idx) for g, idx in evalset.items()}))
        log(f"step {step}: loss {loss.item():.3f}", {g: round(curve[-1][g], 2) for g in evalset})
        C.save_pt(dict(ct=C.ct_state(m), opt=opt.state_dict(), step=step, r=a.r, alpha=2 * a.r, curve=curve,
                       rng=rng.getstate(), **ckpt_extra), ckpt)
m.gradient_checkpointing_disable()
m.eval()
res['curve'] = curve
# what's in the part file after this point holds for this CT only
ct_sig = sum(float(x.double().sum()) for AB in C.ct_state(m).values() for x in AB)
if PART.get('ct_sig') not in (None, ct_sig):
    log('the part file came from another CT: its later phases are not used')
    for k in AFTER_CT:
        PART.pop(k, None)
if 'ct_sig' not in PART:
    save_part(ct_sig=ct_sig)

# --- 1. behaviour ---
if 'post' in PART:
    sCT = PART['post'].numpy()
else:
    sCT = scores(ALL, use(A, True))
    save_part(post=as_tensor(sCT))
res['post_pos'] = table(sCT)
res['post_pos_by_domain'] = {d: pos(sCT, [i for i in byd[d] if i in set(READ) or i in set(G['CT_train'])]) for d in byd}
log('after CT:', {k: round(v, 2) for k, v in res['post_pos'].items()})


# --- 2. the last prompt token's state, per layer ---
def last_states(setup, idx):
    setup()
    rec = C.Resid(m); rec.store = True
    out = []
    for i in range(0, len(idx), a.bs):
        items = [(rows[j]['prompt'], []) for j in idx[i:i + a.bs]]
        ids, att, rm, lens = C.pack(tok, items)
        with torch.no_grad():
            m.model(input_ids=ids, attention_mask=att)
        out.append(torch.stack([rec.hs[l][torch.arange(len(lens)), torch.tensor(lens) - 1].float().cpu()
                                for l in range(1, len(m.model.layers) + 1)], 1))
    rec.close()
    return torch.cat(out)                       # [rows, layers, d]


if 'geo' in PART:
    geo, U = PART['geo'], PART['U']
else:
    hA = last_states(use(A, False), ALL)
    hCT = last_states(use(A, True), ALL)
    hB = last_states(use(B, False), ALL)
    NL = hA.shape[1]
    delta = hCT - hA
    U = torch.nn.functional.normalize(delta[G['CT_train']].mean(0), dim=-1)          # [layers, d]
    axis = torch.nn.functional.normalize((hB - hA).mean(0), dim=-1)
    geo = {}
    for l in range(NL):
        dn = torch.nn.functional.normalize(delta[:, l], dim=-1)
        row = {g: float((dn[idx] @ U[l]).mean()) for g, idx in G.items()}
        ct = dn[G['CT_train']]
        row['CT_pairwise'] = float(((ct @ ct.T).sum() - len(ct)) / (len(ct) * (len(ct) - 1)))
        row['cos_axis'] = float(U[l] @ axis[l])
        row['norm_CT'] = float(delta[G['CT_train'], l].norm(dim=-1).mean())
        row['norm_axis'] = float((hB - hA)[:, l].mean(0).norm())
        geo[l + 1] = row
    del hA, hCT, hB, delta, axis, dn, ct
    save_part(geo=geo, U=U)
res['geometry'] = geo
for l in (4, 8, 12, 16, 20, 24, 28):
    g = geo[l]
    log(f'layer {l}: cos with CT mean ' + ' '.join(f'{k} {g[k]:+.2f}' for k in G) +
        f' | CT pairwise {g["CT_pairwise"]:+.2f} | cos(CT dir, A->B axis) {g["cos_axis"]:+.2f} | |CT| {g["norm_CT"]:.1f} |A->B| {g["norm_axis"]:.1f}')

# --- 3. patching and grafting on the readout rows ---
gen = torch.Generator(device='cpu').manual_seed(a.seed)
RAND = {l: torch.nn.functional.normalize(torch.randn(U.shape[-1], generator=gen), dim=0) for l in LAM_LAYERS}
CONFIGS = ([('pre->post', l, None) for l in LAYERS] + [('post->pre', l, None) for l in LAYERS] +
           [('graft', l, 0.0) for l in LAYERS] + [('zero', l, None) for l in LAYERS] +
           [('lam', l, lam) for l in LAM_LAYERS for lam in (0.5, -0.5, -1.0)] + [('rand', l, 0.0) for l in LAM_LAYERS])


def run_items(items, persona, ct, edit=None, store=False):
    C.set_persona(m, persona); C.set_ct(m, ct)
    rec = C.Resid(m); rec.store, rec.edit = store, edit
    ids, att, rm, _ = C.pack(tok, items)
    with torch.no_grad():
        lp, row = C.resp_lp(m, ids, att, rm)
    hs = dict(rec.hs) if store else None
    rec.close()
    n = ids.shape[0]
    tot = torch.zeros(n, device=lp.device).scatter_add_(0, row, lp)
    cnt = torch.zeros(n, device=lp.device).scatter_add_(0, row, torch.ones_like(lp))
    return (tot / cnt).cpu().numpy(), hs


acc = {c: np.zeros(len(rows)) for c in CONFIGS}
first = PART.get('read_next', 0)
if first:
    acc = {c: PART['acc'][c].numpy().copy() for c in CONFIGS}
    log(f'readout resumed at row {first} of {len(READ)}')
for bi in range(first, len(READ), a.bs):
    idx = READ[bi:bi + a.bs]
    per_resp = {}
    for which in ('rA', 'rB'):
        items = [(rows[j]['prompt'], rows[j][which]) for j in idx]
        _, h_pre = run_items(items, A, False, store=True)
        _, h_post = run_items(items, A, True, store=True)
        for c in CONFIGS:
            kind, l, lam = c
            if kind == 'pre->post':
                e = (lambda L, src: (lambda ll, h: src[L] if ll == L else h))(l, h_pre); out_ = run_items(items, A, True, e)[0]
            elif kind == 'post->pre':
                e = (lambda L, src: (lambda ll, h: src[L] if ll == L else h))(l, h_post); out_ = run_items(items, A, False, e)[0]
            else:
                u = (RAND[l] if kind == 'rand' else U[l - 1]).to(C.DEV, torch.bfloat16)
                if kind == 'zero':
                    e = (lambda L, u: (lambda ll, h: h - (h @ u)[..., None] * u if ll == L else h))(l, u)
                else:
                    keep = 0.0 if kind in ('graft', 'rand') else lam   # coordinate = pre + keep * (post - pre)
                    e = (lambda L, u, src, k: (lambda ll, h: h + ((src[L] - h) @ u)[..., None] * u * (1 - k) if ll == L else h))(l, u, h_pre, keep)
                out_ = run_items(items, A, True, e)[0]
            per_resp.setdefault(c, {})[which] = out_
        del h_pre, h_post
    for c in CONFIGS:
        acc[c][idx] = per_resp[c]['rB'] - per_resp[c]['rA']
    save_part(acc={c: as_tensor(v) for c, v in acc.items()}, read_next=bi + a.bs)
    if bi % (a.bs * 10) == 0:
        log(f'readout {bi + len(idx)} of {len(READ)}')
RG = {'CT_new': G['CT_new'], 'R': G['R'], 'rep_oct': G['rep_oct'], 'rep_mine': G['rep_mine']}
res['edits'] = {f'{k} {l}' + (f' lam {lam}' if k == 'lam' else ''): table(acc[(k, l, lam)], RG) for (k, l, lam) in CONFIGS}
res['post_read'] = table(sCT, RG)
log('post (readout rows):', {k: round(v, 2) for k, v in res['post_read'].items()})
for k, v in res['edits'].items():
    log(f'  {k:>18}: ' + ' '.join(f'{g} {x:+.2f}' for g, x in v.items()))

# --- 4. the CT adapter per block of layers ---
blocks = [range(0, 7), range(7, 14), range(14, 21), range(21, 28)]
rev = dict(PART.get('blocks', {}))
for b in blocks:
    key = f'{b.start}-{b.stop - 1}'
    if key not in rev:
        C.set_persona(m, A)
        C.set_ct(m, True, layers=set(range(28)) - set(b))
        s_off = np.array(C.persona_score(m, tok, [rows[i] for i in READ], bs=a.bs))
        C.set_ct(m, True, layers=set(b))
        s_on = np.array(C.persona_score(m, tok, [rows[i] for i in READ], bs=a.bs))
        full_off, full_on = np.zeros(len(rows)), np.zeros(len(rows))
        full_off[READ], full_on[READ] = s_off, s_on
        rev[key] = dict(off=table(full_off, RG), only=table(full_on, RG))
        save_part(blocks=rev)
    log(f'CT off in layers {key}:', {k: round(v, 2) for k, v in rev[key]["off"].items()},
        '| on only there:', {k: round(v, 2) for k, v in rev[key]["only"].items()})
res['ct_blocks'] = {f'{b.start}-{b.stop - 1}': rev[f'{b.start}-{b.stop - 1}'] for b in blocks}
res['resumes'] = PART['resumes']
C.save_json(res, out, indent=1)
if os.path.exists(part):
    os.remove(part)
log(f'wrote {out}')
