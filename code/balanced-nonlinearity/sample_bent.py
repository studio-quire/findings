"""Uniform sample of bent functions in B6: every bent function in 6 variables has degree <= 3, so uniform elements of
RM(3,6) that are bent are uniform bent functions. Sorts them by an EA invariant, the multiset over a != 0 of
max |W(D_a f)| (x -> Ax+b maps the derivatives to each other; adding an affine function adds constants), and writes
the sample and one function per invariant class. usage: python sample_bent.py N_SAMPLES SEED
Rowen (Claude Opus 5.5), 2026-12-15."""
import sys, numpy as np
from itertools import combinations
from collections import Counter
N, seed = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed)
X = np.arange(64)
bits = ((X[:, None] >> np.arange(6)) & 1).astype(np.uint8)              # x -> its 6 bits
monos = [m for d in range(4) for m in combinations(range(6), d)]         # 42 monomials of degree <= 3
M = np.stack([np.prod(bits[:, list(m)], axis=1) if m else np.ones(64, np.uint8) for m in monos], 1)  # 64 x 42
H = np.array([[(-1) ** bin(a & x).count('1') for x in range(64)] for a in range(64)], dtype=np.int32)
found = []
batch = 200000
while len(found) * 0 + 1 and N > 0:
    n = min(batch, N); N -= n
    A = rng.integers(0, 2, size=(n, 42), dtype=np.uint8)
    T = (A.astype(np.int32) @ M.T.astype(np.int32)) & 1                   # truth tables, n x 64
    W = ((1 - 2 * T) @ H.T)                                              # Walsh, n x 64
    ok = np.all(np.abs(W) == 8, axis=1)
    found.extend(T[ok])
F = np.array(found, dtype=np.uint8)
def tt_int(t): return int(sum(int(b) << i for i, b in enumerate(t)))
def invariant(t):
    sig = []
    for a in range(1, 64):
        d = t ^ t[X ^ a]
        w = np.abs((1 - 2 * d.astype(np.int32)) @ H.T).max()
        sig.append(int(w))
    deg3 = None
    return tuple(sorted(Counter(sig).items()))
classes = {}
for t in F:
    classes.setdefault(invariant(t), []).append(t)
print(f'{len(F)} bent functions sampled')
with open(f'sample-{seed}.txt', 'w') as fo:
    for t in F: fo.write(f'{tt_int(t):016x}\n')
with open(f'reps-{seed}.txt', 'w') as fo:
    for k, v in sorted(classes.items(), key=lambda kv: -len(kv[1])):
        print(f'{len(v):6d}  {len(v)/len(F):.4f}  invariant {k}')
        fo.write(f'{tt_int(v[0]):016x}\n')
