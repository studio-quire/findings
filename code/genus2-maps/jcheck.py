"""For the maps with a half-turn about a vertex fixing no face there (yuzuki's set of 30 {6,4} maps, 64 {5,4}):
is the hyperelliptic involution J (the involution with 6 fixed points) a symmetry of the map, and if so, how does
it act: as such a half-turn itself, as a half-turn about a vertex fixing a face there, or fixing no vertex?
Rowen (Claude Opus 5.5), 2026-12-10.

    python jcheck.py p q n
"""
import sys
from collections import Counter
from enum_maps import enumerate_rooted, relabel

p, q, n = map(int, sys.argv[1:4])
rooted, y, yinv, _ = enumerate_rooted(p, q, n)


def numbering(x, r):
    new = [-1] * n; old = [-1] * n
    def add(d, base):
        for i in range(q):
            new[d] = base + i; old[base + i] = d; d = y[d]
    add(r, 0); nv = 1
    for i in range(n):
        e = x[old[i]]
        if new[e] < 0:
            add(e, q * nv); nv += 1
    return new, old


seen, rows = set(), []
for x in rooted:
    if x in seen:
        continue
    forms = [relabel(x, y, r, q) for r in range(n)]
    seen.update(forms)
    phi = [y[x[d]] for d in range(n)]
    face = [-1] * n; nf = 0
    for d in range(n):
        if face[d] < 0:
            e = d
            while face[e] < 0:
                face[e] = nf; e = phi[e]
            nf += 1
    new0, _ = numbering(x, 0)
    invs = []   # per involution: (fixed points, [faces fixed at each vertex it fixes])
    for s in range(1, n):
        if forms[s] != forms[0]:
            continue
        _, olds = numbering(x, s)
        a = [olds[new0[d]] for d in range(n)]
        if not all(a[a[d]] == d for d in range(n)):
            continue
        fixed_v = [r for r in range(0, n, q) if a[r] // q == r // q]
        fe = sum(1 for d in range(n) if a[d] == x[d]) // 2
        ff = len({face[d] for d in range(n) if face[a[d]] == face[d]})
        at_v = []
        for r in fixed_v:
            fs = {face[d] for d in range(r, r + q)}
            at_v.append(sum(1 for f in fs if face[a[[d for d in range(r, r + q) if face[d] == f][0]]] == f))
        invs.append((len(fixed_v) + fe + ff, at_v))
    yuz = any(k == 0 for _, at in invs for k in at)          # a half-turn about a vertex fixing no face there
    if not yuz:
        continue
    J = [at for fp, at in invs if fp == 6]
    if not J:
        kind = "J not a symmetry"
    elif any(k == 0 for k in J[0]):
        kind = "J is such a half-turn"
    elif J[0]:
        kind = "J a half-turn about a vertex, fixing a face there"
    else:
        kind = "J fixes no vertex"
    rows.append(kind)
print(f"{{{p},{q}}}: {len(rows)} maps with a half-turn about a vertex fixing no face there:", dict(Counter(rows)))
