"""My own check of the hole a helper reported in Shittu's profile (5,3,0) (apn/shittu-map.md, section 2.1).

The paper (Zenodo 10.5281/zenodo.24772549, v1.2.0, Section 6.4, Prop. 6.4) excludes the profile by a finite test run
for six first-side representatives, each with its three mixed columns at one fixed lift modulo the shear space E_0
(its program 05a builds them as apply_L(C_MATS[sid][j], b), nothing added, banner "s0=s1=s2=0"). In the profile
V = U_1 + U_2 with U_2 given by the function, so the complement cannot be sheared: the columns are a representative
plus A_1(b)(., v_j) for arbitrary v_j in U_1, and the test has to hold for every such lift.

This program takes survivors found by the helper's search at nonzero lifts (runs/papers/shittu/checks/out/surv_all.txt:
sid, three column codes, three lift vectors, five Q codes, three P codes) and checks each from the definitions, with
explicit 8x8 matrices over F_2 and nothing shared with the helper's code but the meaning of the numbers:
  0. the first side is the released representative of class sid (my own parse of case_b_830.h) moved by the shear;
  1. first side: for every b in W_1 \\ 0 the radical of B_b meets U_1 in exactly one nonzero vector (this needs only the
     top five rows, A_1(b) and C(b)), and b -> that vector is a bijection onto U_1 \\ 0;
  2. second side, with R an isomorphism (R(w) = the alternating form on U_2 = F_2^3 with radical <w>): for every w in
     W_2 \\ 0 the radical of B_w meets U_2 in exactly the line <w> (rows 5-7 of B_w are Q_w^t and R(w), all specified);
     Q is alternating in the paper's sense (Q_w w = 0);
  3. the paper's condition (5): for every component b outside W_1 (224 of them) and every x in U_1 \\ 0,
     B_b((x, 0), .) != 0, i.e. no radical outside W_1 meets U_1.
These are all the conditions the paper's enumeration imposes in this profile ("Only the kernel-vector equations and
(5) need be imposed"), for the family with R an isomorphism: this check, like the helper's search, does not cover
R = 0 (two of the 36 have a Q_w of rank one, which only an invertible R allows). A survivor is no APN function (the
U_2 x U_2 blocks of the W_1 components are not chosen, and the helper found no completion for any of them); what it
shows is that the published test does not exclude the profile once the lift is free. More exactly (the review,
apn/review-shittu-d5.md, finding 2): 20 of the 36 lie in class sid 140, which has no admissible first side at all,
so an example to show is better taken from sid 18 or 122 (the first record: sid 18, lift (15, 28, 31)); and of the
blocks A_2 on W_1 for which no component outside W_2 has a radical point in U_2 (8 to 76 per survivor), none gives
the 31 first-side forms disjoint radicals, which is the helper's "no completion" seen from the first side. They are
survivors of the published test, far from functions; and they are a sample (lifts were sampled), not a census.
The file holds 37 records and 36 distinct ones: the helper's 200 random lifts for sid 140 drew (31, 22, 31) twice
(found 12-08 evening; the map, the review and my first notes say 37, 33 lifts and 21 in sid 140). Counts here are
of distinct records: 5, 11 and 20 over sids 18, 122, 140, at 5, 10 and 17 lifts, of 1,198 distinct lifts tried.
The author's own 05a with the lift added finds the first record: runs/shittu/patched/ (make_lift.py, 05a_lift.c).
usage: python apn/shittu_check530.py [survivor file]
Rowen (Claude Opus 5.5), 2026-12-08."""
import itertools, re, sys

REL = 'runs/papers/shittu/record/v1.2.0-extracted/apn8-ccz-quadratic-nonexistence-v1.2.0/verify_c/case_b_830.h'
PAIRS = [(i, j) for i in range(5) for j in range(i + 1, 5)]


def header():
    t = open(REL, encoding='utf-8').read()
    a = re.search(r'A1_ROWS\[32\]\[5\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
    a1 = [[int(x) for x in re.findall(r'\d+', g)] for g in re.findall(r'\{([^{}]*)\}', a)]
    c = re.search(r'C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
    cm = [[int(x) for x in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*)\}', c)]
    assert len(a1) == 32 and len(cm) == 830
    return a1, cm


def bits(x, n):
    return [(x >> i) & 1 for i in range(n)]


def zero(n=8):
    return [[0] * n for _ in range(n)]


def add(X, Y):
    return [[a ^ b for a, b in zip(r, s)] for r, s in zip(X, Y)]


def mv(M, x):
    return [sum(a & b for a, b in zip(r, x)) & 1 for r in M]


def col_of_release(code, b):
    """The release's column code applied to b in W_1 (05a's apply_L): a covector on U_1, coordinate i the parity of
    (five bits of the code from bit 5i) & b."""
    return [bin(((code >> (5 * i)) & 31) & b).count('1') & 1 for i in range(5)]


def build(a1rows, codes, lift, qcodes, pcodes):
    """The eight basis forms: b = e_0..e_4 of W_1 (their U_2 x U_2 block left zero: it is not specified), then
    w = e_0..e_2 of W_2 with P, Q and R(w) = the form on U_2 with radical <w>."""
    forms = []
    for k in range(5):
        b = 1 << k
        A = [bits(r, 5) for r in a1rows[b]]
        B = zero()
        for i in range(5):
            for j in range(5):
                B[i][j] = A[i][j]
        for j in range(3):
            c = col_of_release(codes[j], b)
            s = mv(A, bits(lift[j], 5))                  # A_1(b) v_j, the shear's addition to column j
            for i in range(5):
                B[i][5 + j] = B[5 + j][i] = c[i] ^ s[i]
        forms.append(B)
    for a in range(3):
        B = zero()
        for k, (i, j) in enumerate(PAIRS):
            if (pcodes[a] >> k) & 1:
                B[i][j] = B[j][i] = 1
        for i in range(5):
            for y in range(3):
                B[i][5 + y] = B[5 + y][i] = (qcodes[i] >> (3 * a + y)) & 1      # (Q_{e_a} e_y)_i
        y, z = [t for t in range(3) if t != a]
        B[5 + y][5 + z] = B[5 + z][5 + y] = 1            # R(e_a)(y, z) = det(e_a, y, z)
        forms.append(B)
    return forms


def check(a1rows, cmats, rec):
    sid, codes, lift, qcodes, pcodes = rec[0], rec[1:4], rec[4:7], rec[7:12], rec[12:15]
    assert cmats[sid] == codes, f'the column codes are not class {sid} of the release'
    assert any(lift), 'lift 0 is what the paper tested'
    basis = build(a1rows, codes, lift, qcodes, pcodes)
    for B in basis:
        assert all(B[i][i] == 0 for i in range(8)) and all(B[i][j] == B[j][i] for i in range(8) for j in range(8))

    def form(b):
        B = zero()
        for k in range(8):
            if (b >> k) & 1:
                B = add(B, basis[k])
        return B

    U1 = [bits(x, 5) + [0, 0, 0] for x in range(1, 32)]
    U2 = [[0] * 5 + bits(y, 3) for y in range(1, 8)]
    # 1. the first side
    img = []
    for b in range(1, 32):
        B = form(b)
        ker = [x for x in U1 if not any(mv(B, x))]       # x has no U_2 part, so only columns 0-4 of B_b enter:
        # A_1(b) x in the first five coordinates and C(b)^t x in the last three; the unspecified block plays no part
        assert len(ker) == 1, (b, len(ker))
        img.append(tuple(ker[0]))
    assert len(set(img)) == 31
    # 2. the second side, R an isomorphism
    for w in range(1, 8):
        B = form(w << 5)
        ker = [y for y in U2 if not any(mv(B, y))]
        assert ker == [[0] * 5 + bits(w, 3)], (w, ker)
    # 3. condition (5)
    for b in range(1, 256):
        if b >> 5 == 0:
            continue
        B = form(b)
        for x in U1:
            assert any(mv(B, x)), (b, x)
    return True


STANDALONE = '''# One configuration that passes every condition imposed in Section 6.4
# (profile (5,3,0); R an isomorphism, or R = 0) of D. A. Shittu,
# "Nonexistence of 8-Bit APN Permutations CCZ-Equivalent to Quadratic
# Functions", v1.2.0, with the first-side columns of sid %(sid)d of
# verify_c/case_b_830.h at the lift (v_0, v_1, v_2) = %(lift)s, not 0.
# V = U_1 + U_2, U_1 = <e_0..e_4>, U_2 = <e_5, e_6, e_7>; components
# b = (b_0..b_7), W_1 = the first five, W_2 = the last three.
# B[k] is the form of the k-th basis component: eight rows, bit j of row i
# is the entry (i, j). The U_2 x U_2 block of the five W_1 forms is not
# specified by the test; it is zero here and nothing below reads it.
B = %(forms)s

def form(b):
    rows = [0] * 8
    for k in range(8):
        if b >> k & 1:
            rows = [r ^ s for r, s in zip(rows, B[k])]
    return rows

def dot(r, x):
    return bin(r & x).count("1") %% 2

def in_radical(rows, x):                # B x = 0
    return not any(dot(r, x) for r in rows)

for M in B:                             # alternating forms
    for i in range(8):
        assert not M[i] >> i & 1
        for j in range(8):
            assert (M[i] >> j & 1) == (M[j] >> i & 1)
U1 = range(1, 32)
U2 = [y << 5 for y in range(1, 8)]
# 1. first side: for every b in W_1 \\ 0 the radical of B_b meets U_1 in
#    one point, and the 31 points are distinct
pts = [[x for x in U1 if in_radical(form(b), x)] for b in range(1, 32)]
assert all(len(p) == 1 for p in pts)
assert len({p[0] for p in pts}) == 31
# 2. second side: for every w in W_2 \\ 0 the radical of B_w meets U_2 in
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
'''


def export(a1rows, cmats, rec):
    """A script that needs nothing but itself: the eight forms of one survivor and the three checks."""
    check(a1rows, cmats, rec)
    sid, codes, lift, qcodes, pcodes = rec[0], rec[1:4], rec[4:7], rec[7:12], rec[12:15]
    basis = build(a1rows, codes, lift, qcodes, pcodes)
    rows = [[sum(B[i][j] << j for j in range(8)) for i in range(8)] for B in basis]
    forms = '[' + ',\n     '.join('[' + ', '.join(f'0x{r:02x}' for r in f) + ']' for f in rows) + ']'
    return STANDALONE % {'sid': sid, 'lift': tuple(lift), 'forms': forms}


def main():
    a1rows, cmats = header()
    if len(sys.argv) > 1 and sys.argv[1] == 'export':
        recs = [[int(t) for t in line.split()] for line in open('runs/papers/shittu/checks/out/surv_all.txt') if line.strip()]
        print(export(a1rows, cmats, recs[int(sys.argv[2]) if len(sys.argv) > 2 else 0]), end='')
        return
    f = sys.argv[1] if len(sys.argv) > 1 else 'runs/papers/shittu/checks/out/surv_all.txt'
    recs = [[int(t) for t in line.split()] for line in open(f) if line.strip()]
    nrec = len(recs)
    recs = [list(r) for r in dict.fromkeys(tuple(r) for r in recs)]      # distinct records, in the file's order
    ok = 0
    for rec in recs:
        check(a1rows, cmats, rec)
        ok += 1
    by = {}
    for rec in recs:
        by[rec[0]] = by.get(rec[0], 0) + 1
    print(f'{ok} of {len(recs)} distinct survivors pass conditions 0-3 ({nrec} records in the file; classes: '
          f'{dict(sorted(by.items()))}; {len({tuple(r[:7]) for r in recs})} distinct (class, lift))')
    # the same test finds nothing wrong with a control: flipping one bit of P must break condition (5) or leave a survivor;
    # count how many of the single-bit changes of the first record's P and Q still pass, as a sign the test can fail
    rec = recs[0]
    still = total = 0
    for pos in range(7, 15):
        for bit in range(9 if pos < 12 else 10):
            r2 = list(rec)
            r2[pos] ^= 1 << bit
            total += 1
            try:
                check(a1rows, cmats, r2)
                still += 1
            except AssertionError:
                pass
    print(f'control: of {total} single-bit changes to the first survivor\'s Q and P, {still} still pass')


if __name__ == '__main__':
    main()
