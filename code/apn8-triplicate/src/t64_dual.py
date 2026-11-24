# Duals of dimension-8 type-64 spaces: for each S line (8 codes of Herm_4(F_4), t64_solve's layout), C = V^perp under
# the trace form tr(HK) (16-dim space, so C is 8-dim too); checks whether C is again a type-64 space (85 rank-3
# elements with distinct radicals, 170 of rank 4) and writes C as an S line and as a classify8 basis line.
# Usage: python -I apn10/t64_dual.py <S file> <out prefix>   -> <prefix>.txt (S lines), <prefix>-basis.txt
# Rowen (Claude Opus 5.5), 2026-11-24.
import sys, itertools

N = 4
MUL = [[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]
INV = [0, 1, 3, 2]
CONJ = [0, 1, 3, 2]
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]
NB = N * N


def decode(code):
    H = [[0] * N for _ in range(N)]
    for i in range(N): H[i][i] = (code >> i) & 1
    q = N
    for i, j in PAIRS:
        h = ((code >> q) & 1) | (((code >> (q + 1)) & 1) << 1); q += 2
        H[i][j] = h; H[j][i] = CONJ[h]
    return H


def rank_rad(code):
    M = decode(code); piv = []; r = 0
    for c in range(N):
        p = next((i for i in range(r, N) if M[i][c]), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        iv = INV[M[r][c]]; M[r] = [MUL[iv][x] for x in M[r]]
        for i in range(N):
            if i != r and M[i][c]:
                f = M[i][c]; M[i] = [M[i][k] ^ MUL[f][M[r][k]] for k in range(N)]
        piv.append(c); r += 1
    if r != N - 1: return r, None
    fc = next(c for c in range(N) if c not in piv)
    x = [0] * N; x[fc] = 1
    for row, c in enumerate(piv): x[c] = M[row][fc]
    k = next(i for i in range(N) if x[i]); iv = INV[x[k]]
    return r, tuple(MUL[iv][v] for v in x)


def pairing(a, b):  # tr(HK): diagonal products + per upper entry Tr(h conj k) = h0 k1 + h1 k0
    s = bin(a & b & ((1 << N) - 1)).count('1')
    x, y = a >> N, b >> N
    m = int('01' * len(PAIRS), 2)
    swapped = ((y & m) << 1) | ((y >> 1) & m)
    s += bin(x & swapped).count('1')
    return s & 1


def perp(codes):
    # rows: for each code, its pairing with each unit vector; solve for the null space over F_2
    rows = [sum(pairing(c, 1 << q) << q for q in range(NB)) for c in codes]
    piv = {}; red = []
    for r in rows:
        for p, pr in piv.items():
            if r >> p & 1: r ^= pr
        if r:
            p = r.bit_length() - 1
            for k in list(piv):
                if piv[k] >> p & 1: piv[k] ^= r
            piv[p] = r
    free = [q for q in range(NB) if q not in piv]
    basis = []
    for f in free:
        v = 1 << f
        for p, pr in piv.items():
            if pr >> f & 1: v |= 1 << p
        basis.append(v)
    return basis


def span(basis):
    els = [0]
    for b in basis: els += [e ^ b for e in els]
    return els


def basis_line(codes):
    out = []
    for c in codes:
        H = decode(c); m = 0; k = 0
        for i in range(2 * N):
            for j in range(i + 1, 2 * N):
                ai = 2 if i & 1 else 1; aj = 2 if j & 1 else 1
                z = MUL[MUL[CONJ[ai]][H[i >> 1][j >> 1]]][aj]
                if z >> 1: m |= 1 << k
                k += 1
        out.append(f"{m:07x}")
    return "basis " + " ".join(out)


def main():
    src, pre = sys.argv[1], sys.argv[2]
    with open(pre + ".txt", "w") as fs, open(pre + "-basis.txt", "w") as fb:
        for line in open(src):
            if not line.startswith("S"): continue
            codes = [int(t, 16) for t in line.split()[1:]]
            C = perp(codes)
            assert len(C) == 8 and all(pairing(a, b) == 0 for a in C for b in codes)
            ranks = {}; rads = set(); ok = True
            for e in span(C)[1:]:
                r, p = rank_rad(e); ranks[r] = ranks.get(r, 0) + 1
                if r == N - 1:
                    if p in rads: ok = False
                    rads.add(p)
            ok = ok and ranks.get(N - 1, 0) == 85 and ranks.get(N, 0) == 170
            print("dual of", " ".join(line.split()[1:3]), "...: ranks", dict(sorted(ranks.items())), "type64" if ok else "NOT type64")
            fs.write("S " + " ".join(f"{c:07x}" for c in C) + "\n")
            fb.write(basis_line(C) + "\n")


if __name__ == "__main__":
    main()
