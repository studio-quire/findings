"""Are the tables that Shittu's programs 02 and 03 run on the tables of his eight spaces?

verify_c/02_dim6_exhaust_non_alt3.c and 03_dim6_exhaust_alt3.c do not compute anything from the spaces of Table B.1:
they include non_alt3_data.h and alt3_generic_data.h, which hold, per space, thirty "patterns" SUB_E0/SUB_E1 (one bit
per form b = 1..63) and masks SUB_VM1/2/3 (per vector, the forms whose kernel vector it is when the pattern at the form
is (1,0), (0,1), (1,1)). No program in the release makes these headers. This script reads them as data and checks them
against the spaces, computed here from scratch:

  - the form of index b is the sum of the basis forms over the bits of b, the basis in the order printed by program 01
    (0201, 0025, 0410, then the three of Table B.1);
  - at every b the three masks name the three radical vectors of that form (vector v is bit v - 1, form b bit b - 1);
  - with k0(b), k1(b) the vectors named by VM2 and VM1 (the kernels of the patterns (0,1) and (1,0)), every one of
    the thirty patterns is the restriction of a linear L : H -> U* (value of L(A_b) at k0(b) in E0, at k1(b) in E1),
    and the thirty are independent; the restrictions form a space of dimension 30, so the thirty are a basis of it.

Then the 2^30 codes of his scan are exactly the restriction patterns of the space, and his test of a code is the test
"injective off its zero set" for it.

    python -I apn/shittu_dim6_paperdata.py        (run from G; the headers are read as text, nothing of them is run)

Claude Opus 5.5, 2026-12-08, for Rowen."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shittu_dim6_common as c

REL = os.path.join('runs', 'papers', 'shittu', 'record', 'v1.2.0-extracted', 'apn8-ccz-quadratic-nonexistence-v1.2.0')
FIRST3 = (0x0201, 0x0025, 0x0410)
NON_ALT3 = [(0x0819, 0x1101, 0x21c4), (0x081b, 0x1100, 0x21c1), (0x081c, 0x1145, 0x21c1), (0x081d, 0x1144, 0x2185),
            (0x081e, 0x1144, 0x21c4), (0x081f, 0x1145, 0x2180)]            # the order of program 01's log
ALT3 = [(0x0818, 0x1100, 0x2180), (0x081a, 0x1101, 0x2185)]
RANK, RAD = c.tables()


def arrays(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    out = {}
    for m in re.finditer(r'static const uint64_t (\w+)\[(\d+)\]\[(\d+)\] = \{(.*?)\};', text, re.S):
        name, n, k, body = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        rows = [[int(t) for t in re.findall(r'(\d+)ULL', r)] for r in re.findall(r'\{(.*?)\}', body, re.S)]
        assert len(rows) == n and all(len(r) == k for r in rows), (name, n, k, [len(r) for r in rows])
        out[name] = rows
    return out


def rank_of(vectors):
    return len(c.echelon(vectors))


def check_space(sid, rest, data):
    basis = FIRST3 + rest
    forms = [0] * 64
    for b in range(1, 64):
        low = b & -b
        forms[b] = forms[b ^ low] ^ basis[low.bit_length() - 1]
    vm = [data['SUB_VM1'][sid], data['SUB_VM2'][sid], data['SUB_VM3'][sid]]
    ok_rad = True
    k0, k1 = [0] * 64, [0] * 64
    for b in range(1, 64):
        named = []
        for t in range(3):
            vs = [v + 1 for v in range(63) if vm[t][v] >> (b - 1) & 1]
            if len(vs) != 1:
                ok_rad = False
            named.append(vs[0] if vs else 0)
        if sorted(named) != sorted(RAD[forms[b]]) or named[0] ^ named[1] != named[2]:
            ok_rad = False
        k1[b], k0[b] = named[0], named[1]             # VM1: kernel of the pattern (1,0), so the second basis vector
    # the restriction patterns of all linear L : H -> U*, as 126-bit masks (bit b - 1: value at k0(b); 63 + b - 1: at k1(b))
    mine = []
    for k in range(6):
        for i in range(6):
            m = 0
            for b in range(1, 64):
                if b >> k & 1:
                    if k0[b] >> i & 1:
                        m |= 1 << (b - 1)
                    if k1[b] >> i & 1:
                        m |= 1 << (63 + b - 1)
            mine.append(m)
    theirs = [e0 | (e1 << 63) for e0, e1 in zip(data['SUB_E0'][sid], data['SUB_E1'][sid])]
    fits = all(e0 >> 63 == 0 and e1 >> 63 == 0 for e0, e1 in zip(data['SUB_E0'][sid], data['SUB_E1'][sid]))
    r_mine, r_theirs, r_both = rank_of(mine), rank_of(theirs), rank_of(mine + theirs)
    ok = ok_rad and fits and r_mine == 30 and r_theirs == 30 and r_both == 30
    print(f'   {"ok  " if ok else "FAIL"} {" ".join("%04x" % f for f in basis)}: masks name the radicals: {ok_rad}; restrictions of all L: rank {r_mine}; '
          f'the thirty patterns: rank {r_theirs}; together: rank {r_both}', flush=True)
    return ok


def main():
    bad = 0
    for header, spaces in (('non_alt3_data.h', NON_ALT3), ('alt3_generic_data.h', ALT3)):
        data = arrays(os.path.join(REL, 'verify_c', header))
        print(f'{header}: ' + ', '.join(f'{k}[{len(v)}][{len(v[0])}]' for k, v in data.items()))
        if len(data['SUB_E0']) != len(spaces):
            print('   FAIL: the number of spaces differs')
            bad += 1
            continue
        for sid, rest in enumerate(spaces):
            bad += not check_space(sid, rest, data)
    print('the tables are the tables of the eight spaces' if not bad else f'{bad} PROBLEMS')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
