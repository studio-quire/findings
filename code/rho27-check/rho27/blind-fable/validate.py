# Checks of the machinery in direct.py against brute force on truth tables.
import numpy as np, itertools, random, sys
sys.argv = ['x', '178', '3']
from common import *
cls = load_classes(); P = np.load(HERE + '/profiles.npy')
random.seed(7); rng = np.random.default_rng(7)
Q = all_quads()
TRIP = list(itertools.combinations(range(6), 3))
def rand_gl():
    while True:
        M = rng.integers(0, 2, (6, 6))
        A = M.copy() ; r = 0
        for col in range(6):
            p = [i for i in range(r, 6) if A[i, col]]
            if not p: break
            A[[r, p[0]]] = A[[p[0], r]]
            for i in range(6):
                if i != r and A[i, col]: A[i] ^= A[r]
            r += 1
        if r == 6: return M
def compose_tt(tt, M, t):   # x -> tt(Mx + t)
    xs = ((X[:, None] >> np.arange(6)) & 1)
    y = (xs @ M.T + t) & 1
    return tt[(y << np.arange(6)).sum(axis=1)]
def nl2_7_brute(f128):
    # independent: all 2^21 quadratic parts in 7 variables, Walsh transform of length 128
    X7 = np.arange(128)
    prs = list(itertools.combinations(range(7), 2))
    QB7 = np.array([(((X7 >> i) & (X7 >> j)) & 1) for i, j in prs], np.uint8)
    H7 = np.array([[(-1) ** bin(i & j).count('1') for j in range(128)] for i in range(128)], np.float32)
    best = 999
    for start in range(0, 1 << 21, 1 << 16):
        idx = np.arange(start, start + (1 << 16))
        bits = ((idx[:, None] >> np.arange(21)) & 1).astype(np.uint8)
        tt = ((bits @ QB7) & 1) ^ f128[None, :]
        W = (1 - 2 * tt.astype(np.float32)) @ H7
        best = min(best, int(64 - np.abs(W).max() / 2))
    return best
def trial(Hc, Cc, brute):
    h = anf_tt(cls[Hc]); c = anf_tt(cls[Cc])
    M = rand_gl(); t = rng.integers(0, 2, 6)
    q1 = Q[rng.integers(1 << 15)]; q2 = Q[rng.integers(1 << 15)]
    aff = lambda: (np.array([bin(int(x) & int(m)).count('1') & 1 for x in X], np.uint8) if (m := rng.integers(64)) is not None else 0) ^ rng.integers(2).astype(np.uint8)
    f1 = h ^ q1 ^ aff(); f2 = compose_tt(c, M, t) ^ q2 ^ aff()
    # (a) profile invariance: sorted profile of f2 equals that of class Cc
    N1 = nl_rows(Q ^ f1[None, :]); N2 = nl_rows(Q ^ f2[None, :])
    assert (np.sort(N1) == np.sort(P[Hc])).all() and (np.sort(N2) == np.sort(P[Cc])).all()
    v = int((N1 + N2).min())
    out = [Hc, Cc, v]
    if brute:
        b = nl2_7_brute(np.concatenate([f1, f2])); out.append(b); assert b == v
    return out
for k in range(3): print(trial(178, 3, True), flush=True)
print(trial(5, 0, True)); print(trial(125, 3, True))
for k in range(40): trial(random.randrange(205), random.randrange(205), False)
print("profile invariance + slice formula checks passed")
