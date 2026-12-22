"""Second proof at m = 4, branch by branch, in exact arithmetic, plus the parity identity (P) on F_2^6.
Written for the third review (Claude Fable 5.2, 2026-12-16) from the relations (E), (S), (U), (V), (V') as the page
states them; it shares no code with cases.py. Standard library only."""
from fractions import Fraction as Fr
import random

m = 4; n = 2 * m; M = 2 ** m; K = M + 4
beta = 2 + Fr(8, M)                                # (V)'s coefficient 2 + 2^(3-m)

def relations(k, D, F):
    C = 2 ** n + (2 * M - 8) * k + Fr(D + F, 8)                    # (E)
    zw = 2 ** (n - 2) - C / (2 * M)                                # (S): z + 2w
    sumM2 = (2 ** (n - 1) - k) * M * M + k * (M - 8) ** 2
    s = Fr(sumM2 - D, 2 ** (n + 1))                                # (U)
    return C, zw, s

def slack(k, D, F, z):                             # (V) minus (V'): must be >= 0
    C, zw, s = relations(k, D, F)
    return 4 + beta * zw - z - (2 ** (n - 2) - s + z)

# the budget as a linear form: slack = const - 2z - c0 D - c1 F
for name, k in (('lambda=1', 64), ('heavy', 72), ('light', 56)):
    const = slack(k, 0, 0, 0)
    c0 = const - slack(k, 1, 0, 0); c1 = const - slack(k, 0, 1, 0); cz = const - slack(k, 0, 0, 1)
    print(f'{name}: k={k}: 2z + c0 D + c1 F <= {const} with cz={cz}, 256*c0={256*c0}, 256*c1={256*c1};'
          f' z+2w = {relations(k,0,0)[1]} - (D+F)/256')
    assert cz == 2 and c0 == Fr(3, 256) and c1 == Fr(5, 512)

# admissible terms at m = 4: D-terms 0 or 256 (W in {0,+-16} at Q=0, +-8 at Q=1); F-terms 0 or 256 (t in {-12,4,20})
assert {M * M - x * x for x in (0, 16, -16)} == {0, 256} and (M - 8) ** 2 - 64 == 0
assert {(K - t) * (t + K - 8) for t in (-12, 4, 20)} == {0, 256}

# lambda = 1: budget 0, D >= 256
assert slack(64, 256, 0, 0) < 0
# heavy weight: enumerate h0 >= 1 zeros, h1 values t = 4, z even, w >= 0, s a nonnegative even integer
left = []
for h0 in range(1, 9):
    for h1 in range(0, 9):
        C, zw, s = relations(72, 256 * h0, 256 * h1)
        if zw < 0 or zw.denominator != 1: continue
        for z in range(0, int(zw) + 1, 2):
            if (zw - z) % 2: continue
            if s.denominator != 1: continue
            if slack(72, 256 * h0, 256 * h1, z) >= 0: left.append((h0, h1, z))
            else: print(f'heavy: h0={h0} h1={h1} z={z} w={(zw-z)//2} s={s}: (V\')={2**(n-2)-s+z} against (V)={4+beta*zw-z}')
print('heavy weight left:', left); assert not left
# light weight: z in {0,4,6} (z even, z != 2, z <= 7); Lemma 5 count; (P) count
def lemma5(z): return Fr(2 ** (n - 2) * z - 2 ** (m - 1) * z * (z - 2), 32)
assert lemma5(4) == 6 and lemma5(6) == 6
left = []
for z in range(0, 40, 2):
    for h0 in range(1, 12):
        for h1 in range(0, 12):
            if slack(56, 256 * h0, 256 * h1, z) < 0: continue
            if z == 2: continue
            if z in (4, 6) and h0 < lemma5(z): continue
            if z == 0 and h1 < 2 ** (n - 3) - 2 ** (m - 2): continue
            left.append((z, h0, h1))
print('light weight left:', left, '| largest z in budget with one zero:', max(z for z in range(40) if slack(56, 256, 0, z) >= 0))
assert not left
print('z = 0 needs h1 >=', 2 ** (n - 3) - 2 ** (m - 2), 'costing', (2 ** (n - 3) - 2 ** (m - 2)) * Fr(5, 2), 'against', slack(56, 0, 0, 0))

# (P) on F_2^6: p bent (Maiorana-McFarland with random permutation and g, or plus random affine change), D' odd
def hadamard(v):
    v = list(v); h = 1
    while h < len(v):
        for i in range(0, len(v), 2 * h):
            for j in range(i, i + h):
                v[j], v[j + h] = v[j] + v[j + h], v[j] - v[j + h]
        h *= 2
    return v
rng = random.Random(1216); d = n - 2; N = 1 << d; seen = set(); trials = 0
for _ in range(400):
    perm = list(range(8)); rng.shuffle(perm); g = [rng.randrange(2) for _ in range(8)]
    lin = rng.randrange(N)
    p = [(bin((x >> 3) & perm[x & 7]).count('1') + g[x & 7] + bin(x & lin).count('1')) & 1 for x in range(N)]
    p = [b ^ p[0] for b in p]                      # p(0) = 0 as on the page
    Wp = hadamard([1 - 2 * b for b in p]); assert all(abs(x) == 8 for x in Wp)
    eps = [x // 8 for x in Wp]
    for w in (1, 3, 5, 7, 9, 13):
        Dp = rng.sample(range(N), w)
        vL = [-eps[x] if x in Dp else eps[x] for x in range(N)]
        H = hadamard(vL)
        S = [(H[a] - 2 * (1 - 2 * p[a])) for a in range(N)]
        assert all(x % 4 == 0 for x in S)          # H vL = 2(-1)^p + 4(X0 + X1)
        odd = sum((x // 4) % 2 for x in S)
        assert odd in (28, 36); seen.add(odd); trials += 1
        # an even w gives no such identity (the constant 6 - 2w is then 2 mod 4): just record it
print(f'(P) at m = 4: {trials} trials, X0 + X1 odd at {sorted(seen)} of 64 points')
