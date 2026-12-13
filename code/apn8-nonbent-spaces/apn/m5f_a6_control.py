"""Positive control for m5f_a6.py: 5-subspaces of the form space of x^3 on F_2^8 (APN) the 7 nonzero cosets of S8/W
must all lie in A6(W). Random 5-subspaces, and ones spanned by non-bent components where possible.
Claude Fable 5.2, 2026-12-13."""
import random, sys
sys.path.insert(0, 'apn')
from m5f_a6 import analyse

def mul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 256: a ^= 0x11b
        b >>= 1
    return r

def form_hex(b):
    f = 0
    for i in range(8):
        for j in range(8):
            x, y = 1 << i, 1 << j
            v = mul(mul(x, x), y) ^ mul(x, mul(y, y))
            if bin(v & b).count('1') & 1:
                f |= 1 << (8 * i + j)
    return '%016x' % f

def rank(b):
    f = int(form_hex(b), 16); rows = [(f >> 8 * i) & 255 for i in range(8)]; r = 0
    for c in range(8):
        p = next((q for q in range(r, 8) if rows[q] >> c & 1), None)
        if p is None: continue
        rows[p], rows[r] = rows[r], rows[p]
        for q in range(8):
            if q != r and rows[q] >> c & 1: rows[q] ^= rows[r]
        r += 1
    return r

nonbent = [b for b in range(1, 256) if rank(b) < 8]
print('non-bent components of x^3:', len(nonbent))
random.seed(5)
for trial in range(6):
    pool = nonbent if trial < 3 else list(range(1, 256))
    while True:
        bs = random.sample(pool, 5)
        sp = {0}
        for b in bs: sp |= {s ^ b for s in sp}
        if len(sp) == 32: break
    nb = sum(1 for s in sp if s in nonbent)
    ex = []
    for b in range(1, 256):
        t = set(sp)
        for e in ex: t |= {s ^ e for s in t}
        if b not in t: ex.append(b)
    assert len(ex) == 3
    r = analyse([form_hex(b) for b in bs], [form_hex(b) for b in ex])
    print('non-bent in W', nb, 'radpts', r[0], 'A6', r[1], 'true cosets in A6:', r[2], 'of 7', flush=True)
