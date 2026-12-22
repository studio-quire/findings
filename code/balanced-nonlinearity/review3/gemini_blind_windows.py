from fractions import Fraction
import math

for m in [4, 5, 6, 7, 8]:
    M = Fraction(2**m)
    K = M + 4
    s_min = M*(M + 4)*(M - 4) / (4*(M + 8))
    assert s_min == M**2/4 - 2*M + 12 - Fraction(96, M + 8)
    print(f"m={m} (M={M}, K={K}): s_min={s_min}")
    for eps in (-1, 0, 1):
        k = M**2/4 + eps*M/2
        s_max = M**2/4 - 8*(M - 4)*k / M**2 - Fraction(1, 2)
        assert s_max == M**2/4 - 2*M + Fraction(15, 2) - 4*eps + 16*eps/M
        gap = s_max - s_min
        assert gap == Fraction(-9, 2) - 4*eps + 16*eps/M + Fraction(96, M + 8)
        ints = list(range(math.ceil(s_min), math.floor(s_max) + 1))
        evens = [x for x in ints if x % 2 == 0]
        print(f"  eps={eps:+d}, k={int(k)}: s_max={s_max}, gap={gap}, ints={ints}, evens={evens}")
        if eps == -1:
            for s in evens:
                z_max = (M + 8)*(s - s_min) / 8
                c_lo = (M/8)*(M**2/4 + 4 - s)
                c_hi = (M/8)*(K + 4*s/K)
                print(f"    4.1.3 s={s}: z<={z_max}, C/2^{m+1} in [{c_lo}, {c_hi}] (width {c_hi-c_lo})")
