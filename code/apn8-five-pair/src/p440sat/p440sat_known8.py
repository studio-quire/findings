"""Dimension-8 controls for the p440sat encoder: the twelve known quadratic APN functions with a 4-dimensional pair.

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

Data: the DATA block of runs/mail/pairs_check.py (read as data, not imported).  Each function has one pair (U, W)
with Lemma 3.2's incidence, so it is a satisfiable instance of everything except the second pair.  For each one this
script builds the adapted configuration (U, W first, standard complements second), checks it from scratch, and asks
the encoder with the second-pair clauses switched off (APN + the U_1 rows) for a completion of its first side:
freely (must be SAT, and the completion found must pass the from-scratch check) and with the true remaining entries
pinned (must be SAT: the clauses admit the real function).

    runs/venv/Scripts/python.exe apn/p440sat_known8.py [names...]
"""
import ast
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import pairs, rank, adapted_config, check_config, first_side

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, 'runs', 'mail', 'pairs_check.py')
OUT = os.path.join(ROOT, 'runs', 'shittu', 'p440sat')


def load_known():
    src = open(DATA_FILE, encoding='utf-8').read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.Assign) and node.targets[0].id == 'DATA':
            data = ast.literal_eval(node.value)
            break
    out = []
    for name, u, w, lifts, c in data:
        cb = bytes.fromhex(c)
        coeffs = {kl: cb[i] for i, kl in enumerate(pairs(8))}
        out.append((name, list(bytes.fromhex(u)), list(bytes.fromhex(w)), coeffs))
    return out


def complete_basis(b, n):
    out = list(b)
    for i in range(n):
        if rank(out + [1 << i]) > len(out):
            out.append(1 << i)
    return out


def known_configs():
    """(name, configuration in adapted coordinates) for the twelve functions"""
    res = []
    for name, ub, wb, coeffs in load_known():
        c = adapted_config(coeffs, 8, complete_basis(ub, 8), complete_basis(wb, 8))
        ok, why = check_config(c, 4, need_inc2=False)
        assert ok, (name, why)
        res.append((name, c))
    return res


def main():
    from p440sat_encode import Encoder
    from p440sat_kim6 import solve_cms
    want = set(a for a in sys.argv[1:] if not a.startswith('--'))
    results = []
    for name, c in known_configs():
        if want and name not in want:
            continue
        fs = first_side(c, 4)
        if '--pinned-only' in sys.argv:
            enc = Encoder(4, fs, inc2=False, rows=True, amo=False, symbreak=False, siderad=2)
            t0 = time.time()
            sat_true, _ = solve_cms(enc, enc.assumptions_for(enc.values_of(c)))
            row = dict(name=name, siderad=2, sat_true=sat_true, seconds_true=round(time.time() - t0, 2))
            print(json.dumps(row), flush=True)
            results.append(row)
            assert sat_true
            continue
        enc = Encoder(4, fs, inc2=False, rows=True, amo=False, symbreak=False)
        t0 = time.time()
        sat, model = solve_cms(enc)
        t_free = time.time() - t0
        ok = None
        if sat:
            ok = check_config(enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)]), 4, need_inc2=False)[0]
        t0 = time.time()
        sat_true, _ = solve_cms(enc, enc.assumptions_for(enc.values_of(c)))
        row = dict(name=name, sat_free=sat, found_checks=ok, seconds_free=round(t_free, 2), sat_true=sat_true,
                   seconds_true=round(time.time() - t0, 2), vars=enc.nv, clauses=len(enc.clauses), xors=len(enc.xors))
        print(json.dumps(row), flush=True)
        results.append(row)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'known8_pinned.json' if '--pinned-only' in sys.argv else 'known8.json'), 'w',
              encoding='utf-8') as f:
        json.dump(results, f, indent=1)


if __name__ == '__main__':
    main()
