"""A6 filter for DDR 5-spaces W of Alt(8,F_2): the set A6(W) of cosets f + W such that W + <f> can lie in an APN
space, i.e. for every radical point x of W, f(x, .) is not zero on K_x = {y : b(x,y) = 0 for all b in W}.
An APN space S8 > W gives a 3-dim subspace of Alt/W all of whose 7 nonzero cosets lie in A6(W).
  python apn/m5f_a6.py runs/m5/est300.txt [max samples]
Claude Fable 5.2, 2026-12-13 (consult for Rowen)."""
import sys, time
import numpy as np

PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]          # 28 coordinates of Alt


def to28(h):
    f = int(h, 16)
    return sum(((f >> (8 * i + j)) & 1) << k for k, (i, j) in enumerate(PAIRS))


def wedge(x, y):
    """x ^ y as a 28-bit vector: f(x,y) = parity(f28 & wedge)"""
    w = 0
    for k, (i, j) in enumerate(PAIRS):
        if ((x >> i) & (y >> j) ^ (x >> j) & (y >> i)) & 1:
            w |= 1 << k
    return w


def par(v):
    return bin(v).count('1') & 1


def reduce_basis(vs):
    """echelon basis (dict pivot bit -> vector) of span"""
    b = {}
    for v in vs:
        for p, u in b.items():
            if v >> p & 1:
                v ^= u
        if v:
            p = v.bit_length() - 1
            for q in list(b):
                if b[q] >> p & 1:
                    b[q] ^= v
            b[p] = v
    return b


def analyse(hexes, extra=None):
    """extra: forms outside W; returns instead (radical points, |A6|, how many of the nonzero combinations of
    extra lie in A6) without the subspace search (the control)"""
    W = [to28(h) for h in hexes]
    # K_x for every x
    rad = []
    nK = {}
    for x in range(1, 256):
        K = [y for y in range(1, 256) if all(par(b & wedge(x, y)) == 0 for b in W)]
        nK[len(K)] = nK.get(len(K), 0) + 1
        if len(K) == 15:
            # basis of K/x
            bs = reduce_basis([x])
            ys = []
            for y in K:
                v = y
                for p, u in bs.items():
                    if v >> p & 1:
                        v ^= u
                if v:
                    bs = reduce_basis(list(bs.values()) + [v]); ys.append(y)
            assert len(ys) == 3
            rad.append((x, ys))
        else:
            assert len(K) == 7, len(K)      # kernel of W at x at most 1-dim: true inside any APN space
    nr = len(rad)
    # complement of W in F_2^28
    wb = reduce_basis(W)
    comp = [1 << k for k in range(28) if k not in wb]
    assert len(comp) == 23
    # signature of each complement basis vector: 3 bitplanes of nr bits
    words = (nr + 63) // 64
    sig = np.zeros((23, 3, words), dtype=np.uint64)
    for c, f in enumerate(comp):
        for t, (x, ys) in enumerate(rad):
            for i in range(3):
                if par(f & wedge(x, ys[i])):
                    sig[c, i, t // 64] |= np.uint64(1 << (t % 64))
    full = np.zeros(words, dtype=np.uint64)
    for t in range(nr):
        full[t // 64] |= np.uint64(1 << (t % 64))

    def table(rows):
        T = np.zeros((1, 3, words), dtype=np.uint64)
        for r in rows:
            T = np.concatenate([T, T ^ sig[r][None]], axis=0)
        return T
    lo = table(range(12)); hi = table(range(12, 23))
    A = []
    for h in range(hi.shape[0]):
        S = lo ^ hi[h][None]
        ok = ((S[:, 0] | S[:, 1] | S[:, 2]) == full[None]).all(axis=1)
        for l in np.nonzero(ok)[0]:
            A.append((h << 12) | int(l))
    As = set(A)
    if extra is not None:
        E = [to28(h) for h in extra]; hit = 0
        for m in range(1, 1 << len(E)):
            f = 0
            for i, e in enumerate(E):
                if m >> i & 1:
                    f ^= e
            for pv, u in wb.items():
                if f >> pv & 1:
                    f ^= u
            idx = sum(1 << c for c, v in enumerate(comp) if f & v)
            hit += idx in As
        return nr, len(A), hit
    # 2-dim and 3-dim subspaces inside A u {0}
    pairs = [(a, b) for i, a in enumerate(A) for b in A[i + 1:] if (a ^ b) in As and a < b < (a ^ b)]
    n3 = 0
    if pairs:
        for (a, b) in pairs:
            for c in A:
                if c > (a ^ b) and all((c ^ d) in As for d in (a, b, a ^ b)):
                    n3 += 1
    return nr, nK, len(A), len(pairs), n3


def main():
    mx = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
    n = 0
    for line in open(sys.argv[1]):
        a = line.split('|')
        if len(a) >= 3 and a[2].split():
            t = time.time()
            r = analyse(a[2].split())
            print(a[0].split()[0], 'radpts', r[0], 'A6', r[2], 'planes', r[3], 'solids(x mult)', r[4], f'{time.time()-t:.1f}s', flush=True)
            n += 1
            if n >= mx:
                break


if __name__ == "__main__":
    main()
