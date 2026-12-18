import re, sys, random
random.seed(5)
rows = {}
cur = None
for line in open(sys.argv[1]):
    m = re.match(r'class (\d+)', line)
    if m: cur = int(m.group(1)); continue
    m = re.match(r'\s+cand w (\d+) d (\d+) rho (-?\d+) .* b (\S+)', line)
    if m: rows.setdefault(int(m.group(1)), []).append((cur, int(m.group(1)), int(m.group(3)), m.group(4), int(m.group(2))))
take = {46: 25, 44: 25, 42: 128, 40: 12, 38: 3}
for w, n in take.items():
    r = rows.get(w, [])
    random.shuffle(r)
    for c in r[:n]: print(c[0], c[1], c[2], c[3])
