"""Reviewer's replication (Claude Fable 5.2, 2026-12-11) of shittu440.cpp on sampled (side, P), written from the
note's mathematics with 8x8 forms, sharing no code with the program or its checks:
  - P valid; which branches apply (cover of two-spaces)
  - the pool of every branch, exhaustively over all (A, D, Q), against the program's dump
  - heavy forms and |Z| against the dump
  - the search itself: lines A, lines B, planes, second sides, against the program's printed numbers
  - the symmetries in stab.txt as 8x8 congruences, and the action on P the program uses
    python replicate.py EXE SIDE N SEED [MAXR]
"""
import itertools, os, re, subprocess, sys, time
import numpy as np

ROOT = os.getcwd()
exe = os.path.join(ROOT, sys.argv[1]); side = int(sys.argv[2]); N = int(sys.argv[3]); seed = sys.argv[4]
MAXR = int(sys.argv[5]) if len(sys.argv) > 5 else 2
PAIRS = list(itertools.combinations(range(4), 2))
tmp = os.path.join(ROOT, 'runs', 'review-shittu', '440', f'dump_{side}.txt')

def rows_of(key):
    Q, D, A = key & 63, key >> 6 & 0xFFFF, key >> 22
    r = [0] * 8
    for t, (i, j) in enumerate(PAIRS):
        if Q >> t & 1: r[i] |= 1 << j; r[j] |= 1 << i
        if A >> t & 1: r[4 + i] |= 1 << (4 + j); r[4 + j] |= 1 << (4 + i)
    for i in range(4):
        for k in range(4):
            if D >> (4 * i + k) & 1: r[i] |= 1 << (4 + k); r[4 + k] |= 1 << i
    return r

def vals_of(key):
    r = rows_of(key)
    v = np.zeros(256, dtype=np.uint8)
    for p in range(1, 256):
        low = p & -p
        v[p] = v[p ^ low] ^ r[low.bit_length() - 1]
    return v

BIT = np.array([vals_of(1 << t) for t in range(28)])          # [bit][p]
def table(bits):
    T = np.zeros((1 << len(bits), 256), dtype=np.uint8)
    for m in range(1, 1 << len(bits)):
        low = m & -m
        T[m] = T[m ^ low] ^ BIT[bits[low.bit_length() - 1]]
    return T
TL, TH, TA = table(list(range(11))), table(list(range(11, 22))), table(list(range(22, 28)))
def vals(keys, pts):
    """B_f(p, .) for keys (array) at the points pts (array): (len(keys), len(pts)) uint8"""
    keys = np.asarray(keys, dtype=np.int64)
    return TL[(keys & 2047)[:, None], pts[None, :]] ^ TH[(keys >> 11 & 2047)[:, None], pts[None, :]] ^ TA[(keys >> 22)[:, None], pts[None, :]]

def alt_eval(q, y, y2):
    return sum((q >> t & 1) & ((y >> i & y2 >> j & 1) ^ (y >> j & y2 >> i & 1)) for t, (i, j) in enumerate(PAIRS)) & 1

sides = [l.split() for l in open('runs/shittu/p440/sides.txt')]
kind = sides[side][0]
A1 = [int(x) for x in sides[side][4:8]]; C = [int(x) for x in sides[side][8:12]]

def W1keys(P):
    out = []
    for b in range(16):
        q = d = a = 0
        for j in range(4):
            if b >> j & 1: q ^= A1[j]; d ^= C[j]; a ^= P[j]
        out.append(a << 22 | d << 6 | q)
    return out

# ---- symmetries as congruences
def mat(key):
    r = rows_of(key)
    return np.array([[r[i] >> j & 1 for j in range(8)] for i in range(8)], dtype=np.uint8)
def check_syms(P):
    lines = open('runs/shittu/p440/stab.txt').read().splitlines()
    i = 0; syms = None
    while i < len(lines):
        s, n = map(int, lines[i].split())
        if s == side: syms = [list(map(int, l.split())) for l in lines[i + 1:i + 1 + n]]
        i += 1 + n
    Wk = W1keys(P); M = [mat(k) for k in Wk]
    ident = False
    for sym in syms:
        h, k = sym[:4], sym[4:]
        ident |= (h == [1, 2, 4, 8] and k == [1, 2, 4, 8])
        Hm = np.array([[h[j] >> i & 1 for j in range(4)] for i in range(4)], dtype=np.uint8)   # columns h[j]
        # the program's image of P
        P2 = []
        for j in range(4):
            q = 0
            for t in range(4):
                if k[j] >> t & 1: q ^= P[t]
            P2.append(sum(alt_eval(q, h[a], h[b]) << m for m, (a, b) in enumerate(PAIRS)))
        M2 = [mat(x) for x in W1keys(P2)]
        # g: G^t C(k b_j) H = C(b_j); the rows of G^t one at a time
        Nj = [(M[k[j]][:4, 4:] @ Hm) % 2 for j in range(4)]
        Cj = [M[1 << j][:4, 4:] for j in range(4)]
        Gt = []
        for r in range(4):
            cands = [x for x in range(16) if all(((np.array([x >> i & 1 for i in range(4)], dtype=np.uint8) @ Nj[j]) % 2 == Cj[j][r]).all() for j in range(4))]
            assert len(cands) == 1, 'no g, or not unique'
            Gt.append([cands[0] >> i & 1 for i in range(4)])
        Gt = np.array(Gt, dtype=np.uint8)
        T = np.zeros((8, 8), dtype=np.uint8); T[:4, :4] = Gt.T; T[4:, 4:] = Hm
        assert round(abs(np.linalg.det(T.astype(float)))) % 2 == 1
        for j in range(4):
            assert ((T.T @ M[k[j]] @ T) % 2 == M2[1 << j]).all(), 'not a congruence of the whole first side with P -> image'
    assert ident
    return len(syms)

def analyse(P, cpp):
    t0 = time.time()
    Wk = W1keys(P)
    allp = np.arange(256)
    XW = np.array([vals_of(k) for k in Wk])                 # [b][p]
    rad = [set(np.nonzero(XW[b] == 0)[0].tolist()) - {0} for b in range(16)]
    urad = set()
    us = set()
    for b in range(1, 16):
        assert len(rad[b]) in (3, 15)
        assert not rad[b] & urad, 'radicals meet'
        urad |= rad[b]
        assert not any(p & 15 == 0 for p in rad[b]), 'meets U_2'
        on1 = [p for p in rad[b] if p < 16]
        assert len(on1) == 1
        us.add(on1[0])
    assert len(us) == 15
    kq = (len(urad) - 45) // 12
    inX = np.zeros((256, 256), dtype=bool)                  # [p][v]
    for b in range(16): inX[allp, XW[b]] = True
    inXnz = np.zeros((256, 256), dtype=bool)                # the B_b(p), b != 0
    for b in range(1, 16): inXnz[allp, XW[b]] = True
    cover = lambda y, y2: any(alt_eval(P[j], y, y2) for j in range(4))
    thru = [r for r in range(1, 16) if all(cover(r, y) for y in range(1, 16) if y != r)]
    gold = len(thru) == 15
    branches = []
    if gold: branches.append(0)
    if kind == 'alt3': branches += thru
    assert len(branches) == len(cpp), (branches, cpp)
    upts = np.array(sorted(urad)); ypts = np.array([y << 4 for y in range(1, 16)])
    done = 0
    todo = [(n, R) for n, R in enumerate(branches)]
    if os.environ.get('NTH'):
        todo = [todo[int(v) - 1] for v in os.environ['NTH'].split(',')]
    elif os.environ.get('GOLD'):
        todo = todo[:MAXR]
    elif len(todo) > MAXR:
        rng = np.random.default_rng(int(seed) + sum(P))
        keep = sorted(rng.choice(len(todo), MAXR, replace=False).tolist())
        todo = [todo[i] for i in keep]
    for n, R in todo:
        # ---- my pool
        As = [0] if R == 0 else [a for a in range(64) if all(alt_eval(a, R, y) == 0 for y in range(1, 16))]
        assert len(As) == (1 if R == 0 else 8)
        mine = []
        for A in As:
            for lo in range(0, 1 << 22, 1 << 18):
                keys = (A << 22) | np.arange(lo, lo + (1 << 18), dtype=np.int64)
                v = vals(keys, upts)
                ok = ~inX[upts[None, :], v].any(axis=1)
                keys = keys[ok]
                v = vals(keys, ypts)
                ok = ~inXnz[ypts[None, :], v].any(axis=1)
                z = v == 0
                ok &= z.sum(axis=1) == 1
                u2 = np.argmax(z, axis=1) + 1
                if R: ok &= (u2 == R) if A == 0 else (u2 != R)
                mine.append(keys[ok])
        mine = np.concatenate(mine)
        subprocess.run([exe, 'one', str(side)] + [str(x) for x in P] + [str(R), tmp], cwd=ROOT, check=True, capture_output=True)
        got, hv = [], {}
        for l in open(tmp):
            t = l.split()
            if t[0] == 'p': got.append(int(t[1]))
            else: hv[int(t[1])] = int(t[2])
        assert len(got) == len(set(got))
        assert set(got) == set(mine.tolist()), f'pool differs: mine {len(mine)}, program {len(got)}'
        # ---- Z and weights
        pts = np.arange(1, 256)
        Zn = np.zeros(len(mine), dtype=np.int64)
        Zbits = {}
        for i in range(0, len(mine), 1 << 16):
            ks = mine[i:i + (1 << 16)]
            z = inX[pts[None, :], vals(ks, pts)]
            cnt = z.sum(axis=1)
            Zn[i:i + len(ks)] = cnt
            for t in np.nonzero(cnt <= 12)[0]:
                Zbits[int(ks[t])] = sum(1 << int(p) for p in pts[z[t]])
        assert ((48 - Zn) % 3 == 0).all()
        sw = (48 - Zn) // 3
        assert (sw % 2 == 0).all() and (sw <= 14).all(), 'weights odd or above 14'
        assert set(Zbits) == set(hv), 'heavy sets differ'
        assert all(bin(Zbits[k]).count('1') == hv[k] for k in hv)
        assert all(c in (6, 12) for c in hv.values())
        pool = set(mine.tolist())
        def Z(key):
            if key in Zbits: return Zbits[key]
            z = inX[pts, vals(np.array([key]), pts)[0]]
            return sum(1 << int(p) for p in pts[z])
        hk = sorted(hv)
        h14 = [k for k in hk if hv[k] == 6]; h12 = [k for k in hk if hv[k] == 12]
        def seven(ki, kj, kk):
            acc = 0
            for e in (ki, kj, ki ^ kj, kk, ki ^ kk, kj ^ kk, ki ^ kj ^ kk):
                z = Z(e)
                if acc & z: return None
                acc |= z
            return acc
        planes = []
        # A
        linesA = 0
        for ki in h14:
            zi = Zbits[ki]
            near = [kj for kj in hk if kj != ki and (ki ^ kj) in pool and not zi & Zbits[kj]]
            linesA += len(near)
            for kj, kk in itertools.combinations(near, 2):
                if kj ^ kk == ki or Zbits[kj] & Zbits[kk]: continue
                if (kj ^ kk) in pool and (ki ^ kj ^ kk) in pool:
                    acc = seven(ki, kj, kk)
                    if acc is not None: planes.append((ki, kj, kk, acc))
        # B
        h12a = np.array(h12, dtype=np.int64); h12set = set(h12)
        L3 = Lany = 0
        through = {k: [] for k in h12}
        for a, ki in enumerate(h12):
            x = h12a[a + 1:] ^ ki
            m = np.isin(x, h12a)
            for kj, kk in zip(h12a[a + 1:][m].tolist(), x[m].tolist()):
                if kk < kj: continue                 # ki < kj < kk
                d = [not Zbits[ki] & Zbits[kj], not Zbits[ki] & Zbits[kk], not Zbits[kj] & Zbits[kk]]
                Lany += any(d); L3 += all(d)
                if all(d):
                    through[ki].append(kj); through[kj].append(ki); through[kk].append(ki)
        for ki in h12:
            for kj, kk in itertools.combinations(through[ki], 2):
                if (kj ^ kk) in pool and (ki ^ kj ^ kk) in pool:
                    acc = seven(ki, kj, kk)
                    if acc is not None: planes.append((ki, kj, kk, acc))
        # fourth generators
        spaces = 0
        for ki, kj, kk, acc in planes:
            pl = [0, ki, kj, ki ^ kj, kk, ki ^ kk, kj ^ kk, ki ^ kj ^ kk]
            for f in mine.tolist():
                if f in pl or any((f ^ e) not in pool for e in pl[1:]): continue
                a2 = acc; good = True
                for e in pl:
                    z = Z(f ^ e)
                    if a2 & z: good = False; break
                    a2 |= z
                spaces += good
        c = cpp[n]
        mineN = dict(pool=len(mine), heavy=len(hk), h14=len(h14), linesA=linesA, planes=len(planes), spaces=spaces)
        for name in mineN:
            assert mineN[name] == c[name], (name, mineN[name], c[name])
        assert L3 <= c['linesB'] <= Lany, (L3, c['linesB'], Lany)
        done += 1
        print(f'  side {side} P {P} k={kq} branch {"A2=0" if R == 0 else f"r={R}"}: pool {len(mine)} heavy {len(hk)} h14 {len(h14)} linesA {linesA} linesB {c["linesB"]} (mine: {L3} all disjoint, {Lany} some pair) planes {len(planes)} spaces {spaces}: all equal to the program  [{time.time() - t0:.0f}s]', flush=True)
    return done

GOLD = bool(os.environ.get('GOLD'))
if os.environ.get('PEXPL'):
    o = 'side %d P %s\n' % (side, os.environ['PEXPL']) + subprocess.run([exe, 'one', str(side)] + os.environ['PEXPL'].split(), cwd=ROOT, capture_output=True, text=True).stdout
else:
    o = subprocess.run([exe, 'sample', str(side), str(N), seed, 'gold' if kind == 'zero' or GOLD else 'any'], cwd=ROOT, capture_output=True, text=True).stdout
cur = None; runs = []
for l in o.splitlines():
    if l.startswith('side'):
        cur = ([int(v) for v in l.split()[3:]], []); runs.append(cur)
    m = re.match(r'\s*branch (\d): pool (\d+) heavy (\d+) \(weight 14: (\d+)\) lines A (\d+) B (\d+) planes (\d+) spaces (\d+)', l)
    if m:
        v = [int(x) for x in m.groups()]
        cur[1].append(dict(kind=v[0], pool=v[1], heavy=v[2], h14=v[3], linesA=v[4], linesB=v[5], planes=v[6], spaces=v[7]))
ns = check_syms(runs[0][0])
print(f'side {side} ({kind}): {ns} symmetries are congruences diag(g, h) with k, and the program\'s image of P is the congruent one', flush=True)
tot = 0
for P, cpp in runs:
    tot += analyse(P, cpp)
print(f'side {side}: {tot} branches replicated')
