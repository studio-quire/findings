"""Certificates: each instance as a DIMACS CNF (XORs cut into CNF pieces), refuted by CaDiCaL 1.9.5 (PySAT build) with
a binary DRAT proof written to disk, the proof checked by drat-trim (separately built from its public source).

Claude Opus 5.5, 2026-12-11 (apn/shittu440-second.md).

    runs/venv/Scripts/python.exe apn/p440sat_cert.py m CLASS [--siderad N] [--cube k:VALUE] [--keep]
Writes runs/shittu/p440sat/cert/m{m}_c{CLASS}[_k{k}_{VALUE}].{cnf,drat,log}; appends a line to cert/results.jsonl.
A cube k:VALUE fixes the first k P variables (in the encoder's order) to the bits of VALUE by unit clauses, so the
2^k cubes of a class together cover it (no assumption about P is made anywhere else).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_run import build, a_zero
from p440sat_sides_check import load_sides

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'runs', 'shittu', 'p440sat', 'cert')
DRAT_TRIM = os.path.join(ROOT, 'runs', 'shittu', 'p440sat', 'bin', 'drat-trim.exe')


def p_vars(enc):
    m = enc.m
    return [v for (j, k, l), v in sorted(enc.unknown.items()) if j < m and k >= m]


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    m, cls = int(sys.argv[1]), int(sys.argv[2])
    siderad = int(sys.argv[sys.argv.index('--siderad') + 1]) if '--siderad' in sys.argv else 1
    cube = None
    if '--cube' in sys.argv:
        k, val = sys.argv[sys.argv.index('--cube') + 1].split(':')
        cube = (int(k), int(val))
    os.makedirs(DIR, exist_ok=True)
    tag = f'm{m}_c{cls}' + (f'_k{cube[0]}_{cube[1]}' if cube else '')
    cnf_path, drat_path, log_path = (os.path.join(DIR, f'{tag}.{e}') for e in ('cnf', 'drat', 'log'))
    sides = load_sides(m)
    enc = build(m, sides[cls]['fs'], siderad)
    nv, cls_list = enc.cnf()
    if cube:
        pv = p_vars(enc)
        for i in range(cube[0]):
            cls_list.append([pv[i] if (cube[1] >> i) & 1 else -pv[i]])
    with open(cnf_path, 'w', encoding='ascii', newline='\n') as f:
        f.write(f'p cnf {nv} {len(cls_list)}\n')
        for cl in cls_list:
            f.write(' '.join(map(str, cl)) + ' 0\n')
    from pysat.solvers import Solver
    t0 = time.time()
    s = Solver(name='cadical195', bootstrap_with=cls_list, with_proof=True)
    res = s.solve()
    t_solve = time.time() - t0
    row = dict(m=m, cls=cls, cube=cube, siderad=siderad, jzero=a_zero(sides[cls]['fs'], m), vars=nv,
               clauses=len(cls_list), solver='cadical-1.9.5 (pysat)', seconds_solve=round(t_solve, 1))
    if res:
        row['result'] = 'SAT'
    else:
        inner = s.solver
        import pysolvers
        pysolvers.flushpr(inner.prfp)
        inner.prfile.seek(0)
        with open(drat_path, 'wb') as f:
            shutil.copyfileobj(inner.prfile, f)
        row['result'] = 'UNSAT'
        row['proof_bytes'] = os.path.getsize(drat_path)
        t0 = time.time()
        with open(log_path, 'w', encoding='utf-8') as lf:
            r = subprocess.run([DRAT_TRIM, cnf_path, drat_path, '-t', '200000'], stdout=lf, stderr=subprocess.STDOUT)
        row['seconds_check'] = round(time.time() - t0, 1)
        verdict = [l.strip() for l in open(log_path, encoding='utf-8', errors='replace') if l.startswith('s ')]
        row['drat_trim'] = verdict[-1] if verdict else 'no verdict'
        row['cnf_sha256'] = sha(cnf_path)
        if '--keep' not in sys.argv and row['drat_trim'] == 's VERIFIED':
            os.remove(drat_path)
    s.delete()
    with open(os.path.join(DIR, 'results.jsonl'), 'a', encoding='utf-8') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
