"""Random-function checks of the identities used in the general-m [XW] argument (n = 2m = 8, 10, 12).
Review 2, blind part. numpy; tiny memory."""
import numpy as np, sys
rng = np.random.default_rng(20261215)

def wht(v):
    v = v.astype(np.int64).copy(); n = v.size; h = 1
    while h < n:
        v = v.reshape(-1, 2, h); a = v[:, 0, :] + v[:, 1, :]; b = v[:, 0, :] - v[:, 1, :]
        v = np.stack([a, b], axis=1).reshape(-1); h *= 2
    return v
# index convention: bit i of the index = coordinate i. Index = u + (j << (n-2)) + (c << (n-1)).

def par(x):
    x = x.copy(); r = np.zeros_like(x)
    while x.any(): r ^= x & 1; x >>= 1
    return r

def anf_degree(bits, n):
    a = bits.astype(np.int64).copy(); h = 1
    while h < a.size:
        a = a.reshape(-1, 2, h); a[:, 1, :] ^= a[:, 0, :]; a = a.reshape(-1); h *= 2
    idx = np.nonzero(a)[0]
    return max((bin(i).count("1") for i in idx), default=0)

def rand_quadratic(nv, rank2r):
    """p(u) = sum_{i<r} u_{2i} u_{2i+1} after a random invertible linear map, plus nothing; p(0)=0."""
    while True:
        M = rng.integers(0, 2, (nv, nv))
        # check invertible over F2
        A = M.copy() % 2; rk = 0
        for c in range(nv):
            piv = [r for r in range(rk, nv) if A[r, c]]
            if not piv: continue
            A[[rk, piv[0]]] = A[[piv[0], rk]]
            for r in range(nv):
                if r != rk and A[r, c]: A[r] ^= A[rk]
            rk += 1
        if rk == nv: break
    u = np.arange(2**nv)
    y = np.zeros((nv, 2**nv), dtype=np.int64)
    for i in range(nv):
        mask = int(sum(int(M[i, b]) << b for b in range(nv)))
        y[i] = par(u & mask)
    p = np.zeros(2**nv, dtype=np.int64)
    for i in range(rank2r // 2): p ^= y[2*i] & y[2*i+1]
    return p

def check_congruence(n, trials):
    """Balanced f: W/4 = L + 2R mod 4 with L linear, L(0)=0, R of degree <= 2 (Lemma 2 for any n)."""
    N = 2**n
    for _ in range(trials):
        f = np.zeros(N, dtype=np.int64); f[rng.permutation(N)[:N//2]] = 1
        W = wht(1 - 2*f)
        assert (W % 4 == 0).all()
        w4 = (W // 4) % 4
        L = w4 % 2; R = ((w4 - L) // 2) % 2
        assert L[0] == 0 and anf_degree(L, n) <= 1 and anf_degree(R, n) <= 2 and R[0] == 0
        # after translation by tau: W_g(a) = (-1)^(a.tau) W(a) = 4L(a) + 8Q(a) mod 16 with Q depending
        # only on a modulo ... : test coordinate-free form: exists tau with (W_g/4 - L)/2 mod 2 =: R'
        # satisfying R'(a + e) = R'(a) for... (done concretely below when L = last coordinate)
        ell = sum(int(L[1 << i]) << i for i in range(n))
        if ell == 0: continue
        # R restricted to ker L is Q; on the coset, R = Q(a + a0) + affine. Check: for a0 with L(a0)=1,
        # a -> R(a ^ a0) ^ R(a) restricted to ker L is affine (degree <= 1), which is what lets tau absorb it.
        a0 = 1 << (ell.bit_length() - 1)
        a = np.arange(N); d = R[a ^ a0] ^ R[a]
        assert anf_degree(d, n) <= 1
    return True

def check_identities(n, trials):
    m = n // 2; T = 2**m; P = T + 4; nv = n - 2; Nu = 2**nv
    for tr in range(trials):
        g = rng.integers(0, 2, 2**n)
        if tr % 2 == 0:                       # balanced half the time
            g = np.zeros(2**n, dtype=np.int64); g[rng.permutation(2**n)[:2**(n-1)]] = 1
        phi = (1 - 2*g).reshape(2, 2, Nu)      # [c][j][x]
        W = wht(1 - 2*g).reshape(2, 2, Nu)     # [c][j][u]
        S0 = W[0]; S1 = W[1]                   # S_{j0}(u), S_{j1}(u), index [j][u]
        r2 = int(rng.choice([0, 2, nv - 2, nv])); eps = int(rng.integers(0, 2))
        p = rand_quadratic(nv, r2)
        q = np.stack([p, p ^ eps])             # q_j(u) = Q(u, j) = p(u) + eps*j
        k = int(q.sum())
        t = (1 - 2*q) * S1
        C = int(t.sum())
        D = int((T*T - (16*T - 64)*q - S0**2).sum())
        F = int(((P - t) * (t + P - 8)).sum())
        assert 8*C == 8*T*T + 8*(2*T - 8)*k + D + F, "C identity"
        U = (phi[0] + phi[1]) // 2; V = (phi[0] - phi[1]) // 2      # [j][x]
        assert (S0.reshape(-1) == 2*wht(U.reshape(-1))).all() and (S1.reshape(-1) == 2*wht(V.reshape(-1))).all()
        s = int(np.count_nonzero(U)); z = int(np.count_nonzero(U[0]))
        assert int((S0**2).sum()) == 2*T*T*s
        assert 2*T*T*s == 2**(2*m-1)*T*T - (16*T - 64)*k - D
        assert 8*C == 2*T*T*(T*T//4 + 4 - s) + F
        assert int((t[0]*t[1]).sum()) == (-1)**eps * T*T*(s - 2*z), "product identity"
        # C <= T^2 2^r where Q has polar rank 2r on n-1 variables (= rank of p)
        chi = (1 - 2*q).reshape(-1)
        Hc = wht(chi)
        assert C == 2*int((V.reshape(-1) * Hc).sum())
        assert int(np.abs(Hc).sum()) == 2**(2*m - 1 + r2//2)
        assert C <= T*T * 2**(r2//2)
        if r2 == nv:
            psi = wht(1 - 2*p) // 2**(m-1)
            assert set(np.unique(psi)) <= {-1, 1} and int((psi < 0).sum()) == 2**(2*m-3) - 2**(m-2)
            assert C == 2*T*int((V[eps] * psi).sum())
    return True

for n in (8, 10, 12):
    print(n, "congruence", check_congruence(n, 40), "identities", check_identities(n, 40))
