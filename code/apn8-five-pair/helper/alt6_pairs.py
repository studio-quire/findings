# Spot check of Appendix A.1: for a fixed rank-4 form A on F_2^6, count the forms B with B and A+B of rank 4,
# split by dim(ker A & ker B).  Paper: 12 with equal kernels (dim 2), 2160 with kernels meeting in a line.
# Also decodes the paper's hex roots 0201, 0025, 0028 and reports where they fall.
PAIRS = [(i, j) for i in range(6) for j in range(i + 1, 6)]   # lexicographic, least significant bit first

def rows(code):
    m = [0] * 6
    for k, (i, j) in enumerate(PAIRS):
        if (code >> k) & 1:
            m[i] ^= 1 << j; m[j] ^= 1 << i
    return m

def kernel(m):
    return [x for x in range(64) if all(bin(r & x).count("1") % 2 == 0 for r in m)]

KER = {c: frozenset(kernel(rows(c))) for c in range(1 << 15)}
def rk(c): return 6 - (len(KER[c]).bit_length() - 1)

A = 0x0201
print("A = 0x0201: rank", rk(A), "kernel", sorted(KER[A]))
count = {0: 0, 1: 0, 2: 0}
for B in range(1, 1 << 15):
    if B == A: continue
    if rk(B) == 4 and rk(A ^ B) == 4:
        d = (len(KER[A] & KER[B])).bit_length() - 1
        count[d] += 1
print("B with rk B = rk(A+B) = 4, by dim(ker A & ker B):", count)
for name, B in (("0x0025", 0x0025), ("0x0028", 0x0028)):
    print(name, "rank", rk(B), "rank(A+B)", rk(A ^ B), "dim(ker A & ker B) =", (len(KER[A] & KER[B])).bit_length() - 1)
n4 = sum(1 for c in range(1, 1 << 15) if rk(c) == 4)
n2 = sum(1 for c in range(1, 1 << 15) if rk(c) == 2)
n6 = sum(1 for c in range(1, 1 << 15) if rk(c) == 6)
print("forms of rank 2, 4, 6 in Alt_6(F_2):", n2, n4, n6)
