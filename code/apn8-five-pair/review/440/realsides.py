"""Do the first sides of the twelve known functions (real.txt: a real U_1, W_1 of dimension 4) occur in sides.txt?
Equivalence (g, h, k): k is forced by g through the bijections u, then A_1 and the space M of the four column forms.
Reviewer's check (Claude Fable 5.2), own code."""
import itertools
PAIRS = list(itertools.combinations(range(4), 2))
par = lambda v: bin(v).count('1') & 1

def lin(cols):
    t = [0] * 16
    for v in range(1, 16):
        low = v & -v
        t[v] = t[v ^ low] ^ cols[low.bit_length() - 1]
    return t
GL = [c for c in itertools.product(range(1, 16), repeat=4) if len(set(lin(c))) == 16]
assert len(GL) == 20160
GLt = [lin(c) for c in GL]

class Side:
    def __init__(s, A1, C):
        s.A1b = lin(A1); s.Cb = lin(C)
        s.a1 = [[[sum((s.A1b[b] >> t & 1) & ((x >> i & y >> j & 1) ^ (x >> j & y >> i & 1)) for t, (i, j) in enumerate(PAIRS)) & 1
                  for y in range(16)] for x in range(16)] for b in range(16)]
        # M_k(x, b) = C(b)(x, e_k): as 16 bits over (x_i, b_j)
        col = lambda b, x, k: sum(((s.Cb[b] >> (4 * i + k)) & 1) for i in range(4) if x >> i & 1) & 1
        s.M = [sum(col(1 << j, 1 << i, k) << (4 * i + j) for i in range(4) for j in range(4)) for k in range(4)]
        s.span = set(lin(s.M)); s.dim = len(s.span).bit_length() - 1
        s.u = {}
        for b in range(1, 16):
            xs = [x for x in range(1, 16) if all(s.a1[b][x][1 << i] == 0 for i in range(4)) and all(col(b, x, k) == 0 for k in range(4))]
            s.u[b] = xs
        s.ok = all(len(v) == 1 for v in s.u.values()) and len({v[0] for v in s.u.values()}) == 15
        if s.ok:
            s.u = {b: v[0] for b, v in s.u.items()}; s.uinv = {x: b for b, x in s.u.items()}

def tens(x, b):
    return sum(1 << (4 * i + j) for i in range(4) for j in range(4) if x >> i & 1 and b >> j & 1)

def equivalent(s, t):
    """some (g, k): t.A1(kb)(gx, gx') = s.A1(b)(x, x') and the forms of t.M composed with (g, k) span s.M"""
    for g in GLt:
        k = [0] * 16
        for b in range(1, 16): k[b] = t.uinv[g[s.u[b]]]
        if any(k[b] != k[b & -b] ^ k[b ^ (b & -b)] for b in range(3, 16) if b & (b - 1)): continue
        if any(t.a1[k[1 << j]][g[1 << p]][g[1 << q]] != s.a1[1 << j][1 << p][1 << q] for j in range(4) for p, q in PAIRS): continue
        good = True
        for m in t.M:
            v = sum(par(m & tens(g[1 << i], k[1 << j])) << (4 * i + j) for i in range(4) for j in range(4))
            if v not in s.span: good = False; break
        if good: return True
    return False

listed = []
for l in open('runs/shittu/p440/sides.txt'):
    w = l.split()
    listed.append((w[0] + ' ' + w[1], Side([int(x) for x in w[4:8]], [int(x) for x in w[8:12]])))
    assert listed[-1][1].ok and listed[-1][1].dim == 4, (w[:2], listed[-1][1].ok, listed[-1][1].dim, listed[-1][1].u)
for l in open('runs/shittu/p440/real.txt'):
    w = l.split()
    s = Side([int(x) for x in w[1:5]], [int(x) for x in w[5:9]])
    kind = 'zero' if not any(s.A1b) else f'A1 image of {len(set(s.A1b))} forms'
    if not s.ok:
        print(w[0], kind, 'u is not a bijection ?!'); continue
    if s.dim < 4:
        print(w[0], kind, f'column forms span only dimension {s.dim} (a common right kernel): not a case of the list'); continue
    hits = [name for name, t in listed if (not any(t.A1b)) == (not any(s.A1b)) and equivalent(s, t)]
    print(w[0], kind, 'equivalent to:', hits, flush=True)
