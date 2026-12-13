"""Reviewer's recount of the d_1 = 5 first sides (claude-fable-5-2, 2026-12-08). Own code; reads the release header
as data and compares with runs/shittu/s5_all.txt. Brute force: for every v != 0 in F_2^8 and every block code, count
the nonzero b in W_1 with B_b v = 0; admissible iff never more than one.
usage: python -I recount_s5.py HEADER S5_ALL [first last]"""
import re, sys
import numpy as np

def vb(k):
    """8x8 rows (bit j of rows[i] = entry (i,j)) of the k-th generator of V_B on coordinates 0..4, from the paper's (4)."""
    m = [0] * 8
    pairs = [(0, k + 1)] if k < 4 else [(1, 4), (2, 3)]
    for i, j in pairs:
        m[i] |= 1 << j; m[j] |= 1 << i
    return m

def par(x): return bin(x).count('1') & 1

hdr = open(sys.argv[1], encoding='utf-8').read()
a1txt = hdr[hdr.index('A1_ROWS'):hdr.index('C_MATS')]
a1 = [[int(t) for t in g.split(',')] for g in re.findall(r'\{([\d,\s]+)\}', a1txt)]
assert len(a1) == 32
for b in range(32):
    mine = [0] * 5
    for k in range(5):
        if b >> k & 1:
            mine = [p ^ (q & 31) for p, q in zip(mine, vb(k))]
    assert mine == a1[b], b
print('A1_ROWS of the release is the star space V_B of eq. (4), basis in the stated order')
cm = [[int(t) for t in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*u[^{}]*)\}', hdr[hdr.index('C_MATS'):])]
assert len(cm) == 830

theirs = {}
for line in open(sys.argv[2]):
    t = line.split()
    theirs.setdefault(int(t[0]), set()).add(tuple(t[2:7]))

codes = np.arange(1 << 15, dtype=np.uint32)
# my block convention: A_2(e_k) = bits (3k, 3k+1, 3k+2) = entries (5,6), (5,7), (6,7)
def a2rows(a):
    r = [0, 0, 0]
    for bit, (i, j) in enumerate([(0, 1), (0, 2), (1, 2)]):
        if a >> bit & 1:
            r[i] |= 1 << (5 + j); r[j] |= 1 << (5 + i)
    return r
A2Y = np.zeros((8, 8), dtype=np.uint8)      # [y][a] -> (A_2 y) in bits 5..7
for a in range(8):
    r = a2rows(a)
    for y in range(8):
        A2Y[y][a] = sum(par(r[i] & (y << 5)) << (5 + i) for i in range(3))

first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 830)
tot = 0; diff = 0; hist = {}
for sid in range(first, last):
    base = []
    for k in range(5):
        m = vb(k)
        for j in range(3):
            code = cm[sid][j]
            for i in range(5):                      # (L e_k)_i = bit k of row i of the code
                if (code >> (5 * i + k)) & 1:
                    m[i] |= 1 << (5 + j); m[5 + j] |= 1 << i
        base.append(m)
    bad = np.zeros(1 << 15, dtype=bool)
    for v in range(1, 256):
        y = v >> 5
        fix = [sum(par(base[k][i] & v) << i for i in range(8)) for k in range(5)]
        el = [None] * 32
        el[0] = np.zeros(1 << 15, dtype=np.uint8)
        n = np.zeros(1 << 15, dtype=np.uint8)
        for b in range(1, 32):
            k = b.bit_length() - 1
            el[b] = el[b ^ (1 << k)] ^ np.uint8(fix[k]) ^ A2Y[y][(codes >> (3 * k)) & 7]
            n += el[b] == 0
        bad |= n > 1
    good = np.nonzero(~bad)[0]
    mine = set()
    for c in good:
        c = int(c); fs = []
        for k in range(5):
            m = list(base[k]); r = a2rows((c >> (3 * k)) & 7)
            for i in range(3): m[5 + i] |= r[i]
            fs.append('%016x' % sum(row << (8 * i) for i, row in enumerate(m)))
        mine.add(tuple(fs))
    tot += len(mine); hist[len(mine)] = hist.get(len(mine), 0) + 1
    if mine != theirs.get(sid, set()):
        diff += 1; print('DIFFERENT at sid', sid, len(mine), len(theirs.get(sid, ())))
print(f'sids {first}..{last-1}: {tot} admissible first sides by my count, histogram {dict(sorted(hist.items()))}; '
      f'{diff} column spaces where my set of five-form tuples differs from s5_all.txt')
