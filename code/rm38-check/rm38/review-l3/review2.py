"""Part-2 helpers (Fable 5.2, 2026-12-18): cross-checks of Rowen's l3l/l3u from my side. Shares no code with them.
  review2.py ghex ANF K        hex (for `nl3 d72`) of G = D_h(F o A), A = swap of variable K with h, as l3l's dir K
  review2.py certs DAT T OUT.. my own recheck of l3u's certificates and of the file's mass formula
  review2.py gleason           A_24 of RM(3,7) from Gleason's theorem and A_16 = 94488, A_20 = 0;
                               A_12 of RM(3,6) by MacWilliams from RM(2,6)'s enumerator (computed here)
"""
import sys
from fractions import Fraction
from math import comb

def tt(anf):
    v = 0
    for t in anf.strip().strip('+').split('+'):
        t = t.strip()
        if t in ('', '0'): continue
        mask = 0 if t == '1' else sum(1 << (ord(ch) - 97) for ch in t)
        for p in range(256):
            if p & mask == mask: v ^= 1 << p
    return v

def deg(v, n=8):
    a = [(v >> p) & 1 for p in range(1 << n)]
    for i in range(n):
        for p in range(1 << n):
            if p >> i & 1: a[p] ^= a[p ^ (1 << i)]
    return max([bin(p).count('1') for p in range(1 << n) if a[p]], default=-1)

cmd = sys.argv[1]
if cmd == 'ghex':
    F = tt(sys.argv[2]); k = int(sys.argv[3])
    def sw(x):
        b0, b1 = x >> k & 1, x >> 7 & 1
        x &= ~((1 << k) | (1 << 7))
        return x | (b1 << k) | (b0 << 7)
    Fp = sum(((F >> sw(x)) & 1) << x for x in range(256))
    G = (Fp ^ (Fp >> 128)) & (2**128 - 1)
    assert deg(G, 7) <= 3
    print('hex:%016x%016x%016x%016x' % (G & (2**64 - 1), G >> 64, 0, 0))
elif cmd == 'certs':
    dat, T, outs = sys.argv[2], int(sys.argv[3]), sys.argv[4:]
    anfs, orbs, stabs = [], [], []
    for line in open(dat):
        line = line.strip()
        if line.startswith('anf='): anfs.append(line[4:])
        if line.startswith('Orb='): orbs.append(int(line[4:]))
        if line.startswith('stabSize='): stabs.append(int(line.split('=')[1].split(':')[0]))
    gl = 1
    for i in range(8): gl *= 256 - (1 << i)
    print(len(anfs), 'classes; distinct anf strings', len(set(anfs)), '; distinct truth tables', len({tt(a) for a in anfs}))
    print('Orb*stab == |GL(8,2)| all:', all(o * s == gl for o, s in zip(orbs, stabs)), '; sum Orb == 2^70-1:', sum(orbs) == 2**70 - 1,
          '; all pure quartic forms:', all(all(len(t) == 4 for t in a.strip('+').split('+')) for a in anfs))
    seen, hist, bad = {}, {}, 0
    for fn in outs:
        for line in open(fn):
            if line.startswith('cls ') and ' cubic ' in line:
                p = line.split(); i = int(p[1]); c = tt(line.split(' cubic ', 1)[1])
                d = bin(tt(anfs[i]) ^ c).count('1')
                ok = deg(c) <= 3 and d <= T and d == int(p[3])
                bad += not ok
                seen[i] = seen.get(i, 0) + 1
                if ok: hist[d] = hist.get(d, 0) + 1
    print('certificates: classes covered', len(seen), 'of', len(anfs), '; missing', [i for i in range(len(anfs)) if i not in seen][:5],
          '; doubled', [i for i in seen if seen[i] > 1][:5], '; bad', bad, '; distances', sorted(hist.items()))
elif cmd == 'gleason':
    # doubly-even self-dual length 128: W = sum_{i=0..5} a_i f^(16-3i) g^i, f = 1+14y^4+y^8, g = y^4(1-y^4)^4 (x = 1)
    N = 33  # coefficients in z = y^4 up to z^32
    def mul(p, q):
        r = [Fraction(0)] * N
        for i, a in enumerate(p):
            if a:
                for j, b in enumerate(q):
                    if b and i + j < N: r[i + j] += a * b
        return r
    def pw(p, e):
        r = [Fraction(1)] + [Fraction(0)] * (N - 1)
        for _ in range(e): r = mul(r, p)
        return r
    f = [Fraction(1), Fraction(14), Fraction(1)] + [Fraction(0)] * (N - 3)
    g = mul([Fraction(0), Fraction(1)] + [Fraction(0)] * (N - 2), pw([Fraction(1), Fraction(-1)] + [Fraction(0)] * (N - 2), 4))
    basis = [mul(pw(f, 16 - 3 * i), pw(g, i)) for i in range(6)]
    target = [1, 0, 0, 0, 94488, 0]          # A_0, A_4, ..., A_20
    a = []
    for i in range(6):                        # triangular: basis[i] starts at z^i
        a.append((target[i] - sum(a[j] * basis[j][i] for j in range(i))) / basis[i][i])
    W = [sum(a[j] * basis[j][k] for j in range(6)) for k in range(N)]
    print('RM(3,7) by Gleason from A16=94488, A20=0:', ' '.join('A%d=%d' % (4 * k, W[k]) for k in range(0, 9) if W[k]), '; sum', sum(W) == 2**64)
    # RM(2,6) enumerator by enumeration, then MacWilliams for its dual RM(3,6)
    mons = [m for m in range(64) if bin(m).count('1') <= 2]
    tabs = [sum(1 << p for p in range(64) if p & m == m) for m in mons]
    dist = [0] * 65
    cur = 0; dist[0] += 1
    for i in range(1, 1 << 22):
        cur ^= tabs[(i & -i).bit_length() - 1]
        dist[bin(cur).count('1')] += 1
    def kraw(n, k, x): return sum((-1) ** j * comb(x, j) * comb(n - x, k - j) for j in range(k + 1))
    dual = [sum(dist[x] * kraw(64, k, x) for x in range(65)) // (1 << 22) for k in range(13)]
    print('RM(3,6) by MacWilliams from RM(2,6):', {k: v for k, v in enumerate(dual) if v})
