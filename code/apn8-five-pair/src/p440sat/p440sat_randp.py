"""Pilot timing: per-P instances (P fixed by assumptions) for random P passing the first-side test of a class.

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_randp.py CLASS COUNT SECONDS
P are drawn (seed 7) from runs/shittu/p440sat/pscan_c{CLASS}.txt (written by p440sat_pscan.exe with an output file);
each gets a fresh CryptoMiniSat with that time limit.
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_run import build
from p440sat_cert import p_vars
from p440sat_sides_check import load_sides

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    import pycryptosat
    cls, n, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    sides = load_sides(4)
    enc = build(4, sides[cls]['fs'], 1)
    pv = p_vars(enc)
    Ps = [int(t, 16) for t in open(os.path.join(ROOT, 'runs', 'shittu', 'p440sat', f'pscan_c{cls}.txt')).read().split()]
    for P in random.Random(7).sample(Ps, n):
        s = pycryptosat.Solver(threads=1, time_limit=secs)
        for cl in enc.clauses:
            s.add_clause(cl)
        for vs, rhs in enc.xors:
            s.add_xor_clause(vs, bool(rhs))
        asm = [pv[i] if (P >> i) & 1 else -pv[i] for i in range(24)]
        t0 = time.time()
        sat, _ = s.solve(asm)
        print(f'class {cls} P={P:06x}: {sat} {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
