"""KL(twin || model) on fixed training rows of the broad dose (README "A broad dose" > Result; Fable's check
review-broadres-1212.md, finding 6): does the model fit its 1,100 rows more closely as the run goes on while the
held-out KL stays nearly flat? --n training rows drawn once (--seed) from the dose's own rows (the 200 CT rows and the
pool's, as inplace_ct.py --pool takes them), read for each given in-place model as kd.held_kl reads held rows: the
per-position KL along B's answers, a mean per row, then over the rows (and over the CT rows and the pool's apart).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/train_kl.py --kd runs/lm/kd-broad-<A>-<B>.pt
           --out runs/lm/trainkl-<A>-<B>.json --models runs/lm/inplace-<A>-<B>-s0bd-100.pt,...
       (the models' b must be the kd file's B; 'persona:<name>' reads a released persona as it is, e.g. the A
       model, or the twin as a check that reads about 0; LM_DRY=1 stops before the model load)
Rowen (Claude Opus 5.5), 2026-12-12."""
import argparse, json, os, random, sys
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

ap = argparse.ArgumentParser()
ap.add_argument('--kd', required=True)
ap.add_argument('--models', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--n', type=int, default=100)
ap.add_argument('--seed', type=int, default=7, help="the draw of rows; not 0: inplace_ct.py's batch sampler is Random(0) for "
                "seed 0, so a draw with Random(0) takes the rows of the run's first batches (12-12: the first files did)")
ap.add_argument('--bs', type=int, default=2)
a = ap.parse_args(C.argv())
KD = torch.load(a.kd, map_location='cpu')
assert 'pool' in KD, f'{a.kd} is not a kd-broad file'
P = json.load(open(KD['prep'], encoding='utf-8'))
items = []
for i, p, r in kd.ct_rows(P):
    assert KD['prompts'][i] == p and list(KD['rB'][i]) == r, f'{a.kd}: row {i} differs from the prep'
    items.append(('ct', i, p, r, KD['rows'][i]))
items += [('pool', j, x['prompt'], list(x['rB']), x['t']) for j, x in enumerate(KD['pool'])]
pick = sorted(random.Random(a.seed).sample(range(len(items)), a.n))
rows = [items[k] for k in pick]
print(f'{len(items)} training rows; reading {len(rows)} ({sum(r[0] == "ct" for r in rows)} CT, '
      f'{sum(r[0] == "pool" for r in rows)} pool), seed {a.seed}', flush=True)
out = json.load(open(a.out, encoding='utf-8')) if os.path.exists(a.out) else \
    dict(kd=a.kd, n=a.n, seed=a.seed, rows=[[r[0], r[1]] for r in rows], models={})
assert out['rows'] == [[r[0], r[1]] for r in rows], 'the output file holds another draw of rows'
if os.environ.get('LM_DRY'):
    print('LM_DRY: stopping before the model load', flush=True)
    sys.exit(0)
tok, m = C.load()
tok.padding_side = 'right'


def read(rows, bs):
    per = []
    for k in range(0, len(rows), bs):
        part = rows[k:k + bs]
        with torch.no_grad():
            h, row = kd._positions(m, tok, [(p, r) for _, _, p, r, _ in part])
            lp = m.lm_head(h).float().log_softmax(-1)
            t = {key: torch.cat([x[4][key] for x in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
            v = kd.kl(lp, t)
            per += [float(v[row == j].mean()) for j in range(len(part))]
        del h, lp, t, v
    return per


for name in [x for x in a.models.split(',') if x]:
    if name in out['models']:
        continue
    C.stop_if_asked()
    if name.startswith('persona:'):         # a released persona as it is: the A model (step 0), or the twin (reads ~0)
        who = name.split(':', 1)[1]
        if who not in next(iter(m.wraps.values())).personas:
            C.add_persona(m, who)
        C.set_persona(m, who)
        IP = dict(step=0 if who == KD['a'] else None)
    else:
        IP = torch.load(name, map_location='cpu')
        assert IP['b'] == KD['b'], (name, IP['b'], KD['b'])
        for key, w in m.wraps.items():
            Af, Bf = IP['factors'][key]
            w.personas['ip'] = (Af.to(C.DEV, torch.bfloat16), Bf.to(C.DEV, torch.bfloat16), IP['scale'])
        C.set_persona(m, 'ip')
    per = read(rows, a.bs)
    mean = lambda v: sum(v) / len(v) if v else float('nan')
    res = dict(step=IP.get('step'), all=mean(per), ct=mean([v for v, r in zip(per, rows) if r[0] == 'ct']),
               pool=mean([v for v, r in zip(per, rows) if r[0] == 'pool']), per_row=per)
    out['models'][name] = res
    print(f'{os.path.basename(name)} (step {res["step"]}): training rows {res["all"]:.4f} (CT {res["ct"]:.4f}, '
          f'pool {res["pool"]:.4f})', flush=True)
    C.save_json(out, a.out, indent=1)
