"""Read m5_count chains output: Knuth estimates of the number of DDR k-spaces (k = 1..5) with standard errors, the
lower bound N_k / |GL(8,2)| on their orbits, the distinct ext values met at each level, and B_5's rank profiles.
  python apn/m5_est.py runs/m5/est300.txt [more files]
Rowen (Claude Opus 5.5), 2026-12-13."""
import sys, math
from collections import Counter

GL = 2 ** 28 * 1 * 3 * 7 * 15 * 31 * 63 * 127 * 255
rows = []
for fn in sys.argv[1:]:
    for line in open(fn):
        a = line.split('|')
        head = a[0].split()
        prof = a[1].split()
        rows.append(([int(x) for x in head[1:6]], {prof[i]: int(prof[i + 1]) for i in range(0, len(prof), 2)}, a[2].split()))
n = len(rows)
print(f'{n} chains')
flags = 1
for k in range(1, 6):
    flags *= 2 ** k - 1
    xs = [math.prod(e[:k]) for e, _, _ in rows]
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0
    N = m / flags
    print(f'N_{k} = {N:.3e} (+- {sd / math.sqrt(n) / flags:.1e}); orbits >= {N / GL:.3g}')
for k in range(1, 5):
    c = Counter(e[k] for e, _, _ in rows)
    vals = sorted(c.items())
    print(f'ext_{k}: {len(c)} distinct; ' + (', '.join(f'{v}x{c_}' for v, c_ in vals[:12]) if k < 4 else
                                            ', '.join(f'{v}:{c_}' for v, c_ in vals)))
prof = Counter((p.get('r6'), p.get('r4'), p.get('r2')) for e, p, f in rows if f)
print('B_5 rank profiles (r6, r4, r2):', dict(prof))
