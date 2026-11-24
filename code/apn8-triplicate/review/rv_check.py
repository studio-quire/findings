# Reviewer's checks on the 28 classes, from the definitions and sharing no code with the bundle:
#  1. the 28 database functions (ccz ids from rv_census's hits): APN by brute force, ortho-derivative from its
#     definition, its differential spectrum (ODS); the database's aut_size, source and linearity.
#  2. Rowen's 28 representative spaces (n4-reps.txt): F(x)_k = x^* H_k x, APN, 3-to-1 on PG(3,4), ODS.
#  3. duality: V^perp under tr(HK) by brute force over all 65,536 Hermitian matrices, its rank distribution, its ODS.
#  4. BIK 2023 Table 3 (my own reading of the rendered pages p43/p44): which of the 28 spectra it has.
# Usage: python -I rv_check.py <8_bit_compact.db> <census-hits.txt> <n4-reps.txt>
# Claude Fable 5.2 (review for Rowen), 2026-11-24.
import sqlite3, sys
from collections import Counter

def spectrum(c):
    return ' '.join(f'{k}^{c[k]}' for k in sorted(c))

def analyse(F):
    """F: list of 256 ints, quadratic. Returns (is APN, ODS string, pi)."""
    apn = True; pi = [0] * 256
    for a in range(1, 256):
        d = [F[x ^ a] ^ F[x] ^ F[a] ^ F[0] for x in range(256)]      # linear in x
        if max(Counter(d).values()) != 2: apn = False
        gens = [d[1 << i] for i in range(8)]                         # d is linear, so these span its image
        vs = [v for v in range(1, 256) if all(bin(v & y).count('1') % 2 == 0 for y in gens)]
        if len(vs) != 1: return False, None, None
        pi[a] = vs[0]
    c = Counter()
    for a in range(1, 256):
        row = Counter(pi[x] ^ pi[x ^ a] for x in range(256))
        for b in range(256): c[row.get(b, 0)] += 1
    return apn, spectrum(c), pi

# --- F_4 and Hermitian matrices (codes: 4 diagonal bits, then 2 bits per upper entry, lexicographic) ---
def mul(a, b):
    r = 0
    if b & 1: r ^= a
    if b & 2: r ^= ((a & 1) << 1) ^ (3 if a & 2 else 0)
    return r
conj = lambda a: (0, 1, 3, 2)[a]
def mat(code):
    H = [[0] * 4 for _ in range(4)]
    for i in range(4): H[i][i] = (code >> i) & 1
    q = 4
    for i in range(4):
        for j in range(i + 1, 4):
            H[i][j] = (code >> q) & 3; H[j][i] = conj(H[i][j]); q += 2
    return H
vec = lambda x: [(x >> (2 * i)) & 3 for i in range(4)]
def qform(H, x):                       # x^* H x, in F_2
    s = 0
    for i in range(4):
        for j in range(4): s ^= mul(mul(conj(x[i]), H[i][j]), x[j])
    assert s < 2
    return s
def rank(H):                           # half the F_2-rank of x -> Hx on F_2^8
    cols = []
    for b in range(8):
        x = vec(1 << b); y = 0
        for i in range(4):
            s = 0
            for j in range(4): s ^= mul(H[i][j], x[j])
            y |= s << (2 * i)
        cols.append(y)
    r = 0
    for bit in range(8):
        p = next((c for c in cols if (c >> bit) & 1), None)
        if p is None: continue
        cols = [c ^ p if (c >> bit) & 1 else c for c in cols if c is not p]; r += 1
    assert r % 2 == 0
    return r // 2
def trace_pair(H, K):                  # tr(HK), in F_2
    s = 0
    for i in range(4):
        for j in range(4): s ^= mul(H[i][j], K[j][i])
    assert s < 2
    return s
def span(codes):
    els = [0]
    for c in codes: els += [e ^ c for e in els]
    return els
def function_of(codes):
    Hs = [mat(c) for c in codes]
    return [sum(qform(H, vec(x)) << k for k, H in enumerate(Hs)) for x in range(256)]

db, hitsfile, repsfile = sys.argv[1:4]
BIK = {  # my reading of Table 3 (Cryptogr. Commun. 15, pp. 77-78), in its row order
 'Gold x^3': '0^39780 2^21930 6^3570', 'Gold x^9': '0^35700 2^26520 4^3060',
 'C3, C10': '0^39600 2^19680 4^5220 6^600 8^180', 'C4 x^3+Tr(x^9)': '0^38004 2^22614 4^4008 6^630 10^24',
 'C4 x^3+a^-1 Tr(a^3 x^9)': '0^38592 2^21426 4^4590 6^654 8^18', 'C10,C12,C14': '0^36420 2^25080 4^3780',
 'sc 4': '0^37980 2^22272 4^4716 6^312', 'sc 6': '0^38160 2^22164 4^4428 6^492 8^36',
 'sc 19 (first row so labelled)': '0^37872 2^22788 4^4068 6^492 8^60', 'sc 13': '0^38076 2^22311 4^4374 6^495 8^24',
 'sc 15': '0^38457 2^21552 4^4743 6^510 8^18', 'sc 16': '0^38184 2^22179 4^4338 6^531 8^48',
 'sc 17': '0^38439 2^21618 4^4671 6^528 8^24', 'sc 18': '0^38040 2^22461 4^4218 6^513 8^36 10^12',
 'sc 19 (second)': '0^38256 2^22116 4^4230 6^648 8^30', 'sc 20': '0^38388 2^21723 4^4626 6^507 8^36',
 'sc 21': '0^38442 2^21603 4^4686 6^534 8^12 10^3', 'sc 22': '0^38160 2^22104 4^4536 6^456 8^24',
 'sc 23': '0^38439 2^21717 4^4506 6^564 8^51 10^3', 'ao 9': '0^38196 2^22008 4^4608 6^456 8^12'}
assert len(set(BIK.values())) == 20 and all(sum(int(t.split('^')[1]) for t in s.split()) == 65280 for s in BIK.values())
bik_of = {s: name for name, s in BIK.items()}

print('== 1. database functions with an (A, I) (rv_census) ==')
ids = sorted(int(l) for l in open(hitsfile))
con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]
db_ods = {}
for ccz in ids:
    rows = con.execute('select aut_size, source, linearity, representation from functions where ccz_id=?', (ccz,)).fetchall()
    assert len(rows) == 1
    aut, src, lin, rep = rows[0]; v = int.from_bytes(rep, 'little')
    F = []
    for x in range(256):
        y = 0
        for k in range(8):
            m = (v >> (28 * k)) & 0xFFFFFFF
            y |= (sum(1 for p, (i, j) in enumerate(PAIRS) if (m >> p) & 1 and (x >> i) & 1 and (x >> j) & 1) & 1) << k
        F.append(y)
    apn, s, pi = analyse(F)
    assert apn and Counter(Counter(pi[1:]).values()) == {3: 85}
    db_ods[s] = (ccz, aut, src)
    print(f'ccz {ccz:2d} source {src} aut {aut:6d} = 256 x {aut // 256:4d} lin {lin} | {s} | BIK: {bik_of.get(s, "-")}')
print(len(ids), 'functions,', len(db_ods), 'distinct ODS; BIK rows matched:', sum(1 for s in db_ods if s in bik_of), 'of', len(BIK))
print('BIK rows with no match:', [n for n, s in BIK.items() if s not in db_ods])
print('sources:', dict(Counter(src for _, _, src in db_ods.values())))

print('== 2, 3. Rowen\'s representative spaces and their duals ==')
RK = None
def rank_table():
    global RK
    if RK is None: RK = [rank(mat(c)) for c in range(65536)]
    return RK
reps = [[int(t, 16) for t in l.split()[1:]] for l in open(repsfile) if l.startswith('S')]
ods_of_rep, dual_of = [], {}
MATS = [mat(c) for c in range(65536)]
for codes in reps:
    F = function_of(codes); apn, s, pi = analyse(F)
    # 3-to-1: constant on F_4-multiples, 85 distinct nonzero values
    w = lambda x: sum(mul(2, c) << (2 * i) for i, c in enumerate(vec(x)))
    assert apn and all(F[w(x)] == F[x] for x in range(256)) and len(set(F[1:])) == 85 and 0 not in F[1:]
    rk = rank_table(); els = span(codes)
    assert Counter(rk[e] for e in els) == {0: 1, 3: 85, 4: 170}
    Hs = [MATS[c] for c in codes]
    masks = [sum(trace_pair(MATS[1 << q], H) << q for q in range(16)) for H in Hs]   # tr(HK) is F_2-bilinear
    perp = [c for c in range(65536) if all(bin(c & m).count('1') % 2 == 0 for m in masks)]
    assert all(trace_pair(MATS[c], H) == 0 for c in perp[:40] for H in Hs)
    assert len(perp) == 256
    assert Counter(rk[e] for e in perp) == {0: 1, 3: 85, 4: 170}, Counter(rk[e] for e in perp)
    basis, sp = [], {0}
    for c in perp:
        if c not in sp: basis.append(c); sp |= {e ^ c for e in sp}
    apn2, s2, _ = analyse(function_of(basis))
    assert apn2
    ods_of_rep.append(s); dual_of[s] = s2
assert len(set(ods_of_rep)) == 28 and set(ods_of_rep) == set(db_ods)
print('28 spaces: APN, 3-to-1, ranks 85 x 3 + 170 x 4; ODS = the 28 database ODS, one each')
assert all(dual_of[dual_of[s]] == s and dual_of[s] != s for s in dual_of)
print('duals: all 28 are spaces of the same kind; the map on ODS is an involution without fixed points')
inb = [s in bik_of for s in dual_of]
assert all((s in bik_of) == (dual_of[s] in bik_of) for s in dual_of)
print('duality preserves membership in BIK Table 3 (20 in, 8 out); pairs (ccz, aut/256):')
seen = set()
for s in dual_of:
    if s in seen: continue
    seen |= {s, dual_of[s]}
    a, b = db_ods[s], db_ods[dual_of[s]]
    assert a[1] == b[1]
    print(f'  ccz {a[0]:2d} <-> {b[0]:2d}  stab {a[1] // 256:4d}   {bik_of.get(s, "-")} <-> {bik_of.get(dual_of[s], "-")}')
