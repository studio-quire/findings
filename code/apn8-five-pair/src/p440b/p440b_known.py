"""p440b_known.py: input for "p440b_search relaxed" from the twelve known functions with one 4-dimensional pair.
Claude Fable 5.2, 2026-12-11.

    python apn/p440b_known.py OUT M SEEDS      (from the gleaner root; data: runs/mail/pairs_check.py)

For each function and seed: U_1 = U, W_1 = W, random complements U_2 and W_2; the first side and P in the format
of p440b_search, then a basis of M keys: the four forms of W_2 and M - 4 random keys.  The search, with the
conditions that need a second pair off and the pool cut to that span, must find the span of the first four.
A second line per function, "-broken", has one bit of one real form flipped: there the "real" space is not one, and
the program has to say MISSED.
"""
import ast, random, sys

src = open('runs/mail/pairs_check.py').read()
tree = ast.parse(src)
DATA = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == 'DATA')
PAIRS8 = [(i, j) for i in range(8) for j in range(i + 1, 8)]
PAIRS4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
par = lambda v: bin(v).count('1') & 1

def rank(vs):
    vs = list(vs); r = 0
    for bit in range(8):
        p = next((i for i in range(r, len(vs)) if vs[i] >> bit & 1), None)
        if p is None: continue
        vs[r], vs[p] = vs[p], vs[r]
        for i in range(len(vs)):
            if i != r and vs[i] >> bit & 1: vs[i] ^= vs[r]
        r += 1
    return r

def complete(basis, rng):
    b = list(basis)
    while len(b) < 8:
        v = rng.randrange(1, 256)
        if rank(b + [v]) == len(b) + 1: b.append(v)
    return b

out = open(sys.argv[1], 'w'); M = int(sys.argv[2])
for seed in range(int(sys.argv[3])):
    for name, u, w, lifts, c in DATA:
        rng = random.Random(f'{name}/{seed}')
        c = bytes.fromhex(c)
        F = [0] * 256
        for x in range(256):
            for (i, j), cij in zip(PAIRS8, c):
                if x >> i & 1 and x >> j & 1: F[x] ^= cij
        V = complete(bytes.fromhex(u), rng); Wm = complete(bytes.fromhex(w), rng)
        B = lambda m, a, b: par(m & (F[V[a] ^ V[b]] ^ F[V[a]] ^ F[V[b]] ^ F[0]))
        fs = []; P = 0
        for j in range(4):
            for k in range(4):
                fs.append(sum(B(Wm[j], k, i) << i for i in range(8)))
                assert fs[-1] >> k & 1 == 0
            P |= sum(B(Wm[j], 4 + a, 4 + b) << t for t, (a, b) in enumerate(PAIRS4)) << (6 * j)
        keys = []
        for j in range(4, 8):
            Q = sum(B(Wm[j], a, b) << t for t, (a, b) in enumerate(PAIRS4))
            A = sum(B(Wm[j], 4 + a, 4 + b) << t for t, (a, b) in enumerate(PAIRS4))
            D = sum(B(Wm[j], i, 4 + l) << (4 * i + l) for i in range(4) for l in range(4))
            keys.append(Q | D << 6 | A << 22)
        junk = [rng.randrange(1, 1 << 28) for _ in range(M - 4)]
        tag = name.replace(' ', '_') + f'/{seed}'
        print(tag, bytes(fs).hex(), P, M, *keys, *junk, file=out)
        broken = list(keys); broken[rng.randrange(4)] ^= 1 << rng.randrange(28)
        print(tag + '-broken', bytes(fs).hex(), P, M, *broken, *junk, file=out)
out.close()
