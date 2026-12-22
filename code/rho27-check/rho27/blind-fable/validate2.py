# Check direct.py's orbit/M_A bookkeeping: for orbit elements g with stored B (g.B = c + r_g, r_g quadratic),
# N_g(q) == N_c(M q + r_g) for all q, i.e. equality up to one shift (direct.py ranges over all shifts).
import numpy as np, sys, random, itertools, os
sys.argv = ['x', '178', '3']
src = open(os.path.dirname(os.path.abspath(__file__)) + '/direct.py', encoding='utf-8').read().split("order = np.argsort")[0]
exec(src)
Q = all_quads()
def cubic_tt(g):
    t = np.zeros(64, np.uint8)
    for k, (a, b, c) in enumerate(TRIP):
        if (g >> k) & 1: t ^= mono_tt((1 << a) | (1 << b) | (1 << c))
    return t
random.seed(3)
for g in random.sample(list(seen), 25):
    MT = lin_table(quad_images(seen[g]), 15)
    Ng = nl_rows(Q ^ cubic_tt(g)[None, :])
    S = np.arange(1 << 15)
    for qq in range(0, 1 << 15, 331):
        S = S[Nc[MT[qq] ^ S] == Ng[qq]]
    assert any((Ng == Nc[MT ^ s_]).all() for s_ in S)
print("N_g(q) == N_c(M q + r_g) verified on 25 random orbit elements")
fix = [int(l.strip()[4:]) for l in open(ROOT + '/class-3-6.txt') if l.startswith('fix=')]
print("orbit", len(seen), " AGL/fix =", 1290157424640 // fix[Cc])
best = 0; bestlow = 0
for g in random.sample(list(seen), 300):
    MT = lin_table(quad_images(seen[g]), 15)
    ml = MT[np.nonzero(Nh == Nh.min())[0]]
    lowb = np.min(Nc[ml[:, None] ^ np.arange(1 << 15)[None, :]], axis=0)
    bestlow = max(bestlow, int(lowb.max()))
    ss = np.nonzero(lowb == lowb.max())[0][:20]
    for s in ss: best = max(best, int((Nh + Nc[MT ^ s]).min()))
print("sample of 300 g: largest min of N_c over the 4 minimum points of h (28 needed):", bestlow)
print("largest nl2 seen for the pair on the sample:", best)
