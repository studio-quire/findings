"""Pair instances: first side = class representative K1, second pair's own rows = (X, Y) . representative K2.

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_pairs.py kim6            dimension-6 control (all 28 class pairs)
    runs/venv/Scripts/python.exe apn/p440sat_pairs.py one m i j [secs] [cnf_out]
"""
import itertools
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import check_config, first_side, act, mat_inv, rank
from p440sat_encode import Encoder
from p440sat_sides_check import load_sides, equivalent, gl_cols

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'runs', 'shittu', 'p440sat')


def side2_of(c, m):
    """the second pair's own rows in first-side format: fs2[j][r], bits 0..m-1 the J part, m..2m-1 the E^T part"""
    out = []
    for j in range(m):
        rows = []
        for r in range(m):
            row = c[m + j][m + r]
            jpart = (row >> m) & ((1 << m) - 1)
            epart = row & ((1 << m) - 1)
            rows.append(jpart | (epart << m))
        out.append(rows)
    return out


def build(m, fs1, fs2, inc2=True, amo=True, rows=True):
    return Encoder(m, fs1, side2=fs2, symbreak=False, jzero=False, inc2=inc2, amo=amo, rows=rows)


def solve(enc, secs=None, assumptions=()):
    import pycryptosat
    kw = dict(threads=1)
    if secs:
        kw['time_limit'] = secs
    s = pycryptosat.Solver(**kw)
    for cl in enc.clauses:
        s.add_clause(cl)
    for vs, rhs in enc.xors:
        s.add_xor_clause(vs, bool(rhs))
    t0 = time.time()
    sat, model = s.solve(list(assumptions))
    return sat, model, time.time() - t0


def cols_to_rows_matrix(cols, m):
    """matrix M[a][k] = bit a of column k"""
    return [[(cols[k] >> a) & 1 for k in range(m)] for a in range(m)]


def normal_form(c, m, sides, GL):
    """(i, j, config, X, Y): the configuration moved so its first side is representative i exactly and its second pair's
    own rows are (X, Y) . representative j in the W_2 basis of that representative"""
    fs = first_side(c, m)
    hits = [(s['id'], equivalent(s['fs'], fs, m, GL)) for s in sides]
    hits = [(i, w) for i, w in hits if w]
    assert len(hits) == 1, hits
    i, w = hits[0]
    ident = [1 << t for t in range(m)]
    c1 = act(c, m, mat_inv_cols(w['g'], m), mat_inv_cols(w['h'], m), w['k'], ident)
    assert first_side(c1, m) == sides[i]['fs']
    fs2 = side2_of(c1, m)
    hits = [(s['id'], equivalent(s['fs'], fs2, m, GL)) for s in sides]
    hits = [(j, w2) for j, w2 in hits if w2]
    assert len(hits) == 1, hits
    j, w2 = hits[0]
    c2 = act(c1, m, ident, ident, ident, w2['k'])
    X = cols_to_rows_matrix(w2['h'], m)
    Y = cols_to_rows_matrix(w2['g'], m)
    return i, j, c2, X, Y


def mat_inv_cols(cols, m):
    """inverse of the matrix with the given columns, as columns"""
    rows = [sum(((cols[k] >> a) & 1) << k for k in range(m)) for a in range(m)]
    inv = mat_inv(rows)
    return [sum(((inv[a] >> k) & 1) << a for a in range(m)) for k in range(m)]


def pin(enc, c, X, Y):
    """assumptions pinning P, D (and through them nothing else) and X, Y to a given configuration"""
    m = enc.m
    asm = []
    for (j, k, l), v in enc.unknown.items():
        if (j < m and k >= m) or (j >= m and l < m):          # P and D entries
            asm.append(v if (c[j][k] >> l) & 1 else -v)
    Xv, Yv = enc.XY
    for a in range(m):
        for k in range(m):
            asm.append(Xv[a][k] if X[a][k] else -Xv[a][k])
            asm.append(Yv[a][k] if Y[a][k] else -Yv[a][k])
    return asm


def kim6():
    from p440sat_kim6 import kim_lut, incidence_pairs, basis_of
    from p440sat_core import adapted_config
    m, n = 3, 6
    sides = load_sides(m)
    GL = gl_cols(m)
    F = kim_lut()
    coeffs, owner, prs = incidence_pairs(F, n, m)
    comp = [(p, q) for p, q in itertools.combinations(prs, 2)
            if rank(list(p[0]) + list(q[0])) == n and rank(basis_of(p[1]) + basis_of(q[1])) == n]
    need = {}
    for p, q in comp:
        for (u1, w1), (u2, w2) in ((p, q), (q, p)):
            c = adapted_config(coeffs, n, list(u1) + list(u2), basis_of(w1) + basis_of(w2))
            assert check_config(c, m)[0]
            i, j, cn, X, Y = normal_form(c, m, sides, GL)
            assert check_config(cn, m)[0]
            enc = build(m, sides[i]['fs'], sides[j]['fs'])
            t0 = time.time()
            sat, _, dt = solve(enc, assumptions=pin(enc, cn, X, Y))
            print(f'orientation: classes ({i},{j}) pinned check {sat} ({time.time() - t0:.2f}s)', flush=True)
            assert sat, ('true configuration rejected', i, j)
            need.setdefault((min(i, j), max(i, j)), 0)
            need[(min(i, j), max(i, j))] += 1
    print(f'Kim: {len(comp)} complementary pairs, 54 orientations; each moved to normal form and accepted by the '
          f'clauses with X, Y, P, D pinned.  Class pairs used: {sorted(need.items())}')
    res = []
    for i in range(len(sides)):
        for j in range(i, len(sides)):
            enc = build(m, sides[i]['fs'], sides[j]['fs'])
            sat, model, dt = solve(enc)
            ok = None
            if sat:
                cf = enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)])
                ok = check_config(cf, m)[0]
            row = dict(i=i, j=j, sat=sat, found_checks=ok, seconds=round(dt, 3), kim=need.get((i, j), 0))
            res.append(row)
            print(json.dumps(row), flush=True)
    for row in res:
        if row['kim']:
            assert row['sat'] and row['found_checks'], row
    with open(os.path.join(OUT, 'pairs_kim6.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1)
    print('dimension 6: every class pair holding a Kim configuration is SAT; every SAT answer passes the check')


def one(m, i, j, secs=None, cnf_out=None):
    sides = load_sides(m)
    t0 = time.time()
    enc = build(m, sides[i]['fs'], sides[j]['fs'])
    tb = time.time() - t0
    print(f'pair ({i},{j}) m={m}: vars {enc.nv}, clauses {len(enc.clauses)}, xors {len(enc.xors)}, build {tb:.1f}s',
          flush=True)
    if cnf_out:
        nv, cls = enc.cnf()
        with open(cnf_out, 'w', encoding='ascii') as f:
            f.write(f'p cnf {nv} {len(cls)}\n')
            for cl in cls:
                f.write(' '.join(map(str, cl)) + ' 0\n')
        print('cnf written', cnf_out, flush=True)
        return
    sat, model, dt = solve(enc, secs)
    print(f'result {sat} in {dt:.1f}s', flush=True)
    if sat:
        cf = enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)])
        print('check', check_config(cf, m))


if __name__ == '__main__':
    if sys.argv[1] == 'kim6':
        kim6()
    elif sys.argv[1] == 'one':
        one(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
            float(sys.argv[5]) if len(sys.argv) > 5 else None, sys.argv[6] if len(sys.argv) > 6 else None)
