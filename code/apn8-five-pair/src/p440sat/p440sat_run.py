"""Run the completion problem for first-side classes and record results; resumable.

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_run.py m results.jsonl secs CLASS[,CLASS...] [--siderad N] [--cube BITS]
For each class (representative from runs/shittu/p440sat/sides_m{m}.txt): first side fixed, P and the second side free,
J = 0 when the class has A_1 = 0 (see the encoder's docstring), u_2 symmetry breaking, side-radical extras at level N
(default 1).  A SAT answer is decoded and checked from scratch (APN and both incidences) before it is recorded.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import check_config
from p440sat_encode import Encoder
from p440sat_sides_check import load_sides


def a_zero(fs, m):
    return all(fs[j][k] & ((1 << m) - 1) == 0 for j in range(m) for k in range(m))


def build(m, fs, siderad=1):
    return Encoder(m, fs, inc2=True, rows=True, amo=True, symbreak=True, jzero=a_zero(fs, m), siderad=siderad)


def solve_cms(enc, secs=None, assumptions=()):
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


def done_set(path):
    out = set()
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                if r['result'] in ('UNSAT', 'SAT'):
                    out.add(r['cls'])
    return out


def main():
    m, path, secs = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    classes = [int(t) for t in sys.argv[4].split(',')]
    siderad = int(sys.argv[sys.argv.index('--siderad') + 1]) if '--siderad' in sys.argv else 1
    sides = load_sides(m)
    done = done_set(path)
    for i in classes:
        if i in done:
            continue
        fs = sides[i]['fs']
        t0 = time.time()
        enc = build(m, fs, siderad)
        tb = time.time() - t0
        sat, model, dt = solve_cms(enc, secs)
        row = dict(cls=i, m=m, jzero=a_zero(fs, m), siderad=siderad, solver='cryptominisat5.17', seconds=round(dt, 2),
                   build=round(tb, 1), vars=enc.nv, clauses=len(enc.clauses), xors=len(enc.xors))
        if sat is None:
            row['result'] = 'UNKNOWN'
        elif sat:
            cf = enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)])
            row['result'] = 'SAT'
            row['check'] = check_config(cf, m)[1]
            row['config'] = [list(f) for f in cf]
        else:
            row['result'] = 'UNSAT'
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(row) + '\n')
        print(json.dumps({k: v for k, v in row.items() if k != 'config'}), flush=True)


if __name__ == '__main__':
    main()
