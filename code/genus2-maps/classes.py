"""Maps of type {p,q} with n darts up to orientation-preserving isomorphism, from enum_maps.py's rooted maps, one
class at a time (every re-rooting of a new map is marked seen), with how many have a face that meets a vertex more
than once ("pinched": two corners of one face at the same vertex), loops and multiple edges. Faster than
enum_maps.py for many maps, as it relabels each map once rather than each rooted map.

    python classes.py p q n [--dump FILE]     e.g.  python classes.py 5 4 40   (6 4 48 for genus-3 {6,4}: 4 min)
--dump writes one JSON line per map: x in the generation's numbering (y = (0 1 .. q-1)(q .. 2q-1)...), |Aut|,
whether it equals its mirror image, and (pinched faces, loops, repeated-edge pairs).
"""
import ctypes
import sys
from collections import Counter

from enum_maps import enumerate_rooted, relabel

if sys.platform == "win32":  # below normal priority: it shares the machine
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)

p, q, n = map(int, sys.argv[1:4])
rooted, y, yinv, stats = enumerate_rooted(p, q, n)
rootedset = set(rooted)
assert len(rootedset) == len(rooted)
print(f"{{{p},{q}}} maps with {n} darts: {n // q} vertices, {n // 2} edges, {n // p} faces; "
      f"search nodes {stats['nodes']}, closed early {stats['closed early']}")
print(f"rooted maps: {len(rooted)}")

seen = set()
classes = []        # (canonical form, |Aut|, mirror's canonical form)
for x in rooted:
    if x in seen:
        continue
    forms = [relabel(x, y, r, q) for r in range(n)]
    assert all(f in rootedset for f in forms), "a re-rooting is missing from the generated set"
    seen.update(forms)
    aut = sum(1 for f in forms if f == forms[0])
    mirror = min(relabel(x, yinv, r, q) for r in range(n))
    classes.append((min(forms), aut, mirror))
assert seen == rootedset
assert sum(n // a for _, a, _ in classes) == len(rooted)
canon = {c for c, _, _ in classes}
assert all(m in canon for _, _, m in classes), "a mirror image is missing"
refl = sum(1 for c, _, m in classes if m == c)
print(f"maps up to orientation-preserving isomorphism: {len(classes)}; check: sum of n / |Aut| = {len(rooted)}")
print(f"  equal to their mirror image: {refl}; mirror pairs: {(len(classes) - refl) // 2}; "
      f"up to all isomorphisms: {refl + (len(classes) - refl) // 2}")
hist = Counter(a for _, a, _ in classes)
print("  |Aut| : maps  " + ", ".join(f"{a}: {hist[a]}" for a in sorted(hist)))


def shape(x):
    """(pinched faces, loops, multiple-edge pairs) of the map x in the generation's numbering (vertex = dart // q)."""
    phi = [y[x[d]] for d in range(n)]
    seen_d = [False] * n
    pinched = 0
    for d in range(n):
        if not seen_d[d]:
            corners, e = [], d
            while not seen_d[e]:
                seen_d[e] = True
                corners.append(e // q)
                e = phi[e]
            assert len(corners) == p
            pinched += len(set(corners)) < p
    loops = sum(1 for d in range(n) if d < x[d] and d // q == x[d] // q)
    pairs = Counter(tuple(sorted((d // q, x[d] // q))) for d in range(n) if d < x[d] and d // q != x[d] // q)
    multi = sum(1 for v in pairs.values() if v > 1)
    return pinched, loops, multi


sh = [(shape(c), a, m == c) for c, a, m in classes]
nf = n // p
print(f"  with no pinched face: {sum(1 for s, _, _ in sh if s[0] == 0)}; with every face pinched: "
      f"{sum(1 for s, _, _ in sh if s[0] == nf)}; with some but not all: {sum(1 for s, _, _ in sh if 0 < s[0] < nf)}")
print(f"  with no loop: {sum(1 for s, _, _ in sh if s[1] == 0)}; "
      f"with no loop and no multiple edge: {sum(1 for s, _, _ in sh if s[1] == 0 and s[2] == 0)}; "
      f"no pinched face, loop or multiple edge: {sum(1 for s, _, _ in sh if s == (0, 0, 0))}")
print("  pinched faces : maps  " + ", ".join(f"{k}: {v}" for k, v in sorted(Counter(s[0] for s, _, _ in sh).items())))
if "--dump" in sys.argv:
    import json
    with open(sys.argv[sys.argv.index("--dump") + 1], "w", encoding="utf-8") as f:
        for (c, a, m), (s_, _, r) in zip(classes, sh):
            f.write(json.dumps({"x": list(c), "aut": a, "reflexible": r, "pinched": s_[0], "loops": s_[1],
                                "repeated": s_[2]}) + "\n")
