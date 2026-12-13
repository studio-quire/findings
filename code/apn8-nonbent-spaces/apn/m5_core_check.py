"""An independent decider on the 5-spaces search B decided: core.exe (runs/consult/fable1, a search for a linear map
from the span of the isotropic planes to F_2^3, a different algorithm from the A6 test of all three searches'
deciders) on the 200 kept 5-spaces with the most planes inside A6 (the nearest misses) and 1,800 others at random.
A capped run is retried from other forced points (a radical point with 7 isotropic planes through it).
  python apn/m5_core_check.py runs/m5b runs/m5/core_check.txt [threads]
Rowen (Claude Opus 5.5), 2026-12-13."""
import os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

CORE = os.path.abspath('runs/consult/fable1/core.exe')


def kernel(rows):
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
    piv = sum(1 << c for c in pc); out = []
    for f in range(8):
        if not piv >> f & 1:
            x = 1 << f
            for k in range(rank):
                if r[k] >> f & 1:
                    x |= 1 << pc[k]
            out.append(x)
    return out


def radpoints(forms):
    pts = []
    for c in range(1, 32):
        f = 0
        for i in range(5):
            if c >> i & 1:
                f ^= forms[i]
        kb = kernel([(f >> (8 * k)) & 255 for k in range(8)])
        if kb:
            pts.append(kb[0])
    return pts


def one(item):
    tag, hexes = item
    forms = [int(h, 16) for h in hexes]
    tries = [-1] + radpoints(forms)[:4]
    for a0 in tries:
        out = subprocess.run([CORE] + hexes + ['1', '0', str(a0)], capture_output=True, text=True).stdout
        if 'SAT!' in out:
            return f'{tag} SAT a0 {a0}'
        if 'iter 0' in out:
            return f'{tag} UNSAT a0 {a0}'
    return f'{tag} UNDECIDED'


def main():
    src, dst = sys.argv[1], sys.argv[2]
    nt = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    allw = []
    for r in range(417):
        ws = [l.split() for l in open(f'{src}/l5/r{r:03d}.txt') if l.startswith('W ')]
        ds = [l.split() for l in open(f'{src}/dec/d{r:03d}.txt') if l.strip() and l.split()[0].isdigit()]
        assert len(ws) == len(ds), (r, len(ws), len(ds))
        for i, (w, d) in enumerate(zip(ws, ds)):
            assert int(d[0]) == i
            allw.append((int(d[3]), f'r{r:03d}.{i}', w[1:6]))
    allw.sort(key=lambda t: -t[0])
    top = allw[:200]
    rest = allw[200:]
    random.Random(13).shuffle(rest)
    items = [(f'{t} planes {p}', h) for p, t, h in top + rest[:1800]]
    print(f'{len(allw)} kept 5-spaces; most planes {allw[0][0]}; checking {len(items)}', flush=True)
    with open(dst, 'w') as f, ThreadPoolExecutor(nt) as ex:
        for res in ex.map(one, items):
            print(res, file=f, flush=True)


main()
