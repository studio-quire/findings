# Second implementation (plain Python) of the count in firstside5.cpp: for a class of first-side columns,
# the choices of A_2 on W_1 (W_1 -> Alt_3 linear, 2^15) for which the 31 forms B_b, b in W_1 \ 0, on F_2^8
# have pairwise disjoint punctured radicals and are all singular.  Prints the count and the list of codes,
# to compare with the codes printed by "firstside5 ... print".
import sys
L = [int(t) for t in sys.argv[1:4]]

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
def applyL(code, b):
    return sum(par(((code >> (5 * i)) & 31) & b) << i for i in range(5))
def form(b, a):
    """rows of B_b with the Alt_3 block given by a = (a01, a02, a12) bits"""
    a1 = A1(b)
    c = [applyL(L[j], b) for j in range(3)]
    rows = [a1[i] | sum(((c[j] >> i) & 1) << (5 + j) for j in range(3)) for i in range(5)]
    a01, a02, a12 = a & 1, (a >> 1) & 1, (a >> 2) & 1
    rows.append(c[0] | (a01 << 6) | (a02 << 7))
    rows.append(c[1] | (a01 << 5) | (a12 << 7))
    rows.append(c[2] | (a02 << 5) | (a12 << 6))
    return rows
def radical_mask(rows):
    m = 0
    for x in range(1, 256):
        if all(par(r & x) == 0 for r in rows):
            m |= 1 << x
    return m

RAD = {(b, a): radical_mask(form(b, a)) for b in range(1, 32) for a in range(8)}
valid = []
for code in range(1 << 15):
    ab = [(code >> (3 * k)) & 7 for k in range(5)]
    acc = 0
    ok = True
    for b in range(1, 32):
        a = 0
        for k in range(5):
            if (b >> k) & 1: a ^= ab[k]
        m = RAD[(b, a)]
        if m == 0 or (acc & m):
            ok = False; break
        acc |= m
    if ok: valid.append(code)
print(len(valid), " ".join(str(v) for v in valid))
