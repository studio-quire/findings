# Carlet-Gong-Tan (arXiv 1410.2903, Des. Codes Cryptogr. 2016), Appendix Table 2: "Quadratic APN functions on F_2^8 with
# the form G(x^3)", 18 functions said to be those of Weng-Tan-Gong 2013. Which of the 28 classes are they?
# Polynomials copied from the PDF text layer; field: x^8+x^4+x^3+x^2+1, w primitive.
# Usage: python -I rv_cgt.py <check.txt from rv_check.py>     Claude Fable 5.2 (review for Rowen), 2026-11-24.
import re, sys
from collections import Counter
T = """1 w132x192 + w37x144 + w91x132 + w188x129 + w76x96 + w162x72 + w46x66 + w252x48 +w42x36 + w81x33 + w83x24 + w13x18 + w185x12 + w163x9 + w216x6 + w181x3
2 x144 + x6 + x3
3 w91x192 + w124x144 + w214x132 + w106x129 + w59x96 + w172x72 + w138x66 + w163x48 +w58x36 + w100x33 + w32x24 + w250x18 + w45x12 + w241x6 + w157x3
4 w21x144 + w183x66 + w245x33 + x3
5 w155x192 + w96x144 + w223x132 + w77x129 + w88x96 + w232x72 + w69x66 + w142x48 +w168x36 + x33 + w145x24 + w234x18 + w202x12 + w94x9 + w189x6 + w241x3
6 x72 + x6 + x3
7 w126x192 + w119x144 + w221x132 + w222x129 + w79x96 + w221x72 + w187x66 +w148x48 + w187x36 + w237x24 + w231x12 + w119x9 + w244x6 + w236x3
8 w25x192 + w140x144 + w59x132 + w129x129 + w42x96 + w164x72 + w149x66 + w119x48 +w74x36 + w211x33 + w9x24 + w46x18 + w130x12 + w185x9 + w147x6 + w27x3
9 w151x192 + w13x144 + w58x132 + w143x129 + w110x96 + wx72 + w244x66 + w26x48 +w180x36 + w8x33 + w69x24 + w76x18 + w201x12 + w201x9 + w19x6 + w107x3
10 w135x144 + w120x66 + w65x18 + x3
11 w113x192 + w56x144 + w68x132 + w155x129 + w91x96 + w78x72 + w159x66 +w30x48 + w194x36 + w14x33 + w238x24 + w91x18 + w100x12 + w96x9 + w222x6 + w178x3
12 w86x192 + w224x129 + w163x96 + w102x66 + w129x48 + w102x36 + w170x33 + w14x24 +w170x18 + w101x12 + w58x6 + w254x3
13 x9
14 x3
15 w95x192 + w242x144 + w195x132 + w98x129 + w84x96 + w45x72 + w234x66 +w202x48 + w159x36 + w58x33 + w23x24 + w148x18 + w230x12 + w32x9 + w54x6 + w41x3
16 w189x192 + w143x144 + w22x132 + w21x129 + w133x96 + w239x72 + w229x66 + w31x48 +w187x36 + w185x33 + w68x24 + w236x18 + w75x12 + w91x9 + w97x6 + w160x3
17 x57
18 w67x192 + w182x132 + w24x6 + x3"""
EXP = [1] * 255
for i in range(1, 255):
    v = EXP[i - 1] << 1
    EXP[i] = v ^ 0x11D if v & 0x100 else v
LOG = {v: i for i, v in enumerate(EXP)}
def gmul(a, b): return 0 if not a or not b else EXP[(LOG[a] + LOG[b]) % 255]
def gpow(x, e): return 0 if not x else EXP[(LOG[x] * e) % 255]
def spectrum(c): return ' '.join(f'{k}^{c[k]}' for k in sorted(c))
def ods(F):
    pi = [0] * 256
    for a in range(1, 256):
        d = [F[x ^ a] ^ F[x] ^ F[a] ^ F[0] for x in range(256)]
        if max(Counter(d).values()) != 2: return 'not APN'
        if any(d[x ^ y] != d[x] ^ d[y] for x in (1, 2, 4, 8, 16, 32, 64, 128) for y in (3, 5, 9, 17, 33, 65, 129, 255)): return 'APN, not quadratic'
        gens = [d[1 << i] for i in range(8)]
        vs = [v for v in range(1, 256) if all(bin(v & y).count('1') % 2 == 0 for y in gens)]
        pi[a] = vs[0]
    c = Counter()
    for a in range(1, 256):
        row = Counter(pi[x] ^ pi[x ^ a] for x in range(256))
        for b in range(256): c[row.get(b, 0)] += 1
    return spectrum(c)
known = {}
for l in open(sys.argv[1]):
    m = re.match(r'ccz +(\d+) source (\d) aut +(\d+).*?\| (.*?) \| BIK: (.*)', l)
    if m: known[m.group(4)] = (int(m.group(1)), int(m.group(2)), int(m.group(3)) // 256, m.group(5).strip())
seen = Counter()
for line in T.split('\n'):
    no, poly = line.split(' ', 1)
    terms = []
    for t in poly.replace(' ', '').split('+'):
        m = re.fullmatch(r'(?:w(\d*))?x(\d+)', t); assert m, t
        coef = 1 if m.group(1) is None else EXP[int(m.group(1) or 1)]
        terms.append((coef, int(m.group(2))))
    assert all(e % 3 == 0 for _, e in terms)
    F = [0] * 256
    for x in range(256):
        for c, e in terms: F[x] ^= gmul(c, gpow(x, e))
    s = ods(F); k = known.get(s); seen[k[0] if k else s] += 1
    print(f'CGT no. {no:>2}: ' + (f'ccz {k[0]} (source {k[1]}, stab {k[2]}, BIK row: {k[3]})' if k else s))
got = {k for k in seen if isinstance(k, int)}
print('classes covered:', sorted(got), '; of the 28 not covered:', sorted(v[0] for v in known.values() if v[0] not in got))
