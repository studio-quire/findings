"""r3_known.py: the known quadratic APN functions on F_2^8 with three or four rank-4 components, as form bases for r3k.

Reads runs/bgp-scan/cls-all.txt (classify8 --min4 3 over the reference file and BGP's database): each line names a
function by lookup table (runs/a/seeds-known-rare.txt:<line>) or by classify8 basis (the 8 coordinates' quadratic
parts, 28 bits each, monomials x_i x_j, i < j, in order). Writes runs/r3/known_s8.txt, one line per function:
'<invariant> <number of rank-4 forms> <B_0 ... B_7>', B_s the alternating form of coordinate s as r3k's u64 (byte p =
row p, bit q = B(e_p, e_q)). Rowen (Claude Opus 5.5), 2026-11-25.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *a: os.path.join(ROOT, *a)
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]


def forms_from_lut(F):
    out = []
    for s in range(8):
        f = 0
        for p in range(8):
            for q in range(8):
                if p != q and (F[(1 << p) ^ (1 << q)] ^ F[1 << p] ^ F[1 << q] ^ F[0]) >> s & 1:
                    f |= 1 << (8 * p + q)
        out.append(f)
    return out


def forms_from_basis(basis):
    out = []
    for b in basis:
        f = 0
        for k, (i, j) in enumerate(PAIRS):
            if b >> k & 1:
                f |= (1 << (8 * i + j)) | (1 << (8 * j + i))
        out.append(f)
    return out


def rank(f):
    rows = [(f >> (8 * p)) & 255 for p in range(8)]
    r = 0
    for c in range(8):
        piv = next((i for i in range(r, 8) if rows[i] >> c & 1), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(8):
            if i != r and rows[i] >> c & 1:
                rows[i] ^= rows[r]
        r += 1
    return r


def main():
    luts = [[int(t) for t in re.findall(r'\d+', line)] for line in open(R('runs', 'a', 'seeds-known-rare.txt'))]
    out, n = [], {}
    for line in open(R('runs', 'bgp-scan', 'cls-all.txt')):
        tok = line.split()
        src = tok[tok.index('src') + 1]
        if ' basis ' in line:
            fs = forms_from_basis([int(t, 16) for t in tok[tok.index('basis') + 1:][:8]])
        else:
            path, ln = src.rsplit(':', 1)
            assert path.endswith('seeds-known-rare.txt'), src
            F = luts[int(ln) - 1]
            assert len(F) == 256 and len(set(F)) <= 256
            fs = forms_from_lut(F)
        r4 = 0
        for m in range(1, 256):
            x = 0
            for s in range(8):
                if m >> s & 1:
                    x ^= fs[s]
            rk = rank(x)
            assert rk in (2, 4, 6, 8), (src, m, rk)
            r4 += rk == 4
        n[r4] = n.get(r4, 0) + 1
        out.append(f'{tok[0]} {r4} ' + ' '.join(f'{f:016x}' for f in fs))
    os.makedirs(R('runs', 'r3'), exist_ok=True)
    open(R('runs', 'r3', 'known_s8.txt'), 'w').write('\n'.join(out) + '\n')
    print('functions by number of rank-4 forms:', dict(sorted(n.items())))


if __name__ == '__main__':
    main()
