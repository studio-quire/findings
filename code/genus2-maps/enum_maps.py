"""Every oriented map of type {p, q} with n darts (faces p-gons, q of them at each vertex), by orderly generation.

A map here is a pair of permutations of the n darts: x, a fixed-point-free involution (the two darts of an edge),
and y, all cycles of length q (turning about a vertex), with phi = "x then y" having all cycles of length exactly p
(walking round a face). That is a transitive action of the triangle group <a, b | a^2 = b^q = (ab)^p = 1> in which
no nontrivial power of a, b or ab fixes a point: the cosets of a torsion-free subgroup of index n.

Rooted maps are generated once each. y is fixed as (0 1 .. q-1)(q .. 2q-1)..., the root is dart 0, and vertices are
numbered in the order they are met when the darts are scanned 0, 1, 2, ...: if x(d) lies in a vertex not yet
numbered, that vertex gets the next number and x(d) becomes its first dart. So the search only chooses, for the
smallest unmatched dart, a partner among the unmatched darts of numbered vertices or the first dart of a new vertex.
Pruning: a face may not close short of p darts, a face path may not exceed p darts, and a path of exactly p darts
must close (a forced edge).

Unrooted: two rooted maps are the same map iff one is the other re-rooted, so a map's canonical form is the smallest
relabelling over its n roots, and its orientation-preserving automorphisms are the roots giving the same labelling.
The mirror image is the same x with y inverted.

    python enum_maps.py p q n [--list]        e.g.  python enum_maps.py 5 4 40
"""
import sys
from collections import Counter


def enumerate_rooted(p, q, n):
    assert n % q == 0 and n % p == 0 and n % 2 == 0
    V = n // q
    y = [q * (d // q) + (d % q + 1) % q for d in range(n)]
    yinv = [q * (d // q) + (d % q - 1) % q for d in range(n)]
    x = [-1] * n
    trail = []
    out = []
    stats = Counter()

    def check_from(s, forced):
        # The face path through s. phi(d) = y[x[d]], so the dart before h is x[yinv[h]].
        h, steps = s, 0
        while True:
            pre = x[yinv[h]]
            if pre < 0:
                break
            h = pre
            steps += 1
            if h == s:
                return steps == p
            if steps > p:
                return False
        length, t = 1, h
        while x[t] >= 0:
            t = y[x[t]]
            length += 1
            if length > p:
                return False
        if length == p:
            e = yinv[h]
            if e == t:
                return False
            forced.append((t, e))
        return True

    def assign(d, e):
        queue = [(d, e)]
        while queue:
            a, b = queue.pop()
            if x[a] == b:
                continue
            if x[a] >= 0 or x[b] >= 0 or a == b:
                return False
            x[a] = b
            x[b] = a
            trail.append(a)
            if not check_from(a, queue) or not check_from(b, queue):
                return False
        return True

    def undo(mark):
        while len(trail) > mark:
            a = trail.pop()
            b = x[a]
            x[a] = -1
            x[b] = -1

    def rec(d, nv):
        while d < n and x[d] >= 0:
            d += 1
        if d == n:
            out.append(tuple(x))
            return
        if d >= q * nv:
            stats["closed early"] += 1
            return
        stats["nodes"] += 1
        cands = [e for e in range(d + 1, q * nv) if x[e] < 0]
        if nv < V:
            cands.append(q * nv)
        for e in cands:
            mark = len(trail)
            if assign(d, e):
                rec(d + 1, nv + 1 if e == q * nv else nv)
            undo(mark)

    rec(0, 1)
    return out, y, yinv, stats


def cycle_type(perm):
    seen = [False] * len(perm)
    ct = Counter()
    for i in range(len(perm)):
        if not seen[i]:
            k, j = 0, i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                k += 1
            ct[k] += 1
    return dict(ct)


def relabel(x, rot, r, q):
    """The map (x, rot) written from root dart r in the generation's own numbering."""
    n = len(x)
    new = [-1] * n
    old = [-1] * n

    def add_vertex(d, base):
        for i in range(q):
            new[d] = base + i
            old[base + i] = d
            d = rot[d]

    add_vertex(r, 0)
    nv = 1
    res = [0] * n
    for i in range(n):
        e = x[old[i]]
        if new[e] < 0:
            add_vertex(e, q * nv)
            nv += 1
        res[i] = new[e]
    return tuple(res)


def main():
    p, q, n = map(int, sys.argv[1:4])
    rooted, y, yinv, stats = enumerate_rooted(p, q, n)
    print(f"{{{p},{q}}} maps with {n} darts: {n // q} vertices, {n // 2} edges, {n // p} faces, "
          f"Euler characteristic {n // q - n // 2 + n // p}")
    print(f"search nodes {stats['nodes']}, closed early {stats['closed early']}")
    assert len(set(rooted)) == len(rooted), "a rooted map was generated twice"
    for x in rooted:
        assert all(x[x[d]] == d and x[d] != d for d in range(n))
        phi = [y[x[d]] for d in range(n)]
        assert cycle_type(phi) == {p: n // p}, cycle_type(phi)
        assert relabel(x, y, 0, q) == x
    print(f"rooted maps (torsion-free subgroups of index {n}): {len(rooted)}")

    rootedset = set(rooted)
    classes = {}       # canonical form -> (number of automorphisms, quarter-turn?, half-turn?)
    for x in rooted:
        forms = [relabel(x, y, r, q) for r in range(n)]
        assert all(f in rootedset for f in forms), "a re-rooting is missing from the generated set"
        c = min(forms)
        aut = sum(1 for f in forms if f == forms[0])
        turn1 = any(forms[r] == forms[y[r]] for r in range(n))
        turn2 = q % 2 == 0 and any(forms[r] == forms[y[y[r]]] if q == 4 else False for r in range(n))
        if c in classes:
            assert classes[c][:3] == (aut, turn1, turn2)
        else:
            mirror = min(relabel(x, yinv, r, q) for r in range(n))
            classes[c] = (aut, turn1, turn2, mirror)
    total = sum(n // aut for aut, *_ in classes.values())
    assert all(n % aut == 0 for aut, *_ in classes.values())
    assert total == len(rooted), (total, len(rooted))
    print(f"maps up to orientation-preserving isomorphism (conjugacy classes of subgroups): {len(classes)}")
    print(f"  check: sum over maps of n / |Aut| = {total}")
    reflexible = sum(1 for c, v in classes.items() if v[3] == c)
    assert all(v[3] in classes for v in classes.values()), "a mirror image is missing"
    chiral = len(classes) - reflexible
    assert chiral % 2 == 0
    print(f"  equal to their mirror image: {reflexible}; mirror pairs: {chiral // 2}; "
          f"maps up to all isomorphisms: {reflexible + chiral // 2}")
    hist = Counter(aut for aut, *_ in classes.values())
    print("  orientation-preserving automorphisms |Aut| : number of maps  " +
          ", ".join(f"{a}: {hist[a]}" for a in sorted(hist)))
    print(f"  with an automorphism turning a vertex by one step (order {q}): "
          f"{sum(1 for v in classes.values() if v[1])}")
    if q == 4:
        print(f"  with an automorphism turning a vertex by a half-turn: {sum(1 for v in classes.values() if v[2])}")
    if "--list" in sys.argv:
        for i, (c, v) in enumerate(sorted(classes.items())):
            print(i, "aut", v[0], "x =", " ".join(map(str, c)))
    return len(rooted), len(classes)


if __name__ == "__main__":
    main()
