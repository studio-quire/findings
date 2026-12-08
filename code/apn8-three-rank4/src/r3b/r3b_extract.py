"""r3b_extract.py -- known functions not in plain lookup-table lists, made into inputs for r3b_scan
(Claude Opus 5.5, 2026-11-26).

  python apn/r3b_extract.py sboxu   -> runs/r3b/sboxu_extra.txt: the 22 polynomials of sboxU's eightBitAPN
        (all_quadratic_polynomials) evaluated over GF(2^8) = F_2[g]/(g^8+g^4+g^3+g^2+1) (Sage's default modulus
        for GF(2^8)), and the 10 Weng-Tan-Gong tables, one lookup table per line
  python apn/r3b_extract.py bgp     -> runs/r3b/bgp_quad.bin: every type-0 row of runs/bgp-db/8_bit_compact.db as
        <u32 id><u32 ccz_id><28 bytes representation>; the representation is a 224-bit little-endian word whose bit
        28*k + m is the coefficient of monomial m (pairs i<j in lexicographic order) in output coordinate k
        (this reading makes the first rows APN; r3b_scan checks APN for every row it reports)
"""
import os, re, sys, sqlite3, struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'runs', 'r3b')


def gmul(a, b, mod=0x11D):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= mod
    return r


def gpow(x, e):
    r = 1
    while e:
        if e & 1:
            r = gmul(r, x)
        x = gmul(x, x)
        e >>= 1
    return r


class Elt:
    def __init__(self, v): self.v = v
    def __pow__(self, e): return Elt(gpow(self.v, e))
    def __pos__(self): return self  # one source expression has '+   +'
    def __mul__(self, o):
        if isinstance(o, Elt): return Elt(gmul(self.v, o.v))
        if isinstance(o, Fn): return Fn([gmul(self.v, y) for y in o.t])
        return NotImplemented


class Fn:
    def __init__(self, t): self.t = t
    def __pow__(self, e): return Fn([gpow(y, e) for y in self.t])
    def __pos__(self): return self
    def __add__(self, o):
        if isinstance(o, int) and o == 0: return self
        return Fn([a ^ b for a, b in zip(self.t, o.t)])
    __radd__ = __add__
    def __rmul__(self, o):
        if isinstance(o, Elt): return Fn([gmul(o.v, y) for y in self.t])
        return NotImplemented
    __mul__ = __rmul__


def sboxu():
    src = open(os.path.join(ROOT, 'runs', 'known', 'sboxu', 'eightBitAPN.py.txt'), encoding='utf-8').read()
    body = src[src.index('def all_quadratic_polynomials'):src.index('def first_QAMs')]
    exprs = re.findall(r'poly_to_lut\((.*)\),\s*$', body, flags=re.M)
    env = {'X': Fn(list(range(256))), 'g': Elt(2), 'N': 8, 'sum': sum, 'range': range}
    lines = []
    for e in exprs:
        f = eval(e, dict(env, __builtins__={}))
        lines.append('{' + ', '.join(str(v) for v in f.t) + '}')
    wtg = src[src.index('def all_WenTanGon'):src.index('def all_quadratics')]
    tabs = re.findall(r'\[([0-9, ]+)\]', wtg)
    for t in tabs:
        vals = [int(x) for x in t.split(',') if x.strip()]
        if len(vals) == 256:
            lines.append('{' + ', '.join(str(v) for v in vals) + '}')
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'sboxu_extra.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('polynomials %d, WTG tables %d, written %d' % (len(exprs), len(tabs), len(lines)))


def bgp():
    db = sqlite3.connect('file:' + os.path.join(ROOT, 'runs', 'bgp-db', '8_bit_compact.db') + '?mode=ro', uri=True)
    types = dict(db.execute('select type, count(*) from functions group by type').fetchall())
    print('rows by type', types)
    n = 0
    with open(os.path.join(OUT, 'bgp_quad.bin'), 'wb') as f:
        for rid, ccz, rep in db.execute('select id, ccz_id, representation from functions where type=0 order by id'):
            if len(rep) != 28:
                print('row %d: representation of %d bytes' % (rid, len(rep)))
                continue
            f.write(struct.pack('<II', rid, ccz) + rep)
            n += 1
    print('written %d type-0 rows' % n)


if __name__ == '__main__':
    {'sboxu': sboxu, 'bgp': bgp}[sys.argv[1]]()
