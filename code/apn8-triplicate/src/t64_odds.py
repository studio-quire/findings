# Ortho-derivative differential spectrum (classify8's D part: histogram of N(a, b), a != 0, all b, with pi(0) = 0) for
# classify8 basis lines, to compare with the spectra printed in papers (BIK 2023 Table 3).
# Usage: python -I apn10/t64_odds.py <basis file> [<cls file: labels the basis file's lines by hash, in src-line order>]
# Rowen (Claude Opus 5.5), 2026-11-24.
import sys
from collections import Counter

KI, KJ = [], []
for i in range(8):
    for j in range(i + 1, 8):
        KI.append(i); KJ.append(j)


def lut(basis):
    F = []
    for x in range(256):
        y = 0
        for s, b in enumerate(basis):
            v = 0
            for k in range(28):
                if b >> k & 1: v ^= (x >> KI[k]) & (x >> KJ[k]) & 1
            y |= v << s
        F.append(y)
    return F


def ortho(F):
    pi = [0] * 256
    for a in range(1, 256):
        d = [F[(1 << j) ^ a] ^ F[1 << j] ^ F[a] ^ F[0] for j in range(8)]
        found = [c for c in range(1, 256) if all(bin(c & dj).count('1') % 2 == 0 for dj in d)]
        assert len(found) == 1
        pi[a] = found[0]
    return pi


def dspec(pi):
    h = Counter()
    for a in range(1, 256):
        cnt = Counter(pi[x] ^ pi[x ^ a] for x in range(256))
        for b in range(256): h[cnt.get(b, 0)] += 1
    return tuple(sorted(h.items()))


def main():
    lines = [l for l in open(sys.argv[1]) if 'basis' in l]
    label = {}
    if len(sys.argv) > 2:
        for l in open(sys.argv[2]):
            f = l.split(); label[int(f[f.index('src') + 1].rsplit(':', 1)[1])] = f[0]
        label = {i: label[k] for i, k in enumerate(sorted(label), 1)}   # reps files are in source-line order
    for k, l in enumerate(lines, 1):
        b = [int(t, 16) for t in l.split('basis')[1].split()]
        s = dspec(ortho(lut(b)))
        print(label.get(k, k), ' '.join(f'{v}^{m}' for v, m in s), flush=True)


if __name__ == '__main__':
    main()
