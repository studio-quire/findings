"""For every {p,q} map with n darts: its orientation-preserving automorphisms, the rotations about a vertex among
them (and what each does to the faces meeting there), and the fixed points of each involution. On a surface of
genus 2 an orientation-preserving involution has 6 fixed points (the hyperelliptic involution) or 2.

    python symmetries.py p q n
"""
import sys
from collections import Counter
from math import gcd

from enum_maps import enumerate_rooted, relabel

p, q, n = map(int, sys.argv[1:4])
rooted, y, yinv, _ = enumerate_rooted(p, q, n)


def numbering(x, r):
    new = [-1] * n
    old = [-1] * n

    def add(d, base):
        for i in range(q):
            new[d] = base + i
            old[base + i] = d
            d = y[d]

    add(r, 0)
    nv = 1
    for i in range(n):
        e = x[old[i]]
        if new[e] < 0:
            add(e, q * nv)
            nv += 1
    return new, old


maps = {}
for x in rooted:
    forms = [relabel(x, y, r, q) for r in range(n)]
    c = min(forms)
    if c in maps:
        continue
    phi = [y[x[d]] for d in range(n)]
    face = [-1] * n
    nf = 0
    for d in range(n):
        if face[d] < 0:
            e = d
            while face[e] < 0:
                face[e] = nf
                e = phi[e]
            nf += 1
    assert nf == n // p
    new0, _ = numbering(x, 0)
    auts = []
    for s in range(n):
        if forms[s] == forms[0]:
            _, olds = numbering(x, s)
            alpha = [olds[new0[d]] for d in range(n)]
            assert all(alpha[x[d]] == x[alpha[d]] and alpha[y[d]] == y[alpha[d]] for d in range(n))
            auts.append(alpha)
    turns = set()       # (order of the rotation, distinct faces at the vertex, cycle type on them, fixed faces)
    fixed_points = []   # per involution: (fixed vertices, fixed edge midpoints, fixed face centres)
    for alpha in auts:
        if all(alpha[d] == d for d in range(n)):
            continue
        for r in range(0, n, q):
            if alpha[r] // q != r // q:
                continue
            k = (alpha[r] - r) % q
            fs = sorted({face[d] for d in range(r, r + q)})
            fmap = {face[d]: face[alpha[d]] for d in range(n)}
            ct, done = [], set()
            for f in fs:
                if f not in done:
                    L, g = 0, f
                    while g not in done:
                        done.add(g)
                        g = fmap[g]
                        L += 1
                    ct.append(L)
            turns.add((q // gcd(q, k), len(fs), tuple(sorted(ct)), sum(1 for f in fs if fmap[f] == f)))
        if all(alpha[alpha[d]] == d for d in range(n)):
            fv = sum(1 for r in range(0, n, q) if alpha[r] // q == r // q)
            fe = sum(1 for d in range(n) if alpha[d] == x[d]) // 2
            ff = len({face[d] for d in range(n) if face[alpha[d]] == face[d]})
            fixed_points.append((fv, fe, ff))
    maps[c] = (len(auts), frozenset(turns), tuple(sorted(fixed_points)))

print(f"{{{p},{q}}}, {n} darts: {len(maps)} maps")
tally = Counter()
for aut, turns, inv in maps.values():
    for t in turns:
        tally[t] += 1
print("maps with a rotation about a vertex, by (order, distinct faces there, cycle type on them, faces fixed):")
for t in sorted(tally):
    print("  ", t, ":", tally[t])
has = lambda f: sum(1 for v in maps.values() if f(v))
print(f"quarter-turn about some vertex: {has(lambda v: any(t[0] == 4 for t in v[1]))}; "
      f"with four distinct faces there in one 4-cycle: {has(lambda v: any(t[0] == 4 and t[2] == (4,) for t in v[1]))}")
print(f"half-turn about some vertex: {has(lambda v: any(t[0] == 2 for t in v[1]))}; "
      f"with no face there fixed: {has(lambda v: any(t[0] == 2 and t[3] == 0 for t in v[1]))}; "
      f"with four distinct faces swapped in two pairs: {has(lambda v: any(t[0] == 2 and t[2] == (2, 2) for t in v[1]))}")
print(f"with some automorphism besides the identity: {has(lambda v: v[0] > 1)}; with an involution: {has(lambda v: len(v[2]) > 0)}")
invt = Counter()
for aut, turns, inv in maps.values():
    for fp in inv:
        invt[(sum(fp),) + fp] += 1
print("involutions over all maps, by (fixed points, at vertices, at edge midpoints, at face centres):")
for k in sorted(invt):
    print("  ", k, ":", invt[k])
assert all(sum(fp) in (2, 6) for v in maps.values() for fp in v[2])
hyp = has(lambda v: any(sum(fp) == 6 for fp in v[2]))
assert all(sum(1 for fp in v[2] if sum(fp) == 6) <= 1 for v in maps.values())
print(f"maps on which the involution with 6 fixed points (the hyperelliptic one) is an automorphism: {hyp} of {len(maps)}")
print(f"  of those, fixing at least one vertex: {has(lambda v: any(sum(fp) == 6 and fp[0] > 0 for fp in v[2]))}")
