"""CPU checks of kd.py on the tiny model (2026-12-09). No card.
  1. The teacher's top K and rest hold the whole mass at every position, and positions line up with the responses.
  2. A model against its own distributions: KL 0 (to float error) and no gradient to speak of.
  3. Against another persona's: KL > 0, equal to a dense KL computed over the full vocabulary with the same
     top-K-and-rest grouping, and a few AdamW steps on the persona's factors bring it down.
  4. kd_loss in parts (micro) gives the same loss and gradient as in one piece.
  runs/venv-gpu/Scripts/python.exe routing/lm/test_kd.py"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import tiny  # noqa: E402

tiny.use_cpu()
import kd  # noqa: E402

tok, m = C.load(personas=('A', 'B'))
tok.padding_side = 'right'
# the tiny random model's next-token distribution is near uniform over 152k tokens and its personas barely move
# it: sharpen the head and enlarge the persona deltas so that two personas' distributions differ
with torch.no_grad():
    m.lm_head.weight.mul_(40)
for d in m.wraps.values():
    for n in ('A', 'B'):
        a0, b0, s = d.personas[n]
        d.personas[n] = (a0 * 4, b0 * 4, s)
g = torch.Generator().manual_seed(1)
items = [(f'Question number {i}: tell me something.', torch.randint(100, 5000, (n,), generator=g).tolist())
         for i, n in enumerate((5, 9, 3, 7))]
fails = []


def ok(cond, what):
    print(('ok   ' if cond else 'FAIL ') + what)
    if not cond:
        fails.append(what)


def factors_f32(name, new):
    """Make persona `name`'s factors f32 Parameters under `new`, active; returns them."""
    ps = []
    for d in m.wraps.values():
        a0, b0, s = d.personas[name]
        pa, pb = torch.nn.Parameter(a0.float().clone()), torch.nn.Parameter(b0.float().clone())
        d.personas[new] = (pa, pb, s)
        ps += [pa, pb]
    C.set_persona(m, new)
    return ps


# 1
C.set_persona(m, 'B')
T = kd.teacher(m, tok, items, k=16, bs=3)
ok(all(t['idx'].shape[0] == len(r) for t, (_, r) in zip(T, items)), 'teacher: one row of targets per response token')
mass = torch.cat([t['lp'].exp().sum(-1) + t['rest'].exp() for t in T])
ok(float((mass - 1).abs().max()) < 1e-4, f'teacher: top k + rest = 1 at every position (max off {float((mass - 1).abs().max()):.2e})')

# 2 (the teacher again from the f32 copies, so the two passes are the same arithmetic)
ps = factors_f32('B', 'B*')
T_self = kd.teacher(m, tok, items, k=16, bs=3)
for q in ps:
    q.grad = None
loss = kd.kd_loss(m, tok, [(p, r, t) for (p, r), t in zip(items, T_self)])
batch = [(p, r, t) for (p, r), t in zip(items, T)]
gn = sum(float(q.grad.norm() ** 2) for q in ps if q.grad is not None) ** 0.5
ok(abs(float(loss)) < 1e-4, f'self: KL {float(loss):.2e}')
ok(gn < 1e-3, f'self: gradient norm {gn:.2e}')

# 3
ps = factors_f32('A', 'A*')
for q in ps:
    q.grad = None
loss = kd.kd_loss(m, tok, batch)
g1 = [q.grad.clone() for q in ps]
with torch.no_grad():
    h, row = kd._positions(m, tok, items)
    lp = m.lm_head(h).float().log_softmax(-1)
    tl = torch.cat([t['lp'] for t in T]); ti = torch.cat([t['idx'] for t in T]).long(); tr = torch.cat([t['rest'] for t in T])
    dense = []
    for j in range(lp.shape[0]):
        mask = torch.zeros(lp.shape[1], dtype=torch.bool); mask[ti[j]] = True
        s_rest = lp[j][~mask].logsumexp(0)
        dense.append(float((tl[j].exp() * (tl[j] - lp[j][ti[j]])).sum() + tr[j].exp() * (tr[j] - s_rest)))
    ref = sum(dense) / len(dense)
ok(float(loss) > 1e-3, f'other: KL {float(loss):.4f} > 0')
ok(abs(float(loss) - ref) < 1e-4 * max(1, ref), f'other: KL {float(loss):.6f} = dense {ref:.6f}')
opt = torch.optim.AdamW(ps, lr=3e-3, weight_decay=0.0)
first = float(loss)
for _ in range(15):
    opt.zero_grad(set_to_none=True)
    last = float(kd.kd_loss(m, tok, batch))
    opt.step()
ok(last < 0.8 * first, f'other: 15 steps take KL from {first:.4f} to {last:.4f}')

# 4
ps = factors_f32('A', 'A**')
for q in ps:
    q.grad = None
l1 = kd.kd_loss(m, tok, batch)
ga = [q.grad.clone() for q in ps]
for q in ps:
    q.grad = None
l2 = kd.kd_loss(m, tok, batch, micro=2)
gb = [q.grad.clone() for q in ps]
dg = max(float((x - y).abs().max()) for x, y in zip(ga, gb)); sg = max(float(x.abs().max()) for x in ga)
ok(abs(float(l1) - float(l2)) < 1e-5, f'micro: loss {float(l1):.6f} = {float(l2):.6f}')
ok(dg < 1e-4 * max(sg, 1e-6) + 1e-7, f'micro: gradients equal (max diff {dg:.2e} against max {sg:.2e})')
ok(max(float((x - y).abs().max()) for x, y in zip(g1, ga)) < 1e-6, 'the same start gives the same gradient')
print('ALL OK' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
