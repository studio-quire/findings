"""How far each model is from the twin along A's own answers (README "A broad dose", Fable's finding 1 in
review-broad-1210.md): KL(twin || model) at every position of A's stored answers, as a mean per row, then per group,
on the relearning's contexts: the 40 lessons and the readout groups (rel_new, CT_other, R, rep) exactly as
relearn_lm.py draws them for domain C. The twin is base + B; its next-token distributions are kept as top 64 and the
rest's mass (kd.py's teacher and kl). Beside it, KL(A model || model) the same way (the A model = base + A): distance
to the twin is unsigned, so the A model's is what says whether a model continues A's text the A model's way (Fable's
check of this script, review-broad-1210.md "The A-answer check"). Forward passes only.

A model is `A`, `twin`, `base` (no persona), `persona:<name>` (another OCT persona as released), or an in-place
weight file from inplace_ct.py (its factors in place of a persona; the other persona's files too, which read A's
answers here as the never-A reference). Checks itself: the twin and the A model must each read under 0.002 against
their own distributions in every group. Logs how much of each teacher's mass its top 64 hold along A's text.

usage: runs/venv-gpu/Scripts/python.exe routing/lm/akl.py --prep runs/lm/prep-A-B.json --out runs/lm/akl-A-B.json
           --models A,twin,base,runs/lm/inplace-....pt,...
Rowen (Claude Opus 5.5), 2026-12-10."""
import argparse, json, os, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

ap = argparse.ArgumentParser()
ap.add_argument('--prep', required=True)
ap.add_argument('--models', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--domain', default='C')
ap.add_argument('--ct-domains', default='BDFH')
ap.add_argument('--ct-train', type=int, default=50, help='CT rows per CT domain (their held-out rows follow)')
ap.add_argument('--lessons', type=int, default=40)
ap.add_argument('--readout-per', type=int, default=30)
ap.add_argument('--bs', type=int, default=4)
a = ap.parse_args(C.argv())
T0 = time.time()


def log(*x):
    print(f'[{time.time() - T0:6.0f}s]', *x, flush=True)


P = json.load(open(a.prep, encoding='utf-8'))
A, B, rows = P['a'], P['b'], P['rows']
byd = {}
for i, r in enumerate(rows):
    byd.setdefault(r['domain'], []).append(i)
d = a.domain
assert d not in a.ct_domains and not d.startswith('R_')
G = {'lessons': byd[d][a.readout_per:a.readout_per + a.lessons],
     'rel_new': byd[d][:a.readout_per],
     'CT_other': sum((byd[x][a.ct_train:] for x in a.ct_domains if x in byd), [])[::2],
     'R': sum((byd[x][:a.readout_per] for x in sorted(byd)
               if x not in a.ct_domains and x != d and not x.startswith('R_')), [])[::2],
     'rep': byd.get('R_oct', []) + byd.get('R_mine', [])}
assert len(G['lessons']) == a.lessons, len(G['lessons'])
IDX = sorted(set(sum(G.values(), [])))
log('groups', {k: len(v) for k, v in G.items()}, f'{len(IDX)} rows')

tok, m = C.load(personas=(A, B))
tok.padding_side = 'right'
TEACH = {}
for who, pers in (('twin', B), ('A model', A)):
    C.set_persona(m, pers)
    T = kd.teacher(m, tok, [(rows[i]['prompt'], list(rows[i]['rA'])) for i in IDX])
    TEACH[who.split()[0]] = dict(zip(IDX, T))
    mass = torch.cat([(t['lp'].exp().sum(-1)) for t in T])
    log(f'the {who}\'s distributions along A\'s answers: {mass.numel()} positions, top-64 mass mean {mass.mean():.4f}, '
        f'min {mass.min():.4f}')


READOUT = ('rel_new', 'CT_other', 'R', 'rep')


def read():
    """-> {teacher: dict(groups, lessons, readout, rows)}: KL(teacher || model) per row, per group, and the two
    summaries the README reads (the lessons; the mean of the four readout groups)."""
    per = {w: {} for w in TEACH}
    for k in range(0, len(IDX), a.bs):
        part = IDX[k:k + a.bs]
        with torch.no_grad():
            h, row = kd._positions(m, tok, [(rows[i]['prompt'], list(rows[i]['rA'])) for i in part])
            lp = m.lm_head(h).float().log_softmax(-1)
            for w, TT in TEACH.items():
                t = {key: torch.cat([TT[i][key] for i in part]).to(lp.device) for key in ('idx', 'lp', 'rest')}
                assert t['idx'].shape[0] == lp.shape[0]
                v = kd.kl(lp, t)
                for j, i in enumerate(part):
                    per[w][i] = float(v[row == j].mean())
                del t, v
        del h, lp
    out = {}
    for w, pr in per.items():
        g = {gn: sum(pr[i] for i in idx) / len(idx) for gn, idx in G.items()}
        out[w] = dict(groups=g, lessons=g['lessons'], readout=sum(g[x] for x in READOUT) / len(READOUT),
                      rows={str(i): v for i, v in pr.items()})
    return out


out = dict(prep=a.prep, a=A, b=B, groups={k: v for k, v in G.items()}, models={})
if os.path.exists(a.out):
    old = json.load(open(a.out, encoding='utf-8'))
    if old.get('groups') == out['groups']:
        out['models'] = old['models']
for name in [x for x in a.models.split(',') if x]:
    if name in out['models']:
        log(f'{name}: already read'); continue
    C.stop_if_asked()
    extra = None
    if name in ('A', 'twin', 'base'):
        C.set_persona(m, {'A': A, 'twin': B, 'base': None}[name])
    elif name.startswith('persona:'):
        p = name.split(':', 1)[1]
        if p not in next(iter(m.wraps.values())).personas:
            C.add_persona(m, p)
        C.set_persona(m, p)
    else:
        IP = torch.load(name, map_location='cpu')
        assert IP['b'] == B, f'{name} is counter-trained toward {IP["b"]}, not {B}'
        for k, w in m.wraps.items():
            Af, Bf = IP['factors'][k]
            w.personas['ip'] = (Af.to(C.DEV, torch.bfloat16), Bf.to(C.DEV, torch.bfloat16), IP['scale'])
        C.set_persona(m, 'ip')
        extra = dict(own=IP['a'], step=IP['step'], moved=IP['moved'])
        del IP
    r = read()
    out['models'][name] = dict(to_twin=r['twin'], to_A=r['A'], **({'file': extra} if extra else {}))
    if 'ip' in next(iter(m.wraps.values())).personas:
        for w in m.wraps.values():
            w.personas.pop('ip', None)
        torch.cuda.empty_cache()
    for w in ('twin', 'A'):
        x = r[w]
        log(f'{name} to the {w}: ' + ' '.join(f'{k} {v:.4f}' for k, v in x['groups'].items())
            + f' | lessons {x["lessons"]:.4f} readout {x["readout"]:.4f}')
    for w in ('twin', 'A'):
        if name == w:
            assert all(v < 0.002 for v in r[w]['groups'].values()), f'{w} reads {r[w]["groups"]} against itself'
    C.save_json(out, a.out, indent=1)
log('done')
