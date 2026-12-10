"""Per map: each half-turn about a vertex, with its involution's number of fixed points (6 = the hyperelliptic
involution, 2 = the other kind) and how many faces at that vertex it fixes; then how many maps have only the 2-point
kind. Rowen (Claude Opus 5.5), 2026-12-09, on symmetries.py's loop.

    python halfturns.py p q n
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

maps = {}
for x in rooted:
    forms = [relabel(x, y, r, q) for r in range(n)]
    c = min(forms)
    if c in maps:
        continue
    phi = [y[x[d]] for d in range(n)]
    face = [-1] * n; nf = 0
    for d in range(n):
        if face[d] < 0:
            e = d
            while face[e] < 0:
                face[e] = nf; e = phi[e]
            nf += 1
    new0, _ = numbering(x, 0)
    halfturns = set()   # (fixed points of the involution, faces fixed at the vertex, distinct faces at the vertex)
    for s in range(n):
        if forms[s] != forms[0] or s == 0:
            continue
        _, olds = numbering(x, s)
        alpha = [olds[new0[d]] for d in range(n)]
        if not all(alpha[alpha[d]] == d for d in range(n)):
            continue
        fv = sum(1 for r in range(0, n, q) if alpha[r] // q == r // q)
        fe = sum(1 for d in range(n) if alpha[d] == x[d]) // 2
        ff = len({face[d] for d in range(n) if face[alpha[d]] == face[d]})
        for r in range(0, n, q):
            if alpha[r] // q == r // q:
                fs = {face[d] for d in range(r, r + q)}
                halfturns.add((fv + fe + ff, sum(1 for f in fs if face[alpha[[d for d in range(r, r + q) if face[d] == f][0]]] == f), len(fs)))
    maps[c] = halfturns

print(f"{{{p},{q}}}: {len(maps)} maps")
any_ht = [h for h in maps.values() if h]
nofix = [h for h in maps.values() if any(t[1] == 0 for t in h)]
print("with a half-turn about a vertex:", len(any_ht))
print("  of which some such half-turn is hyperelliptic:", sum(1 for h in any_ht if any(t[0] == 6 for t in h)),
      "| some is the 2-point kind:", sum(1 for h in any_ht if any(t[0] == 2 for t in h)),
      "| only the 2-point kind:", sum(1 for h in any_ht if all(t[0] == 2 for t in h)))
print("with a half-turn about a vertex fixing no face there (yuzuki's set):", len(nofix))
nf_h = lambda h: [t for t in h if t[1] == 0]
print("  of which such a half-turn is hyperelliptic:", sum(1 for h in nofix if any(t[0] == 6 for t in nf_h(h))),
      "| is the 2-point kind:", sum(1 for h in nofix if any(t[0] == 2 for t in nf_h(h))),
      "| only the 2-point kind:", sum(1 for h in nofix if all(t[0] == 2 for t in nf_h(h))))
print("half-turn types over maps (fixed points, faces fixed at vertex, distinct faces):", sorted(Counter(t for h in maps.values() for t in h).items()))
