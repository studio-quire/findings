"""Part A (blind): exact enumeration of what survives the counting constraints, sigma = -1 branch.
Units: a position's defect e = (deficit of its squared value from the extreme)/(16M), M = 2^m.
  c=0, Q=0: |W| = M-16j        e = 2j - 16j^2/M           (j = M/16 is a zero)
  c=0, Q=1: |W| = M-8-16j      e = 2j(1-8/M) - 16j^2/M
  c=1:      |W - 4(-1)^Q| = M-16j   e = 2j - 16j^2/M
Constraints:
  (I)   2z + (2+8/M) delta + (8/M) delta0 <= 20 - 32/M        (generalised Lemma 4 with (9),(10))
  (O)   delta0 contains a zero (the origin, Q(0)=0)
  (S)   |supp u| integer  <=>  delta0 = -2 mod M/8
  (II)  z + 2w = M - 2 - delta, so delta is an integer, = z mod 2
  (Z)   z even, z != 2
  (W)   z = 0 => w odd
Survivors are printed; the remaining arguments (Lemma 5 analogue for z >= 4, parity lemma for z = 0)
are applied by hand in blind.md."""
from fractions import Fraction as F
import sys

def survivors(m):
    M = 1 << m
    c0 = [("Q0|W|=%d" % (M-16*j), F(2*j) - F(16*j*j, M)) for j in range(1, M//16+1)]
    c0 += [("Q1|W|=%d" % (M-8-16*j), F(2*j)*(1-F(8, M)) - F(16*j*j, M)) for j in range(1, M//16)]
    c1 = [("c1|X|=%d" % (M//16-j), F(2*j) - F(16*j*j, M)) for j in range(1, M//16+1)]
    zero = F(M, 16)
    bound = 20 - F(32, M)
    out = []
    def cost(z, d0, d1): return 2*z + (2+F(8, M))*(d0+d1) + F(8, M)*d0
    def rec1(z, d0, pick0, i, d1, pick1):
        if cost(z, d0, d1) > bound: return
        d = d0 + d1
        if d.denominator == 1 and (d - z) % 2 == 0 and (d0 + 2) % F(M, 8) == 0:
            w2 = M - 2 - d - z
            if not (z == 0 and (w2 // 2) % 2 == 0):
                out.append((z, int(w2)//2, d0, d1, tuple(pick0), tuple(pick1)))
        for t in range(i, len(c1)):
            rec1(z, d0, pick0, t, d1 + c1[t][1], pick1 + [c1[t][0]])
    def rec0(z, d0, pick0, i):
        if cost(z, d0, 0) > bound: return
        rec1(z, d0, pick0, 0, F(0), [])
        for t in range(i, len(c0)):
            rec0(z, d0 + c0[t][1], pick0 + [c0[t][0]], t)
    for z in (0, 4, 6, 8, 10):
        rec0(z, zero, ["origin"], 0)
    return out

for m in range(5, int(sys.argv[1]) if len(sys.argv) > 1 else 13):
    s = survivors(m)
    print(f"m={m}: {len(s)} survivor(s)")
    for z, w, d0, d1, p0, p1 in s:
        print(f"   z={z} w={w} delta0={d0} delta1={d1}  c0:{p0}  c1:{p1}")
