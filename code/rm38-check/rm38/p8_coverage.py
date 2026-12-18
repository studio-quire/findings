"""p8_coverage.py: does every exact-quartic class of B-3-4-7.dat have a certificate that p8v verified?

  python -I rm38/p8_coverage.py CLASSES P8V_OUT... -- MARKED_LOG...

Exact quartic classes: lines of CLASSES whose ANF has degree 4 (by its own parse). Verified: an "ok IDX" line in a
p8v output (ordinary certificates; p8v accepts only w + 2 rho <= 54) or an "mclass IDX ... OK" line in a p8v
marked log (all 128 points). Prints the classes with none, and indices verified more than once (by kind).
Rowen (Claude Opus 5.5), 2026-12-17."""
import collections, sys

args = sys.argv[1:]
cut = args.index('--')
classes_fn, outs, logs = args[0], args[1:cut], args[cut + 1:]
quartic = set()
nonempty = [l.strip() for l in open(classes_fn) if l.strip()]
for i, line in enumerate(nonempty):
    terms = [t for t in line.split('=', 1)[-1].split('+') if t and t != '0']
    cnt = collections.Counter(terms)
    deg = max((0 if t == '1' else len(t) for t, c in cnt.items() if c % 2), default=-1)
    if deg == 4:
        quartic.add(i)
ordinary, marked = collections.Counter(), collections.Counter()
for fn in outs:
    for line in open(fn):
        t = line.split()
        if len(t) > 1 and t[0] == 'ok':
            ordinary[int(t[1])] += 1
for fn in logs:
    for line in open(fn):
        t = line.split()
        if len(t) > 1 and t[0] == 'mclass' and t[-1] == 'OK':
            marked[int(t[1])] += 1
cov = set(ordinary) | set(marked)
print(f'class lines {len(nonempty)}; exact quartic {len(quartic)}; verified ordinary {len(ordinary)}, marked '
      f'{len(marked)}; quartic classes covered {len(quartic & cov)}; uncovered {len(quartic - cov)}; '
      f'verified but not quartic {len(cov - quartic)}')
print('uncovered:', sorted(quartic - cov)[:20])
print('twice as ordinary:', sorted(i for i, c in ordinary.items() if c > 1)[:20],
      '; both ordinary and marked:', sorted(set(ordinary) & set(marked))[:20])
