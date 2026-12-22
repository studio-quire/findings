"""Part B: checks of my own on Rowen's README (not using his code).
 1. reps-1.txt: bent, algebraic degree, the derivative invariant (pairwise different), which is quadratic.
 2. Lemma 6 at k = 5, exhaustively over all C(64,5) h for each rep, by a different loop structure (numpy).
 3. Step 9's lambda = 0, wt = 2^(2m-2) - 2^(m-1) branch re-enumerated in my Part A units, with Rowen's pairing rule
    for z = 0 (c = 0 defects in equal pairs) and WITHOUT my parity rule 'w odd', to see exactly what his route leaves."""
import sys, itertools
import numpy as np
from fractions import Fraction as F

def wht_rows(A):
    A = A.astype(np.int32); n = A.shape[-1]; h = 1
    while h < n:
        B = A.reshape(A.shape[0], -1, 2, h)
        A = np.stack([B[:, :, 0]+B[:, :, 1], B[:, :, 0]-B[:, :, 1]], 2).reshape(A.shape[0], -1); h *= 2
    return A

X = np.arange(64)
reps = [int(l, 16) for l in open("../reps-1.txt").read().split()]
Hm = np.array([[1-2*(bin(a & x).count("1") & 1) for x in range(64)] for a in range(64)], dtype=np.int32)
for f in reps:
    tt = np.array([(f >> x) & 1 for x in range(64)], dtype=np.int64)
    W = wht_rows((1-2*tt)[None, :])[0]
    assert np.all(np.abs(W) == 8)
    anf = tt.copy()
    for i in range(6):
        anf = anf ^ np.where(X >> i & 1, anf[X ^ (1 << i)], 0)
    deg = max(bin(x).count("1") for x in range(64) if anf[x])
    inv = sorted(int(np.abs(wht_rows((1-2*(tt ^ tt[X ^ a]))[None, :])).max()) for a in range(1, 64))
    print(f"{f:016x} bent, degree {deg}, invariant counts {sorted((v, inv.count(v)) for v in set(inv))}")

if "lemma6" in sys.argv:
    trip = np.array(list(itertools.combinations(range(64), 3)), dtype=np.int64)
    for f in reps:
        tt = np.array([(f >> x) & 1 for x in range(64)], dtype=np.int64)
        W = wht_rows((1-2*tt)[None, :])[0].astype(np.int16)
        C = (2*(1-2*tt)[:, None]*Hm.T).astype(np.int16)        # C[x][a] = 2(-1)^(f(x)+a.x)
        best = 99; cnt = 0; total = 0
        for i in range(64):
            for j in range(i+1, 64):
                t = trip[trip[:, 0] > j]
                if not len(t): continue
                V = W[None, :] - C[i] - C[j] - C[t[:, 0]] - C[t[:, 1]] - C[t[:, 2]]
                mx = np.abs(V).max(1)
                total += len(t); mn = int(mx.min())
                if mn < best: best, cnt = mn, 0
                if mn == best: cnt += int((mx == best).sum())
        print(f"{f:016x} k=5: {total} h, largest nl {32-best//2}, reached by {cnt}")

def branch(m, pairing):
    M = 1 << m
    q0 = [("Q0|W|=%d" % (M-16*j), F(2*j)-F(16*j*j, M)) for j in range(1, M//16+1)]
    q1 = [("Q1|W|=%d" % (M-8-16*j), F(2*j)*(1-F(8, M))-F(16*j*j, M)) for j in range(1, M//16)]
    c0 = q0 + q1
    c1 = [("c1 dev=%d" % (M-16*j), F(2*j)-F(16*j*j, M)) for j in range(1, M//16+1)]
    zero = F(M, 16); bound = 20-F(32, M); out = []
    cost = lambda z, d0, d1: 2*z + (2+F(8, M))*(d0+d1) + F(8, M)*d0
    for z in (0, 4, 6, 8, 10):
        mult = 2 if (pairing and z == 0) else 1
        def rec1(d0, p0, i, d1, p1):
            if cost(z, d0, d1) > bound: return
            d = d0+d1
            if d.denominator == 1 and (d-z) % 2 == 0 and (d0+2) % F(M, 8) == 0:
                out.append((z, int(M-2-d-z)//2, d0, d1, tuple(p0), tuple(p1)))
            for t in range(i, len(c1)): rec1(d0, p0, t, d1+c1[t][1], p1+[c1[t][0]])
        def rec0(d0, p0, i):
            if cost(z, d0, 0) > bound: return
            rec1(d0, p0, 0, F(0), [])
            for t in range(i, len(c0)): rec0(d0+mult*c0[t][1], p0+[c0[t][0]]*mult, t)
        rec0(mult*zero, ["zero"]*mult, 0)
    return out

for m in range(5, 11):
    for pairing in (False, True):
        s = branch(m, pairing)
        print(f"m={m} pairing={pairing}: {len(s)} left before Lemma 5 / parity")
        for r in s: print("    z=%d w=%d delta0=%s delta1=%s c0=%s c1=%s" % r)
