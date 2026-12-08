"""rv3_prep.py: input for rv3_canon (apn/review-r3-classify.md). Claude Fable 5.2, 2026-12-06.
Every S8 line of search A's outputs, every SOL line of search B's, and the known tables with three or four rank-4
components read from the raw lists (rows named by runs/r3b/scan-known.txt; each table's forms are computed here from
the list's own row and the row is checked to be quadratic and to match the scan's copy), as 28-bit form codes."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *a: os.path.join(ROOT, *a)
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]

def code_from_u64(f):
    c = 0
    for k, (i, j) in enumerate(PAIRS):
        b = f >> (8 * i + j) & 1
        assert b == (f >> (8 * j + i) & 1)
        c |= b << k
    for i in range(8):
        assert not f >> (9 * i) & 1
    return c

out = open(sys.argv[1], 'w')
# ---- search A
for orb in ['0_0_0', '0_0_1', '0_0_6', '0_1_2', '0_1_6', '0_1_12', '0_6_9']:
    hdr = open(R('runs', 'r3', 'a', 'tasks_%s.txt' % orb)).readline()
    m = re.search(r'first N_R solid (\d)', hdr)
    mode = m.group(1) if m else 'L'
    assert m or 'first light' in hdr
    n = 0
    for line in open(R('runs', 'r3', 'a', 'out_%s.txt' % orb)):
        if not line.startswith('S8 '):
            continue
        t = line.split()
        assert t[1] == 'APN' and len(t) == 21
        forms = [code_from_u64(int(x, 16)) for x in t[-8:]]
        n += 1
        out.write('A%s %s:%d %s %07x %s\n' % (orb, t[11], n, mode, forms[3], ' '.join('%07x' % f for f in forms)))

# ---- search B
def a4(m):
    rows = [0] * 4
    for k, (i, j) in enumerate([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]):
        if m >> k & 1:
            rows[i] |= 1 << j; rows[j] |= 1 << i
    return rows
def block(P, M, Q):
    r = [0] * 8
    for i in range(4):
        r[i] = P[i] | (M[i] << 4)
        mt = 0
        for j in range(4):
            if M[j] >> i & 1:
                mt |= 1 << j
        r[4 + i] = mt | (Q[i] << 4)
    c = 0
    for k, (i, j) in enumerate(PAIRS):
        assert (r[i] >> j & 1) == (r[j] >> i & 1)
        c |= (r[i] >> j & 1) << k
    return c
CLASSES = [(0x0c, 0x0c, 0x0c), (0x0c, 0x0c, 0x16), (0x0c, 0x0c, 0x0d), (0x0c, 0x16, 0x1b), (0x0c, 0x0d, 0x0e), (0x0c, 0x0d, 0x16), (0x0c, 0x0d, 0x21)]
Z4 = [0, 0, 0, 0]
BMODE = ['M', 'M', 'I44:5', 'P48', 'I08:12', '2', '0']   # r3b_plan.h's first levels (rad Z = f3's radical, rad X = f1's)
for c, (ma, mb, mc) in enumerate(CLASSES):
    hdr = open(R('runs', 'r3b', 'run-%d.txt' % c)).readline()
    assert '(a,b,c)=(%02x,%02x,%02x)' % (ma, mb, mc) in hdr
    a, b, cc = a4(ma), a4(mb), a4(mc)
    S = [block(Z4, Z4, a), block(b, Z4, Z4), block(cc, cc, cc)]
    ech, piv = [], []
    for v in S:
        for k in range(len(ech)):
            if v >> piv[k] & 1:
                v ^= ech[k]
        p = v.bit_length() - 1
        for k in range(len(ech)):
            if ech[k] >> p & 1:
                ech[k] ^= v
        ech.append(v); piv.append(p)
    free = [q for q in range(28) if q not in piv]
    spread = lambda t: sum(1 << free[j] for j in range(25) if t >> j & 1)
    n = 0
    for line in open(R('runs', 'r3b', 'run-%d.txt' % c)):
        if not line.startswith('SOL '):
            continue
        t = line.split(); assert t[3] == 'T' and t[9] == 'n4'
        T = [spread(int(x, 16)) for x in t[4:9]]
        n += 1
        out.write('B%d %s:%d %s %07x %s\n' % (c, t[1], n, BMODE[c], spread(int(t[2], 16)), ' '.join('%07x' % f for f in S + T)))

# ---- known tables, from the raw lists
want = {}
for line in open(R('runs', 'r3b', 'scan-known.txt')):
    t = line.split()
    if t[0] != 'HIT' or t[1].endswith('.bin'):
        continue
    want.setdefault(os.path.basename(t[1].replace(chr(92), '/')), {})[int(t[2])] = (int(t[5]), t[t.index('lut') + 1])
nk = 0
for fn, rows in want.items():
    left = dict(rows)
    with open(R('runs', 'known', fn), 'rb') as f:
        for idx, raw in enumerate(f):
            for cand in (idx, idx + 1):       # the scan's row numbering is settled by content below
                if cand in left:
                    nums = [int(x) for x in re.findall(rb'\d+', raw)]
                    if len(nums) != 256:
                        continue
                    if bytes(nums).hex() != left[cand][1]:
                        continue
                    L = nums
                    beta = {}
                    forms = [0] * 8
                    for k, (i, j) in enumerate(PAIRS):
                        b = L[(1 << i) ^ (1 << j)] ^ L[1 << i] ^ L[1 << j] ^ L[0]
                        beta[(i, j)] = b
                        for o in range(8):
                            forms[o] |= (b >> o & 1) << k
                    for x in range(256):   # quadratic: the table is its own degree-2 extension
                        y = L[0]
                        bits = [i for i in range(8) if x >> i & 1]
                        for i in bits:
                            y ^= L[1 << i] ^ L[0]
                        for p in range(len(bits)):
                            for q in range(p + 1, len(bits)):
                                y ^= beta[(bits[p], bits[q])]
                        assert y == L[x], 'not quadratic: %s %d' % (fn, cand)
                    out.write('K %s:%d:n4=%d - 0 %s\n' % (fn, cand, left[cand][0], ' '.join('%07x' % f for f in forms)))
                    del left[cand]; nk += 1
            if not left:
                break
    assert not left, (fn, sorted(left)[:5])
print('tables written', nk)
out.close()
