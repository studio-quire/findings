"""The Taniguchi family at n = 8, from its formula (Goloeglu-Koelsch's bivariate form, as quoted in the README of
Bellini's database): F(x, y) = (x^(q+1) + x y^q + d y^(q+1), x y^(q^2)) on F_16 x F_16, q = 2^k, k = 1, 3, for the d
with x^(q+1) + x + d != 0 on F_16. Own field arithmetic (F_16 = F_2[t]/(t^4 + t + 1)); (x, y) <-> x + 16 y.
Writes 'tan_k<k>_d<d><TAB>lut' lines for scan_luts, and prints each member's class key (apn/bellini_key.py)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'apn'))
import numpy as np
import bellini_key as bk

def mul(a, b):
    r = 0
    for i in range(4):
        if b >> i & 1: r ^= a << i
    for i in range(7, 3, -1):
        if r >> i & 1: r ^= 0b10011 << (i - 4)
    return r
def pw(a, e):
    r = 1
    for _ in range(e): r = mul(r, a)
    return r
out = open(sys.argv[1], 'w', newline='\n'); out.write('inv\tlut\n')
for k in (1, 3):
    q = 1 << k
    for d in range(16):
        if any((pw(x, q + 1) ^ x ^ d) == 0 for x in range(16)): continue
        F = []
        for v in range(256):
            x, y = v & 15, v >> 4
            f = pw(x, q + 1) ^ mul(x, pw(y, q)) ^ mul(d, pw(y, q + 1))
            g = mul(x, pw(y, q * q))
            F.append(f | g << 4)
        key = bk.key(np.array(F, dtype=np.int64))
        print('k', k, 'd', d, 'key', key)
        out.write('tan_k%d_d%d\t%s\n' % (k, d, ','.join(map(str, F))))
