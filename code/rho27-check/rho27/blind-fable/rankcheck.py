# Independent, GL-invariant explanation of the (178, 3) result: ranks of quadratic-form differences.
import numpy as np, itertools
from common import *
P = np.load(HERE + '/profiles.npy')
def rank(q):  # rank of the symplectic form of quadratic part q (15-bit)
    M = np.zeros((6, 6), int)
    for k, (i, j) in enumerate(PAIRS):
        if (q >> k) & 1: M[i, j] = M[j, i] = 1
    r = 0; A = M.copy()
    for col in range(6):
        p = [i for i in range(r, 6) if A[i, col]]
        if not p: continue
        A[[r, p[0]]] = A[[p[0], r]]
        for i in range(6):
            if i != r and A[i, col]: A[i] ^= A[r]
        r += 1
    return r
B = np.nonzero(P[3] == 28)[0]; L = np.nonzero(P[178] == 13)[0]
dB = {}
for x, y in itertools.combinations(B.tolist(), 2): dB[x ^ y] = 1
span_is_affine = len(dB) == 63
from collections import Counter
print("class 3: 64 bent points; distinct nonzero differences:", len(dB), "(63 means an affine subspace)")
print("ranks of those differences:", Counter(rank(d) for d in dB))
print("class 178: 4 minimum points", L.tolist(), "; ranks of pairwise differences:", [rank(x ^ y) for x, y in itertools.combinations(L.tolist(), 2)])
