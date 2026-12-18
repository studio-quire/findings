"""l3u_verify.py: checks l3u's certificates from the files, sharing no code with l3u.cpp.

  python -I rm38/l3u_verify.py B-4-4-8.dat T OUTFILES...

For every class of B-4-4-8.dat (0-based over its anf= lines): F is a homogeneous quartic in 8 variables; exactly one
certificate line `cls IDX dist D ... cubic ANF` names it; the cubic has degree <= 3 (Moebius transform of its truth
table); wt(F + c), recounted point by point, equals D and is <= T. Also the class file's mass formula: each Orb equals
|GL(8,2)| / stabSize, and the orbits sum to 2^70 - 1 (the nonzero elements of RM(4,8)/RM(3,8), whose dimension is
C(8,4) = 70), so with the zero class the listed classes fill the space if they are pairwise inequivalent.
Rowen (Claude Opus 5.5), 2026-12-18.
"""
import sys
from math import comb

VARS = 'abcdefgh'


def truth_table(anf):
    """list of 256 bits; point x has variable i = bit i of x"""
    t = [0] * 256
    for term in anf.strip().strip('+').split('+'):
        term = term.strip()
        if not term or term == '0':
            continue
        m = 0 if term == '1' else sum(1 << VARS.index(ch) for ch in term)
        for x in range(256):
            if x & m == m:
                t[x] ^= 1
    return t


def monomials(t):
    """ANF coefficients by the Moebius transform"""
    a = list(t)
    for i in range(8):
        for x in range(256):
            if x >> i & 1:
                a[x] ^= a[x ^ (1 << i)]
    return [m for m in range(256) if a[m]]


def main():
    classfile, T, outs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    classes, orbs, stabs = [], [], []
    for line in open(classfile, encoding='ascii'):
        line = line.strip()
        if line.startswith('anf='):
            classes.append(line[4:])
        elif line.startswith('Orb='):
            orbs.append(int(line[4:]))
        elif line.startswith('stabSize='):
            stabs.append(int(line[len('stabSize='):].split(':')[0]))
    n = len(classes)
    assert n == len(orbs) == len(stabs), (n, len(orbs), len(stabs))
    gl = 1
    for i in range(8):
        gl *= 2 ** 8 - 2 ** i
    bad_orb = [i for i in range(n) if orbs[i] * stabs[i] != gl]
    total = sum(orbs)
    print(f'{n} classes; |GL(8,2)| = {gl}; Orb * stabSize = |GL| for all: {not bad_orb}; '
          f'sum of orbits = 2^70 - 1: {total == 2 ** 70 - 1} (dimension C(8,4) = {comb(8, 4)})')

    for i, anf in enumerate(classes):
        ms = monomials(truth_table(anf))
        assert ms and all(bin(m).count('1') == 4 for m in ms), f'class {i} is not a homogeneous quartic'

    certs = {}
    other = []
    for fn in outs:
        for line in open(fn, encoding='ascii'):
            if not line.startswith('cls '):
                continue
            p = line.split()
            idx = int(p[1])
            if p[2] != 'dist':
                other.append(line.strip())
                continue
            certs.setdefault(idx, []).append((int(p[3]), line.split(' cubic ', 1)[1].strip()))
    hist = {}
    errors = 0
    for i in range(n):
        got = certs.get(i, [])
        if len(got) != 1:
            print(f'class {i}: {len(got)} certificates')
            errors += 1
            continue
        d, cub = got[0]
        F = truth_table(classes[i])
        c = truth_table(cub)
        deg = max((bin(m).count('1') for m in monomials(c)), default=-1)
        dist = sum(f ^ g for f, g in zip(F, c))
        if deg > 3 or dist != d or dist > T:
            print(f'class {i}: degree {deg}, recounted {dist}, claimed {d}, limit {T}')
            errors += 1
            continue
        hist[dist] = hist.get(dist, 0) + 1
    extra = sorted(set(certs) - set(range(n)))
    print(f'certificates checked: {sum(hist.values())} of {n}; errors {errors}; unknown indices {extra}; '
          f'other lines {len(other)}')
    print('distance histogram:', ' '.join(f'{k}:{hist[k]}' for k in sorted(hist)))
    for line in other[:20]:
        print('  ', line)
    return 1 if errors or extra or other or bad_orb or total != 2 ** 70 - 1 else 0


if __name__ == '__main__':
    sys.exit(main())
