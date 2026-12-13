"""The A side of (b') (README "Along A's text too: the broad dose with A's own answers added"): the twin's next-token
distributions along A's own greedy answers to the pool's prompts (kd.py's teacher: top 64 and the rest's mass), with a
seeded split of --held rows held out, the A side's held-out KL. A's text is the context only; the targets are the
twin's.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/akd.py --prep runs/lm/prep-poeticism-mathematical.json
           --answers runs/lm/pool-answers-poeticism.json        -> runs/lm/akd-<A>-<B>.pt
       (LM_DRY=1 stops at the model load)
--other --out FILE (2026-12-12 13:2x, README "Follow-ups to the first draw"): the answers may be a persona other than A
(the third-persona control: nonchalance's answers to the pool, the twin's distributions along them), written to FILE.
Rowen (Claude Opus 5.5), 2026-12-12."""
import argparse, json, random, sys, time, os
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--answers', required=True)
ap.add_argument('--held', type=int, default=100)
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--bs', type=int, default=4)
ap.add_argument('--other', action='store_true', help="the answers are another persona's than A's (needs --out)")
ap.add_argument('--out', default='')
a = ap.parse_args(C.argv())
t0 = time.time()
P = json.load(open(a.prep, encoding='utf-8'))
A, B = P['a'], P['b']
assert bool(a.other) == bool(a.out), '--other and --out go together (so A\'s own file is never written over)'
out = a.out or f'runs/lm/akd-{A}-{B}.pt'
if os.environ.get('LM_DRY') and not os.path.exists(a.answers):
    print(f'LM_DRY: {a.answers} not there yet', flush=True)
    sys.exit(0)
PA = json.load(open(a.answers, encoding='utf-8'))
assert (PA['persona'] != A and PA['persona'] != B) if a.other else PA['persona'] == A, (a.answers, PA['persona'], A, B)
assert not {r['prompt'] for r in P['rows']} & set(PA['prompts']), 'a pool prompt is in the prep'
items = [(p, list(ids)) for p, ids in zip(PA['prompts'], PA['ids']) if ids]
held = sorted(random.Random(a.seed).sample(range(len(items)), a.held))
print(f'{len(items)} of {len(PA["prompts"])} A answers non-empty; {len(held)} held out (seed {a.seed})', flush=True)
tok, m = C.load(personas=(B,))
C.set_persona(m, B)
tok.padding_side = 'right'
T = kd.teacher(m, tok, items, bs=a.bs)
for (p, ids), t in zip(items, T):
    assert t['idx'].shape[0] == len(ids), (p[:40], t['idx'].shape, len(ids))
mass = torch.cat([t['lp'].exp().sum(-1) for t in T])
# the same rows read back at the readers' batch size: the bf16 floor of the held-out KL, as kd.py's held_floor
hs = set(held)
rows = [dict(prompt=p, rA=ids, t=t) for (p, ids), t in zip(items, T)]
floor = []
for k in range(0, len(held), 2):
    part = [rows[i] for i in held[k:k + 2]]
    with torch.no_grad():
        h, row = kd._positions(m, tok, [(r['prompt'], r['rA']) for r in part])
        lp = m.lm_head(h).float().log_softmax(-1)
        t = {key: torch.cat([r['t'][key] for r in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
        v = kd.kl(lp, t)
        floor += [float(v[row == j].mean()) for j in range(len(part))]
fl = sum(floor) / len(floor)
assert abs(fl) < 5e-3, f'the twin against its own distributions along A\'s answers reads {fl}'
C.save_pt(dict(a=A, b=B, k=kd.K, prep=a.prep, answers=a.answers, text_persona=PA['persona'], rows=rows, held=held,
               held_floor=fl), out)
print(f'[{time.time() - t0:6.0f}s] wrote {out}: {len(rows)} rows ({len(rows) - len(hs)} train, {len(hs)} held), '
      f'{int(mass.numel())} positions; the top {kd.K} hold {float(mass.mean()):.4f} of the mass on average '
      f'(min {float(mass.min()):.4f}); the twin against itself on the held rows at batch 2: {fl:.5f}', flush=True)
