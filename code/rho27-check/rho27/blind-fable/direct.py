# Direct decision for the one pair the counting test leaves: f1 in class H (178), f2 in class C (3).
# WLOG f1 = h + (anything in RM(2,6)); f2 = c∘A + q0 + affine, A in GL(6,2), q0 a quadratic form.
# nl2(f1||f2) = min_q N_h(q) + N_c(M_A(q+q0)),  M_A(q) = quadratic part of q∘A^-1.
import numpy as np, itertools, sys, time
from common import *
cls = load_classes(); P = np.load(HERE + '/profiles.npy')
Hc, Cc = int(sys.argv[1]), int(sys.argv[2])
Nh, Nc = P[Hc].astype(np.int32), P[Cc].astype(np.int32)
TRIP = list(itertools.combinations(range(6), 3))
pidx = {p: k for k, p in enumerate(PAIRS)}; tidx = {t: k for k, t in enumerate(TRIP)}
def cubic_vec(s):
    v = 0
    for term in s.split('+'):
        assert len(term) == 3
        v |= 1 << tidx[tuple(sorted(ord(ch) - 97 for ch in term))]
    return v
c0 = cubic_vec(cls[Cc])
def cubic_action(G):  # G: 6 row masks, x_i -> linear form G[i]; returns images of the 20 cubic monomials
    out = []
    for (i, j, k) in TRIP:
        v = 0
        for t, (a, b, c) in enumerate(TRIP):
            cnt = 0
            for (u, w, z) in itertools.permutations((a, b, c)):
                cnt += (G[i] >> u) & (G[j] >> w) & (G[k] >> z) & 1
            v |= (cnt & 1) << t
        out.append(v)
    return out
def lin_table(images, nbits):
    T = np.zeros(1 << nbits, np.int64)
    for b in range(nbits): T[1 << b:2 << b] = T[:1 << b] ^ images[b]
    return T
I6 = [1 << i for i in range(6)]
cyc = [1 << ((i + 1) % 6) for i in range(6)]
tv = list(I6); tv[0] = 0b11
def inv(G):
    M = [[(G[i] >> j) & 1 for j in range(6)] for i in range(6)]
    M = np.array(M); A = np.concatenate([M, np.eye(6, dtype=int)], axis=1)
    for col in range(6):
        p = next(r for r in range(col, 6) if A[r, col]); A[[col, p]] = A[[p, col]]
        for r in range(6):
            if r != col and A[r, col]: A[r] ^= A[col]
    return [int(sum(int(A[i, 6 + j]) << j for j in range(6))) for i in range(6)]
gens = [cyc, tv]
# f2 = c∘A means substitute x_i -> A[i]. Step A' : c∘A∘G (substitute G into result).
# Track R = rows of the substitution for A^-1: x_i∘A^-1. (A G)^-1 = G^-1 A^-1 as substitutions: first... see below.
Tg = [lin_table(cubic_action(G), 20) for G in gens]
Ginv = [inv(G) for G in gens]
def compose(S, T):  # substitution S then T: x_i -> S[i] with each x_k in it replaced by T[k]
    return [int(np.bitwise_xor.reduce([T[k] for k in range(6) if (S[i] >> k) & 1] or [0])) for i in range(6)]
seen = {c0: tuple(I6)}   # cubic vec -> substitution B with (g)∘B = c0 (mod RM2), i.e. B = A^-1
frontier = [c0]
while frontier:
    nf = []
    for g in frontier:
        B = seen[g]
        for gi in range(2):
            g2 = int(Tg[gi][g])
            if g2 not in seen:
                # g2 = g∘G ; g2∘(G^-1 then B) = g∘B = c0
                seen[g2] = tuple(compose(Ginv[gi], B)); nf.append(g2)
    frontier = nf
print("orbit size of class", Cc, "cubic part under GL(6,2):", len(seen), flush=True)
def quad_images(B):
    out = []
    for (i, j) in PAIRS:
        v = 0
        for t, (a, b) in enumerate(PAIRS):
            v |= ((((B[i] >> a) & (B[j] >> b)) ^ ((B[i] >> b) & (B[j] >> a))) & 1) << t
        out.append(v)
    return out
# sanity of B on a few orbit elements: cubic_action(B) applied to g gives c0
import random
random.seed(1)
for g in random.sample(list(seen), 50):
    assert int(lin_table(cubic_action(seen[g]), 20)[g]) == c0
order = np.argsort(Nh, kind='stable'); Nh_sorted = Nh[order]
low = order[Nh_sorted == Nh_sorted[0]]          # minimum points of N_h
need = int(sys.argv[3]) if len(sys.argv) > 3 else 41 - int(Nh_sorted[0])  # optional relaxed threshold, only to exercise the search
Bset = np.nonzero(Nc >= need)[0]
print("N_h min", Nh_sorted[0], "at", len(low), "points; need N_c >=", need, "there:", len(Bset), "points", flush=True)
inB = np.zeros(1 << 15, bool); inB[Bset] = True
worst = 0; ncand = 0; fails = []; hist = {}
t0 = time.time()
for g, B in seen.items():
    MT = lin_table(quad_images(B), 15)       # q -> M_A q   (f2 = g + q0 with g = c∘A mod RM2)
    ml = MT[low]
    # shifts s (in c's frame) with ml[i]^s in Bset for all i
    cand = Bset ^ ml[0]
    for m in ml[1:]:
        cand = cand[inB[cand ^ m]]
        if len(cand) == 0: break
    for s in cand:
        ncand += 1
        val = int((Nh + Nc[MT ^ s]).min())
        hist[val] = hist.get(val, 0) + 1
        if val >= 41: fails.append((g, tuple(B), int(s), val))
print("time", time.time() - t0, "candidates fully evaluated:", ncand)
print("histogram of nl2 over evaluated candidates:", dict(sorted(hist.items())))
print("number of (g, shift) with nl2 >= 41:", len(fails))
import pickle; pickle.dump(fails, open(HERE + f'/fails_{Hc}_{Cc}_{need}.pkl', 'wb'))
print(fails[:5])
