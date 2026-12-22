# Exercise direct.py's candidate filter with a relaxed threshold on a few orbit elements and compare
# with brute force over all 2^15 shifts.
import numpy as np, sys, random, itertools, os
sys.argv = ['x', '178', '3']
src = open(os.path.dirname(os.path.abspath(__file__)) + '/direct.py', encoding='utf-8').read().split("order = np.argsort")[0]
exec(src)
low = np.nonzero(Nh == Nh.min())[0]
random.seed(5); S = np.arange(1 << 15); tot = 0
for need in (24, 28):
    Bset = np.nonzero(Nc >= need)[0]; inB = np.zeros(1 << 15, bool); inB[Bset] = True
    for g in random.sample(list(seen), 40):
        MT = lin_table(quad_images(seen[g]), 15); ml = MT[low]
        cand = Bset ^ ml[0]
        for m in ml[1:]: cand = cand[inB[cand ^ m]]
        brute = S[np.min(Nc[ml[:, None] ^ S[None, :]], axis=0) >= need]
        assert sorted(cand.tolist()) == sorted(brute.tolist()); tot += len(cand)
        # full brute force over all shifts of the pair's nl2 for this g
        if need == 28:
            full = max(int((Nh + Nc[MT ^ s]).min()) for s in range(0, 1 << 15))
            assert full <= 40; mx = max(globals().get('mx', 0), full)
print("filter agrees with brute force on 80 cases; candidates seen at threshold 24:", tot)
print("max over all 2^15 shifts and 40 random g of nl2(f1||f2):", mx)
