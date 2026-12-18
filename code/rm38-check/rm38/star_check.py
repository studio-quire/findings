"""star_check.py: a from-scratch recheck of one star (Zhao-Wu Section V-B) in plain Python, sharing no code with p15.cpp.
  python rm38/star_check.py REP ROOT POINT LEVEL     REP in 6..12 (Wang's numbering, the paper's Appendix A)
Labels: quadratic monomial masks in increasing order, label bit k <-> k-th mask (Appendix A). Rowen, 2026-12-17."""
import sys, itertools
H = {6: "x123456 + x126 + x135 + x234",
     7: "x123456 + x1234 + x126 + x145 + x235 + x45",
     8: "x123456 + x1234 + x135 + x146 + x235 + x236 + x245",
     9: "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x46",
     10: "x123456 + x1234 + x134 + x156 + x234 + x236 + x245 + x34 + x36 + x45",
     11: "x123456 + x1236 + x1245 + x135 + x145 + x146 + x234 + x236 + x245 + x35 + x45 + x46",
     12: "x123456 + x2345 + x1256 + x1346 + x124 + x125 + x235 + x345 + x126 + x346"}
MASKS = sorted(m for m in range(64) if bin(m).count('1') == 2)
def tt_of(poly):
    ms = [sum(1 << (int(c) - 1) for c in t.strip()[1:]) for t in poly.split('+')]
    return [sum(1 for m in ms if (x & m) == m) % 2 for x in range(64)]
def label_tt(q):
    return [sum((q >> k) & 1 for k, m in enumerate(MASKS) if (x & m) == m) % 2 for x in range(64)]
def nl1(f):
    best = 64
    for u in range(64):
        for e in (0, 1):
            w = sum(f[x] ^ (bin(u & x).count('1') & 1) ^ e for x in range(64))
            best = min(best, w)
    return best
def bilinear(q):  # matrix rows as 6-bit ints
    rows = [0] * 6
    for k, m in enumerate(MASKS):
        if q >> k & 1:
            i, j = [v for v in range(6) if m >> v & 1]
            rows[i] ^= 1 << j; rows[j] ^= 1 << i
    return rows
def rank_and_image(rows):
    vecs = []
    for r in rows:
        for b in vecs:
            r = min(r, r ^ b)
        if r: vecs.append(r)
    img = {0}
    for v in vecs:
        img |= {x ^ v for x in img}
    return len(vecs), img
def span_dim(labels):
    basis = []
    for v in labels:
        for b in basis:
            v = min(v, v ^ b)
        if v: basis.append(v)
    return len(basis)
rep, root, point, level = (int(a) for a in sys.argv[1:5])
f = tt_of(H[rep])
star = []
for b in range(1 << 15):
    r = root ^ b
    rk, img = rank_and_image(bilinear(r))
    if rk != 2 or point not in img:
        continue
    g = [f[x] ^ t for x, t in enumerate(label_tt(b))]
    if nl1(g) == level:
        star.append(r)
print(f"h{rep} root {root} point {point} level {level}: {len(star)} elements, span dim {span_dim(star)}; "
      f"the root's own cost D(root) = {nl1([f[x] ^ t for x, t in enumerate(label_tt(root))])}")
print("elements a+b:", star)
for r in star:
    print("  ", r, "rank", rank_and_image(bilinear(r))[0], "image", sorted(rank_and_image(bilinear(r))[1]),
          "b =", r ^ root, "D(b) =", nl1([f[x] ^ t for x, t in enumerate(label_tt(r ^ root))]))
