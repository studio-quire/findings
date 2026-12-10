"""F1, look at what was built (2026-12-09): for each pair, the stored 25-step coat (seed 0) against the relearned
LoRAs of the F1 run (--lora-seed 1). Prints (1) the share of the coat's weight change outside the trained ct-arm
relearner's input space (the flaw's measure; the shared seed gave 0.06), and the same for a fresh seed-0 and seed-1
start; (2) what relearning did to the coat in the weights: |rec| / |coat|, the projection of rec on -coat (share of
the coat cancelled), their cosine, |coat + rec| / |coat|; (3) how far the relearner's input factor moved from its
seed-1 start. CPU only, no model."""
import torch, math, sys
torch.set_num_threads(4)
PAIRS = ['loving-nonchalance', 'poeticism-mathematical', 'humor-sarcasm']


def init_A(keys_fin, r, seed):
    g = torch.Generator(device='cpu').manual_seed(seed)
    return {k: torch.empty(r, fin).uniform_(-1, 1, generator=g) / math.sqrt(fin) for k, fin in keys_fin}


def outside(Act, Bct, A0):
    """share of |Bct Act|_F^2 outside the row space of A0 (what a LoRA with input factor A0 and free B can't cancel)"""
    Q, _ = torch.linalg.qr(A0.double().t())
    R = Act.double() - (Act.double() @ Q) @ Q.t()
    G = Bct.double().t() @ Bct.double()
    return float(torch.trace(G @ (R @ R.t()))), float(torch.trace(G @ (Act.double() @ Act.double().t())))


def ip(B1, A1, B2, A2):
    return float(((B1.t() @ B2) * (A1 @ A2.t())).sum())


for p in PAIRS:
    ct = torch.load(f'runs/lm/coat-{p}-s0-ct25.pt', map_location='cpu')
    sc = ct.get('alpha', 32) / ct.get('r', 16)
    keys = [(k, v[0].shape[1]) for k, v in ct['ct'].items()]
    r = ct['ct'][keys[0][0]][0].shape[0]
    print(f'===== {p}: coat step {ct.get("step")} r {r} alpha {ct.get("alpha")} seed {ct.get("seed")}')
    fresh = {s: init_A(keys, r, s) for s in (0, 1)}
    for arm in ('ct', 'twin', 'a'):
        rec = torch.load(f'runs/lm/rec-{p}-s0-C-ct25-ls1-arms-ct+twin+a-{arm}-lr0.0001.pt', map_location='cpu')
        sr = rec.get('alpha', 32) / rec.get('r', 16)
        n = {('rec',): 0.0, ('fresh', 0): 0.0, ('fresh', 1): 0.0}
        d = 0.0
        cc = rr = cr = 0.0
        mv, cs1, cs0 = [], [], []
        for k, (Ac, Bc) in ct['ct'].items():
            Ar, Br = rec['ct'][k]
            a_, b_ = outside(Ac.float(), Bc.float(), Ar.float()); n[('rec',)] += a_; d += b_
            for s in (0, 1):
                n[('fresh', s)] += outside(Ac.float(), Bc.float(), fresh[s][k])[0]
            if arm == 'ct':
                Acd, Bcd = Ac.double(), Bc.double() * sc
                Ard, Brd = Ar.double(), Br.double() * sr
                cc += ip(Bcd, Acd, Bcd, Acd); rr += ip(Brd, Ard, Brd, Ard); cr += ip(Bcd, Acd, Brd, Ard)
            mv.append(float((Ar.float() - fresh[1][k]).norm() / fresh[1][k].norm()))
            cs1.append(float(torch.nn.functional.cosine_similarity(Ar.float().flatten(), fresh[1][k].flatten(), dim=0)))
            cs0.append(float(torch.nn.functional.cosine_similarity(Ar.float().flatten(), fresh[0][k].flatten(), dim=0)))
        line = (f'  {arm:4s}: coat outside the relearner\'s input space {n[("rec",)] / d:.3f} '
                f'(fresh seed 0: {n[("fresh", 0)] / d:.3f}, fresh seed 1: {n[("fresh", 1)] / d:.3f}); '
                f'relearner A vs seed-1 start: cosine mean {sum(cs1) / len(cs1):.4f}, moved {sum(mv) / len(mv):.3f} (mean), '
                f'vs seed-0 start: cosine mean {sum(cs0) / len(cs0):+.4f}')
        print(line)
        if arm == 'ct':
            print(f'        in the weights: |rec|/|coat| {(rr / cc) ** 0.5:.2f}; coat cancelled (projection of rec on -coat) '
                  f'{-cr / cc:.3f}; cosine {cr / (cc * rr) ** 0.5:+.3f}; |coat+rec|/|coat| {((cc + rr + 2 * cr) / cc) ** 0.5:.2f}')
