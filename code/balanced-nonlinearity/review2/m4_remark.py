"""m = 4 (8 variables): what [XW]'s product inequality + the parity fact + [LXW]'s Lemma 5 leave.
Exact enumeration over (h0, h1, z, w); h0 = zeros of W_g(.,0), h1 = number of t = 4 (i.e. |W_g(.,1)| = 4).
T = 16, K = 20, k = 56, lambda = 0. D = 256 h0, F = 256 h1 (t in {-12, 4, 20})."""
from fractions import Fraction as Fr
left = []
for h0 in range(1, 20):
    s = Fr(64) - Fr(192*56 + 256*h0, 512)                 # step 4
    if s.denominator != 1 or s % 2: continue             # s is an even integer
    s = int(s)
    for h1 in range(0, 20):
        C = 64*(68 - s) + 32*h1                          # C = 2^(2m-2)(2^(2m-2)+4-s) + F/8
        for z in range(0, s + 1):
            P = 64*400 - 20*C + 256*(s - 2*z)            # sum_a (20-t0)(20-t1) >= 0
            if P < 0: break
            if z % 2 or z == 2: continue                 # Hu_L = 0 mod 4, = z mod 2; z = 2 impossible
            if z >= 4 and z <= 6 and h0 < 6: continue    # [LXW] Lemma 5 / Prop. 4: h0 >= 6
            if z >= 8: continue                          # excluded below by P anyway; report if reached
            # C = 32 (64 - z - 2w)
            w2 = Fr(64 - z) - Fr(C, 32)
            if w2.denominator != 1 or w2 < 0 or w2 % 2: continue
            w = int(w2) // 2
            if z == 0 and w % 2 == 0: continue           # Hv_L = 2 mod 4 => w odd
            # counting: P = 1024 n_bb + 512 n_b4 + 256 n_44, fours used n_b4 + 2 n_44 <= h1
            ok = any(1024*a + 512*b + 256*c == P and b + 2*c <= h1
                     for a in range(P//1024 + 1) for b in range(h1 + 1) for c in range(h1//2 + 1))
            if ok: left.append((h0, h1, s, z, w, C, P))
print("left:", left)
