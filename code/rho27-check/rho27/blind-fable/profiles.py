import numpy as np, sys
from common import *
cls = load_classes()
Q = all_quads()
P = np.zeros((len(cls), 1 << 15), np.uint8)
for i, s in enumerate(cls):
    P[i] = nl_rows(Q ^ anf_tt(s)[None, :])
np.save(HERE + '/profiles.npy', P)
with open(HERE + '/profiles.txt', 'w') as fo:
    for i, s in enumerate(cls):
        v, c = np.unique(P[i], return_counts=True)
        fo.write(f"{i}\tnl2={P[i].min()}\t{s}\t" + ' '.join(f"{a}:{b}" for a, b in zip(v, c)) + "\n")
v, c = np.unique(P.min(axis=1), return_counts=True)
print(dict(zip(v.tolist(), c.tolist())))
