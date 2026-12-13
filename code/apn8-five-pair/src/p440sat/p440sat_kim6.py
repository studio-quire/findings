"""Dimension-6 positive control for the p440sat encoder: the Kim function, profile (3,3,0).

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

kappa(x) = x^3 + x^10 + u x^24 on F_64 = F_2[x]/(x^6+x^4+x^3+x+1), u = x (primitive): quadratic APN and
CCZ-equivalent to a permutation (Browning-Dillon-McQuistan-Wolfe), so it has complementary Walsh-zero spaces of profile
(3,3,0).  From the function alone this script finds every pair (U, W) of 3-dimensional subspaces with Lemma 3.2's
incidence, the complementary pairs of pairs, and which of them lift to Walsh-zero spaces; then, for each complementary
pair in both orders, it builds the adapted configuration, checks it from scratch, takes its first side, and asks the
encoder (same code as dimension 8) whether a completion exists, freely and with the true second side pinned.

    runs/venv/Scripts/python.exe apn/p440sat_kim6.py [--enumerate]
"""
import itertools
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import (par, rank, span, subspaces, radicals, quad_coeffs_of_lut, adapted_config, check_config,
                          first_side, comp)
from p440sat_encode import Encoder, normalize_w2, y_order

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'runs', 'shittu', 'p440sat')

POLY = 0b1011011  # x^6+x^4+x^3+x+1


def gmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x40:
            a ^= POLY
        b >>= 1
    return r


def gpow(a, e):
    r = 1
    while e:
        if e & 1:
            r = gmul(r, a)
        a = gmul(a, a)
        e >>= 1
    return r


def kim_lut():
    u = 2
    assert len({gpow(u, k) for k in range(63)}) == 63
    return [gpow(x, 3) ^ gpow(x, 10) ^ gmul(u, gpow(x, 24)) for x in range(64)]


def walsh(F, n, a, b):
    return sum(1 - 2 * (par(a & x) ^ par(b & F[x])) for x in range(1 << n))


def incidence_pairs(F, n, d):
    """all (U, W), dim d, with: for b != 0, R_b meets U in one nonzero vector iff b in W, else only in 0"""
    coeffs = quad_coeffs_of_lut(F, n)
    c_std = [None] * n
    R = None
    # radicals of the components b . F in standard coordinates
    from p440sat_core import component_form, radical
    R = {b: [x for x in radical(component_form(coeffs, n, b)) if x] for b in range(1, 1 << n)}
    owner = {}
    for b, r in R.items():
        for x in r:
            assert x not in owner
            owner[x] = b
    assert len(owner) == (1 << n) - 1, 'not APN'
    out = []
    for ub in subspaces(n, d):
        U = set(span(ub))
        img = [owner[x] for x in U if x]
        if len(set(img)) == len(img) and rank(img) == d:
            W = set(span(img))
            out.append((tuple(ub), tuple(sorted(W))))
    return coeffs, owner, out


def lifts(F, n, U, W, owner):
    """does a linear lift a: W -> V^* exist with every (a(b) + k, b), k in U^perp, a Walsh zero?  Brute force over lifts
    of a basis of W modulo U^perp, checking the Walsh transform itself."""
    Ub = [v for v in U if v]
    K = [k for k in range(1 << n) if not any(par(k & u) for u in U)]
    Wl = sorted(W)
    wb = []
    for b in Wl:
        if b and rank(wb + [b]) > len(wb):
            wb.append(b)
    reps = []
    seen = set()
    for a in range(1 << n):
        if a not in seen:
            reps.append(a)
            seen |= {a ^ k for k in K}
    Wt = {}
    for choice in itertools.product(reps, repeat=len(wb)):
        ok = True
        for coef in range(1, 1 << len(wb)):
            b = a = 0
            for i in range(len(wb)):
                if coef >> i & 1:
                    b ^= wb[i]
                    a ^= choice[i]
            for k in K:
                key = (a ^ k, b)
                if key not in Wt:
                    Wt[key] = walsh(F, n, a ^ k, b)
                if Wt[key] != 0:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return True
    return False


def basis_of(vs):
    out = []
    for v in sorted(vs):
        if v and rank(out + [v]) > len(out):
            out.append(v)
    return out


def solve_cms(enc, assumptions=(), count=False, limit=100000):
    import pycryptosat
    s = pycryptosat.Solver(threads=1)
    for cl in enc.clauses:
        s.add_clause(cl)
    for vs, rhs in enc.xors:
        s.add_xor_clause(vs, bool(rhs))
    if not count:
        sat, model = s.solve(list(assumptions))
        return sat, model
    sols = []
    unk = sorted(enc.unknown.values())
    while len(sols) < limit:
        sat, model = s.solve(list(assumptions))
        if not sat:
            break
        lits = [v if model[v] else -v for v in unk]
        sols.append(lits)
        s.add_clause([-l for l in lits])
    return sols


def main():
    enumerate_all = '--enumerate' in sys.argv
    n, m = 6, 3
    F = kim_lut()
    t0 = time.time()
    coeffs, owner, prs = incidence_pairs(F, n, m)
    print(f'Kim: {len(prs)} three-dimensional pairs (U, W) with the incidence')
    comp_pairs = []
    for (u1, w1), (u2, w2) in itertools.combinations(prs, 2):
        if rank(list(u1) + list(u2)) == n and rank(basis_of(w1) + basis_of(w2)) == n:
            comp_pairs.append(((u1, w1), (u2, w2)))
    print(f'complementary pairs: {len(comp_pairs)}')
    lift = {}
    for (u, w) in prs:
        lift[(u, w)] = lifts(F, n, set(span(list(u))), set(w), owner)
    nl = sum(1 for p, q in comp_pairs if lift[p] and lift[q])
    print(f'pairs (U, W) that lift to a Walsh-zero space: {sum(lift.values())} of {len(prs)}; complementary pairs with '
          f'both lifting: {nl}')
    results = []
    for idx, (p, q) in enumerate(comp_pairs):
        for (u1, w1), (u2, w2) in ((p, q), (q, p)):
            ub = list(u1) + list(u2)
            wb = basis_of(w1) + basis_of(w2)
            c = adapted_config(coeffs, n, ub, wb)
            ok, why = check_config(c, m)
            assert ok, why
            c = normalize_w2(c, m, y_order(m))
            ok, why = check_config(c, m)
            assert ok, why
            fs = first_side(c, m)
            a1zero = all(fs[j][k] & ((1 << m) - 1) == 0 for j in range(m) for k in range(m))
            enc = Encoder(m, fs, jzero=False)
            t1 = time.time()
            sat_free, model = solve_cms(enc)
            t_free = time.time() - t1
            found_ok = None
            if sat_free:
                cfound = enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)])
                found_ok = check_config(cfound, m)[0]
            asm = enc.assumptions_for(enc.values_of(c))
            sat_true, _ = solve_cms(enc, asm)
            enc2 = Encoder(m, fs, jzero=False, siderad=2)          # the strongest set of extras, same true values
            sat_true2, _ = solve_cms(enc2, enc2.assumptions_for(enc2.values_of(c)))
            sat_true = sat_true and sat_true2
            row = dict(pair=idx, lifts=bool(lift[(u1, w1)] and lift[(u2, w2)]), A1_zero=a1zero,
                       sat_free=sat_free, found_checks=found_ok, sat_with_true_second_side=sat_true,
                       seconds=round(t_free, 3), vars=enc.nv, clauses=len(enc.clauses), xors=len(enc.xors))
            if enumerate_all:
                sols = solve_cms(enc, count=True)
                row['solutions'] = len(sols)
                truth = sorted(asm)
                row['true_among'] = any(sorted(s) == truth for s in sols)
                bad = 0
                for s in sols:
                    if not check_config(enc.decode(s), m)[0]:
                        bad += 1
                row['solutions_failing_check'] = bad
            results.append(row)
            print(json.dumps(row))
    assert all(r['sat_free'] and r['found_checks'] and r['sat_with_true_second_side'] for r in results)
    print(f'all {len(results)} ordered complementary pairs: SAT, the found completion passes the from-scratch check, '
          f'and the true second side satisfies the clauses ({time.time() - t0:.1f} s)')
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'kim6.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=1)


if __name__ == '__main__':
    main()
