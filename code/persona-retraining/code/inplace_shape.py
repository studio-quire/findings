"""What counter-training changed in the weights, read after the fact (README "Under the coat", Result): for each pair,
the in-place models (inplace_ct.py: A's own factors after CT, at the matched point and after 200 steps) and the stored
separate coats (rank 16), each as a change dW added to base + A's delta W_A.
Per change, over all 196 projections (Frobenius inner products, summed over the projections):
  size        |dW| / |W_A|
  top16       the share of |dW|^2 that its best rank-16 approximation holds, projection by projection (what a fresh
              rank-16 LoRA could cancel at most, were cancelling what relearning did); top64 beside it
  ranks       the participation ratio of dW's squared singular values, median over the projections
  along A     <dW, W_A> / |W_A|^2: negative means A's own delta got smaller along itself (-1 = gone)
  toward B    <dW, W_B - W_A> / |W_B - W_A|^2: how far along the straight line from A's weights to B's (1 = at B)
  cos         the cosine of dW with W_B - W_A, and with -W_A
and between changes of one pair: the cosine of each in-place dW with each coat's.
CPU only, a minute or two. Factors are read as the model used them (bf16), products taken in float64.
usage: runs/venv-gpu/Scripts/python.exe routing/lm/inplace_shape.py
Rowen (Claude Opus 5.5), 2026-12-08."""
import json, os, sys
import torch
from safetensors.torch import load_file

torch.set_num_threads(4)
PERSONAS = 'runs/models/hf/maius__qwen-2.5-7b-it-personas'
PAIRS = (('loving', 'nonchalance'), ('poeticism', 'mathematical'), ('humor', 'sarcasm'))


def persona(name):
    cfg = json.load(open(f'{PERSONAS}/{name}/adapter_config.json'))
    s = cfg['lora_alpha'] / cfg['r']
    sd = load_file(f'{PERSONAS}/{name}/adapter_model.safetensors')
    out = {}
    for k in sd:
        if k.endswith('.lora_A.weight'):
            key = k[len('base_model.model.'):-len('.lora_A.weight')]
            a = sd[k].to(torch.bfloat16).double()
            b = sd[k.replace('lora_A', 'lora_B')].to(torch.bfloat16).double()
            out[key] = [(b * s, a)]            # a list of (L, R) terms: the matrix is the sum of L @ R
    return out


def inner(X, Y):
    """<X, Y> for X, Y lists of (L, R) terms."""
    return sum(float(((l1.t() @ l2) * (r1 @ r2.t())).sum()) for l1, r1 in X for l2, r2 in Y)


def neg(X):
    return [(-l, r) for l, r in X]


def svals(X):
    L = torch.cat([l for l, _ in X], 1)
    R = torch.cat([r for _, r in X], 0)
    r1 = torch.linalg.qr(L, mode='r').R
    r2 = torch.linalg.qr(R.t(), mode='r').R
    return torch.linalg.svdvals(r1 @ r2.t())


def describe(label, dW, WA, WB):
    n2 = nA = nAB = dA = dAB = 0.0
    top16 = top64 = 0.0
    pr = []
    for k in WA:
        X = dW[k]
        s = svals(X) ** 2
        tot = float(s.sum())
        n2 += tot
        top16 += float(s[:16].sum()); top64 += float(s[:64].sum())
        pr.append(float(s.sum() ** 2 / (s ** 2).sum()))
        AB = WB[k] + neg(WA[k])
        nA += inner(WA[k], WA[k]); nAB += inner(AB, AB)
        dA += inner(X, WA[k]); dAB += inner(X, AB)
    pr.sort()
    print(f'   {label:<26} size {n2 ** 0.5 / nA ** 0.5:.3f} | top16 {top16 / n2:.2f} top64 {top64 / n2:.2f} | ranks {pr[len(pr) // 2]:.1f} '
          f'| along A {dA / nA:+.3f} | toward B {dAB / nAB:+.3f} | cos with B-A {dAB / (n2 * nAB) ** 0.5:+.2f}, with -A {-dA / (n2 * nA) ** 0.5:+.2f}')
    return n2


def main():
    for A, B in PAIRS:
        WA, WB = persona(A), persona(B)
        nA = sum(inner(WA[k], WA[k]) for k in WA); nB = sum(inner(WB[k], WB[k]) for k in WB)
        AB = {k: WB[k] + neg(WA[k]) for k in WA}
        nAB = sum(inner(AB[k], AB[k]) for k in WA)
        print(f'===== {A} -> {B}: {len(WA)} projections; |W_B| / |W_A| {nB ** 0.5 / nA ** 0.5:.2f}, |W_B - W_A| / |W_A| {nAB ** 0.5 / nA ** 0.5:.2f}, '
              f'cos(W_A, W_B) {sum(inner(WA[k], WB[k]) for k in WA) / (nA * nB) ** 0.5:+.2f}')
        changes = {}
        for lab in ('matched', '200'):
            f = f'runs/lm/inplace-{A}-{B}-s0-{lab}.pt'
            if not os.path.exists(f):
                continue
            st = torch.load(f, map_location='cpu')
            dW = {}
            for k in WA:
                a1, b1 = st['factors'][k]
                dW[k] = [(b1.double() * st['scale'], a1.double())] + neg(WA[k])
            changes[f'in place, {st["step"]} steps'] = dW
            del st
        for lab, f in (('coat, 25 steps', f'runs/lm/ct-{A}-{B}-ct25.pt'), ('coat, 200 steps', f'runs/lm/ct-{A}-{B}.pt')):
            if not os.path.exists(f):
                continue
            st = torch.load(f, map_location='cpu')
            s = st.get('alpha', 32) / st.get('r', 16)
            changes[lab + f' (rank {st.get("r", 16)})'] = {k: [(st['ct'][k][1].double() * s, st['ct'][k][0].double())] for k in WA}
            del st
        norms = {lab: describe(lab, dW, WA, WB) for lab, dW in changes.items()}
        labs = list(changes)
        for i, x in enumerate(labs):
            for y in labs[i + 1:]:
                c = sum(inner(changes[x][k], changes[y][k]) for k in WA) / (norms[x] * norms[y]) ** 0.5
                print(f'   cos({x}; {y}) {c:+.2f}')
        sys.stdout.flush()


if __name__ == '__main__':
    main()
