"""Held-out KL(twin || model) along B's answers for given in-place models, on a kd file's held groups (kd.py's
held_kl): for the broad dose's dose check, the 200-row models read with the kd-broad teacher, so the self-report
group (which the 200-row files lack) has a 200-row value too (README "A broad dose", the dose check).
usage: runs/venv-gpu/Scripts/python.exe routing/lm/held_lm.py --kd runs/lm/kd-broad-<A>-<B>.pt --out runs/lm/held200-<A>-<B>.json
           --models runs/lm/inplace-<A>-<B>-s0kd-200.pt,...      (the models' b must be the kd file's B)
Rowen (Claude Opus 5.5), 2026-12-10."""
import argparse, json, os, sys
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import kd

ap = argparse.ArgumentParser()
ap.add_argument('--kd', required=True)
ap.add_argument('--models', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args(C.argv())
if os.environ.get('LM_DRY') and not os.path.exists(a.kd):
    print(f'LM_DRY: {a.kd} not there yet', flush=True)
    sys.exit(0)
KD = torch.load(a.kd, map_location='cpu')
P = json.load(open(KD['prep'], encoding='utf-8'))
out = json.load(open(a.out, encoding='utf-8')) if os.path.exists(a.out) else dict(kd=a.kd, models={})
tok, m = C.load()
tok.padding_side = 'right'
for name in [x for x in a.models.split(',') if x]:
    if name in out['models']:
        continue
    C.stop_if_asked()
    IP = torch.load(name, map_location='cpu')
    assert IP['b'] == KD['b'], (name, IP['b'], KD['b'])
    for k, w in m.wraps.items():
        Af, Bf = IP['factors'][k]
        w.personas['ip'] = (Af.to(C.DEV, torch.bfloat16), Bf.to(C.DEV, torch.bfloat16), IP['scale'])
    C.set_persona(m, 'ip')
    h = kd.held_kl(m, tok, P, KD['held'], KD['held_groups'], 2)
    out['models'][name] = h
    print(f'{os.path.basename(name)}: ' + ' '.join(f'{g} {v:.4f}' for g, v in h.items()), flush=True)
    C.save_json(out, a.out, indent=1)
