# Independent rebuild of the mail's configuration from program 05a's own conventions (apply_L, build_B_rows,
# P5_ROWS pair order, h1/h2/h4 for Q), then: equality with the matrices in survivor_sid18.py, the three conditions,
# ranks, and the same Q,P at lift 0.  Reviewer: claude-fable-5-2.
import re, sys
hdr, surv = sys.argv[1], sys.argv[2]
t = open(hdr, encoding='utf-8').read()
a = re.search(r'A1_ROWS\[32\]\[5\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
A1 = [[int(x) for x in re.findall(r'\d+', g)] for g in re.findall(r'\{([^{}]*)\}', a)]
c = re.search(r'C_MATS\[830\]\[3\]\s*=\s*\{(.*?)\};', t, re.S).group(1)
CM = [[int(x) for x in re.findall(r'(\d+)u', g)] for g in re.findall(r'\{([^{}]*)\}', c)]
par = lambda x: bin(x).count('1') & 1
def apply_L(L, b): return sum(par(((L >> 5*i) & 31) & b) << i for i in range(5))
def shear(b, v): return sum(par(A1[b][i] & v) << i for i in range(5))
PAIRS = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,3),(2,4),(3,4)]
def prow(m):
    r = [0]*5
    for p,(i,j) in enumerate(PAIRS):
        if m >> p & 1: r[i] |= 1 << j; r[j] |= 1 << i
    return r
def build(sid, lift, q, p, withR=True):
    q01, q02, q12 = q
    B = []
    for k in range(5):
        b = 1 << k
        cols = [apply_L(CM[sid][j], b) ^ shear(b, lift[j]) for j in range(3)]
        rows = [A1[b][i] | sum(((cols[j] >> i) & 1) << (5+j) for j in range(3)) for i in range(5)]
        rows += cols            # a2 = 0
        B.append(rows)
    # w = e0: Q_w^t x = (0, q01.x, q02.x); e1: (q01.x, 0, q12.x); e2: (q02.x, q12.x, 0)
    qc = [[0, q01, q02], [q01, 0, q12], [q02, q12, 0]]
    for a_ in range(3):
        P = prow(p[a_])
        rows = [P[i] | sum(((qc[a_][j] >> i) & 1) << (5+j) for j in range(3)) for i in range(5)]
        rows += [qc[a_][j] for j in range(3)]
        if withR:
            y, z = [u for u in range(3) if u != a_]
            rows[5+y] |= 1 << (5+z); rows[5+z] |= 1 << (5+y)
        B.append(rows)
    return B
def form(B, b):
    r = [0]*8
    for k in range(8):
        if b >> k & 1: r = [x ^ y for x, y in zip(r, B[k])]
    return r
def rad(rows): return [x for x in range(1, 256) if all(par(r & x) == 0 for r in rows)]
def rank(rows):
    piv = {}; rk = 0
    for r in rows:
        while r:
            h = r.bit_length()
            if h in piv: r ^= piv[h]
            else: piv[h] = r; rk += 1; break
    return rk
def conds(B):
    c1 = [[x for x in rad(form(B, b)) if x < 32] for b in range(1, 32)]
    first = all(len(p) == 1 for p in c1) and len({p[0] for p in c1}) == 31
    second = all([y for y in rad(form(B, w << 5)) if y & 31 == 0] == [w << 5] for w in range(1, 8))
    five = not any(x < 32 for b in range(32, 256) for x in rad(form(B, b)))
    return first, second, five
sid, lift, q, p = 18, (15, 28, 31), (10, 8, 19), (748, 373, 208)
B = build(sid, lift, q, p)
ns = {}
src = open(surv, encoding='utf-8').read()
exec(src.split('def form')[0], ns)       # only the matrix literal of the mail's script
print('equals the matrices of survivor_sid18.py:', B == ns['B'])
print('conditions (first side, kernel vectors with R iso, (5)):', conds(B))
B0 = build(sid, lift, q, p, withR=False)
print('same with R = 0 (identity bijection): radical of B_w meets U_2 in',
      [[y >> 5 for y in rad(form(B0, w << 5)) if y & 31 == 0] for w in range(1, 8)])
print('rank of Q_w (rows 5-7 restricted to U_1 coords), w=1..7:',
      [rank([r & 31 for r in form(B0, w << 5)[5:]]) for w in range(1, 8)])
print('same Q, P at lift 0:', conds(build(sid, (0, 0, 0), q, p)))
print('ranks of the 255 forms (A_2|W_1 = 0, R iso):', sorted({rank(form(B, b)) for b in range(1, 256)}))
ov = sum(1 for x in range(1, 256) if sum(1 for b in range(1, 256) if all(par(r & x) == 0 for r in form(B, b))) != 1)
print('x != 0 lying in the radical of other than exactly one component:', ov, 'of 255')
