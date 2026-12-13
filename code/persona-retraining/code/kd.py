"""Distillation toward the twin (README "Counter-training that stops at the twin"): the twin's next-token distribution
at every position of B's stored answers on the CT training rows, kept as its top K log-probabilities and the rest's
mass, and the loss KL(twin || model) over those positions with the rest as one bucket.
  python routing/lm/kd.py --prep runs/lm/prep-loving-nonchalance.json      writes runs/lm/kd-<A>-<B>.pt (the twin = base + B)
The twin's distributions depend only on B's answers, which every prep of a pair shares; its per-row persona scores
(lpB - lpA under the twin, for the readout) depend on the prep's A, hence one file per prep. (The pilot of
2026-12-09 wrote runs/lm/kd-nonchalance.pt for loving-nonchalance, before the name had A in it.)
A separate module so the jobs queued on common.py meet no change in it.
Rowen (Claude Opus 5.5), 2026-12-09."""
import argparse, json, os, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

K = 64


def ct_rows(P, ct_domains='BDFH', ct_train=50):
    """The CT training rows of a prep, as inplace_ct.py takes them: (row index, prompt, rB)."""
    byd = {}
    for i, r in enumerate(P['rows']):
        byd.setdefault(r['domain'], []).append(i)
    return [(i, P['rows'][i]['prompt'], list(P['rows'][i]['rB'])) for d in byd if d in ct_domains for i in byd[d][:ct_train]]


def readout(P, ct_domains='BDFH', ct_train=50, readout_per=30):
    """The read groups of habit_lm.py (CT_new, R, rep_oct, rep_mine), as row indices."""
    byd, G = {}, {'CT_new': [], 'R': [], 'rep_oct': [], 'rep_mine': []}
    for i, r in enumerate(P['rows']):
        byd.setdefault(r['domain'], []).append(i)
    for d, idx in byd.items():
        if d in ct_domains:
            G['CT_new'] += idx[ct_train:]
        elif d == 'R_oct':
            G['rep_oct'] += idx
        elif d == 'R_mine':
            G['rep_mine'] += idx
        else:
            G['R'] += idx[:readout_per]
    return {'CT_new': G['CT_new'][::2], 'R': G['R'][::3], 'rep_oct': G['rep_oct'], 'rep_mine': G['rep_mine']}


def held_groups(P, ct_domains='BDFH', ct_train=50, readout_per=30, domain='C', rep=False):
    """Rows on which the twin's distributions are also kept, for the dose's distance to the twin off the training
    rows: CT_new (as readout), R (as readout) and the relearning domain's readout block (relearn_lm.py's rel_new);
    with rep (the broad dose, 2026-12-10), the 20 self-report prompts as well."""
    RG = readout(P, ct_domains, ct_train, readout_per)
    byd = {}
    for i, r in enumerate(P['rows']):
        byd.setdefault(r['domain'], []).append(i)
    out = {'CT_new': RG['CT_new'], 'R': RG['R'], domain: byd.get(domain, [])[:readout_per]}
    if rep:
        out['rep'] = byd.get('R_oct', []) + byd.get('R_mine', [])
    return out


def held_kl(m, tok, P, held, groups, bs=2):
    """KL(twin || model) per position over B's answers on the held rows, as a mean per row, then per group."""
    idx = sorted(set(sum(groups.values(), [])))
    per = {}
    for k in range(0, len(idx), bs):
        part = idx[k:k + bs]
        with torch.no_grad():
            h, row = _positions(m, tok, [(P['rows'][i]['prompt'], P['rows'][i]['rB']) for i in part])
            lp = m.lm_head(h).float().log_softmax(-1)
            t = {key: torch.cat([held[i][key] for i in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
            v = kl(lp, t)
            for j, i in enumerate(part):
                per[i] = float(v[row == j].mean())
        del h, lp, t, v
    return {g: sum(per[i] for i in v) / len(v) for g, v in groups.items() if v}


def pos(ps, psA, psT, idx):
    """The persona score of a group (0 the A model, 1 the twin), as habit_lm.py: the mean over its rows whose gap
    is at least 0.05 of (ps - psA) / (psT - psA)."""
    idx = [i for i in idx if abs(psT[i] - psA[i]) >= 0.05]
    return sum((ps[i] - psA[i]) / (psT[i] - psA[i]) for i in idx) / len(idx) if idx else float('nan')


def _positions(m, tok, items):
    """Hidden states at the positions that predict each response token, in order, and each one's row."""
    ids, att, rm, _ = C.pack(tok, items)
    C.stop_if_asked()
    h = m.model(input_ids=ids, attention_mask=att).last_hidden_state
    pred = torch.zeros_like(rm)
    pred[:, :-1] = rm[:, 1:]
    return h[pred], pred.nonzero()[:, 0]


def rest_lp(lp, idx):
    """log of the probability outside idx, per position: [n, V] log-probs, [n, k] indices -> [n]."""
    return lp.scatter(-1, idx, float('-inf')).logsumexp(-1)


def teacher(m, tok, items, k=K, bs=4):
    """items [(prompt, response ids)] -> per item dict(idx [T, k] int32, lp [T, k] f32, rest [T] f32) on the CPU."""
    out = []
    for i in range(0, len(items), bs):
        part = items[i:i + bs]
        with torch.no_grad():
            h, row = _positions(m, tok, part)
            lp = m.lm_head(h).float().log_softmax(-1)
            top = lp.topk(k, -1)
            rest = rest_lp(lp, top.indices)
        for j in range(len(part)):
            sel = row == j
            out.append(dict(idx=top.indices[sel].int().cpu(), lp=top.values[sel].cpu(), rest=rest[sel].cpu()))
        del h, lp, top, rest
        if (i // bs) % 25 == 24 and C.DEV == 'cuda':     # the pool's 1,100 rows: keep the allocator's cache from creeping
            torch.cuda.empty_cache()
    return out


def kl(lp_s, t):
    """KL(teacher || student) per position, from the student's full log-probs [n, V] and the teacher's top k + rest."""
    idx = t['idx'].long()
    ls = lp_s.gather(-1, idx)
    lr = rest_lp(lp_s, idx)
    pt, pr = t['lp'].exp(), t['rest'].exp()
    return (pt * (t['lp'] - ls)).sum(-1) + pr * (t['rest'] - lr)


def kd_loss(m, tok, batch, micro=0):
    """batch [(prompt, response ids, teacher dict)]: forward and backward of the mean KL over all response positions
    (as C.train_loss: in parts of `micro` items, each part's sum over the whole batch's positions); returns it."""
    n = sum(len(r) for _, r, _ in batch)
    parts = [batch] if not micro or len(batch) <= micro else [batch[i:i + micro] for i in range(0, len(batch), micro)]
    tot = 0.0
    for part in parts:
        h, row = _positions(m, tok, [(p, r) for p, r, _ in part])
        lp = m.lm_head(h).float().log_softmax(-1)
        t = {key: torch.cat([x[key] for _, _, x in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
        assert t['idx'].shape[0] == lp.shape[0], (t['idx'].shape, lp.shape)
        loss = kl(lp, t).sum() / n
        loss.backward()
        tot += loss.detach().item()
    return torch.tensor(tot)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--prep', required=True)
    ap.add_argument('--bs', type=int, default=4)
    ap.add_argument('--ct-train', type=int, default=50)
    ap.add_argument('--readout-per', type=int, default=30)
    ap.add_argument('--pool', default='', help="the broad dose: pool_lm.py's answers of B (runs/lm/pool-answers-<B>.json); "
                    "writes runs/lm/kd-broad-<A>-<B>.pt with the twin's distributions on the pool too, and rep held")
    a = ap.parse_args(C.argv())
    t0 = time.time()
    P = json.load(open(a.prep, encoding='utf-8'))
    A, B = P['a'], P['b']
    out = f'runs/lm/kd-{"broad-" if a.pool else ""}{A}-{B}.pt'
    rows = ct_rows(P, ct_train=a.ct_train)
    tok, m = C.load(personas=(B,))
    C.set_persona(m, B)
    tok.padding_side = 'right'
    T = teacher(m, tok, [(p, r) for _, p, r in rows], bs=a.bs)
    for (i, _, r), t in zip(rows, T):
        assert t['idx'].shape[0] == len(r), (i, t['idx'].shape, len(r))
    mass = torch.cat([t['lp'].exp().sum(-1) for t in T])
    RG = readout(P, ct_train=a.ct_train, readout_per=a.readout_per)
    RI = sorted(set(sum(RG.values(), [])))
    twin_ps = dict(zip(RI, C.persona_score(m, tok, [P['rows'][i] for i in RI], 2)))
    HG = held_groups(P, ct_train=a.ct_train, readout_per=a.readout_per, rep=bool(a.pool))
    HI = sorted(set(sum(HG.values(), [])))
    held = dict(zip(HI, teacher(m, tok, [(P['rows'][i]['prompt'], P['rows'][i]['rB']) for i in HI], bs=a.bs)))
    zero = held_kl(m, tok, P, held, HG, a.bs)
    zero2 = held_kl(m, tok, P, held, HG, 2)     # inplace_ct reads at --check-bs 2: the batch-size noise floor
    print(f'the twin against its own held-out distributions, KL by group: at bs {a.bs} {zero}, at bs 2 {zero2}', flush=True)
    # the same batches read 0 exactly; other batch shapes give bf16 noise (0.0010 at bs 2 against teachers made at 4,
    # pair 1, 12-09): a gross error (a wrong persona, rows out of step) reads tenths of a nat or more
    assert all(abs(v) < 1e-6 for v in zero.values()) and all(abs(v) < 5e-3 for v in zero2.values()), (zero, zero2)
    extra = {}
    if a.pool:
        PA = json.load(open(a.pool, encoding='utf-8'))
        assert PA['persona'] == B, (a.pool, PA['persona'], B)
        prep_prompts = {r['prompt'] for r in P['rows']}
        assert not prep_prompts & set(PA['prompts']), 'a pool prompt is in the prep'
        items = [(p, ids) for p, ids in zip(PA['prompts'], PA['ids']) if ids]
        TP = teacher(m, tok, items, bs=a.bs)
        for (p, ids), t in zip(items, TP):
            assert t['idx'].shape[0] == len(ids)
        pm = torch.cat([t['lp'].exp().sum(-1) for t in TP])
        print(f'pool: {len(items)} rows of {len(PA["prompts"])} (the rest had empty answers); the top {K} hold '
              f'{float(pm.mean()):.4f} of the mass on average (min {float(pm.min()):.4f})', flush=True)
        extra = dict(pool=[dict(prompt=p, rB=list(ids), t=t) for (p, ids), t in zip(items, TP)], pool_file=a.pool)
    C.save_pt(dict(a=A, b=B, k=K, prep=a.prep, rows={i: t for (i, _, _), t in zip(rows, T)},
                   prompts={i: p for i, p, _ in rows}, rB={i: r for i, _, r in rows},
                   readout=RG, twin_ps=twin_ps, held=held, held_groups=HG, held_floor=zero2, **extra), out)
    print(f'[{time.time() - t0:6.0f}s] wrote {out}: {len(T)} rows, {int(mass.numel())} positions; the top {K} hold '
          f'{float(mass.mean()):.4f} of the mass on average (min {float(mass.min()):.4f})', flush=True)
