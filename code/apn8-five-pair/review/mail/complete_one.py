# For the configuration in the mail (matrices read from survivor_sid18.py): over all 2^15 blocks A_2|W_1 and
# R in {as given (isomorphism), 0}, is every x != 0 in the radical of exactly one nonzero component?  claude-fable-5-2
import sys
ns = {}
exec(open(sys.argv[1], encoding='utf-8').read().split('def form')[0], ns)
B = ns['B']
def rank(vs):
    piv = [0]*8; rk = 0
    for r in vs:
        while r:
            h = r.bit_length() - 1
            if piv[h]: r ^= piv[h]
            else: piv[h] = r; rk += 1; break
    return rk
par = [bin(i).count('1') & 1 for i in range(256)]
def img(rows, x): return sum(par[rows[i] & x] << i for i in range(8))
def a2y(a, y):   # alternating 3x3 (a01,a02,a12) times y, as bits 5..7
    a01, a02, a12 = a & 1, a >> 1 & 1, a >> 2 & 1
    y0, y1, y2 = y & 1, y >> 1 & 1, y >> 2 & 1
    return (((a01 & y1) ^ (a02 & y2)) | (((a01 & y0) ^ (a12 & y2)) << 1) | (((a02 & y0) ^ (a12 & y1)) << 2)) << 5
xs = [x for x in range(32, 256)]
best = 0; done = 0
for rmode in (1, 0):
    W2 = [list(B[k]) for k in (5, 6, 7)]
    if not rmode:
        W2 = [[r & 31 if i >= 5 else r for i, r in enumerate(rows)] for rows in W2]
    base = {x: [img(B[k], x) for k in range(5)] + [img(W2[k], x) for k in range(3)] for x in xs}
    # order x's so the ones that fail for the zero block come first is not needed; plain order with early exit
    for code in range(1 << 15):
        blk = [(code >> 3*k) & 7 for k in range(5)]
        ok = 0
        for x in xs:
            y = x >> 5
            v = base[x][:]
            for k in range(5): v[k] ^= a2y(blk[k], y)
            if rank(v) != 7: break
            ok += 1
        best = max(best, ok)
        if ok == len(xs): done += 1
    print('R', 'isomorphism' if rmode else 'zero', ': completions so far', done, '| most x outside U_1 passed in order', best, 'of 224', flush=True)
