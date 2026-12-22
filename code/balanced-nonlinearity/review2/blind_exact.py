"""Exact arithmetic for the [XW] argument at general m (n = 2m variables, T = 2^m, peak P = T+4).
Blind derivation, review 2. Standard library only."""
from fractions import Fraction as Fr

def lower_ranks(m):
    T = 2**m
    ok = True
    # r = 0: Q linear, k in {0, T^2/4}
    for r in range(0, m - 1):
        ks = [0, T*T//4] if r == 0 else [T*T//4 - 2**(2*m-2-r), T*T//4, T*T//4 + 2**(2*m-2-r)]
        for k in ks:
            lo = T*T + (2*T - 8)*k + Fr(T*T, 8)      # C >= this (D >= T^2, F >= 0)
            hi = T*T * 2**r                          # C <= this
            if lo <= hi: ok = False
    return ok

def top_rank(m):
    T = 2**m; P = T + 4
    out = []
    for sign, k in ((-1, T*T//4 - T//2), (0, T*T//4), (1, T*T//4 + T//2)):
        # s = T^2/4 - (8T-32)k/T^2 - D/(2T^2), D >= T^2, D >= 0 termwise
        s_hi = Fr(T*T, 4) - Fr((8*T - 32)*k, T*T) - Fr(1, 2)
        # P*C <= (T^2/4) P^2 + T^2 s and C >= (T^2/4)(T^2/4 + 4 - s)
        s_lo = Fr(P*(T*T//4 + 4 - P), P + 4)
        cand = [s for s in range(int(s_lo) - 1, int(s_hi) + 2) if s_lo <= s <= s_hi and s % 2 == 0]
        out.append((k, s_lo, s_hi, cand))
    return out

for m in range(4, 13):
    T = 2**m
    print(f"m={m} T={T} s0=T^2/4-2T={T*T//4-2*T}  lower ranks excluded: {lower_ranks(m)}")
    for k, lo, hi, cand in top_rank(m):
        print(f"   k={k}: {float(lo):.4f} <= s <= {float(hi):.4f}  even s: {cand}")

# residual analysis for m = 4, 5: z and C windows (eps = 0 forced when k = kmin)
for m in (4, 5):
    T = 2**m; P = T + 4; k = T*T//4 - T//2
    for kk, lo, hi, cand in top_rank(m):
        if kk != k: continue
        for s in cand:
            D = (Fr(T*T, 4) - Fr((8*T-32)*k, T*T) - s) * 2*T*T
            Cmin = Fr(T*T, 4)*(Fr(T*T, 4) + 4 - s)
            for z in range(0, s + 1):
                Cmax = (Fr(T*T, 4)*P*P + T*T*(s - 2*z)) / P
                if Cmax < Cmin: break
                # C = Cmin + F/8; if z = 0 parity: C/(2T) = 2 mod 4
                ints = [c for c in range(int(Cmin), int(Cmax) + 1) if c >= Cmin]
                par = [c for c in ints if c % (2*T) == 0 and (c // (2*T)) % 4 == 2]
                print(f"m={m} s={s} D={D} z={z}: {Cmin} <= C <= {float(Cmax):.2f}; "
                      f"C/2T window [{float(Cmin/(2*T)):.3f},{float(Cmax/(2*T)):.3f}]; values with C/2T=2 mod 4: {par}")
