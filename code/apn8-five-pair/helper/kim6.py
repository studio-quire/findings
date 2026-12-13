# Positive control for Lemmas 2.1/3.2 in dimension 6: the Kim function kappa(x) = x^3 + x^10 + u x^24 on F_64
# (u primitive, minimal polynomial x^6+x^4+x^3+x+1) is CCZ-equivalent to a permutation (Browning-Dillon-McQuistan-Wolfe).
# Lemma 3.2 then predicts subspaces U_1, U_2 with the ortho-derivative pi mapping U_i\0 bijectively onto W_i\0,
# W_i subspaces, dims (3,3) or (4,2), U_1 + U_2 = V, W_1 + W_2 = V^*.  This script looks for them from pi alone,
# and separately looks for complementary 6-dimensional subspaces inside the Walsh zeros, to see the two agree.
import itertools, sys
POLY = 0x5B
def mul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 0x40: a ^= POLY
        b >>= 1
    return r
def power(a, e):
    r = 1
    while e:
        if e & 1: r = mul(r, a)
        a = mul(a, a); e >>= 1
    return r
u = 2
order = next(k for k in range(1, 64) if power(u, k) == 1)
assert order == 63, order
N = 6; Q = 64
F = [power(x, 3) ^ power(x, 10) ^ mul(u, power(x, 24)) for x in range(Q)]
def par(x): return bin(x).count("1") & 1
# APN check
for a in range(1, Q):
    cnt = {}
    for x in range(Q):
        d = F[x ^ a] ^ F[x]; cnt[d] = cnt.get(d, 0) + 1
    assert max(cnt.values()) == 2
print("Kim function: APN on F_2^6, F(0) =", F[0], " permutation itself:", len(set(F)) == Q)

def span(basis):
    s = [0]
    for b in basis: s += [t ^ b for t in s]
    return s
def rank(vs):
    piv = {}
    for v in vs:
        while v:
            h = v.bit_length() - 1
            if h in piv: v ^= piv[h]
            else:
                piv[h] = v; break
    return len(piv)
pi = [0] * Q
for a in range(1, Q):
    img = [F[x ^ a] ^ F[x] ^ F[a] ^ F[0] for x in range(Q)]
    assert rank(img) == N - 1
    c = [b for b in range(1, Q) if all(par(b & v) == 0 for v in img)]
    assert len(c) == 1; pi[a] = c[0]

def subspaces(n, d):
    for piv in itertools.combinations(range(n), d):
        ps = set(piv)
        free = [[c for c in range(p + 1, n) if c not in ps] for p in piv]
        for choice in itertools.product(*[range(1 << len(fr)) for fr in free]):
            basis = []
            for p, fr, ch in zip(piv, free, choice):
                v = 1 << p
                for k, c in enumerate(fr):
                    if (ch >> k) & 1: v |= 1 << c
                basis.append(v)
            yield basis

good = {}
for d in (2, 3, 4, 5):
    good[d] = []
    for basis in subspaces(N, d):
        U = span(basis)
        img = [pi[x] for x in U[1:]]
        if len(set(img)) == len(img) and rank(img) == d:
            good[d].append((frozenset(U), frozenset(img) | {0}))
    print(f"d={d}: {len(good[d])} subspaces U with pi(U\\0) u 0 a subspace of the same dimension")
def compl(A, B): return len(A & B) == 1 and rank(list(A) + list(B)) == N
pairs33 = [(a, b) for a, b in itertools.combinations(good[3], 2) if compl(a[0], b[0]) and compl(a[1], b[1])]
pairs42 = [(a, b) for a in good[4] for b in good[2] if compl(a[0], b[0]) and compl(a[1], b[1])]
print("complementary pairs with complementary images: (3,3):", len(pairs33), " (4,2):", len(pairs42))

# Walsh zeros and the Lemma 3.2 data of an actual pair of complementary zero spaces, for comparison:
W = {}
for a in range(Q):
    for b in range(Q):
        W[(a, b)] = sum((-1) ** (par(a & x) ^ par(b & F[x])) for x in range(Q))
Z = {(a, b) for (a, b), w in W.items() if w == 0} | {(0, 0)}
print("Walsh zeros (with origin):", len(Z))
# For each pi-pair (U_1,W_1),(U_2,W_2) of type (3,3): does a pair of complementary 6-dim subspaces of Z with these
# projections exist?  Z_i = {(a_i(b) + k, b): b in W_i, k in K_i = U_i^perp}; a_i a linear lift.  Search lifts.
def perp(U): return [a for a in range(Q) if all(par(a & x) == 0 for x in U)]
def lifts(U, Wsp):
    K = perp(U)
    Wl = sorted(Wsp)
    # basis of W
    bas = []
    for b in Wl[1:]:
        if rank(bas + [b]) > len(bas): bas.append(b)
    # coset representatives of V^*/K for the lift values
    reps = []
    seen = set()
    for a in range(Q):
        if a not in seen:
            reps.append(a); seen |= {a ^ k for k in K}
    out = []
    for choice in itertools.product(reps, repeat=len(bas)):
        ok = True
        Zi = set()
        for coeffs in range(1 << len(bas)):
            b = 0; a = 0
            for i in range(len(bas)):
                if (coeffs >> i) & 1: b ^= bas[i]; a ^= choice[i]
            for k in K:
                if (a ^ k, b) not in Z: ok = False; break
                Zi.add((a ^ k, b))
            if not ok: break
        if ok: out.append(Zi)
    return out
found = 0
for (U1, W1), (U2, W2) in pairs33[:40]:
    L1, L2 = lifts(U1, W1), lifts(U2, W2)
    if L1 and L2:
        # complementary automatically since W_1 & W_2 = 0 and K_1 & K_2 = 0
        assert all(len(z1 & z2) == 1 for z1 in L1 for z2 in L2)
        found += 1
print(f"of the first {min(40, len(pairs33))} (3,3) pi-pairs, {found} lift to complementary 6-dimensional subspaces of the Walsh zeros")
