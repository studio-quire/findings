"""core.exe (runs/consult/fable1, Fable 5.2's extension solver) on every sampled DDR 5-space of m5_count's output:
does the space lie in an APN space? One line per sample: chain, verdict (UNSAT / SAT / cap / ?), seconds, G5.
  python apn/m5_core_samples.py <chains file> <out> [threads]
Rowen (Claude Opus 5.5), 2026-12-13."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

CORE = os.path.abspath('runs/consult/fable1/core.exe')


def one(item):
    ch, forms = item
    t = time.time()
    # seed 1, no core minimisation; the first solve decides (SAT! is printed if an extension exists)
    p = subprocess.run([CORE] + forms + ['1', '0'], capture_output=True, text=True)
    out = p.stdout
    g5 = next((l.split()[1] for l in out.splitlines() if l.startswith('G5')), '?')
    # 'iter 0' is printed only after the first solve, on the whole set, returned UNSAT; a later cap is on a subset
    v = 'SAT' if 'SAT!' in out else 'UNSAT' if 'iter 0' in out else 'cap' if 'cap' in out else '?'
    return f'{ch} {v} {time.time() - t:.1f} G5 {g5}'


def main():
    src, dst = sys.argv[1], sys.argv[2]
    nt = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    items = []
    for line in open(src):
        a = line.split('|')
        if len(a) >= 3 and a[2].split():
            items.append((a[0].split()[0], a[2].split()))
    with open(dst, 'w') as f, ThreadPoolExecutor(nt) as ex:
        for r in ex.map(one, items):
            print(r, file=f, flush=True)


main()
