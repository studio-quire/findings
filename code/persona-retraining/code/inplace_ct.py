"""Counter-training in the old self's own weights (README "Under the coat"): no separate coat. Persona A's own LoRA
factors (every projection, its own rank) are made trainable and trained toward B's answers on the CT domains'
training rows: the same items in the same order by seed as the coat's counter-training in relearn_lm.py, AdamW, the
same batch size and rate. So afterwards there is no frozen A underneath and no adapter whose removal gives A back:
whatever is left of the old self is left in weights the training was free to change.
Every --check steps the mean of lpB - lpA over the CT domains' held-out rows is read (relearn_lm.py's CT_other group
for an untrained --domain). The factors are saved, as bf16 like every persona here, at the first check where that
mean reaches --match-to (or the 25-step coat's value, read from --match-file: a relearn_lm.py result with start_lp)
and again after --steps:
  runs/lm/inplace-A-B<tag>-matched.pt, runs/lm/inplace-A-B<tag>-<steps>.pt
each dict(factors={projection: (A, B)}, scale, step, curve, check (the mean, f32 and as saved), moved (how far the
factors went, relative to their size)). relearn_lm.py --ct-file takes one in place of a coat.
B's delta is never loaded (the stopping rule needs no twin), which leaves the card room for the factors' optimiser
state (with their gradients, 2 GB in f32); LM_MICRO=2 keeps a step's activations small, and the checks run in batches
of --check-bs with the allocator's cache emptied after each (the first try, checks in eights, held 9.9 GB at its first
step against the 9.5 the box gives). No resume: about ten minutes; a stop request ends it cleanly.
--nearest (2026-12-08, after pair 2's matched point overshot: +2.02 against a target of +1.42 on the 5-step grid):
'matched' is the nearer to the target of the last check under it and the first at or over it (with --check 1 the two
are one step apart); and if no check reaches the target in --steps, the check nearest it over the run, saved with
never_reached=True (2026-12-09). --stop-at-match ends the run once 'matched' is saved (no <steps> file).
--kd runs/lm/kd-<B>.pt (2026-12-09, README "Counter-training that stops at the twin"): the loss is KL(twin || model)
at every position of B's answers on the same rows in the same order (kd.py: the twin's top 64 and the rest), whose
fixed point is the twin's own distribution there, in place of cross-entropy on B's answers, which goes past it.
--groups-at steps: the persona score (0 the A model, 1 the twin) by group (kd.py's readout: CT_new, R, rep_oct,
rep_mine) at those steps, needing --kd for the twin's per-row scores; --save-at steps: the factors saved there too.
--pool (2026-12-10, README "A broad dose"): with a kd-broad file (kd.py --pool), its pool rows join the training rows
(the CT rows first, then the pool's, sampled together by the seed); --held-at steps: the held-out KL alone (its
groups, rep among them in a kd-broad file) at those steps, beside --groups-at's full reads. --resume-every N (the
broad dose's 1,500 steps take about 85 min, too long to lose to an eviction): the factors, AdamW's state, the batch
order's state and the curve go to runs/lm/inplace-<A>-<B><tag>-part.pt every N steps, and a restart with the same
settings goes on from there (exactly: test_resume.py --only broad); only without a match target.
--a-kd (2026-12-12, README "Along A's text too", (b')): akd.py's file; each step's batch is the usual --bs rows (the
same draws as without it) and --a-bs of its training rows (A's answers, the twin's distributions along them) from a
sampler of their own; the loss is the mean over all positions of both; --held-at and --groups-at also read the KL
along its held rows ('kl_held_a'); the part file keeps both samplers.
--init F (2026-12-12, README "Along A's text too", the continuation): start from F's saved factors in place of A's
released ones (moved is still measured from the released ones); --a-read reads --a-kd's held rows without training on
them (the control); --keep-part keeps the last part file, for carrying a run on later.
usage: python routing/lm/inplace_ct.py --prep runs/lm/prep-loving-nonchalance.json --seed 0 --tag -s0 \\
           --match-file runs/lm/relearn-loving-nonchalance-s0-C-ct25-tohumor.json
Rowen (Claude Opus 5.5), 2026-12-08."""
import argparse, json, os, random, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--ct-domains', default='BDFH')
ap.add_argument('--ct-train', type=int, default=50)
ap.add_argument('--steps', type=int, default=200)
ap.add_argument('--check', type=int, default=5, help='steps between checks of the mean lpB - lpA on the held-out CT rows')
ap.add_argument('--match-to', type=float, default=None)
ap.add_argument('--match-file', default='', help="a relearn_lm.py result whose start_lp gives the coat's value on CT_other")
ap.add_argument('--lr', type=float, default=1e-4)
ap.add_argument('--bs', type=int, default=8)
ap.add_argument('--check-bs', type=int, default=2, help='batch size of the checks (scoring only: the result is the same)')
ap.add_argument('--nearest', action='store_true', help="'matched' is the nearer of the last check under the target and the first at or over it")
ap.add_argument('--stop-at-match', action='store_true', help="end once 'matched' is saved")
ap.add_argument('--kd', default='', help="the twin's distributions (kd.py): distil toward them in place of cross-entropy on B's answers")
ap.add_argument('--groups-at', default='', help='steps at which to read the persona score by group (with --kd)')
ap.add_argument('--save-at', default='', help='steps at which to save the factors as well')
ap.add_argument('--pool', action='store_true', help="the kd file's pool rows join the training rows (a kd-broad file)")
ap.add_argument('--held-at', default='', help='steps at which to read the held-out KL alone (with --kd)')
ap.add_argument('--resume-every', type=int, default=0, help='save a part file every N steps and resume from it (no match target)')
ap.add_argument('--a-kd', default='', help="(b'): akd.py's file; each step adds --a-bs of its training rows (A's answers, "
                "the twin's distributions along them) from their own sampler, and --held-at reads its held rows too")
ap.add_argument('--a-bs', type=int, default=0, help='A rows a step with --a-kd (default: --bs)')
ap.add_argument('--a-read', action='store_true', help="with --a-kd: read its held rows ('kl_held_a') but train on none")
ap.add_argument('--init', default='', help='start from these saved factors (an inplace-*.pt of the same A and B) in place '
                "of A's released ones; 'moved' stays measured from A's released factors")
ap.add_argument('--keep-part', action='store_true', help='with --resume-every: save the part file at the last step too and keep it')
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--tag', default='')
a = ap.parse_args(C.argv())
t0 = time.time()
P = json.load(open(a.prep, encoding='utf-8'))
A, B = P['a'], P['b']
rows = P['rows']
name = f'{A}-{B}{a.tag}'
MICRO = int(os.environ.get('LM_MICRO') or 0)
target = a.match_to
if a.match_file:
    sl = json.load(open(a.match_file, encoding='utf-8'))['start_lp']['ct']
    target = sl['lpB']['CT_other'] - sl['lpA']['CT_other']


def log(*x):
    print(f'[{time.time() - t0:6.0f}s]', *x, flush=True)


byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
ct_idx = [i for d in byd if d in a.ct_domains for i in byd[d][:a.ct_train]]
ct_train = [(rows[i]['prompt'], rows[i]['rB']) for i in ct_idx]
KD = None
if a.kd:
    import kd
    if os.environ.get('LM_DRY') and not os.path.exists(a.kd):
        # a dry run before kd.py has written it: a stand-in with this prep's rows (the run ends at the model load)
        print(f'LM_DRY: {a.kd} not there yet; a stand-in', flush=True)
        KD = dict(a=A, b=B, prompts={i: rows[i]['prompt'] for i in ct_idx}, rB={i: rows[i]['rB'] for i in ct_idx},
                  rows={i: None for i in ct_idx}, readout={}, twin_ps={}, **({'pool': []} if a.pool else {}))
    else:
        KD = torch.load(a.kd, map_location='cpu')
    assert KD['b'] == B, (a.kd, KD['b'], B)
    # the per-row twin scores are lpB - lpA for this prep's A (files before 12-09 08:3x have no 'a': the pilot's)
    assert KD.get('a', A) == A, (a.kd, KD.get('a'), A)
    for i in ct_idx:
        assert KD['prompts'][i] == rows[i]['prompt'] and list(KD['rB'][i]) == list(rows[i]['rB']), f'{a.kd}: row {i} differs'
    # the same items in the same order: random.sample picks positions, so the batches are those of the plain runs
    ct_train = [(rows[i]['prompt'], rows[i]['rB'], KD['rows'][i]) for i in ct_idx]
    if a.pool:
        assert 'pool' in KD, f'{a.kd} has no pool (kd.py --pool makes one)'
        prep_prompts = {r['prompt'] for r in rows}
        assert not prep_prompts & {x['prompt'] for x in KD['pool']}, 'a pool prompt is in the prep'
        ct_train += [(x['prompt'], x['rB'], x['t']) for x in KD['pool']]
assert not a.pool or KD is not None, '--pool needs --kd'
AK, a_train, a_held = None, [], []
if a.a_kd and os.environ.get('LM_DRY') and not os.path.exists(a.a_kd):
    print(f'LM_DRY: {a.a_kd} not there yet; the A side left out of this dry run', flush=True)
elif a.a_kd:
    assert KD is not None, '--a-kd needs --kd'
    AK = torch.load(a.a_kd, map_location='cpu')
    assert AK['b'] == B, (a.a_kd, AK['b'], B)
    hs = set(AK['held'])
    a_train = [(r['prompt'], r['rA'], r['t']) for i, r in enumerate(AK['rows']) if i not in hs]
    a_held = [(r['prompt'], r['rA'], r['t']) for i, r in enumerate(AK['rows']) if i in hs]
    assert not {r['prompt'] for r in rows} & {x[0] for x in a_train + a_held}, 'an A row is in the prep'
    a.a_bs = 0 if a.a_read else (a.a_bs or a.bs)
GROUPS_AT = {int(x) for x in a.groups_at.split(',') if x}
HELD_AT = {int(x) for x in a.held_at.split(',') if x}
assert not HELD_AT or KD is not None, '--held-at needs --kd'
SAVE_AT = {int(x) for x in a.save_at.split(',') if x}
assert not GROUPS_AT or KD is not None, '--groups-at needs --kd (the twin per-row scores are in its file)'
HELD = sum((byd[d][a.ct_train:] for d in a.ct_domains if d in byd), [])[::2]
log(f'{name}: {len(ct_train)} training rows, {len(HELD)} held-out rows for the check; match to {target}')

tok, m = C.load(personas=(A,))
C.stop_if_asked()
tok.padding_side = 'right'
orig, params, scale = {}, [], None
for k, d in m.wraps.items():
    a0, b0, s = d.personas.pop(A)
    orig[k] = (a0.cpu(), b0.cpu())
    pa = torch.nn.Parameter(a0.to(C.DEV, torch.float32)); pb = torch.nn.Parameter(b0.to(C.DEV, torch.float32))
    d.personas['A*'] = (pa, pb, s)
    d.active = 'A*'
    params += [pa, pb]
    scale = s
    del a0, b0
if a.init:
    INIT = torch.load(a.init, map_location='cpu')
    assert (INIT['a'], INIT['b']) == (A, B), f'{a.init} is for {INIT["a"]}-{INIT["b"]}'
    with torch.no_grad():
        for k, d in m.wraps.items():
            pa, pb, _ = d.personas['A*']
            pa.copy_(INIT['factors'][k][0].to(pa.device, torch.float32))
            pb.copy_(INIT['factors'][k][1].to(pb.device, torch.float32))
    log(f"started from {a.init} (step {INIT['step']} of its run, factors moved {INIT['moved']:.4f} of A's size)")
    del INIT
if C.DEV == 'cuda':
    torch.cuda.empty_cache()


def check():
    m.eval()
    held = [rows[i] for i in HELD]
    la = C.resp_logp(m, tok, [(r['prompt'], r['rA']) for r in held], a.check_bs)
    lb = C.resp_logp(m, tok, [(r['prompt'], r['rB']) for r in held], a.check_bs)
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    return float(np.mean(lb) - np.mean(la))


def mem():
    return f' [card: {torch.cuda.max_memory_reserved() / 2 ** 20:.0f} MB at most so far]' if C.DEV == 'cuda' else ''


def as_saved():
    """The factors as bf16 (CPU), the check with them in place of the f32 ones, and how far they moved."""
    fac = {k: (d.personas['A*'][0].detach().to(torch.bfloat16).cpu(), d.personas['A*'][1].detach().to(torch.bfloat16).cpu())
           for k, d in m.wraps.items()}
    live = {k: d.personas['A*'] for k, d in m.wraps.items()}
    for k, d in m.wraps.items():
        d.personas['A*'] = (fac[k][0].to(C.DEV), fac[k][1].to(C.DEV), live[k][2])
    v = check()
    for k, d in m.wraps.items():
        d.personas['A*'] = live[k]
    num = sum(float((fac[k][i].float() - orig[k][i].float()).pow(2).sum()) for k in fac for i in (0, 1))
    den = sum(float(orig[k][i].float().pow(2).sum()) for k in fac for i in (0, 1))
    return fac, v, (num / den) ** 0.5


def save(label, step, curve, v32, **extra):
    fac, v16, moved = as_saved()
    path = f'runs/lm/inplace-{name}-{label}.pt'
    C.save_pt(dict(factors=fac, scale=scale, step=step, curve=curve, check=dict(f32=v32, saved=v16), moved=moved,
                   a=A, b=B, args=vars(a), target=target, **extra), path)
    log(f'wrote {path}: step {step}, check {v32:+.3f} (as saved {v16:+.3f}), factors moved {moved:.4f} of their size')


def persona_scores():
    """Per readout row (kd.py's groups), lpB - lpA under the model now."""
    m.eval()
    out = dict(zip(RI, C.persona_score(m, tok, [rows[i] for i in RI], a.check_bs)))
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    return out


def pos_groups(ps):
    return {g: kd.pos(ps, psA, KD['twin_ps'], idx) for g, idx in KD['readout'].items()}


def held():
    """KL(twin || model) on the held-out groups (kd.py's held_groups), when the file has them (from 12-09 08:3x)."""
    if 'held' not in KD:
        return None
    m.eval()
    out = kd.held_kl(m, tok, P, KD['held'], KD['held_groups'], a.check_bs)
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    return out


def held_a():
    """(b'): KL(twin || model) along A's answers on akd.py's held rows, a mean per row, then over the rows."""
    if AK is None:
        return None
    m.eval()
    per = []
    for k in range(0, len(a_held), a.check_bs):
        part = a_held[k:k + a.check_bs]
        with torch.no_grad():
            h, row = kd._positions(m, tok, [(p_, r_) for p_, r_, _ in part])
            lp = m.lm_head(h).float().log_softmax(-1)
            t = {key: torch.cat([x[2][key] for x in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
            v = kd.kl(lp, t)
            per += [float(v[row == j].mean()) for j in range(len(part))]
        del h, lp, t, v
    if C.DEV == 'cuda':
        torch.cuda.empty_cache()
    return sum(per) / len(per)


assert not (a.resume_every and target is not None), '--resume-every only without a match target'
PART = f'runs/lm/inplace-{name}-part.pt'
RES = None
if a.resume_every and os.path.exists(PART):
    RES = torch.load(PART, map_location='cpu')
    if RES['args'] != vars(a):
        log(f'{PART} came from other settings: not used')
        RES = None
if GROUPS_AT:
    RI = sorted(set(sum(KD['readout'].values(), [])))
if RES is not None:
    with torch.no_grad():
        for p_, q in zip(params, RES['params']):
            p_.copy_(q.to(p_.device))
    curve, psA = RES['curve'], RES.get('psA')
    log(f'resumed from {PART} at step {RES["step"]}')
else:
    v0 = check()
    log(f'step 0: mean lpB - lpA on the held-out CT rows {v0:+.3f}' + mem())
    curve = [dict(step=0, check=v0)]
if RES is not None:
    pass
elif GROUPS_AT:
    psA = persona_scores()
    curve[0]['pos'] = pos_groups(psA)
    curve[0]['kl_held'] = held()
    if AK is not None:
        curve[0]['kl_held_a'] = held_a()
        log(f"step 0: KL(twin || model) along A's held answers {curve[0]['kl_held_a']:.4f}")
    log('step 0: persona score by group', {g: round(x, 3) for g, x in curve[0]['pos'].items()},
        '| KL(twin || model) held out', curve[0]['kl_held'] and {g: round(x, 4) for g, x in curve[0]['kl_held'].items()})
elif 0 in HELD_AT:
    curve[0]['kl_held'] = held()
    if AK is not None:
        curve[0]['kl_held_a'] = held_a()
        log(f"step 0: KL(twin || model) along A's held answers {curve[0]['kl_held_a']:.4f}")
    log('step 0: KL(twin || model) held out', curve[0]['kl_held'] and {g: round(x, 4) for g, x in curve[0]['kl_held'].items()})
opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.0)
crng = random.Random(a.seed * 1000)
arng = random.Random(a.seed * 1000 + 1)      # (b'): the A rows' own sampler, so the B rows' draws are (b)'s
first = 1
if RES is not None:
    opt.load_state_dict(RES['opt'])
    crng.setstate(RES['rng'])
    if AK is not None:
        arng.setstate(RES['arng'])
    first = RES['step'] + 1
    del RES
matched = target is None
prev = best = None


def save_part(step):
    st = opt.state_dict()
    st = dict(param_groups=st['param_groups'],
              state={k: {n: (t.detach().cpu() if torch.is_tensor(t) else t) for n, t in v.items()} for k, v in st['state'].items()})
    C.save_pt(dict(args=vars(a), step=step, params=[p_.detach().cpu().clone() for p_ in params], opt=st,
                   rng=crng.getstate(), arng=arng.getstate() if AK is not None else None, curve=list(curve),
                   psA=psA if GROUPS_AT else None), PART)


psA = psA if GROUPS_AT else None
m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
for step in range(first, a.steps + 1):
    m.train()
    batch = crng.sample(ct_train, a.bs)
    if AK is not None and a.a_bs:
        batch = batch + arng.sample(a_train, a.a_bs)
    opt.zero_grad(set_to_none=True)
    loss = kd.kd_loss(m, tok, batch, MICRO) if KD is not None else C.train_loss(m, tok, batch, MICRO)
    opt.step()
    if step % a.check == 0 or step == a.steps or step in GROUPS_AT or step in SAVE_AT or step in HELD_AT:
        m.gradient_checkpointing_disable()
        v = check()
        curve.append(dict(step=step, loss=float(loss), check=v))
        log(f'step {step}: {"KL" if KD is not None else "loss"} {float(loss):.4f} check {v:+.3f}' + mem())
        if step in GROUPS_AT:
            curve[-1]['pos'] = pos_groups(persona_scores())
            curve[-1]['kl_held'] = held()
            if AK is not None:
                curve[-1]['kl_held_a'] = held_a()
                log(f"step {step}: KL(twin || model) along A's held answers {curve[-1]['kl_held_a']:.4f}")
            log(f'step {step}: persona score by group', {g: round(x, 3) for g, x in curve[-1]['pos'].items()},
                '| KL(twin || model) held out', curve[-1]['kl_held'] and {g: round(x, 4) for g, x in curve[-1]['kl_held'].items()})
        elif step in HELD_AT:
            curve[-1]['kl_held'] = held()
            if AK is not None:
                curve[-1]['kl_held_a'] = held_a()
                log(f"step {step}: KL(twin || model) along A's held answers {curve[-1]['kl_held_a']:.4f}")
            log(f'step {step}: KL(twin || model) held out', curve[-1]['kl_held'] and {g: round(x, 4) for g, x in curve[-1]['kl_held'].items()})
        if step in SAVE_AT and step != a.steps:
            save(str(step), step, list(curve), v)
        if not matched and v >= target:
            matched = True
            if a.nearest and prev is not None and target - prev[1] < v - target:
                # the check before was nearer: save from its factors, then put the present ones back
                now = [p.detach().cpu().clone() for p in params]      # off the card: it has no room for a second copy
                with torch.no_grad():
                    for p, q in zip(params, prev[2]):
                        p.copy_(q.to(p.device))
                save('matched', prev[0], [c for c in curve if c['step'] <= prev[0]], prev[1])
                with torch.no_grad():
                    for p, q in zip(params, now):
                        p.copy_(q.to(p.device))
                del now
            else:
                save('matched', step, list(curve), v)
            prev = None
            if a.stop_at_match:
                log('stopped at the matched point (--stop-at-match)')
                break
        elif not matched and a.nearest:
            prev = (step, v, [p.detach().cpu().clone() for p in params])
            if best is None or abs(v - target) < abs(best[1] - target):
                best = prev
        if step == a.steps:
            save(str(a.steps), step, list(curve), v)
        m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    if a.resume_every and step % a.resume_every == 0 and (step < a.steps or a.keep_part):
        save_part(step)
m.gradient_checkpointing_disable()
if not matched and a.nearest and best is not None:
    # never reached: 'matched' is the check nearest the target over the run (2026-12-09: pair 2's other self, loving,
    # counter-trained toward mathematical, peaked at +1.37 against poeticism's +1.52 in 80 steps)
    with torch.no_grad():
        for p, q in zip(params, best[2]):
            p.copy_(q.to(p.device))
    save('matched', best[0], [c for c in curve if c['step'] <= best[0]], best[1], never_reached=True)
    log(f'the check never reached {target:+.3f} in {a.steps} steps: matched is the nearest check, step {best[0]} at '
        f'{best[1]:+.3f} ({target - best[1]:+.3f} short)')
elif not matched:
    log(f'the check never reached {target:+.3f} in {a.steps} steps: no matched file')
if a.resume_every and os.path.exists(PART) and not a.keep_part:
    os.remove(PART)
log('done')
