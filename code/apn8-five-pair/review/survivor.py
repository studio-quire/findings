"""Reviewer's check of the (5,3,0) survivors (claude-fable-5-2, 2026-12-08). Own code. A record is: sid, three
release column codes, three lift vectors, five Q codes, three P codes (the helper's conventions). Eight forms on
F_2^8 = U_1 (coords 0-4) + U_2 (5-7), components W_1 (b0-b4) + W_2 (b5-b7).
Checked from Lemma 3.2 / Section 6.4:
 (a) every x in U_1\0 is in the radical of exactly one nonzero component, which lies in W_1, and x -> it is injective
     (first side + the paper's condition (5), all 224 components outside W_1);
 (b) for w in W_2\0, with R(w) = det(w,.,.): rad B_w meets U_2 in exactly <w> (Q_w w = 0). Records where Q_w also
     has rank < 2 are flagged: they would not do for R = 0.
Extra, not a condition of the paper: (c) number of blocks A_2|W_1 (2^15), R as above, for which also no component
outside W_2 has a radical vector in U_2 (the mirror incidence of Lemma 3.2).
usage: python -I survivor.py SURV_FILE"""
import sys, itertools

def par(x): return bin(x).count('1') & 1

def sym(m, i, j): m[i] ^= 1 << j; m[j] ^= 1 << i

def vb(k):
    m = [0] * 8
    for i, j in ([(0, k + 1)] if k < 4 else [(1, 4), (2, 3)]): sym(m, i, j)
    return m

def mv(m, x): return sum(par(r & x) << i for i, r in enumerate(m))

P5 = [(i, j) for i in range(5) for j in range(i + 1, 5)]

def forms(rec, a2=(0,) * 5):
    codes, lift, q, p = rec[1:4], rec[4:7], rec[7:12], rec[12:15]
    F = []
    for k in range(5):
        m = vb(k)
        a = [r & 31 for r in m[:5]]
        for j in range(3):
            col = sum(((codes[j] >> (5 * i + k)) & 1) << i for i in range(5)) ^ mv(a, lift[j])
            for i in range(5):
                if col >> i & 1: sym(m, i, 5 + j)
        for bit, (i, j) in enumerate([(5, 6), (5, 7), (6, 7)]):
            if a2[k] >> bit & 1: sym(m, i, j)
        F.append(m)
    for a in range(3):
        m = [0] * 8
        for bit, (i, j) in enumerate(P5):
            if p[a] >> bit & 1: sym(m, i, j)
        for i in range(5):
            for y in range(3):
                if q[i] >> (3 * a + y) & 1: sym(m, i, 5 + y)
        y, z = [t for t in range(3) if t != a]
        sym(m, 5 + y, 5 + z)
        F.append(m)
    for m in F:
        assert all(not m[i] >> i & 1 for i in range(8)) and all((m[i] >> j & 1) == (m[j] >> i & 1) for i in range(8) for j in range(8))
    return F

def comp(F, b):
    m = [0] * 8
    for k in range(8):
        if b >> k & 1: m = [s ^ t for s, t in zip(m, F[k])]
    return m

def check(rec):
    F = forms(rec)
    C = [comp(F, b) for b in range(256)]
    beta = {}
    weak = False
    for x in range(1, 32):
        ks = [b for b in range(1, 256) if mv(C[b], x) == 0]
        if len(ks) != 1 or ks[0] >> 5: return 'fails (a) at x=%d: %s' % (x, ks)
        beta[x] = ks[0]
    if len(set(beta.values())) != 31: return 'fails (a): not injective'
    for w in range(1, 8):
        ys = [y for y in range(1, 8) if mv(C[w << 5], y << 5) == 0]
        if ys != [w]: return 'fails (b) at w=%d: %s' % (w, ys)
        if [y for y in range(1, 8) if mv(C[w << 5], y << 5) & 31 == 0] != [w]: weak = True
    return 'ok, but some Q_w has rank < 2 (fine for invertible R, not for R = 0)' if weak else 'ok'

def mirror(rec):
    """blocks A_2|W_1 for which every y in U_2\0 is killed only by its own w (R the isomorphism)."""
    F = forms(rec)
    C = [comp(F, b) for b in range(256)]
    n = 0
    # for y, the components b with rows 0-4 of B_b y = 0 form a subspace K_y; need exactly one nonzero b in K_y with
    # rows 5-7 zero too (it is w = y, already there), so no other
    need = []
    for y in range(1, 8):
        K = [b for b in range(1, 256) if mv(C[b], y << 5) & 31 == 0 and b != y << 5]
        need.append((y, K))
    def a2y(a, y):
        m = [0] * 3
        for bit, (i, j) in enumerate([(0, 1), (0, 2), (1, 2)]):
            if a >> bit & 1: m[i] ^= 1 << j; m[j] ^= 1 << i
        return sum(par(m[i] & y) << i for i in range(3))
    T = [[a2y(a, y) for y in range(8)] for a in range(8)]
    for code in range(1 << 15):
        a = [(code >> (3 * k)) & 7 for k in range(5)]
        ok = True
        for y, K in need:
            for b in K:
                low = mv(C[b], y << 5) >> 5
                for k in range(5):
                    if b >> k & 1: low ^= T[a[k]][y]
                if low == 0: ok = False; break
            if not ok: break
        n += ok
    return n

recs = [[int(t) for t in l.split()] for l in open(sys.argv[1]) if l.strip()]
res = [check(r) for r in recs]
print(len(recs), 'records;', sum(r.startswith('ok') for r in res), 'pass (a) and (b);', sum(r == 'ok' for r in res), 'with every Q_w of rank 2;', 'nonzero lift in all:', all(any(r[4:7]) for r in recs))
for r in res:
    if not r.startswith('ok'): print(' ', r)
r0 = recs[0]
print('first record:', r0)
z = list(r0); z[4:7] = [0, 0, 0]
print('same Q, P at lift 0:', check(z))
if '--mirror' in sys.argv:
    cnt = [mirror(r) for r in recs]
    print('blocks A_2|W_1 meeting the mirror incidence too, per record:', cnt)
