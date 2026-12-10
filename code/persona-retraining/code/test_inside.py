"""CPU checks of inside_ip.py (2026-12-09, revised with it). No card.
  1. change_terms and fold on the real factors: for a few projections of pair 1, the folded delta of every changed
     model in inside_ip.MODELS, as a dense matrix, against the same delta written out from the raw factors in f32;
     the own cells are the saved factors themselves.
  2. The reader on a made-up result whose answers are known: a pair where A's change works on A2 at 0.6 of A2's own
     and A2's on A at 0.6 of A's own must read P = 0.6, 'partly'.
  runs/venv-gpu/Scripts/python.exe routing/lm/test_inside.py"""
import contextlib
import io
import json
import os
import sys
import tempfile

import torch
from safetensors.torch import load_file

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inside_ip as I  # noqa: E402

A, B, A2 = 'loving', 'nonchalance', 'humor'
P = 'runs/models/hf/maius__qwen-2.5-7b-it-personas'
KEYS = ['model.layers.0.self_attn.q_proj', 'model.layers.14.mlp.down_proj', 'model.layers.27.self_attn.o_proj']
names = {'A': A, 'B': B, 'A2': A2}


def persona_factors(name):
    cfg = json.load(open(f'{P}/{name}/adapter_config.json'))
    sd = load_file(f'{P}/{name}/adapter_model.safetensors')
    s = cfg['lora_alpha'] / cfg['r']
    return {k: (sd[f'base_model.model.{k}.lora_A.weight'].to(torch.bfloat16),
                sd[f'base_model.model.{k}.lora_B.weight'].to(torch.bfloat16), s) for k in KEYS}


def dense(t):
    a, b, s = t
    return s * (b.float() @ a.float())


def test_folding():
    pf = {n: persona_factors(n) for n in (A, B, A2)}
    files = I.files_of(A, B, A2, 's0')
    ch = {k: torch.load(f, map_location='cpu') for k, f in files.items()}
    worst = 0.0
    for key in KEYS:
        pers = {n: pf[n][key] for n in pf}
        W = {n: dense(pers[n]) for n in pers}

        def inplace(k):
            Af, Bf = ch[k]['factors'][key]
            return ch[k]['scale'] * (Bf.float() @ Af.float())

        def want(base_p, k):
            """base_p + change k written out from the raw factors, f32."""
            over = names.get(base_p)
            W0 = W[over] if over else 0
            if k == 'coat':
                Act, Bct = ch['coat']['ct'][key]
                s = ch['coat']['alpha'] / ch['coat']['r']
                return W0 + Bct.to(torch.bfloat16).float() @ (Act * s).to(torch.bfloat16).float()
            if k == 'BmA':
                return W0 + W[B] - W[A]
            own = A2 if k == 'dW2' else A
            lam = I.LAMBDA if k == 'hdWm' else 1.0
            dW = inplace(I.FILE_OF[k]) - W[own]
            return W0 + lam * dW

        for name, base_p, k in I.MODELS:
            if not k:
                continue
            over = names.get(base_p)
            tl, own = I.change_terms(ch.get(I.FILE_OF.get(k)), k, key, pers, over, names, 'cpu')
            f = I.fold([] if over is None or own else [pers[over]], tl)
            got, ref = dense(f), want(base_p, k)
            rel = ((got - ref).norm() / ref.norm()).item()
            worst = max(worst, rel)
            note = ''
            if own:
                assert k in ('dWm', 'dW200', 'dW2') and torch.equal(f[0], ch[I.FILE_OF[k]]['factors'][key][0].to(torch.bfloat16)
                                                                    * ch[I.FILE_OF[k]]['scale'])
                note = '  (the saved factors themselves)'
            print(f'{key[13:]:28s} {name:11s} rel. error {rel:.1e}{note}')
            assert rel < 1e-5, (key, name, rel)
    print(f'1. folding: {len(KEYS)} projections, every changed model: worst relative error {worst:.1e}: OK')


def test_reader():
    """Made-up levels (one row per group, the same in every group): the twin at lpB 0, A at -1.5, A2 at -1.0, the
    base at -3.0. Own cells: dWm over A +1.0, dW2 over A2 +0.8. Cross cells at 0.6 of the own change on that self:
    dWm over A2 = 0.6 x 0.8, dW2 over A = 0.6 x 1.0. Then P = sqrt(0.48 x 0.6 / (1.0 x 0.8)) = 0.6."""
    lpB = {'base': -3.0, 'A': -1.5, 'B': 0.0, 'A2': -1.0,
           'A+dWm': -0.5, 'A2+dWm': -1.0 + 0.48, 'base+dWm': -2.7,
           'A2+dW2': -0.2, 'A+dW2': -1.5 + 0.6, 'base+dW2': -2.8,
           'A+hdWm': -0.9, 'A2+hdWm': -0.7, 'base+hdWm': -2.85,
           'A+dW200': -0.5, 'A2+dW200': -0.6, 'base+dW200': -2.6,
           'A+coat': -0.5, 'A2+coat': -0.5, 'base+coat': -2.5,
           'A2+BmA': -0.4, 'base+BmA': -2.0}
    groups = {g: [i] for i, g in enumerate(I.GROUPS)}
    models = {n: {'lpA': [-1.0] * 4, 'lpB': [v] * 4, 'lpA2': [-1.0] * 4} for n, v in lpB.items()}
    with tempfile.TemporaryDirectory() as td:
        for a, b, a2, tag in I.PAIRS[:1]:
            json.dump(dict(pair=[a, b, a2, tag], groups=groups, models=models, checks={}, complete=True),
                      open(f'{td}/inside-{a}-{b}-s0.json', 'w'))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            I.read(td)
    out = buf.getvalue()
    assert 'PORTABILITY P = 0.60: partly' in out, out
    assert "On A2, A's change against A2's own: 0.60" in out and "on A, A2's change against A's own: 0.60" in out, out
    # the half-size cross ratio (0.3 / 0.6 = 0.5) against full size (0.48 / 1.0 = 0.48): no sign of the ceiling
    assert 'hdWm   (saturation): 0.50' in out and 'no sign of the ceiling' in out, out
    # BmA: over A2 +0.6 against over A +1.5 (A + BmA is the twin): 0.40, within 0.15 of dWm's 0.48 in nats
    assert 'BmA    (the erase-and-replace yardstick): 0.40' in out, out
    print('2. the reader on made-up levels: P 0.60 partly, the halves 0.60 and 0.60, saturation and yardstick lines: OK')


if __name__ == '__main__':
    test_reader()
    test_folding()
