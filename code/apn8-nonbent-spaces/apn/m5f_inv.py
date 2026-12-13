"""Pencil types and a cheap GL(8,2)-invariant of the 3-subspaces of sampled DDR 5-spaces: how many of the 155
3-subspaces of a 5-space attain the smallest invariant (the repeat factor of 'accept B5 from B3 only if B3 has
the smallest invariant among B5's 3-subspaces').
  python apn/m5f_inv.py runs/m5/est300.txt
Claude Fable 5.2, 2026-12-13."""
import sys
from collections import Counter
from itertools import combinations


def rows(f):
    return [(f >> (8 * k)) & 255 for k in range(8)]


def kernel(f):
    r = rows(f); pc = []; rank = 0
    for c in range(8):
        p = next((q for q in range(rank, 8) if r[q] >> c & 1), None)
        if p is None:
            continue
        r[p], r[rank] = r[rank], r[p]
        for q in range(8):
            if q != rank and r[q] >> c & 1:
                r[q] ^= r[rank]
        pc.append(c); rank += 1
    piv = sum(1 << c for c in pc); out = []
    for fr in range(8):
        if not piv >> fr & 1:
            x = 1 << fr
            for k in range(rank):
                if r[k] >> fr & 1:
                    x |= 1 << pc[k]
            out.append(x)
    return out


def dim(vs):
    b = []
    for v in vs:
        for u in b:
            v = min(v, v ^ u)
        if v:
            b.append(v)
    return len(b)


def val(f, x, y):
    r = 0
    for i in range(8):
        if x >> i & 1:
            r ^= (f >> (8 * i)) & 255
    return bin(r & y).count('1') & 1


def main():
    types = Counter(); ties = []; invs = Counter(); per = []
    for line in open(sys.argv[1]):
        a = line.split('|')
        if len(a) < 3 or not a[2].split():
            continue
        basis = [int(h, 16) for h in a[2].split()]
        sp = [0] * 32
        for m in range(32):
            for i in range(5):
                if m >> i & 1:
                    sp[m] ^= basis[i]
        rad = {m: kernel(sp[m]) for m in range(1, 32)}
        ptype = {}
        for m1, m2 in combinations(range(1, 32), 2):
            m3 = m1 ^ m2
            if m3 < m2:
                continue
            key = frozenset((m1, m2, m3))
            rk = tuple(sorted(8 - len(rad[m]) for m in key))
            t = (rk, dim(rad[m1] + rad[m2] + rad[m3]))
            ptype[key] = t; types[t] += 1
        # 3-subspaces
        seen = set(); inv3 = []
        for m1, m2, m3 in combinations(range(1, 32), 3):
            if m3 == m1 ^ m2:
                continue
            el = set([0])
            for m in (m1, m2, m3):
                el |= {e ^ m for e in el}
            el = frozenset(el - {0})
            if el in seen:
                continue
            seen.add(el)
            pts = sorted(ptype[k] for k in ptype if k <= el)
            sp_dim = dim([x for m in el for x in rad[m]])
            cross = sorted(sum(1 for c in el if c != b and len(rad[c]) == 2 and val(sp[b], rad[c][0], rad[c][1]))
                           for b in el)
            tri = sorted(dim(rad[u] + rad[v] + rad[w]) for u, v, w in combinations(sorted(el), 3) if u ^ v != w)
            inv3.append((tuple(pts), sp_dim, tuple(cross), tuple(tri)))
        assert len(inv3) == 155
        per.append(inv3)
        for i in inv3:
            invs[i] += 1
    print('pencil types (ranks, dim span of radicals): count')
    for t, c in sorted(types.items()):
        print(' ', t, c)
    print('distinct 3-space invariants seen:', len(invs), 'over', sum(invs.values()), '3-subspaces')
    # order: rarer invariants first (any fixed order is sound)
    order = {i: (c, i) for i, c in invs.items()}
    for inv3 in per:
        mn = min(order[i] for i in inv3)
        ties.append(sum(1 for i in inv3 if order[i] == mn))
    ties.sort()
    print('3-subspaces attaining the smallest invariant, per 5-space: mean %.2f median %d max %d' %
          (sum(ties) / len(ties), ties[len(ties) // 2], ties[-1]))
    print('distribution:', sorted(Counter(ties).items()))


main()
