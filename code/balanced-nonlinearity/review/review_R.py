"""Part B: the one inequality chain that neither identities.py nor blind_identities.py exercises, (R) = [LXW] Lemma 4.
In the form with K = the function's own max |W| it needs no hypothesis:
    |supp vR| <= (K/2)^2 - K (2^(2k) - z - 2w)/2^k + 2^(2k) - z        (k = m-1; Q of polar rank 2m-2)
and reduces to (R) at K = 2^m + 4. Tested on random balanced functions (very slack there) and on 6-variable balanced
functions with max |W| = 12 (nl 26, the m = 3 analogue of the forbidden object, which exists), where it is tight-ish.
Reuses run() from blind_identities.py with two small patches."""
import random, sys
import numpy as np
from fractions import Fraction as F
src = open("blind_identities.py").read().split("\nrng = random.Random")[0]
src = src.replace("def run(m, rng):", "def run(m, rng, given=None):")
src = src.replace("        if b: break\n", "        if given is not None:\n            tt = given.copy(); b = 0\n            for x in np.nonzero(tt)[0]: b ^= int(x)\n        if b: break\n", 1)
src = src.replace('    return f"lam={lam} sig={sig} z={z} w={w}"',
                  "    return dict(lam=lam, sig=sig, z=z, w=w, K=int(np.abs(W).max()), vR=int(np.abs(vR).sum()))")
exec(src)

def check(m, r):
    k = m-1; K = r["K"]
    rhs = F(K, 2)**2 - F(K*((1 << 2*k) - r["z"] - 2*r["w"]), 1 << k) + (1 << 2*k) - r["z"]
    assert r["vR"] <= rhs, (r, rhs)
    return f"K={K} lam={r['lam']} sig={r['sig']} z={r['z']} w={r['w']}: |supp vR| = {r['vR']} <= {float(rhs):.2f}"

rng = random.Random(5)
for m in (4, 5):
    n = 0
    while n < 6:
        r = run(m, rng)
        if isinstance(r, dict): print(m, check(m, r)); n += 1
# m = 3: bent (Maiorana-McFarland, weight 28) with 4 zeros flipped, kept when max |W| = 12 and support sum != 0
n = 0; tries = 0; found = 0; lowrank = 0
while n < 12 and tries < 300:
    tries += 1
    perm = list(range(8)); rng.shuffle(perm); gg = [rng.randrange(2) for _ in range(8)]
    tt = np.array([par(perm[x >> 3] & (x & 7)) ^ gg[x >> 3] for x in range(64)], dtype=np.int64)
    if tt.sum() == 36: tt ^= 1
    for _ in range(200):
        t2 = tt.copy(); t2[rng.sample([x for x in range(64) if tt[x] == 0], 4)] = 1
        b = 0
        for x in np.nonzero(t2)[0]: b ^= int(x)
        if b and np.abs(wht(1-2*t2)).max() == 12:
            found += 1
            r = run(3, rng, t2)
            if isinstance(r, dict): print(3, check(3, r)); n += 1
            else: lowrank += 1
            break
print(f"m=3: {tries} bent starts, {found} balanced with max|W|=12 found, {lowrank} with Q of polar rank < 4")

# m = 4: bent (weight 120) with 8 zeros flipped, kept when balanced with max |W| = 24 (nl 116, the true optimum)
import time
t0 = time.time(); found = lowrank = n = 0
while n < 8 and time.time() - t0 < 240:
    perm = list(range(16)); rng.shuffle(perm); gg = [rng.randrange(2) for _ in range(16)]
    tt = np.array([par(perm[x >> 4] & (x & 15)) ^ gg[x >> 4] for x in range(256)], dtype=np.int64)
    if tt.sum() == 136: tt ^= 1
    zeros = [x for x in range(256) if tt[x] == 0]
    for _ in range(3000):
        t2 = tt.copy(); t2[rng.sample(zeros, 8)] = 1
        if np.abs(wht(1-2*t2)).max() == 24:
            b = 0
            for x in np.nonzero(t2)[0]: b ^= int(x)
            if not b: continue
            found += 1
            r = run(4, rng, t2)
            if isinstance(r, dict): print(4, check(4, r)); n += 1
            else: lowrank += 1
            break
print(f"m=4: {found} balanced with max|W|=24 found, {lowrank} with Q of polar rank < 6, {time.time()-t0:.0f}s")
