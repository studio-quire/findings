# Which (half, half) class pairs with a half outside {15,16} survive successively stronger arguments.
import numpy as np
from common import *
cls = load_classes(); P = np.load(HERE + '/profiles.npy').astype(int)
nl2 = P.min(axis=1); mx = P.max(axis=1); n = len(cls)
cnt = np.array([[(P[i] == k).sum() for k in range(42)] for i in range(n)])
le = cnt.cumsum(axis=1); ge = cnt[:, ::-1].cumsum(axis=1)[:, ::-1]
def trivial(a, b): return min(nl2[a] + mx[b], nl2[b] + mx[a]) <= 40
def lemma12(a, b):   # [27] Lemma 12 at n1 + n2 = 41, either orientation, any level
    for i, j in ((a, b), (b, a)):
        for n2 in range(0, 41):
            if cnt[i][n2] > ge[j][41 - n2]: return True
    return False
def cumul(a, b): return any(le[a][k] + le[b][40 - k] > (1 << 15) for k in range(41))
bad = [(a, b) for a in range(n) for b in range(a, n) if not (nl2[a] in (15, 16) and nl2[b] in (15, 16))]
s1 = [p for p in bad if not trivial(*p)]
s2 = [p for p in s1 if not lemma12(*p)]
s3 = [p for p in bad if not cumul(*p)]
print("unordered class pairs with a half outside {15,16}:", len(bad))
print("left by the trivial bound nl2(f) <= nl2(fi) + max nl(fj + quadratic):", len(s1))
from collections import Counter
print("  by (nl2,nl2):", Counter((int(nl2[a]), int(nl2[b])) for a, b in s1))
for a, b in s1: print("   ", a, cls[a], f"[{nl2[a]}]", "||", b, cls[b], f"[{nl2[b]}]", "" if (a, b) in s2 else "  <- excluded by Lemma 12 of [27]")
print("left after also Lemma 12 of [27] (single level, with profiles of all 205 classes):", len(s2))
print("left by the cumulative counting test alone:", s3)
print("bent-coset classes:", [(i, cls[i], int(nl2[i])) for i in range(n) if mx[i] == 28], " classes with max 27:", [(i, cls[i], int(nl2[i])) for i in range(n) if mx[i] == 27])
print("nl2=14 classes with 26:", [(i, cls[i], int(cnt[i][14]), int(cnt[i][26])) for i in range(n) if nl2[i] == 14 and mx[i] == 26])
