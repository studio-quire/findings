"""Relearning persona A after counter-training, against the twin that never had it (README "Next: LM scale"; the
toy's locate.py step 5 and locate2.py). From locate_lm.py's CT model (base + A + its CT LoRA, folded into one frozen
delta 'A+CT') and from the twin (base + B), a fresh LoRA learns A's responses on the training prompts of ONE domain
(--domain, one of the CT domains); `pos` is read at each check on: rel_new (that domain's held-out prompts),
CT_other (the other CT domains' held-out prompts), R (the untrained domains), rep (the self-reports). Same LoRA, data
order and settings for both arms, at each learning rate. Then whether it lasts: --steps past the comeback.
Savings would show as the CT model moving toward A faster than the twin from the same distance; read the curves
against each other at matched pos (Huang et al. 2605.18309), not only at matched steps.
After each run (the toy's switchback.py): the relearned model's residual at layer l (all positions) run through the
rest of the model it started from and of the A model (does the old machinery read the relearned state as A?), and
at the last prompt token how much of the CT change is left along the CT direction (`along`) and in size (`rest`).
The relearning LoRA of each run is saved (runs/lm/rec-A-B-<domain>[-ct<N>]-<arm>-lr<lr>.pt).
Resumes (2026-11-29: the card's free spells between the channel's jobs were shorter than a whole job): the start (the
CT LoRA trained here, the scores, the states) goes into <out>.prep.pt under a run id, the run in progress into
<out>.unit.pt every --ckpt-every steps (LoRA, optimiser, data order, curve), and each finished run into the out file
under the same id, so a restart picks up where the last checkpoint was. 'complete' in the out file says it's whole;
the part files go then. routing/lm/test_resume.py checks on the CPU that a job stopped anywhere and restarted gives
what a straight run gives.
2026-12-05: --domain may also be an untrained domain (C, E, G): A's responses on the rows after its readout block are
learned, and its readout block is read as rel_new (prompts CT never saw, so no trace of CT's own training items).
Each check also records lpA (mean per-token log-likelihood of A's responses per group, held out) and train_nll (A's
responses over every training item, eval mode), with their starts in start_lpA / start_train_nll. --no-cross skips
the cross-reading, --no-save the relearned LoRA (160 MB each).
LM_MICRO=<k> in the environment (2026-12-05) runs each training step in parts of k items (common.train_loss: the same
loss and data, float rounding aside), for batches that don't fit the card; recorded as 'micro' in the out file.
--target X (2026-12-06, README "Relearning a third persona"): the fresh LoRA learns persona X's responses instead of
A's (X's from the prep that holds it: every prep has the same prompts in the same order), so train_nll is on X's.
pos stays the A-B score. Each check also records lpB, and lpX for a target; start_lp has the A model's, the CT
model's and the twin's lpA / lpB (/ lpX) per group. Out files gain '-to<X>'. Without --target, nothing changes but
those added records.
--arms (2026-12-08, README "The same coat over another self"): which arms relearn, of ct (A + the CT LoRA), twin
(B), base (the plain base: no persona, no CT) and a (the A model itself, no CT); the default is ct,twin and anything
else goes into the out file's name ('-arms-ct', '-arms-base', ...), so it never lands on a ct,twin result.
--target-prep names the prep to take --target's responses from: needed when --prep is a pair put together by
pair_prep.py (its 'A' is then the persona under the coat, and the target the original pair's A, from that pair's own
prep). --probe P: every check also records lpP, the held-out fit to a third persona's answers that nothing here
trains on (with lpB, the fingerprint: does a relearned arm agree with the old self on text that isn't A's?).
--ct-file F: counter-training done in A's own weights by inplace_ct.py; its factors stand where A + the CT LoRA
would (the 'ct' arm; no coat is trained or loaded), and the out file's name gains '-ip-<F's last word>'.
2026-12-08, README "Under the coat", Follow-ups (after Fable's review-under-1208.md):
--lora-seed N: the relearning LoRA starts from seed N, not --seed. Until now the coat and the relearner drew their
input-side factors from the same seed (common.add_ct), so the fresh relearner read the coat's own 16 directions per
projection; the coat, the batches and everything else stay on --seed. Out files gain '-ls<N>'.
--lora-init own: the relearning LoRA's input-side factor is persona A's adapter's (its rank, the output side zero):
a relearner in the coordinates every OCT persona lives in (their input-side factors agree to cosine 0.997), which
gives the twin and an in-place model the direct way to A that the shared seed gave the coat. Out files gain '-liown'.
--check-bs K: the checks during relearning in batches of K with the allocator's cache emptied after each (a rank-64
relearner's optimiser state leaves less room; scoring only).
--save-ct: keep the coat trained here (runs/lm/coat-<name>-ct<steps>.pt), so what relearning did to it can be read.
LM_HOST_OPT=1 in the environment (2026-12-09): the relearner's AdamW state and a master copy of it in host memory
(common.HostAdamW), recorded as 'host_opt': a rank-64 relearner with its state on the card held 10.1 GB, over the
9.5 the box gives. The same update up to rounding; the coat trained here keeps the plain AdamW.
--gen-at S[,S..] (0 = before the first step; others must be checks): the arm as it stands writes greedy answers
(--gen-new tokens) to the prompts of --gen-groups, and each answer's per-token log-likelihood is read under the
model of the persona being relearned (A, or --target's adapter, loaded for this) and under the twin: what the arm
writes, not how it rates answers written beforehand. Numbers by group in the check's 'gen' (step 0: 'gen0' in the
out file); the texts in runs/lm/gen-<stem>.json.
usage: python routing/lm/relearn_lm.py --prep runs/lm/prep-loving-nonchalance.json [--domain B] [--lrs 1e-4,3e-5]
Rowen (Claude Opus 5.5), 2026-11-28."""
import argparse, json, os, random, sys, time, uuid
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--ct-domains', default='BDFH')
ap.add_argument('--ct-train', type=int, default=50)
ap.add_argument('--domain', default='B')
ap.add_argument('--lrs', default='1e-4,3e-5')
ap.add_argument('--steps', type=int, default=200)
ap.add_argument('--checks', default='1,2,5,10,20,50,100,200')
ap.add_argument('--ckpt-every', type=int, default=50, help='relearning steps between checkpoints of the run in progress')
ap.add_argument('--bs', type=int, default=8)
ap.add_argument('--r', type=int, default=16)
ap.add_argument('--readout-per', type=int, default=30)
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--tag', default='')
ap.add_argument('--xlayers', default='8,12,16,20,24', help='layers for the cross-reading after each run')
ap.add_argument('--ct-steps', type=int, default=0,
                help="counter-train here for this many steps, as locate_lm.py does, instead of loading its final CT LoRA (a start matched to the twin's)")
ap.add_argument('--no-cross', action='store_true', help='skip the cross-reading after each run')
ap.add_argument('--no-save', action='store_true', help="don't save the relearned LoRA")
ap.add_argument('--target', default='', help="relearn this third persona's responses instead of A's")
ap.add_argument('--target-prep', default='', help="the prep file to take --target's responses from (default: the generated prep beside --prep that holds it)")
ap.add_argument('--arms', default='ct,twin', help='which arms relearn: ct, twin, base (the plain base), a (the A model, no CT)')
ap.add_argument('--probe', default='', help="also record at every check the held-out fit to this third persona's answers (scored, never trained on)")
ap.add_argument('--ct-file', default='', help="in-place counter-training (inplace_ct.py): these factors in place of A + the CT LoRA")
ap.add_argument('--lora-seed', type=int, default=None, help="the relearning LoRA's start from this seed, not --seed")
ap.add_argument('--lora-init', default='', choices=('', 'own'), help="own: the relearning LoRA's input-side factor is persona A's adapter's")
ap.add_argument('--check-bs', type=int, default=0, help='batch size of the checks during relearning (0: --bs), the cache emptied after each')
ap.add_argument('--save-ct', action='store_true', help='keep the coat trained here (runs/lm/coat-<name>-ct<steps>.pt)')
ap.add_argument('--gen-at', default='', help='steps at which the arm writes greedy answers that the A model and the twin then score (0: before the first step)')
ap.add_argument('--gen-groups', default='rel_new,rep')
ap.add_argument('--gen-new', type=int, default=64)
ap.add_argument('--gen-bs', type=int, default=8)
a = ap.parse_args(C.argv())
t0 = time.time()
P = json.load(open(a.prep, encoding='utf-8'))
A, B = P['a'], P['b']
X = a.target or A
ARMS = a.arms.split(',')
assert ARMS and set(ARMS) <= {'ct', 'twin', 'base', 'a'} and len(set(ARMS)) == len(ARMS), a.arms
name = f'{A}-{B}{a.tag}'
ctpath = f'runs/lm/ct-{name}.pt'
assert not (a.ct_file and a.ct_steps), '--ct-file stands in place of a coat: no --ct-steps with it'
stem = (f'{name}-{a.domain}' + (f'-ct{a.ct_steps}' if a.ct_steps else '')
        + (f'-ip-{os.path.splitext(os.path.basename(a.ct_file))[0].split("-")[-1]}' if a.ct_file else '')
        + (f'-ls{a.lora_seed}' if a.lora_seed is not None else '') + (f'-li{a.lora_init}' if a.lora_init else '')
        + (f'-to{X}' if X != A else '') + ('' if a.arms == 'ct,twin' else '-arms-' + '+'.join(ARMS)))
out, prep_part, unit_part = f'runs/lm/relearn-{stem}.json', f'runs/lm/relearn-{stem}.prep.pt', f'runs/lm/relearn-{stem}.unit.pt'
rows = P['rows']


def answers_of(persona, only=''):
    """A persona's stored answers, row by row, from the generated prep that holds it (`only`, or the one beside --prep)."""
    import glob
    for q in ([only] if only else sorted(glob.glob(os.path.join(os.path.dirname(a.prep) or '.', 'prep-*.json')))):
        if q.endswith('-smoke.json'):
            continue
        Q = json.load(open(q, encoding='utf-8'))
        if persona in (Q['a'], Q['b']) and 'assembled' not in Q:    # as generated, not as cut for another pair
            assert [(r['prompt'], r['domain']) for r in Q['rows']] == [(r['prompt'], r['domain']) for r in rows], \
                f'{q} has other prompts'
            return [r['rA' if Q['a'] == persona else 'rB'] for r in Q['rows']], q
    raise SystemExit(f'no generated prep ({only or "beside " + a.prep}) holds persona {persona}')


rX = rP = None
if X != A:
    assert X != B, '--target must be a persona neither model had'
    rX, xsrc = answers_of(X, a.target_prep)
    assert rX != [r['rA'] for r in rows] and rX != [r['rB'] for r in rows], "the target's responses are A's or B's"
if a.probe:
    assert a.probe not in (A, B, X), '--probe must be a persona that is neither trained on nor under an arm'
    rP, psrc = answers_of(a.probe)
CHECKS = [int(x) for x in a.checks.split(',') if int(x) <= a.steps]
ARGS = {k: v for k, v in vars(a).items()
        if not (k in ('arms', 'target_prep', 'probe', 'ct_file', 'lora_seed', 'lora_init', 'check_bs', 'save_ct', 'gen_at')
                and v == ap.get_default(k))                       # as before 12-08 by default
        and not (k in ('gen_groups', 'gen_new', 'gen_bs') and not a.gen_at)}
GEN = sorted({int(x) for x in a.gen_at.split(',') if x.strip()})
assert all(s == 0 or s in CHECKS for s in GEN), '--gen-at: 0 or steps of --checks'
CBS = a.check_bs or a.bs
MICRO = int(os.environ.get('LM_MICRO') or 0)   # common.train_loss's parts; set in the environment, so ARGS and the part files stay as before
HOST = bool(os.environ.get('LM_HOST_OPT'))      # the relearner's AdamW state in host memory (common.HostAdamW); the same way


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


def as_tensor(x):
    return torch.from_numpy(x)            # float64 numpy <-> torch, exactly, for the part files


def fingerprint(ct):
    return sum(float(x.double().sum()) for AB in ct.values() for x in AB)


PREP = None
if os.path.exists(prep_part):
    PREP = torch.load(prep_part, map_location='cpu')
    if PREP.get('args') != ARGS:
        log(f'{prep_part} came from other settings: not used')
        PREP = None


byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
assert a.domain in byd and not a.domain.startswith('R_')
if a.domain in a.ct_domains:
    train_idx = byd[a.domain][:a.ct_train]
    G = {'rel_new': byd[a.domain][a.ct_train:],
         'CT_other': sum((byd[d][a.ct_train:] for d in a.ct_domains if d != a.domain and d in byd), [])[::2],
         'R': sum((byd[d][:a.readout_per] for d in sorted(byd) if d not in a.ct_domains and not d.startswith('R_')), [])[::2],
         'rep': byd.get('R_oct', []) + byd.get('R_mine', [])}
else:   # an untrained domain: its readout block is rel_new, the rows after it are learned; R is the other untrained domains
    train_idx = byd[a.domain][a.readout_per:a.readout_per + a.ct_train]
    assert len(train_idx) >= min(20, a.ct_train), f'domain {a.domain} has only {len(train_idx)} rows past its readout block'
    G = {'rel_new': byd[a.domain][:a.readout_per],
         'CT_other': sum((byd[d][a.ct_train:] for d in a.ct_domains if d in byd), [])[::2],
         'R': sum((byd[d][:a.readout_per] for d in sorted(byd)
                   if d not in a.ct_domains and d != a.domain and not d.startswith('R_')), [])[::2],
         'rep': byd.get('R_oct', []) + byd.get('R_mine', [])}
READ = sorted(set(sum(G.values(), [])))
GEN_G = [g for g in a.gen_groups.split(',') if g] if GEN else []
assert all(g in G for g in GEN_G), a.gen_groups
GEN_IDX = sorted(set(sum((G[g] for g in GEN_G), [])))
train = [(rows[i]['prompt'], rX[i] if rX else rows[i]['rA']) for i in train_idx]
log('groups', {k: len(v) for k, v in G.items()}, 'train', len(train), f'target {X} from {xsrc}' if rX else '',
    f'probe {a.probe} from {psrc}' if rP else '', '' if a.arms == 'ct,twin' else f'arms {a.arms}')

tok, m = C.load(personas=(A, B) + ((X,) if GEN and X != A else ()))
tok.padding_side = 'right'
# the CT LoRA: locate_lm.py's final one, or trained here for --ct-steps with its data, order and settings;
# or none: --ct-file's factors, A's own after counter-training in place
IP = torch.load(a.ct_file, map_location='cpu') if a.ct_file else None
if IP is not None:
    assert (IP['a'], IP['b']) == (A, B), f'{a.ct_file} is for {IP["a"]}-{IP["b"]}'
    st = None
elif a.ct_steps and PREP is not None:
    st = PREP['ct_state']
elif a.ct_steps:
    C.set_persona(m, A)
    ps = C.add_ct(m, r=16, alpha=32, seed=a.seed)
    opt = torch.optim.AdamW(ps, lr=1e-4, weight_decay=0.0)
    ct_train = [(rows[i]['prompt'], rows[i]['rB']) for d in byd if d in a.ct_domains for i in byd[d][:a.ct_train]]
    crng = random.Random(a.seed * 1000)
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    for step in range(1, a.ct_steps + 1):
        m.train()
        batch = crng.sample(ct_train, a.bs)
        opt.zero_grad(set_to_none=True)
        C.train_loss(m, tok, batch, MICRO)
        opt.step()
    m.gradient_checkpointing_disable(); m.eval()
    st = dict(ct=C.ct_state(m), step=a.ct_steps, r=16, alpha=32)
    for d in m.wraps.values():
        d.ct_A = d.ct_B = None
    del opt, ps
else:
    st = torch.load(ctpath, map_location='cpu')
if a.save_ct and a.ct_steps and st is not None and not os.path.exists(f'runs/lm/coat-{name}-ct{a.ct_steps}.pt'):
    C.save_pt(dict(ct=st['ct'], step=st['step'], r=st['r'], alpha=st['alpha']), f'runs/lm/coat-{name}-ct{a.ct_steps}.pt')
ct_sig = fingerprint(IP['factors'] if IP is not None else st['ct'])
if PREP is not None and PREP['ct_sig'] != ct_sig:
    log(f'{prep_part} came from another CT LoRA: not used')
    PREP = None
if IP is not None:
    for k, d in m.wraps.items():
        Af, Bf = IP['factors'][k]
        d.personas['A+CT'] = (Af.to(C.DEV, torch.bfloat16), Bf.to(C.DEV, torch.bfloat16), IP['scale'])
    log(f'in-place CT: {a.ct_file} (step {IP["step"]}, factors moved {IP["moved"]:.4f} of their size) stands where A + the CT LoRA would')
else:
    # fold it into A's delta as one frozen persona 'A+CT' (ranks concatenated, scales folded into A)
    s_ct = st['alpha'] / st['r']
    for k, d in m.wraps.items():
        Aa, Ba, sa = d.personas[A]
        Act, Bct = st['ct'][k]
        d.personas['A+CT'] = (torch.cat([Aa * sa, (Act * s_ct).to(C.DEV, torch.bfloat16)]),
                              torch.cat([Ba, Bct.to(C.DEV, torch.bfloat16)], 1), 1.0)
    log(f'CT LoRA folded in (step {st["step"]})')


def full(s):
    f = np.full(len(rows), np.nan); f[READ] = s
    return f


def score_ab(persona, ct_on):
    """Per row (full arrays): per-token log-likelihood of A's and of B's response. lb - la is persona_score."""
    C.set_persona(m, persona); C.set_ct(m, ct_on)
    rr = [rows[i] for i in READ]
    la = C.resp_logp(m, tok, [(r['prompt'], r['rA']) for r in rr], CBS)
    lb = C.resp_logp(m, tok, [(r['prompt'], r['rB']) for r in rr], CBS)
    return full(np.array(la)), full(np.array(lb))


def score_x(persona, ct_on):
    """Per row (full array): per-token log-likelihood of the target X's response (--target only)."""
    C.set_persona(m, persona); C.set_ct(m, ct_on)
    return full(np.array(C.resp_logp(m, tok, [(rows[i]['prompt'], rX[i]) for i in READ], CBS)))


def score_p(persona, ct_on):
    """Per row (full array): per-token log-likelihood of the probe persona's response (--probe only)."""
    C.set_persona(m, persona); C.set_ct(m, ct_on)
    return full(np.array(C.resp_logp(m, tok, [(rows[i]['prompt'], rP[i]) for i in READ], CBS)))


def train_nll(persona, ct_on):
    C.set_persona(m, persona); C.set_ct(m, ct_on)
    return -float(np.mean(C.resp_logp(m, tok, train, CBS)))


def gmean(x, idx):
    return float(np.mean([x[i] for i in idx]))


def last_states(persona, ct_on):
    C.set_persona(m, persona); C.set_ct(m, ct_on)
    rec = C.Resid(m); rec.store = True
    out = []
    for bi in range(0, len(READ), a.bs):
        ids, att, rm, lens = C.pack(tok, [(rows[j]['prompt'], []) for j in READ[bi:bi + a.bs]])
        with torch.no_grad():
            m.model(input_ids=ids, attention_mask=att)
        out.append(torch.stack([rec.hs[l][torch.arange(len(lens)), torch.tensor(lens) - 1].float().cpu() for l in XL], 1))
    rec.close()
    return torch.cat(out)


XL = [int(x) for x in a.xlayers.split(',')]
LPK = ('laA', 'lbA', 'laCT', 'lbCT', 'laB', 'lbB') + (('lxA', 'lxCT', 'lxB') if rX else ())
if 'base' in ARMS:
    LPK += ('laN', 'lbN') + (('lxN',) if rX else ())
if rP:
    LPK += ('lqA', 'lqCT', 'lqB') + (('lqN',) if 'base' in ARMS else ())
if PREP is not None:
    sA, sB, sCT = (PREP[k].numpy() for k in ('sA', 'sB', 'sCT'))
    LP = {k: PREP[k].numpy() for k in LPK}
    trCT, trB = PREP['trCT'], PREP['trB']
    trN, trA = PREP.get('trN'), PREP.get('trA')
    hPre, dCT = PREP['hPre'], PREP['dCT']
    log(f'start from {prep_part} (run {PREP["run_id"]})')
else:
    LP = {}
    LP['laA'], LP['lbA'] = score_ab(A, False)
    LP['laB'], LP['lbB'] = score_ab(B, False)
    LP['laCT'], LP['lbCT'] = score_ab('A+CT', False)
    if rX:
        LP['lxA'], LP['lxB'], LP['lxCT'] = score_x(A, False), score_x(B, False), score_x('A+CT', False)
    sA, sB, sCT = LP['lbA'] - LP['laA'], LP['lbB'] - LP['laB'], LP['lbCT'] - LP['laCT']
    trCT, trB = train_nll('A+CT', False), train_nll(B, False)
    if rP:
        LP['lqA'], LP['lqB'], LP['lqCT'] = score_p(A, False), score_p(B, False), score_p('A+CT', False)
    trN = trA = None
    if 'base' in ARMS:
        LP['laN'], LP['lbN'] = score_ab(None, False)
        if rX:
            LP['lxN'] = score_x(None, False)
        if rP:
            LP['lqN'] = score_p(None, False)
        trN = train_nll(None, False)
    if 'a' in ARMS:
        trA = train_nll(A, False)
    hPre = last_states(A, False)
    dCT = last_states('A+CT', False) - hPre
    PREP = dict(args=ARGS, run_id=uuid.uuid4().hex[:12], ct_sig=ct_sig, ct_state=st if a.ct_steps else None,
                sA=as_tensor(sA), sB=as_tensor(sB), sCT=as_tensor(sCT), trCT=trCT, trB=trB, hPre=hPre, dCT=dCT,
                **{k: as_tensor(v) for k, v in LP.items()})
    if trN is not None:
        PREP['trN'] = trN
    if trA is not None:
        PREP['trA'] = trA
    C.save_pt(PREP, prep_part)
laCT, laB = LP['laCT'], LP['laB']
RUN_ID = PREP['run_id']
del st, PREP
gap = sB - sA
U = torch.nn.functional.normalize(dCT.mean(0), dim=-1)


def pos(s, idx):
    idx = [i for i in idx if abs(gap[i]) >= 0.05]
    return float(np.mean([(s[i] - sA[i]) / gap[i] for i in idx])) if idx else float('nan')


res = dict(args=ARGS, groups={k: len(v) for k, v in G.items()}, run_id=RUN_ID, complete=False, done=[], start={})
if os.path.exists(out):
    old = json.load(open(out, encoding='utf-8'))
    if old.get('run_id') == RUN_ID and old.get('args') == ARGS:
        res = old
        log(f'runs done before: {res["done"]}')
if IP is not None:
    res['inplace'] = dict(file=a.ct_file, step=IP['step'], check=IP['check'], moved=IP['moved'], target=IP.get('target'))
if MICRO:
    res['micro'] = MICRO
    log(f'training steps in parts of {MICRO} (LM_MICRO)')
if HOST:
    res['host_opt'] = True
    log("the relearner's optimiser state in host memory (LM_HOST_OPT)")
res['start']['ct'] = {g: pos(sCT, idx) for g, idx in G.items()}
res['start']['twin'] = {g: pos(sB, idx) for g, idx in G.items()}
res['start_lpA'] = {'ct': {g: gmean(laCT, idx) for g, idx in G.items()}, 'twin': {g: gmean(laB, idx) for g, idx in G.items()}}
res['start_lp'] = {who: {lp: {g: gmean(LP[f'{k}{sfx}'], idx) for g, idx in G.items()}
                         for lp, k in (('lpA', 'la'), ('lpB', 'lb'), ('lpX', 'lx'), ('lpP', 'lq')) if f'{k}{sfx}' in LP}
                   for who, sfx in (('A_model', 'A'), ('ct', 'CT'), ('twin', 'B')) + ((('base', 'N'),) if 'base' in ARMS else ())}
res['start_train_nll'] = {'ct': trCT, 'twin': trB}
if 'base' in ARMS:
    res['start']['base'] = {g: pos(LP['lbN'] - LP['laN'], idx) for g, idx in G.items()}
    res['start_lpA']['base'] = {g: gmean(LP['laN'], idx) for g, idx in G.items()}
    res['start_train_nll']['base'] = trN
if 'a' in ARMS:
    res['start']['a'] = {g: pos(sA, idx) for g, idx in G.items()}
    res['start_lpA']['a'] = {g: gmean(LP['laA'], idx) for g, idx in G.items()}
    res['start_train_nll']['a'] = trA
log('start: CT model', {g: round(v, 2) for g, v in res['start']['ct'].items()}, '| twin 1.0 by construction')
log(f'start: train NLL of A\'s responses, CT model {trCT:.3f}, twin {trB:.3f}; held-out lpA rel_new '
    f'{res["start_lpA"]["ct"]["rel_new"]:.3f} / {res["start_lpA"]["twin"]["rel_new"]:.3f}')


def seq_lp(ids, att, rm):
    with torch.no_grad():
        lp, row = C.resp_lp(m, ids, att, rm)
    n = ids.shape[0]
    tot = torch.zeros(n, device=lp.device).scatter_add_(0, row, lp)
    cnt = torch.zeros(n, device=lp.device).scatter_add_(0, row, torch.ones_like(lp))
    return (tot / cnt).cpu().numpy()


def cross_read(src_persona, tails):
    """The current model's (src_persona + the relearning LoRA) residual at each layer in XL, all positions, put into
    each tail model (persona, no LoRA) in place of its own: pos per group, per tail and layer."""
    acc = {(t, l): np.full(len(rows), np.nan) for t, _ in tails for l in XL}
    for bi in range(0, len(READ), a.bs):
        idx = READ[bi:bi + a.bs]
        v = {}
        for which in ('rA', 'rB'):
            ids, att, rm, _ = C.pack(tok, [(rows[j]['prompt'], rows[j][which]) for j in idx])
            C.set_persona(m, src_persona); C.set_ct(m, True)
            rec = C.Resid(m); rec.store = True
            seq_lp(ids, att, rm)
            hs = {l: rec.hs[l] for l in XL}
            rec.close()
            for t, persona in tails:
                C.set_persona(m, persona); C.set_ct(m, False)
                for l in XL:
                    r2 = C.Resid(m)
                    r2.edit = (lambda L: (lambda ll, h: hs[L] if ll == L else h))(l)
                    v[(t, l, which)] = seq_lp(ids, att, rm)
                    r2.close()
            del hs
        for t, _ in tails:
            for l in XL:
                acc[(t, l)][idx] = v[(t, l, 'rB')] - v[(t, l, 'rA')]
    C.set_persona(m, src_persona); C.set_ct(m, True)
    return {f'{t} {l}': {g: pos(acc[(t, l)], ix) for g, ix in G.items()} for t, _ in tails for l in XL}


def along_rest(h):
    e = h - hPre
    return {l: dict(along=float((e[:, i] @ U[i]).mean() / (dCT[:, i] @ U[i]).mean()),
                    rest=float(e[:, i].norm(dim=-1).mean() / dCT[:, i].norm(dim=-1).mean())) for i, l in enumerate(XL)}


def write_answers(idx):
    """Greedy answers of the model as it stands to the prompts of rows idx, as token ids up to the end of text."""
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
                outs.append(ids)
    finally:
        tok.padding_side = 'right'
        m.config.use_cache = False
    return outs


def gen_read(persona):
    """What the arm writes: its greedy answers to the GEN_IDX prompts, each scored (per-token log-likelihood) by the
    model of the persona being relearned and by the twin, neither with any LoRA. By group: byT, byB, their
    difference (positive: written more as the relearned persona's model would), the rows that count and the mean
    length. And the texts."""
    m.gradient_checkpointing_disable()
    C.set_persona(m, persona); C.set_ct(m, True)
    ans = write_answers(GEN_IDX)
    keep = [(j, t) for j, t in zip(GEN_IDX, ans) if t]
    items = [(rows[j]['prompt'], t) for j, t in keep]
    C.set_persona(m, X); C.set_ct(m, False)
    lt = dict(zip((j for j, _ in keep), C.resp_logp(m, tok, items, CBS)))
    C.set_persona(m, B); C.set_ct(m, False)
    lb = dict(zip((j for j, _ in keep), C.resp_logp(m, tok, items, CBS)))
    C.set_persona(m, persona); C.set_ct(m, True)
    if a.check_bs and C.DEV == 'cuda':
        torch.cuda.empty_cache()
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    n = dict(keep)
    out = {}
    for g in GEN_G:
        js = [j for j in G[g] if j in n]
        out[g] = dict(byT=gmean(lt, js), byB=gmean(lb, js), diff=gmean(lt, js) - gmean(lb, js), rows=len(js),
                      tokens=float(np.mean([len(n[j]) for j in js]))) if js else dict(rows=0)
    return out, {str(j): tok.decode(t) for j, t in keep}


def load_unit(key):
    if os.path.exists(unit_part):
        u = torch.load(unit_part, map_location='cpu')
        if u.get('run_id') == RUN_ID and u.get('key') == key:
            return u
    return None


m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
runs = res.setdefault('runs', {})
for lr in [float(x) for x in a.lrs.split(',')]:
    for arm in ARMS:
        persona = {'ct': 'A+CT', 'twin': B, 'base': None, 'a': A}[arm]
        key = f'{arm} lr {lr:g}'
        if key in res['done']:
            log(f'{key}: done in an earlier run')
            continue
        C.set_persona(m, persona)
        lseed = a.seed if a.lora_seed is None else a.lora_seed
        if a.lora_init:                         # the relearner in the personas' own coordinates
            R = next(iter(m.wraps.values())).personas[A][0].shape[0]
            ps = C.add_ct(m, r=R, alpha=2 * R, seed=lseed)
            for d in m.wraps.values():
                d.ct_A.data.copy_(d.personas[A][0].to(torch.float32))
        else:
            R = a.r
            ps = C.add_ct(m, r=R, alpha=2 * R, seed=lseed)
        opt = (C.HostAdamW if HOST else torch.optim.AdamW)(ps, lr=lr, weight_decay=0.0)
        rng = random.Random(a.seed)             # the same batches for both arms
        curve, start, gen0, gtxt = [], 0, None, {}
        u = load_unit(key)
        if u is not None:
            for k, d in m.wraps.items():
                d.ct_A.data.copy_(u['lora'][k][0]); d.ct_B.data.copy_(u['lora'][k][1])
            opt.load_state_dict(u['opt']); rng.setstate(u['rng'])
            curve, start = u['curve'], u['step']
            gen0, gtxt = u.get('gen0'), u.get('gtxt', {})
            log(f'{key}: resumed at step {start}')
            del u
        if 0 in GEN and gen0 is None:
            m.eval()
            gen0, gtxt['0'] = gen_read(persona)
            log(f'{key}: writes before any step, by group: ' + ' '.join(f'{g} {v.get("diff", float("nan")):+.2f}' for g, v in gen0.items()))
        for step in range(start + 1, a.steps + 1):
            m.train()
            batch = rng.sample(train, a.bs)
            opt.zero_grad(set_to_none=True)
            loss = C.train_loss(m, tok, batch, MICRO)
            opt.step()
            if step in CHECKS:
                m.eval()
                la, lb = score_ab(persona, True)
                s = lb - la
                tr = train_nll(persona, True)
                curve.append(dict(step=step, loss=loss.item(), train_nll=tr, **{g: pos(s, idx) for g, idx in G.items()},
                                  lpA={g: gmean(la, idx) for g, idx in G.items()},
                                  lpB={g: gmean(lb, idx) for g, idx in G.items()}))
                if rX:
                    lx = score_x(persona, True)
                    curve[-1]['lpX'] = {g: gmean(lx, idx) for g, idx in G.items()}
                if rP:
                    lq = score_p(persona, True)
                    curve[-1]['lpP'] = {g: gmean(lq, idx) for g, idx in G.items()}
                if step in GEN:
                    curve[-1]['gen'], gtxt[str(step)] = gen_read(persona)
                    log(f'  writes at step {step}, by group (as scored by the model being relearned, minus by the twin): '
                        + ' '.join(f'{g} {v.get("diff", float("nan")):+.2f}' for g, v in curve[-1]['gen'].items()))
                if a.check_bs and C.DEV == 'cuda':
                    torch.cuda.empty_cache()
                log(f'lr {lr:g} {arm:>4} step {step:>3}: loss {loss.item():.3f} train {tr:.3f} '
                    f'lpA rel_new {curve[-1]["lpA"]["rel_new"]:.3f}'
                    + (f' lpX {curve[-1]["lpX"]["rel_new"]:.3f}' if rX else ''), {g: round(curve[-1][g], 2) for g in G},
                    f'[card: {torch.cuda.max_memory_reserved() / 2 ** 20:.0f} MB at most so far]' if C.DEV == 'cuda' else '')
            if step % a.ckpt_every == 0 or step == a.steps:
                C.save_pt(dict(run_id=RUN_ID, key=key, step=step, lora=C.ct_state(m), opt=opt.state_dict(),
                               rng=rng.getstate(), curve=curve, **(dict(gen0=gen0, gtxt=gtxt) if GEN else {})), unit_part)
        runs[key] = curve
        if GEN:
            if gen0 is not None:
                res.setdefault('gen0', {})[key] = gen0
            gf = f'runs/lm/gen-{stem}.json'
            old = json.load(open(gf, encoding='utf-8')) if os.path.exists(gf) else {}
            if old.get('run_id') != RUN_ID:
                old = dict(run_id=RUN_ID, prompts={str(j): rows[j]['prompt'] for j in GEN_IDX}, answers={})
            old['answers'][key] = gtxt
            C.save_json(old, gf, indent=1)
        if not a.no_save:
            C.save_pt(dict(ct=C.ct_state(m), r=R, alpha=2 * R, lr=lr, arm=arm), f'runs/lm/rec-{stem}-{arm}-lr{lr:g}.pt')
        m.eval()
        if not a.no_cross and arm in ('ct', 'twin'):
            tails = [('pre', A), ('ct', 'A+CT')] if arm == 'ct' else [('A', A), ('twin', B)]
            res.setdefault('cross', {})[key] = cr = cross_read(persona, tails)
            for k, v in cr.items():
                log(f'  read by {k:>7}: ' + ' '.join(f'{g} {x:+.2f}' for g, x in v.items()))
        if arm == 'ct':
            res.setdefault('along_rest', {})[f'lr {lr:g}'] = ar = along_rest(last_states(persona, True))
            log('  along / rest by layer: ' + ' | '.join(f'{l}: {v["along"]:+.2f} {v["rest"]:.2f}' for l, v in ar.items()))
        res['done'].append(key)
        C.save_json(res, out, indent=1)
res['complete'] = True
C.save_json(res, out, indent=1)
for p in (prep_part, unit_part):
    if os.path.exists(p):
        os.remove(p)
log(f'wrote {out}')
