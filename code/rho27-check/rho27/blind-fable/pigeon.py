import numpy as np
from common import *
cls = load_classes()
P = np.load(HERE + '/profiles.npy')
nl2 = P.min(axis=1)
print("max over all classes of first-order nl:", P.max())
# cumulative counts: cnt[i][k] = #{Q: N_i(Q) <= k}
cnt = np.array([[(P[i] <= k).sum() for k in range(41)] for i in range(len(cls))])
bad = [i for i in range(len(cls)) if nl2[i] not in (15, 16)]
surv = []
for h in bad:
    for c in range(len(cls)):
        dead = any(cnt[h][k] + cnt[c][40 - k] > (1 << 15) for k in range(41))
        if not dead: surv.append((h, c))
print("bad classes:", len(bad), " surviving (h,c) pairs after counting test:", len(surv))
from collections import defaultdict
d = defaultdict(list)
for h, c in surv: d[c].append(h)
for c in d: print("c =", c, cls[c], "nl2", nl2[c], "#28:", (P[c] == 28).sum(), " h's:", len(d[c]), d[c])
print("classes whose coset contains bent functions:", [(i, cls[i], int((P[i]==28).sum())) for i in range(len(cls)) if P[i].max() == 28])
# mass formula
fix = [int(l.strip()[4:]) for l in open(ROOT + '/class-3-6.txt') if l.startswith('fix=')]
hd = [l.strip()[4:] for l in open(ROOT + '/class-3-6.txt') if l.startswith('hdr=')]
assert hd == cls
AGL = 64
for i in range(6): AGL *= (64 - 2 ** i)
print("|AGL(6,2)| =", AGL, " all fix divide:", all(AGL % f == 0 for f in fix))
print("sum of orbit sizes:", sum(AGL // f for f in fix), " 2^42 =", 1 << 42)
for i in (5, 125): print(i, cls[i], "fix", fix[i], "orbit", AGL // fix[i])
print("orbit mass of classes by nl2:")
for v in sorted(set(nl2.tolist())):
    print(v, sum(AGL // fix[i] for i in range(len(cls)) if nl2[i] == v) / 2 ** 42)
