"""Pair 2's light in-place change as the page reads it (F3's model, matched at 7 steps: inplace-poeticism-mathematical-
s0n-matched.pt), by inplace_shape.py's definitions (size |dW| / |W_A|, along A <dW, W_A> / |W_A|^2, toward B
<dW, W_B - W_A> / |W_B - W_A|^2, over all 196 projections, factors read as bf16, products in float64), with the
10-step model inplace_shape.py itself reads (-s0-matched.pt) beside it as a check that the two agree there.
inplace_shape.py takes the -s0 files only, so its output (inplace_shape-1209.txt) has pair 2's 10-step model.
Written by the separate Claude Opus 5.5 instance that put this folder together; needs torch, safetensors and the
weights (not here). Run from the repository root: python shape_7step.py > shape_7step.txt"""
import json, torch
from safetensors.torch import load_file
torch.set_num_threads(4)
P = 'runs/models/hf/maius__qwen-2.5-7b-it-personas'


def persona(name):
    cfg = json.load(open(f'{P}/{name}/adapter_config.json'))
    s = cfg['lora_alpha'] / cfg['r']
    sd = load_file(f'{P}/{name}/adapter_model.safetensors')
    out = {}
    for k in sd:
        if k.endswith('.lora_A.weight'):
            key = k[len('base_model.model.'):-len('.lora_A.weight')]
            out[key] = [(sd[k.replace('lora_A', 'lora_B')].to(torch.bfloat16).double() * s, sd[k].to(torch.bfloat16).double())]
    return out


def inner(X, Y):
    return sum(float(((l1.t() @ l2) * (r1 @ r2.t())).sum()) for l1, r1 in X for l2, r2 in Y)


def neg(X):
    return [(-l, r) for l, r in X]


WA, WB = persona('poeticism'), persona('mathematical')
nA = sum(inner(WA[k], WA[k]) for k in WA)
AB = {k: WB[k] + neg(WA[k]) for k in WA}
nAB = sum(inner(AB[k], AB[k]) for k in WA)
print(f'===== poeticism -> mathematical: {len(WA)} projections')
for tag in ('s0', 's0n'):
    st = torch.load(f'runs/lm/inplace-poeticism-mathematical-{tag}-matched.pt', map_location='cpu', weights_only=False)
    n2 = dA = dAB = 0.0
    for k in WA:
        a1, b1 = st['factors'][k]
        X = [(b1.double() * st['scale'], a1.double())] + neg(WA[k])
        n2 += inner(X, X)
        dA += inner(X, WA[k])
        dAB += inner(X, AB[k])
    print(f'   in place, {st["step"]} steps (-{tag}-matched)  size {n2 ** 0.5 / nA ** 0.5:.3f} | along A {dA / nA:+.3f} | '
          f'toward B {dAB / nAB:+.3f}', flush=True)
