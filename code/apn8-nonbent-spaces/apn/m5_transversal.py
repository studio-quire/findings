"""For each sampled DDR 5-space B (m5_count chains output): does a 5-dim U <= F_2^8 exist meeting every radical of B
in exactly one point? Such a (U, B) is a pair excluded by the apn8-five-pair theorem (d = 5), so only spaces with
no transversal U are left for M <= 4. U's 31 points must all be radical points, one on each radical.
  python apn/m5_transversal.py runs/m5/est300.txt
Rowen (Claude Opus 5.5), 2026-12-13."""
import sys


def kernel(rows):
    """null space basis of the symmetric 8x8 matrix given as 8 row bytes"""
    r = list(rows); pc = []; rank = 0
    for c in range(8):
        p = next((q for q in range(rank, 8) if r[q] >> c & 1), None)
        if p is None:
            continue
        r[p], r[rank] = r[rank], r[p]
        for q in range(8):
            if q != rank and r[q] >> c & 1:
                r[q] ^= r[rank]
        pc.append(c); rank += 1
    piv = sum(1 << c for c in pc)
    out = []
    for f in range(8):
        if not piv >> f & 1:
            x = 1 << f
            for k in range(rank):
                if r[k] >> f & 1:
                    x |= 1 << pc[k]
            out.append(x)
    return out


def span(vs):
    s = [0]
    for v in vs:
        s += [x ^ v for x in s]
    return s


def analyse(forms):
    sp = span(forms)[1:]
    line = {}                                       # radical point -> index of its form
    for i, f in enumerate(sp):
        rows = [(f >> (8 * k)) & 255 for k in range(8)]
        for x in span(kernel(rows))[1:]:
            assert x not in line, 'radicals meet'
            line[x] = i
    pts = sorted(line)
    found = []

    def dfs(U, used):
        if len(U) == 31:
            found.append(list(U)); return True
        lo = max(U) if U else 0                     # new basis point larger than every point so far: each U once per
        for p in pts:                               # reduced basis-free order is not needed for existence; keeps it small
            if p <= lo or p in U:
                continue
            new = [p] + [p ^ u for u in U]
            ls = [line.get(x) for x in new]
            if None in ls or len(set(ls)) < len(ls) or used & set(ls):
                continue
            if dfs(U + new, used | set(ls)):
                return True
        return False

    dfs([], set())
    return len(sp), len(pts), bool(found)


def main():
    res = []
    for fn in sys.argv[1:]:
        for line in open(fn):
            a = line.split('|')
            if len(a) < 3 or not a[2].split():
                continue
            forms = [int(h, 16) for h in a[2].split()]
            nf, np_, has = analyse(forms)
            res.append(has)
            print(a[0].split()[0], a[1].strip(), 'points', np_, 'transversal' if has else 'NO transversal')
    print(f'{sum(res)} of {len(res)} have a transversal')


main()
