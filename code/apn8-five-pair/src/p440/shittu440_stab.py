"""The symmetries of each first side in runs/shittu/p440/sides.txt: all (g, h, k) in GL(U_1) x GL(U_2) x GL(W_1) with
A_1(kb)(gx, gx') = A_1(b)(x, x') and C(kb)(gx, hy) = C(b)(x, y). They carry P to P'(b)(y, y') = P(kb)(hy, hy'), so the
search need only run on one P of each orbit. g determines k (k = u^-1 g u, u the bijection b -> the point of U_1 in R_b)
and then h, so all 20,160 g are tried. Writes runs/shittu/p440/stab.txt: a line "side n", then n lines "h k", each four
column vectors (4 bits).
    python apn/shittu440_stab.py
Rowen (Claude Opus 5.5), 2026-12-11."""
import itertools
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'runs', 'shittu', 'p440')
P4 = list(itertools.combinations(range(4), 2))
par = lambda v: bin(v).count('1') & 1


def lin(cols):
    """the map v -> sum of cols[i], i in v, as a table"""
    t = [0] * 16
    for v in range(1, 16):
        low = v & -v
        t[v] = t[v ^ low] ^ cols[low.bit_length() - 1]
    return t


GL = []
for c0 in range(1, 16):
    for c1 in range(1, 16):
        if c1 == c0:
            continue
        s2 = {0, c0, c1, c0 ^ c1}
        for c2 in range(1, 16):
            if c2 in s2:
                continue
            s3 = s2 | {v ^ c2 for v in s2}
            for c3 in range(1, 16):
                if c3 not in s3:
                    GL.append((c0, c1, c2, c3))
assert len(GL) == 20160


def main():
    out = []
    for n, l in enumerate(open(os.path.join(DIR, 'sides.txt'))):
        t = l.split()
        A1, C = [int(x) for x in t[4:8]], [int(x) for x in t[8:12]]
        a1 = lambda b, x, x2: sum((((A1b[b] >> q) & 1) & ((x >> i & x2 >> j & 1) ^ (x >> j & x2 >> i & 1))) for q, (i, j) in enumerate(P4)) & 1
        A1b = [0] * 16; Cb = [0] * 16
        for b in range(16):
            for j in range(4):
                if b >> j & 1:
                    A1b[b] ^= A1[j]; Cb[b] ^= C[j]
        c = lambda b, x, y: par(sum((par((Cb[b] >> (4 * i)) & 15 & y) if x >> i & 1 else 0) << i for i in range(4)))
        u = {}
        for b in range(1, 16):
            xs = [x for x in range(1, 16) if all(a1(b, x, 1 << i) == 0 for i in range(4)) and all(c(b, x, 1 << k) == 0 for k in range(4))]
            assert len(xs) == 1
            u[b] = xs[0]
        uinv = {x: b for b, x in u.items()}
        assert len(uinv) == 15
        Mvals = [[[c(b, x, 1 << k) for b in range(16)] for x in range(16)] for k in range(4)]   # M_k(x, b)
        vec = lambda f: sum(f(1 << i, 1 << j) << (4 * i + j) for i in range(4) for j in range(4))
        M = [vec(lambda x, b, k=k: Mvals[k][x][b]) for k in range(4)]
        comb = {}
        for m in range(16):
            v = 0
            for k in range(4):
                if m >> k & 1:
                    v ^= M[k]
            comb[v] = m
        assert len(comb) == 16
        els = []
        for gc in GL:
            g = lin(gc)
            kt = [0] * 16
            for b in range(1, 16):
                kt[b] = uinv[g[u[b]]]
            if any(kt[b] != kt[b & -b] ^ kt[b ^ (b & -b)] for b in range(1, 16) if b & (b - 1)):
                continue
            if any(a1(kt[1 << j], g[1 << p], g[1 << q]) != a1(1 << j, 1 << p, 1 << q) for j in range(4) for (p, q) in P4):
                continue
            R = []
            for k in range(4):
                nv = vec(lambda x, b, k=k: Mvals[k][g[x]][kt[b]])
                if nv not in comb:
                    break
                R.append(comb[nv])             # M_k o (g, k) = sum over bits of R[k]
            if len(R) < 4:
                continue
            # sum_c (hy)_c R[c][c'] = y_c': find h column by column
            Rt = lin(R)                        # z -> sum over c in z of the row R[c]
            inv = {Rt[z]: z for z in range(16)}
            assert len(inv) == 16
            hc = [inv[1 << k] for k in range(4)]
            h = lin(hc)
            assert all(c(kt[1 << j], g[1 << i], h[1 << k]) == c(1 << j, 1 << i, 1 << k) for i in range(4) for j in range(4) for k in range(4))
            els.append((hc, [kt[1 << j] for j in range(4)]))
        print(f'side {n} {t[0]} {t[1]}: {len(els)} symmetries (the sides list says {t[2]})', flush=True)
        out.append(f'{n} {len(els)}')
        out += [' '.join(str(v) for v in h + k) for h, k in els]
    open(os.path.join(DIR, 'stab.txt'), 'w').write('\n'.join(out) + '\n')


main()
