"""Cube runs: a class's instance split by fixing the first k P variables (all 2^k values cover the class).

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_cubes.py m CLASS k results.jsonl secs [VALUES|all|sample:N:seed]
One solver per class with the clauses loaded once; each cube is solved under assumptions (the cube's literals), so what
the solver learns in one cube carries over to the next.  Resumable: cubes already in results.jsonl are skipped.
secs is the solver's overall CPU deadline (CryptoMiniSat's limit counts from its creation, not per call); the run
stops at the first cube left undecided.
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import check_config
from p440sat_run import build
from p440sat_cert import p_vars
from p440sat_sides_check import load_sides


def main():
    m, cls, k, path, secs = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], float(sys.argv[5])
    sel = sys.argv[6] if len(sys.argv) > 6 else 'all'
    if sel == 'all':
        values = list(range(1 << k))
    elif sel.startswith('sample:'):
        _, cnt, seed = sel.split(':')
        values = random.Random(int(seed)).sample(range(1 << k), int(cnt))
    else:
        values = [int(t) for t in sel.split(',')]
    done = set()
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                if r['cls'] == cls and r['k'] == k and r['result'] in ('UNSAT', 'SAT'):
                    done.add(r['value'])
    sides = load_sides(m)
    enc = build(m, sides[cls]['fs'], 1)
    pv = p_vars(enc)
    import pycryptosat
    s = pycryptosat.Solver(threads=1, time_limit=secs)
    for cl in enc.clauses:
        s.add_clause(cl)
    for vs, rhs in enc.xors:
        s.add_xor_clause(vs, bool(rhs))
    for val in values:
        if val in done:
            continue
        asm = [pv[i] if (val >> i) & 1 else -pv[i] for i in range(k)]
        t0 = time.time()
        sat, model = s.solve(asm)
        dt = time.time() - t0
        row = dict(cls=cls, k=k, value=val, seconds=round(dt, 2))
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
        print(json.dumps({a: b for a, b in row.items() if a != 'config'}), flush=True)
        if sat is None:
            break


if __name__ == '__main__':
    main()
