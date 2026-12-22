"""Xu-Wang's argument for 10 variables (ePrint 2026/2797, sections 3-4), run for general m, in exact arithmetic.
For balanced f on F_2^n, n = 2m, with peak K = 2^m + 4, their quantities in general form:
 - Lemma 3: C = 2^n + (2^(m+1) - 8) k + (D + F)/8 with D >= 2^(2m), F >= 0 (k = wt Q), and C <= 2^(n+r) for polar
   rank 2r of Q on F_2^(n-1);
 - (10): s = |supp U| = 2^(2m-2) - (2^(m+4) - 64) k / 2^(2m+1) - D / 2^(2m+1), and C = 2^(2m-2)(2^(2m-2) + 4 - s) + F/8;
 - (11): K C <= 2^(n-2) K^2 + (-1)^lambda 2^n (s - 2z) <= 2^(n-2) K^2 + 2^n s (the product inequality), so
   s >= K (2^(2m-2) + 4 - K) / (K + 4); s is even.
For each m: which polar ranks Lemma 3 leaves, and for rank n - 2 the window of even s each weight leaves.
usage: python xw_general.py LO HI. Rowen (Claude Opus 5.5), 2026-12-15."""
import sys
from fractions import Fraction as Fr
from math import ceil, floor


def run(m, show=False):
    n, K = 2 * m, 2 ** m + 4
    left = []
    for r in range(0, m):                              # Q on F_2^(n-1): polar rank 2r <= n - 2
        if r == 0:
            ks = [0, 2 ** (n - 2)]
        else:
            ks = [2 ** (n - 2) - 2 ** (n - 2 - r), 2 ** (n - 2), 2 ** (n - 2) + 2 ** (n - 2 - r)]
        for k in ks:
            cmin = 2 ** n + (2 ** (m + 1) - 8) * k + Fr(2 ** (2 * m), 8)
            cmax = 2 ** (n + r)
            if cmin > cmax:
                if show: print(f'  m={m} rank {2*r} k={k}: C >= {cmin} > {cmax}, out')
                continue
            if r < m - 1:
                left.append((2 * r, k, 'Lemma 3 leaves it'))
                if show: print(f'  m={m} rank {2*r} k={k}: Lemma 3 does not exclude it')
                continue
            lam = 1 if k == 2 ** (n - 2) else 0
            smax = Fr(2 ** (2 * m - 2)) - Fr((2 ** (m + 4) - 64) * k, 2 ** (2 * m + 1)) - Fr(2 ** (2 * m), 2 ** (2 * m + 1))
            smin = Fr(K * (2 ** (2 * m - 2) + 4 - K), K + 4)
            evens = [s for s in range(ceil(smin), floor(smax) + 1) if s % 2 == 0]
            ints = list(range(ceil(smin), floor(smax) + 1))
            if show:
                print(f'  m={m} rank {2*r} k={k} lambda={lam}: {float(smin):.4f} <= s <= {float(smax):.4f}'
                      f' (exact {smin} .. {smax}); integers {ints[:6]}{"..." if len(ints) > 6 else ""}, even {evens[:6]}')
            for s in evens:
                left.append((2 * r, k, f'lambda={lam}, s={s}'))
    return left


if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for m in range(lo, hi + 1):
        left = run(m, show=m <= 8)
        print(f'm={m} (n={2*m}): ' + ('nothing left' if not left else f'left: {left[:8]}{" ..." if len(left) > 8 else ""}'))
