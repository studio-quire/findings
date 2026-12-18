"""p8_pilot_read.py: tally p8's pilot output: per (w, d) bucket, how often a sampled compensation gives
w + 2 rho(C_Z) <= 54, its time, and per class which buckets succeed. Rowen (Claude Opus 5.5), 2026-12-17."""
import sys, re, collections
fn = sys.argv[1]
classes = []
cur = None
for line in open(fn):
    m = re.match(r'class (\d+) nl2 (\d+) scan ([\d.]+)s', line)
    if m:
        cur = {'idx': int(m.group(1)), 'nl2': int(m.group(2)), 'cands': []}
        classes.append(cur)
        continue
    m = re.match(r'\s+cand w (\d+) d (\d+) rho (-?\d+) w\+2rho (-?\d+) ok (\d) t ([\d.]+)s', line)
    if m:
        w, d, rho, s, ok, t = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), float(m.group(6))
        cur['cands'].append((w, d, rho, s, ok, t))
print('classes', len(classes), 'nl2 distribution', sorted(collections.Counter(c['nl2'] for c in classes).items()))
B = collections.defaultdict(lambda: [0, 0, 0.0, collections.Counter()])
for c in classes:
    for (w, d, rho, s, ok, t) in c['cands']:
        b = B[(w, d)]
        b[0] += 1
        b[1] += (s <= 54 and rho >= 0)
        b[2] += t
        b[3][rho] += 1
print('bucket   n  ok  rate   mean-t   rho histogram')
for (w, d) in sorted(B):
    n, ok, t, h = B[(w, d)]
    print(f'w{w:2d} d{d:2d} {n:4d} {ok:4d} {ok/n:5.2f} {t/n:8.3f}  {dict(sorted(h.items()))}')
# per class: does any sampled candidate succeed; which weights
none = [c for c in classes if not any(s <= 54 and rho >= 0 for (w, d, rho, s, ok, t) in c['cands'])]
print('classes with no success among samples:', len(none), [(c['idx'], c['nl2']) for c in none])
for W in (46, 44, 42, 40, 38, 36):
    k = sum(1 for c in classes if any(w == W and s <= 54 and rho >= 0 for (w, d, rho, s, ok, t) in c['cands']))
    have = sum(1 for c in classes if any(w == W for (w, d, rho, s, ok, t) in c['cands']))
    print(f'weight {W}: classes with a success {k} of {have} with samples there')
bad = [(c['idx'], x) for c in classes for x in c['cands'] if x[4] != 1]
print('dual check failures:', bad[:5])
