"""Reviewer's spot check of Prop 26 (Fable 5.2, 2026-12-17), own code: for each of the 8 representatives and NP random
homogeneous cubics P in 6 variables, the number of relative labels s (all 2^15) with min_q A(q) + B(q + s) > 37, by
exact integer XOR convolution of the cost-level indicators; and for a few (P, s) the slice formula's exact minimum
against a direct nl2 over all 2^21 homogeneous quadratic labels of 7 variables (Walsh transform on 128 points)."""
import sys, os, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from rb_common import parse
NP = int(sys.argv[1])
def fwht(S, n):
    S = S.copy(); h = 1
    while h < n:
        S = S.reshape(-1, n // (2 * h), 2, h)
        S = np.concatenate([S[:, :, 0] + S[:, :, 1], S[:, :, 0] - S[:, :, 1]], axis=2).reshape(-1, n)
        h *= 2
    return S
def tables(nv):
    X = np.arange(1 << nv)
    mono = lambda m: ((X & m) == m).astype(np.int8)
    M2 = [m for m in range(1 << nv) if bin(m).count('1') == 2]
    M3 = [m for m in range(1 << nv) if bin(m).count('1') == 3]
    return X, mono, M2, M3
X6, mono6, M2_6, M3_6 = tables(6)
QT = np.zeros((1 << 15, 64), dtype=np.int8)
for k, m in enumerate(M2_6): QT[((np.arange(1 << 15) >> k) & 1) == 1] ^= mono6(m)
def prof(f):
    return (64 - np.abs(fwht((1 - 2 * (QT ^ f)).astype(np.int32), 64)).max(axis=1)) // 2
def tt7(ms):
    X = np.arange(128); f = np.zeros(128, dtype=np.int8)
    for m in ms: f ^= ((X & m) == m).astype(np.int8)
    return f
def xorconv_count(A, B, bound):
    """number of q with A[q] + B[q ^ s] <= bound, for every s."""
    tot = np.zeros(1 << 15, dtype=np.int64)
    for va in np.unique(A):
        ia = fwht((A == va).astype(np.int64).reshape(1, -1), 1 << 15)[0]
        ib = fwht((B <= bound - va).astype(np.int64).reshape(1, -1), 1 << 15)[0]
        c = fwht((ia * ib).reshape(1, -1), 1 << 15)[0]
        assert (c % (1 << 15) == 0).all()
        tot += c >> 15
    return tot
def nl2_7(f):
    X7, mono7, M2_7, _ = tables(7)
    best = 128
    base = np.zeros((1 << 13, 128), dtype=np.int8)
    for k in range(13): base[((np.arange(1 << 13) >> k) & 1) == 1] ^= mono7(M2_7[k])
    for hi in range(1 << 8):
        g = f.copy()
        for k in range(8):
            if hi >> k & 1: g ^= mono7(M2_7[13 + k])
        W = fwht((1 - 2 * (base ^ g)).astype(np.int32), 128)
        best = min(best, int((128 - np.abs(W).max()) // 2))
    return best
reps = [l.strip() for l in open('runs/rm38/p26/reps.txt') if l.strip()]
rng = random.Random(26)
for r, anf in enumerate(reps):
    O = tt7(parse(anf)); f0, f1 = O[:64], O[64:]
    worst = 0; nfail = 0
    for it in range(NP):
        P = np.zeros(64, dtype=np.int8)
        pm = rng.getrandbits(20) if it else 0
        for k, m in enumerate(M3_6):
            if pm >> k & 1: P ^= mono6(m)
        A, B = prof(f0 ^ P), prof(f1 ^ P)
        cnt = xorconv_count(A, B, 37)
        nfail += int((cnt <= 0).sum())
        if it < 1:   # brute-force comparison at one random s
            s = rng.getrandbits(15)
            exact = int((A + B[np.arange(1 << 15) ^ s]).min())
            brute = nl2_7(np.concatenate([f0 ^ P, f1 ^ P ^ QT[s]]))
            print(f'  rep {r} P#{it} s {s}: slice formula {exact}, brute force over 2^21 labels {brute}', 'agree' if exact == brute else 'DISAGREE')
    print(f'rep {r}: {NP} cubics P x 32768 s, labels s with no q at <= 37: {nfail}'); sys.stdout.flush()
