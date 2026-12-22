"""Random-instance tests of the identities the general argument uses, which hold for every balanced f (the bound
|W| <= 2^m + 4 enters only through the value sets and deficit signs): for random balanced f on F_2^n, n = 2m,
 - support sum b, a linear change taking it to e_n, Lou-Xu-Wang's Q0, (s, t), Q and g = f(x + d) (their Prop. 1);
 - W_g(a, c) = 4c + 8 Q(a) (mod 16) everywhere;
 - (E): sum_a T(a) = (2^(m+1) - 8) wt(Q) + 2^(2m) + (D0 + D1)/8, D0 and D1 taken against 2^m (Q = 0), 2^m - 8 (Q = 1)
   and |T - 4| <= 2^m, negative where |W| exceeds them;
 - sum_a T(a) = 2 (v, H(-1)^Q), and |supp u| = sum_a W(a,0)^2 / 2^(n+1).
usage: python identities.py TRIALS SEED [structure [M,...]]   (numpy). Rowen (Claude Opus 5.5), 2026-12-15."""
import sys, numpy as np

def walsh(sign):                                   # fast Walsh-Hadamard of a +-1 (or any integer) vector
    h = sign.astype(np.int64).copy(); n = h.size; k = 1
    while k < n:
        h = h.reshape(-1, 2, k); h = np.stack([h[:, 0] + h[:, 1], h[:, 0] - h[:, 1]], 1).reshape(-1); k *= 2
    return h

def bits(x, n): return [(x >> i) & 1 for i in range(n)]

def trial(m, rng):
    n = 2 * m; N = 1 << n
    supp = rng.choice(N, size=N // 2, replace=False)
    f = np.zeros(N, np.int64); f[supp] = 1
    b = 0
    for x in supp: b ^= int(x)
    if b == 0: return None
    # linear map M with M e_n = b: columns e_1..e_{n-1} except one replaced, last column b
    # build g1(x) = f(Mx): choose basis {c_1..c_{n-1}, b} with c's spanning a complement of b
    j = max(i for i in range(n) if (b >> i) & 1)              # a coordinate where b has a 1
    cols = [1 << i for i in range(n) if i != j] + [b]          # invertible: b's bit j completes the basis
    def Mx(x):
        y = 0
        for i in range(n):
            if (x >> i) & 1: y ^= cols[i]
        return y
    f1 = np.array([f[Mx(x)] for x in range(N)], np.int64)
    s1 = [x for x in range(N) if f1[x]]
    bb = 0
    for x in s1: bb ^= x
    assert bb == 1 << (n - 1), 'support sum is not e_n'
    # Prop 1: X_i, X_ij over the support (coordinate i is bit i; e_n is bit n-1, the 'c' coordinate)
    S = np.array([bits(x, n) for x in s1], np.int64)
    X = S.sum(0); XX = S.T @ S
    D = (X - np.array([1 if i == n - 1 else 0 for i in range(n)])) // 2
    def Q0(w):
        wb = bits(w, n); v = 0
        for i in range(n):
            if wb[i]: v += D[i]
        for i in range(n):
            for k in range(i + 1, n):
                if wb[i] and wb[k]: v += XX[i, k]
        return v & 1
    # Q0(a, c) = Q(a) + c (a.s + t): Q(a) = Q0(a, 0); a.s + t = Q0(a,1) + Q0(a,0)
    half = N // 2
    Q = np.array([Q0(a) for a in range(half)], np.int64)
    lin = np.array([Q0(a | half) ^ Q0(a) for a in range(half)], np.int64)
    t = int(lin[0]); s = 0
    for i in range(n - 1):
        if lin[1 << i] ^ t: s |= 1 << i
    assert all(lin[a] == ((bin(a & s).count('1') + t) & 1) for a in range(half)), 'the c-part is not affine'
    d = s | (t << (n - 1))
    g = np.array([f1[x ^ d] for x in range(N)], np.int64)
    W = walsh(1 - 2 * g)                                       # W[(a) + c*half]
    assert W[0] == 0
    W0, W1 = W[:half], W[half:]
    assert np.all((W0 - 8 * Q) % 16 == 0) and np.all((W1 - 4 - 8 * Q) % 16 == 0), 'congruence fails'
    T = W1 * (1 - 2 * Q)
    wt = int(Q.sum()); Mv = 1 << m
    maxc = np.where(Q == 0, Mv, Mv - 8)
    D0 = int((maxc ** 2 - W0 ** 2).sum()); D1 = int((Mv * Mv - (T - 4) ** 2).sum())
    lhs = int(T.sum()); rhs = (2 ** (m + 1) - 8) * wt + 2 ** (2 * m) + (D0 + D1) / 8
    assert lhs == rhs, ('E fails', lhs, rhs)
    g0, g1 = g[:half], g[half:]
    u = ((1 - 2 * g0) + (1 - 2 * g1)) // 2; v = ((1 - 2 * g0) - (1 - 2 * g1)) // 2
    HQ = walsh(1 - 2 * Q)
    assert lhs == 2 * int((v * HQ).sum()), 'sum T != 2 (v, H(-1)^Q)'
    assert int((u != 0).sum()) * 2 ** (n + 1) == int((W0 ** 2).sum()), '|supp u| identity fails'
    return int(np.abs(W).max())

if __name__ == '__main__':
    trials, seed = int(sys.argv[1]), int(sys.argv[2])
    rng = np.random.default_rng(seed)
    for m in (4, 5, 6):
        done = 0; peaks = []
        while done < trials:
            r = trial(m, rng)
            if r is None: continue
            done += 1; peaks.append(r)
        print(f'm={m} (n={2*m}): {done} random balanced functions, every identity holds; max |W| seen {min(peaks)}..{max(peaks)}')


def gf2_inv(P, k):
    """inverse of a k x k 0/1 matrix over GF(2) (rows as int bitmasks of columns)"""
    A = [row for row in P]; I = [1 << i for i in range(k)]
    for c in range(k):
        r = next(i for i in range(c, k) if (A[i] >> c) & 1)
        A[c], A[r] = A[r], A[c]; I[c], I[r] = I[r], I[c]
        for i in range(k):
            if i != c and (A[i] >> c) & 1: A[i] ^= A[c]; I[i] ^= I[c]
    return I

def apply(rows, x, k):            # matrix (rows as bitmasks) times vector x (bitmask)
    return sum(((bin(rows[i] & x).count('1') & 1) << i) for i in range(k))

def structure(m, rng):
    """For a random balanced f whose Q has polar rank 2m - 2: radical coordinates on the Walsh side, the dual ones on
    the input side, and the identities of steps 7-8: Q(a, j) = p(a) + lambda j with p bent, H(-1)^Q = 2^m eps [t = lambda],
    sum T = 2^(m+1) (vL, eps), H u(a, j) = (-1)^(j lambda) (H uL(a) + (-1)^j H uR(a)), |supp vR| = 2^(n-2) - |supp u| + z."""
    n = 2 * m; N = 1 << n; half = N // 2; k = n - 1
    while True:
        supp = rng.choice(N, size=N // 2, replace=False)
        f = np.zeros(N, np.int64); f[supp] = 1
        b = 0
        for x in supp: b ^= int(x)
        if b: break
    j0 = max(i for i in range(n) if (b >> i) & 1)
    cols = [1 << i for i in range(n) if i != j0] + [b]
    def Mx(x):
        y = 0
        for i in range(n):
            if (x >> i) & 1: y ^= cols[i]
        return y
    f1 = np.array([f[Mx(x)] for x in range(N)], np.int64)
    s1 = [x for x in range(N) if f1[x]]
    S = np.array([bits(x, n) for x in s1], np.int64)
    X = S.sum(0); XX = S.T @ S
    D = (X - np.array([1 if i == n - 1 else 0 for i in range(n)])) // 2
    def Q0(w):
        wb = bits(w, n); v = 0
        for i in range(n):
            if wb[i]: v += D[i]
        for i in range(n):
            for kk in range(i + 1, n):
                if wb[i] and wb[kk]: v += XX[i, kk]
        return v & 1
    Q = np.array([Q0(a) for a in range(half)], np.int64)
    lin = np.array([Q0(a | half) ^ Q0(a) for a in range(half)], np.int64)
    t = int(lin[0]); s = 0
    for i in range(k):
        if lin[1 << i] ^ t: s |= 1 << i
    d = s | (t << (n - 1))
    g = np.array([f1[x ^ d] for x in range(N)], np.int64)
    W = walsh(1 - 2 * g); W1 = W[half:]
    T = W1 * (1 - 2 * Q)
    # radical of B_Q on F_2^k
    Bq = lambda x, y: Q[x ^ y] ^ Q[x] ^ Q[y]
    rad = [y for y in range(1, half) if all(Bq(1 << i, y) == 0 for i in range(k))]
    if len(rad) != 1: return None                    # polar rank not 2m - 2 (radical not of dimension 1)
    r0 = rad[0]
    # Walsh-side basis: complement e'_1..e'_{k-1} (unit vectors, skipping one where r0 has a 1), then r0
    jr = max(i for i in range(k) if (r0 >> i) & 1)
    basis = [1 << i for i in range(k) if i != jr] + [r0]       # columns of P
    # P as rows bitmask: P[i] has bit c set if basis[c] has bit i
    P = [sum((((basis[c] >> i) & 1) << c) for c in range(k)) for i in range(k)]
    Pinv = gf2_inv(P, k)
    PT = [sum((((P[c] >> i) & 1) << c) for c in range(k)) for i in range(k)]   # transpose
    PinvT = gf2_inv(PT, k)                                                   # (P^T)^-1 = (P^-1)^T
    aw = lambda alpha: apply(P, alpha, k)          # Walsh-side point from coordinates (alpha', j) as bitmask
    yi = lambda beta: apply(PinvT, beta, k)        # input-side point from dual coordinates
    for _ in range(50):                            # duality: a . y = alpha . beta
        al, be = int(rng.integers(half)), int(rng.integers(half))
        assert bin(aw(al) & yi(be)).count('1') % 2 == bin(al & be).count('1') % 2
    hk = 1 << (k - 1)                               # j (or t) is the top coordinate
    lam = int(Q[r0])
    p = np.array([Q[aw(al)] for al in range(hk)], np.int64)
    assert all(Q[aw(al | (jj * hk))] == (p[al] ^ (lam & jj)) for al in range(hk) for jj in (0, 1)), 'Q != p + lambda j'
    Wp = walsh(1 - 2 * p)
    assert np.all(np.abs(Wp) == 1 << (m - 1)), 'p is not bent'
    eps = Wp // (1 << (m - 1))
    HQ = walsh(1 - 2 * Q)
    for be in range(hk):
        for tt in (0, 1):
            want = (1 << m) * eps[be] if tt == lam else 0
            assert HQ[yi(be | (tt * hk))] == want, 'H(-1)^Q formula'
    g0, g1 = g[:half], g[half:]
    u = ((1 - 2 * g0) + (1 - 2 * g1)) // 2; v = ((1 - 2 * g0) - (1 - 2 * g1)) // 2
    uL = np.array([u[yi(be | (lam * hk))] for be in range(hk)]); uR = np.array([u[yi(be | ((1 - lam) * hk))] for be in range(hk)])
    vL = np.array([v[yi(be | (lam * hk))] for be in range(hk)]); vR = np.array([v[yi(be | ((1 - lam) * hk))] for be in range(hk)])
    assert int(T.sum()) == (1 << (m + 1)) * int((vL * eps).sum()), 'sum T != 2^(m+1) (vL, eps)'
    Hu = walsh(u); HuL, HuR = walsh(uL), walsh(uR)
    for al in range(hk):
        for jj in (0, 1):
            assert Hu[aw(al | (jj * hk))] == (-1) ** (jj * lam) * (HuL[al] + (-1) ** jj * HuR[al]), 'H u split'
    z = int((vL == 0).sum())
    assert int((vR != 0).sum()) == (1 << (n - 2)) - int((u != 0).sum()) + z, "(R') fails"
    assert z == int((uL != 0).sum())
    # Xu-Wang (ePrint 2026/2797) for general m: C - F/8 = 2^(2m-2)(2^(2m-2) + 4 - s) with C = sum T,
    # F = sum (K - T)(T + K - 8), K = 2^m + 4 (an identity for any g); and their product identity
    # sum_u t0(u) t1(u) = (-1)^lambda 2^n (s - 2 z0), t_j(u) = T at (u, j) in radical coordinates, z0 = |supp u(., t = 0)|
    K = (1 << m) + 4; ssup = int((u != 0).sum())
    C = int(T.sum()); F = int(((K - T) * (T + K - 8)).sum())
    assert 8 * C - F == 8 * (1 << (2 * m - 2)) * ((1 << (2 * m - 2)) + 4 - ssup), 'C - F/8 identity'
    t0 = np.array([T[aw(al)] for al in range(hk)]); t1 = np.array([T[aw(al | hk)] for al in range(hk)])
    z0 = int(np.array([u[yi(be)] != 0 for be in range(hk)]).sum())
    assert int((t0 * t1).sum()) == (-1) ** lam * (1 << n) * (ssup - 2 * z0), 'product identity'
    return lam

if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[3] == 'structure':
    rng = np.random.default_rng(int(sys.argv[2]) + 100)
    for m in [int(x) for x in (sys.argv[4].split(',') if len(sys.argv) > 4 else ('4', '5'))]:
        got = []; tries = 0
        while len(got) < int(sys.argv[1]):
            tries += 1
            r = structure(m, rng)
            if r is not None: got.append(r)
        print(f'm={m}: {len(got)} functions with Q of polar rank {2*m-2} (of {tries} tried), lambda = 0 in {got.count(0)}, '
              f'every structural identity holds')
