import re, glob, os
seen = {}; tot = 0; fails = 0; bad = []
for fn in glob.glob('runs/rm38/p26/out/*.txt'):
    L = open(fn).read().splitlines()
    m = re.match(r'rep (\d) chunk (\d+) P (\d+)\.\.(\d+) pairs (\d+) fails (\d+) probes (\d+)', L[0])
    r, ch, lo, hi, pairs, f = (int(m.group(k)) for k in range(1, 7))
    hist = sum(int(x.split(':')[1]) for x in L[1].split()[2:])
    vals = {int(x.split(':')[0]) for x in L[1].split()[2:]}
    if os.path.basename(fn) != f'rep{r}-chunk{ch:02d}.txt' or lo != ch << 14 or hi != (ch + 1 << 14) - 1 or pairs != 1 << 29 or hist + f != pairs or max(vals) > 37 or L[2].strip() != 'first failures (P:s):':
        bad.append(fn)
    assert (r, ch) not in seen; seen[(r, ch)] = 1; tot += pairs; fails += f
print('files', len(seen), 'complete grid 8 x 64:', sorted(seen) == [(r, c) for r in range(8) for c in range(64)], 'pairs', tot, '= 8 * 2^35:', tot == 8 << 35, 'fails', fails, 'bad files', bad)
print('mtimes', min(os.path.getmtime(f) for f in glob.glob('runs/rm38/p26/out/*.txt')), max(os.path.getmtime(f) for f in glob.glob('runs/rm38/p26/out/*.txt')))
