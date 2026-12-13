# One configuration that passes every condition imposed in Section 6.4
# (profile (5,3,0); R an isomorphism, or R = 0) of D. A. Shittu,
# "Nonexistence of 8-Bit APN Permutations CCZ-Equivalent to Quadratic
# Functions", v1.2.0, with the first-side columns of sid 18 of
# verify_c/case_b_830.h at the lift (v_0, v_1, v_2) = (15, 28, 31), not 0.
# V = U_1 + U_2, U_1 = <e_0..e_4>, U_2 = <e_5, e_6, e_7>; components
# b = (b_0..b_7), W_1 = the first five, W_2 = the last three.
# B[k] is the form of the k-th basis component: eight rows, bit j of row i
# is the entry (i, j). The U_2 x U_2 block of the five W_1 forms is not
# specified by the test; it is zero here and nothing below reads it.
B = [[0xa2, 0x21, 0xc0, 0x80, 0x80, 0x03, 0x04, 0x1d],
     [0xe4, 0x20, 0xa1, 0x00, 0x80, 0x07, 0x01, 0x15],
     [0xe8, 0x80, 0x40, 0xa1, 0xc0, 0x09, 0x15, 0x1b],
     [0xd0, 0x80, 0x80, 0x20, 0x21, 0x18, 0x01, 0x07],
     [0x00, 0x50, 0xa8, 0xe4, 0x22, 0x1c, 0x0a, 0x0c],
     [0x18, 0x58, 0x08, 0xd7, 0x0b, 0x00, 0x8a, 0x48],
     [0x8a, 0xbd, 0x12, 0x23, 0x86, 0x8a, 0x00, 0x33],
     [0x40, 0x54, 0x0a, 0x24, 0x42, 0x48, 0x33, 0x00]]

def form(b):
    rows = [0] * 8
    for k in range(8):
        if b >> k & 1:
            rows = [r ^ s for r, s in zip(rows, B[k])]
    return rows

def dot(r, x):
    return bin(r & x).count("1") % 2

def in_radical(rows, x):                # B x = 0
    return not any(dot(r, x) for r in rows)

for M in B:                             # alternating forms
    for i in range(8):
        assert not M[i] >> i & 1
        for j in range(8):
            assert (M[i] >> j & 1) == (M[j] >> i & 1)
U1 = range(1, 32)
U2 = [y << 5 for y in range(1, 8)]
# 1. first side: for every b in W_1 \ 0 the radical of B_b meets U_1 in
#    one point, and the 31 points are distinct
pts = [[x for x in U1 if in_radical(form(b), x)] for b in range(1, 32)]
assert all(len(p) == 1 for p in pts)
assert len({p[0] for p in pts}) == 31
# 2. second side: for every w in W_2 \ 0 the radical of B_w meets U_2 in
#    exactly the line <w>; and it still does with R = 0, that is, with the
#    U_2 x U_2 block of B_w cleared (then only rows 0..4, which hold Q_w,
#    act on a vector of U_2)
for w in range(1, 8):
    f = form(w << 5)
    assert [y for y in U2 if in_radical(f, y)] == [w << 5]
    assert [y for y in U2 if in_radical(f[:5], y)] == [w << 5]
# 3. condition (5): no component outside W_1 has a radical point in U_1
for b in range(32, 256):
    f = form(b)
    assert not any(in_radical(f, x) for x in U1)
print("passes: first-side bijection, kernel-vector equations")
print("(R an isomorphism, and R = 0), condition (5)")
