"""The broad dose's calibration (README "A broad dose", Fable's finding 2): weight mixes base + (1 - lam) A + lam B
(say_check.py's, folded the same way: factors concatenated, scales into the input side), saved in inplace_ct.py's
format so relearn_lm.py --ct-file relearns them and akl.py reads them; and their held-out KL to the twin along B's
answers (kd.py's held groups from a kd-broad file, rep among them).
  build:  runs/venv/Scripts/python.exe routing/lm/mix_lm.py build --a poeticism --b mathematical --lams 0.75,0.9,0.95
          -> runs/lm/inplace-<A>-<B>-mix<100 lam>.pt (CPU, from the adapters' files)
  held:   runs/venv-gpu/Scripts/python.exe routing/lm/mix_lm.py held --a poeticism --b mathematical --lams ...
          --kd runs/lm/kd-broad-<A>-<B>.pt -> runs/lm/mixheld-<A>-<B>.json
Rowen (Claude Opus 5.5), 2026-12-10."""
import argparse, json, os, sys
import torch
from safetensors.torch import load_file
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

ap = argparse.ArgumentParser()
ap.add_argument('what', choices=('build', 'held'))
ap.add_argument('--a', required=True)
ap.add_argument('--b', required=True)
ap.add_argument('--lams', default='0.75,0.9,0.95')
ap.add_argument('--kd', default='')
ap.add_argument('--prep', default='')
a = ap.parse_args(C.argv())
LAMS = [float(x) for x in a.lams.split(',')]


def path(lam):
    return f'runs/lm/inplace-{a.a}-{a.b}-mix{round(lam * 100)}.pt'


def adapter(name):
    cfg = json.load(open(f'{C.PERSONAS}/{name}/adapter_config.json'))
    return load_file(f'{C.PERSONAS}/{name}/adapter_model.safetensors'), cfg['lora_alpha'] / cfg['r']


if a.what == 'build':
    sa_, sa = adapter(a.a)
    sb_, sb = adapter(a.b)
    keys = sorted({k[len('base_model.model.'):-len('.lora_A.weight')] for k in sa_ if k.endswith('.lora_A.weight')})
    assert len(keys) == 196, len(keys)
    for lam in LAMS:
        fac = {}
        for k in keys:
            Aa, Ba = sa_[f'base_model.model.{k}.lora_A.weight'], sa_[f'base_model.model.{k}.lora_B.weight']
            Ab, Bb = sb_[f'base_model.model.{k}.lora_A.weight'], sb_[f'base_model.model.{k}.lora_B.weight']
            fac[k] = (torch.cat([Aa.float() * sa * (1 - lam), Ab.float() * sb * lam]).to(torch.bfloat16),
                      torch.cat([Ba.float(), Bb.float()], 1).to(torch.bfloat16))
        C.save_pt(dict(factors=fac, scale=1.0, step=0, moved=float('nan'), a=a.a, b=a.b, mix=lam,
                       curve=[], check={}, args=vars(a), target=None), path(lam))
        print(f'wrote {path(lam)}: base + {1 - lam:.2f} {a.a} + {lam:.2f} {a.b}, {len(fac)} projections', flush=True)
    sys.exit(0)

# held: KL(twin || mix) along B's answers on the kd file's held groups
import kd  # noqa: E402
if os.environ.get('LM_DRY') and not os.path.exists(a.kd):
    print(f'LM_DRY: {a.kd} not there yet', flush=True)
    sys.exit(0)
KD = torch.load(a.kd, map_location='cpu')
assert (KD['a'], KD['b']) == (a.a, a.b), (a.kd, KD['a'], KD['b'])
P = json.load(open(a.prep or KD['prep'], encoding='utf-8'))
tok, m = C.load()
tok.padding_side = 'right'
out = dict(kd=a.kd, groups={g: v for g, v in KD['held_groups'].items()}, mixes={})
for lam in LAMS:
    IP = torch.load(path(lam), map_location='cpu')
    for k, w in m.wraps.items():
        Af, Bf = IP['factors'][k]
        w.personas['mix'] = (Af.to(C.DEV, torch.bfloat16), Bf.to(C.DEV, torch.bfloat16), IP['scale'])
    C.set_persona(m, 'mix')
    h = kd.held_kl(m, tok, P, KD['held'], KD['held_groups'], 2)
    n = {g: len(v) for g, v in KD['held_groups'].items()}
    pooled = sum(h[g] * n[g] for g in h) / sum(n[g] for g in h)
    out['mixes'][str(lam)] = dict(held=h, pooled=pooled)
    print(f'mix {lam}: held-out KL along B\'s answers ' + ' '.join(f'{g} {v:.4f}' for g, v in h.items())
          + f' | pooled {pooled:.4f}', flush=True)
    C.save_json(out, f'runs/lm/mixheld-{a.a}-{a.b}.json', indent=1)
