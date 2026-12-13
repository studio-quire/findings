# Independent check (plain Python, explicit 8x8 matrices) of one survivor of the profile (5,3,0) test
# found by p530.cpp at a nonzero lift.  Coordinates: V = U_1 + U_2 = F_2^5 + F_2^3 (bits 0-4, 5-7),
# V^* = W_1 + W_2 = F_2^5 + F_2^3.  Vectors are ints, bit i = coordinate i.
import sys, itertools

L = [int(t) for t in sys.argv[1:4]]          # column codes of the first-side class (release encoding)
v = [int(t) for t in sys.argv[4:7]]          # lift vectors v_j in U_1
M = [int(t) for t in sys.argv[7:12]]         # Q: per output coordinate i, 9-bit code, bit 3a+b = (Q_{e_a} e_b)_i
P = [int(t) for t in sys.argv[12:15]]        # P_{e_a} in Alt_5, 10-bit code over pairs (0,1),(0,2),...,(3,4)
sigma = [0] + [int(t) for t in sys.argv[15:22]] if len(sys.argv) >= 22 else list(range(8))

def par(x): return bin(x).count("1") & 1

def A1(b):
    m = [0] * 5
    def add(i, j):
        m[i] ^= 1 << j; m[j] ^= 1 << i
    for i in range(4):
        if (b >> i) & 1: add(0, i + 1)
    if (b >> 4) & 1:
        add(1, 4); add(2, 3)
    return m

def matvec(rows, x):
    return sum(par(r & x) << i for i, r in enumerate(rows))

def applyL(code, b):
    return sum(par(((code >> (5 * i)) & 31) & b) << i for i in range(5))

PAIRS = [(i, j) for i in range(5) for j in range(i + 1, 5)]
def alt5(code):
    m = [0] * 5
    for k, (i, j) in enumerate(PAIRS):
        if (code >> k) & 1:
            m[i] ^= 1 << j; m[j] ^= 1 << i
    return m

def form_W1(b):
    """8x8 symmetric matrix (rows as ints) of B_b, b in W_1, with the unknown A_2(b) set to 0."""
    a = A1(b)
    c = [applyL(L[j], b) ^ matvec(a, v[j]) for j in range(3)]   # c_j(b) in U_1^*
    rows = [a[i] | sum(((c[j] >> i) & 1) << (5 + j) for j in range(3)) for i in range(5)]
    rows += [c[j] for j in range(3)]
    return rows

def form_W2(w):
    """8x8 matrix of B_w, w in W_2, with the unknown R(w) set to 0."""
    p = [0] * 5
    q = [0] * 3      # q[b] = column b of Q_w, a covector on U_1
    for a in range(3):
        if (w >> a) & 1:
            pa = alt5(P[a])
            p = [p[i] ^ pa[i] for i in range(5)]
            for b in range(3):
                q[b] ^= sum(((M[i] >> (3 * a + b)) & 1) << i for i in range(5))
    rows = [p[i] | sum(((q[b] >> i) & 1) << (5 + b) for b in range(3)) for i in range(5)]
    rows += [q[b] for b in range(3)]
    return rows

def rank(vecs):
    piv = {}
    r = 0
    for x in vecs:
        while x:
            h = x.bit_length() - 1
            if h in piv: x ^= piv[h]
            else:
                piv[h] = x; r += 1; break
    return r

basis = [form_W1(1 << k) for k in range(5)] + [form_W2(1 << a) for a in range(3)]
for rows in basis:
    for i in range(8):
        assert not (rows[i] >> i) & 1
        for j in range(8):
            assert ((rows[i] >> j) & 1) == ((rows[j] >> i) & 1)
print("the 8 basis forms are alternating 8x8 matrices (unknown U_2 x U_2 blocks set to 0)")

def form(bfull):
    rows = [0] * 8
    for k in range(8):
        if (bfull >> k) & 1:
            rows = [rows[i] ^ basis[k][i] for i in range(8)]
    return rows

# (i) first side: each b in W_1 \ 0 kills exactly one x in U_1 \ 0, bijectively
u1 = {}
for b in range(1, 32):
    rows = form(b)
    killed = [x for x in range(1, 32) if matvec(rows, x) == 0]
    assert len(killed) == 1, (b, killed)
    u1[b] = killed[0]
assert sorted(u1.values()) == list(range(1, 32))
print("(i)  first side: u_1 is a bijection W_1\\0 -> U_1\\0")

# (ii) admissible Q: Q_w sigma(w) = 0, i.e. B_w(x, (0, sigma(w))) = 0 for every x in U_1
for w in range(1, 8):
    rows = form(w << 5)
    y = sigma[w] << 5
    assert all(par(rows[i] & y) == 0 for i in range(5)), w
print("(ii) Q_w sigma(w) = 0 for all 7 nonzero w, sigma =", sigma[1:])

# (iii) for every x in U_1 \ 0: b -> B_b((x,0), .) has rank 7 on V^*, kernel inside W_1  (this is the paper's (5))
for x in range(1, 32):
    vals = [matvec(basis[k], x) for k in range(8)]
    assert rank(vals) == 7, x
    kern = [b for b in range(1, 256) if matvec(form(b), x) == 0]
    assert len(kern) == 1 and kern[0] < 32 and u1[kern[0]] == x, (x, kern)
print("(iii) every x in U_1\\0 is killed by exactly one of the 255 nonzero components, and it lies in W_1")
print("=> this (first side, lift, Q, P) passes every condition imposed in the paper's (5,3,0) test")
