# control for complete_one.py: its rank-7 test against a direct count of radicals, on a few blocks. claude-fable-5-2
import sys, time, random
src = open(sys.argv[2], encoding='utf-8').read().split("xs = [x for x")[0]
ns = {}; sys.argv = [sys.argv[0], sys.argv[1]]; exec(src, ns)
B, rank, img, a2y, par = ns['B'], ns['rank'], ns['img'], ns['a2y'], ns['par']
random.seed(5); t0 = time.time(); agree = 0; n = 0
for code in [0] + [random.randrange(1 << 15) for _ in range(40)]:
    blk = [(code >> 3*k) & 7 for k in range(5)]
    F = [list(r) for r in B]
    for k in range(5):
        a = blk[k]
        for (i, j, bit) in ((5, 6, 0), (5, 7, 1), (6, 7, 2)):
            if a >> bit & 1: F[k][i] ^= 1 << j; F[k][j] ^= 1 << i
    def form(b):
        r = [0]*8
        for k in range(8):
            if b >> k & 1: r = [p ^ q for p, q in zip(r, F[k])]
        return r
    forms = [form(b) for b in range(1, 256)]
    for x in range(32, 256):
        direct = sum(1 for f in forms if all(par[r & x] == 0 for r in f)) == 1
        v = [img(B[k], x) ^ (a2y(blk[k], x >> 5) if k < 5 else 0) for k in range(8)]
        n += 1; agree += (rank(v) == 7) == direct
print('agree', agree, 'of', n, 'seconds', round(time.time() - t0, 1))
