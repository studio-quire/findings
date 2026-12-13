"""Pilot timings for the p440sat encoder in dimension 8 (apn/shittu440-second.md).  Claude Opus 5.5, 2026-12-11.

    runs/venv/Scripts/python.exe apn/p440sat_pilot.py NAME MODE [seconds]
NAME: one of the twelve known functions (its pair gives a valid first side).
MODE: free     all unknowns free, second pair on (expected UNSAT: the theorem)
      pinP     P pinned to the function's own P, second pair on
      known    second pair off, the function's own entries pinned except form c_7 (expected SAT)
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import first_side, check_config
from p440sat_encode import Encoder
from p440sat_known8 import known_configs


def main():
    name, mode = sys.argv[1], sys.argv[2]
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    c = dict(known_configs())[name]
    fs = first_side(c, 4)
    if mode == 'known':
        enc = Encoder(4, fs, inc2=False, rows=True, amo=False, symbreak=False)
        vals = {k: v for k, v in enc.values_of(c).items() if k[0] != 7}
    else:
        enc = Encoder(4, fs, inc2=True, rows=True, amo=True, symbreak=True)
        vals = {k: v for k, v in enc.values_of(c).items() if k[0] < 4} if mode == 'pinP' else {}
    asm = enc.assumptions_for(vals)
    print(f'{name} {mode}: vars {enc.nv}, clauses {len(enc.clauses)}, xors {len(enc.xors)}, pinned {len(asm)}',
          flush=True)
    import pycryptosat
    s = pycryptosat.Solver(threads=1, time_limit=secs)
    for cl in enc.clauses:
        s.add_clause(cl)
    for vs, rhs in enc.xors:
        s.add_xor_clause(vs, bool(rhs))
    t0 = time.time()
    sat, model = s.solve(asm)
    dt = time.time() - t0
    print(f'result {sat} in {dt:.1f} s', flush=True)
    if sat:
        cf = enc.decode([v if model[v] else -v for v in range(1, enc.nv + 1)])
        print('check:', check_config(cf, 4, need_inc2=(mode != 'known')))


if __name__ == '__main__':
    main()
