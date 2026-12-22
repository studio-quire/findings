import numpy as np, itertools, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
X = np.arange(64)
def mono_tt(m):  # m: bitmask of variables; variable 'a' = bit 0
    return ((X & m) == m).astype(np.uint8)
def anf_tt(s):
    t = np.zeros(64, np.uint8)
    if s.strip() == '0': return t
    for term in s.strip().split('+'):
        m = 0
        for ch in term: m |= 1 << (ord(ch) - 97)
        t ^= mono_tt(m)
    return t
def load_classes():
    return [l.strip()[4:] for l in open(os.path.join(ROOT, 'B-3-6-6.dat')) if l.startswith('hdr=')]
PAIRS = list(itertools.combinations(range(6), 2))
QB = np.array([mono_tt((1 << i) | (1 << j)) for i, j in PAIRS], np.uint8)  # 15 x 64
def all_quads():
    idx = np.arange(1 << 15)
    bits = ((idx[:, None] >> np.arange(15)) & 1).astype(np.uint8)
    return (bits @ QB) & 1  # 32768 x 64
H = np.array([[(-1) ** bin(i & j).count('1') for j in range(64)] for i in range(64)], np.int32)
def nl_rows(tts):  # first-order nonlinearity of each row
    W = (1 - 2 * tts.astype(np.int32)) @ H
    return 32 - np.abs(W).max(axis=1) // 2
