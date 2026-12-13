"""Pilot experiment: per-P instances for one first side (apn/shittu440-second.md).  Claude Opus 5.5, 2026-12-11.

    runs/venv/Scripts/python.exe apn/p440sat_pexp.py NAME PFILE COUNT MODE [seed]
MODE: plain | radrows | incr (one solver, P by assumptions, learned clauses kept)
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import first_side
from p440sat_encode import Encoder
from p440sat_known8 import known_configs

PK = [(4, 5), (4, 6), (4, 7), (5, 6), (5, 7), (6, 7)]


def pdict(P):
    return {(j, k, l): (P >> (6 * j + t)) & 1 for j in range(4) for t, (k, l) in enumerate(PK)}


def main():
    name, pfile, count, mode = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    c = dict(known_configs())[name]
    fs = first_side(c, 4)
    Ps = [int(t, 16) for t in open(pfile).read().split()]
    rng = random.Random(seed)
    sample = rng.sample(Ps, count)
    import pycryptosat
    if mode == 'incr':
        enc = Encoder(4, fs)
        s = pycryptosat.Solver(threads=1)
        for cl in enc.clauses:
            s.add_clause(cl)
        for vs, rhs in enc.xors:
            s.add_xor_clause(vs, bool(rhs))
        tot = 0
        for i, P in enumerate(sample):
            asm = enc.assumptions_for(pdict(P))
            t0 = time.time()
            sat, _ = s.solve(asm)
            dt = time.time() - t0
            tot += dt
            print(f'{i} P={P:06x} {sat} {dt:.2f}s cum {tot:.1f}s', flush=True)
        return
    tot = 0
    for i, P in enumerate(sample):
        enc = Encoder(4, fs, fixed=pdict(P), radrows=(mode == 'radrows'))
        s = pycryptosat.Solver(threads=1)
        for cl in enc.clauses:
            s.add_clause(cl)
        for vs, rhs in enc.xors:
            s.add_xor_clause(vs, bool(rhs))
        t0 = time.time()
        sat, _ = s.solve()
        dt = time.time() - t0
        tot += dt
        print(f'{i} P={P:06x} {sat} {dt:.2f}s cum {tot:.1f}s rad {len(getattr(enc, "radpoints", []))}', flush=True)


if __name__ == '__main__':
    main()
