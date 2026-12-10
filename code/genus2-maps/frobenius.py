"""Exact number of pairs (x, y) of permutations of n points with x of cycle type l^(n/l), y of type m^(n/m) and
xy of type p^(n/p), by Frobenius' formula over the irreducible characters of S_n:

    N = |C1| |C2| |C3| / n!  *  sum over partitions lam of n of  chi(C1) chi(C2) chi(C3) / chi(1).

Such a pair is an action of the triangle group D(l,m,p) = <a, b | a^l = b^m = (ab)^p = 1> on n points in which no
nontrivial power of a, b or ab fixes a point. When every such action on n points is transitive (true for (2,4,5) on
40 points and (2,4,6) on 24: an orbit of k points is a torsion-free subgroup of index k, a closed surface of genus
g >= 2 with 2 - 2g = k (1/l + 1/m + 1/p - 1), so k is a multiple of 40, resp. 24), N / (n-1)! is the number of
torsion-free subgroups of index n: the maps of type {p, m} with n darts, each counted once per choice of a root dart.

Characters by the Murnaghan-Nakayama rule on beta-sets (first-column hook lengths): removing a rim hook of length r
moves one bead b to b - r, with sign (-1)^(beads strictly between). Exact integer and rational arithmetic throughout.

    python frobenius.py l m p n        e.g.  python frobenius.py 2 4 5 40
    python frobenius.py test           known small cases
"""
import sys
from fractions import Fraction
from functools import lru_cache
from math import factorial

sys.setrecursionlimit(10000)


def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def beta(lam):
    k = len(lam)
    return tuple(sorted(lam[i] + (k - 1 - i) for i in range(k)))


@lru_cache(maxsize=None)
def chi(B, r, m):
    """Character of the partition with beta-set B on the class r^m (the partition has size r*m)."""
    if m == 0:
        return 1
    S = set(B)
    total = 0
    for b in B:
        c = b - r
        if c >= 0 and c not in S:
            leg = sum(1 for t in B if c < t < b)
            v = chi(tuple(sorted((S - {b}) | {c})), r, m - 1)
            total += -v if leg & 1 else v
    return total


def dim(B, n):
    """chi(1): n! * prod_{i<j} (b_j - b_i) / prod b_i!"""
    num = factorial(n)
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            num *= B[j] - B[i]
    den = 1
    for b in B:
        den *= factorial(b)
    assert num % den == 0
    return num // den


def class_size(n, r):
    m = n // r
    return factorial(n) // (r ** m * factorial(m))


def count(l, m, p, n):
    assert n % l == 0 and n % m == 0 and n % p == 0
    S = Fraction(0)
    nparts = 0
    dimsq = 0
    for lam in partitions(n):
        B = beta(lam)
        f = dim(B, n)
        dimsq += f * f
        nparts += 1
        c = chi(B, l, n // l) * chi(B, m, n // m) * chi(B, p, n // p)
        if c:
            S += Fraction(c, f)
    assert dimsq == factorial(n), "sum of squared dimensions should be n!"
    N = Fraction(class_size(n, l) * class_size(n, m) * class_size(n, p), factorial(n)) * S
    assert N.denominator == 1, N
    return int(N), nparts


def report(l, m, p, n):
    N, nparts = count(l, m, p, n)
    R = Fraction(N, factorial(n - 1))
    print(f"({l},{m},{p}) on {n} points: {nparts} partitions; pairs N = {N}")
    print(f"  N / (n-1)! = {R}" + ("" if R.denominator == 1 else "   NOT AN INTEGER"))
    return R


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        # Rooted one-face maps of genus g with e edges (Harer-Zagier): genus 1, 2 edges: 1; genus 2, 4 edges: 21.
        # Both have one vertex, so x = 2^e, y = one (2e)-cycle, xy = one (2e)-cycle.
        assert report(2, 4, 4, 4) == 1
        assert report(2, 8, 8, 8) == 21
        # The hexagon with opposite sides glued: a torus, two vertices of degree 3, one map, 6 automorphisms.
        assert report(2, 3, 6, 6) == 1
        # Genus 0: the tetrahedron (2,3,3) on 12 darts and the cube (2,3,4) on 24: one map each, with 12 and 24
        # rotations, so one rooted map each.
        assert report(2, 3, 3, 12) == 1
        assert report(2, 3, 4, 24) == 1
        print("tests ok")
    else:
        l, m, p, n = map(int, sys.argv[1:5])
        report(l, m, p, n)
