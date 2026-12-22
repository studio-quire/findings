"""Part A (blind): test the identities of the generalised two-block argument on random
balanced functions in 2m = 8, 10 variables. None of these need the hypothesis |W| <= 2^m+4;
they are the exact identities/congruences the inequalities are built from.
Bit i of an integer is coordinate i; the last coordinate (c) is bit N-1."""
import sys, random
import numpy as np

def wht(a):
    a = np.array(a, dtype=np.int64); n = len(a); h = 1
    while h < n:
        a = a.reshape(-1, 2, h); a = np.stack([a[:,0]+a[:,1], a[:,0]-a[:,1]], 1).reshape(-1); h *= 2
    return a

def par(x): return bin(x).count("1") & 1

def run(m, rng):
    N = 2*m; n = N-1; k = m-1; M = 1 << m; size = 1 << N
    while True:
        tt = np.zeros(size, dtype=np.int64); tt[rng.sample(range(size), size//2)] = 1
        b = 0
        for x in np.nonzero(tt)[0]: b ^= int(x)
        if b: break
    # f'(x) = f(Mx), M e_last = b
    i = max(j for j in range(N) if b >> j & 1)
    cols = [1 << j for j in range(N)]; cols[i] = 1 << (N-1); cols[N-1] = b
    if i == N-1: cols = [1 << j for j in range(N-1)] + [b]
    Mx = np.zeros(size, dtype=np.int64)
    for j in range(N): Mx[(np.arange(size) >> j & 1) == 1] ^= cols[j]
    f = tt[Mx]
    supp = np.nonzero(f)[0]
    bb = 0
    for x in supp: bb ^= int(x)
    assert bb == 1 << (N-1)
    # shift d = (s,t) read off from X_i, X_ij
    X = [int(((supp >> a) & 1).sum()) for a in range(N)]
    s = 0
    for a in range(n):
        if int((((supp >> a) & 1) & ((supp >> n) & 1)).sum()) & 1: s |= 1 << a
    t = ((X[n]-1)//2) & 1
    d = s | (t << n)
    g = f[np.arange(size) ^ d]
    W = wht(1-2*g)
    W0, W1 = W[:1 << n], W[1 << n:]
    Q = (W0 // 8) & 1
    assert np.all(W0 % 16 == 8*Q) and np.all(W1 % 16 == (4+8*Q) % 16), "Prop 1 congruence"
    assert Q[0] == 0
    # Q quadratic: polar form bilinear
    Bq = lambda x, y: int(Q[x ^ y] ^ Q[x] ^ Q[y])
    for _ in range(300):
        x, y, z_ = (rng.randrange(1 << n) for _ in range(3))
        assert Bq(x ^ y, z_) == Bq(x, z_) ^ Bq(y, z_)
    rad = [r for r in range(1, 1 << n) if all(Bq(1 << j, r) == 0 for j in range(n))]
    if len(rad) != 1: return "rank<2m-2"
    r0 = rad[0]
    i = max(j for j in range(n) if r0 >> j & 1)
    cols = [1 << j for j in range(n)]; cols[i] = 1 << (n-1); cols[n-1] = r0
    if i == n-1: cols = [1 << j for j in range(n-1)] + [r0]
    Ba = np.zeros(1 << n, dtype=np.int64)
    for j in range(n): Ba[(np.arange(1 << n) >> j & 1) == 1] ^= cols[j]
    W0, W1, Q = W0[Ba], W1[Ba], Q[Ba]
    gs = wht(np.concatenate([W0, W1])) // size       # the function with this spectrum
    assert np.all(np.abs(gs) == 1)
    g0, g1 = gs[:1 << n], gs[1 << n:]
    u, v = (g0+g1)//2, (g0-g1)//2
    assert np.all(2*wht(u) == W0) and np.all(2*wht(v) == W1)
    h = 1 << (2*k)
    p = Q[:h]; lam = int(Q[h])
    assert np.all(Q[h:] == p ^ lam)
    eps = wht(1-2*p); assert np.all(np.abs(eps) == 1 << k); eps //= 1 << k
    sgnQ = 1-2*Q
    D0 = int((M*M - W0**2).sum()); D1 = int((M*M - (W1-4*sgnQ)**2).sum())
    lhs = 8*int((W1*sgnQ).sum())
    assert lhs == 16*(1 << n) + D0 + D1, "defect identity"
    halves = lambda a: (a[:h], a[h:]) if lam == 0 else (a[h:], a[:h])
    vL, vR = halves(v); uL, uR = halves(u)
    z = int((vL == 0).sum()); w = int((vL == -eps).sum())
    assert int((W1*sgnQ).sum()) == (1 << (m+1))*(h - z - 2*w)
    assert int(np.abs(vR).sum()) * (1 << (2*m+1)) == z*(1 << (2*m+1)) + D0, "|supp vR| = z + D0/2^(2m+1)"
    wtQ = int(Q.sum()); sig = (wtQ - (1 << (n-1))) // (1 << (m-1))
    assert wtQ == (1 << (n-1)) + sig*(1 << (m-1)) and sig in (-1, 0, 1) and (sig == 0) == (lam == 1)
    # budget identity: 16M(z+2w) = 16M((M/2)(1-sig)+2 sig) - D0' - D1
    D0p = D0 - wtQ*(16*M-64)
    assert 16*M*(z+2*w) == 16*M*((M//2)*(1-sig) + 2*sig) - D0p - D1, "budget identity"
    HuL, HuR, HvL, HvR = wht(uL), wht(uR), wht(vL), wht(vR)
    if lam == 0:
        assert np.all(HuL % 4 == 0) and np.all(HuR % 4 == 0) and np.all(HvR % 4 == 0) and np.all(HvL % 4 == 2)
    else:
        assert np.all(HuL % 4 == 2) and np.all(HuR % 4 == 2) and np.all(HvR % 4 == 0) and np.all(HvL % 4 == 2)
    return f"lam={lam} sig={sig} z={z} w={w}"

def parity_lemma(k, rng):
    """eps = dual of a Maiorana-McFarland bent p on 2k vars; vL = eps flipped on an odd set D.
    Then sum_a (-1)^((H vL(a) - 2(-1)^p(a))/4) = +-2^k."""
    h = 1 << (2*k); mask = (1 << k)-1
    perm = list(range(1 << k)); rng.shuffle(perm)
    gg = [rng.randrange(2) for _ in range(1 << k)]
    p = np.array([par(perm[x >> k] & (x & mask)) ^ gg[x >> k] for x in range(h)])
    eps = wht(1-2*p) // (1 << k)
    wsz = rng.randrange(1, h, 2)
    vL = eps.copy(); vL[rng.sample(range(h), wsz)] *= -1
    H = wht(vL); e = (H - 2*(1-2*p))
    assert np.all(e % 4 == 0)
    S = int((1-2*((e//4) & 1)).sum())
    assert abs(S) == 1 << k, (S, k)

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
for m in (4, 5):
    for _ in range(12 if m == 4 else 6): print(m, run(m, rng))
for k in (3, 4, 5):
    for _ in range(50): parity_lemma(k, rng)
print("parity lemma ok")
