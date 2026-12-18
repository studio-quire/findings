"""Reviewer's re-verification of Prop 22: for each of Langevin's ten nontrivial cubic classes, one compensation from
runs/rm38/p22 that p22 reports at w + 2R = 56, rechecked with rb_cover (own dual, own search). Fable 5.2, 2026-12-17."""
import sys, re, glob, subprocess
B2 = [m for m in range(128) if bin(m).count('1') <= 2]
def tt_masks(ms):
    return [sum(1 for m in ms if x & m == m) & 1 for x in range(128)]
def digits(s):
    out = set()
    for t in s.split('+'):
        out ^= {sum(1 << (int(c) - 1) for c in t)}
    return out
reps = {}
for l in open('runs/rm38/langevin/rep-2-3-7.txt'):
    if l.startswith('hdr='): reps[len(reps)] = l.strip()[4:]
jobs, info = [], {}
for i in range(2, 12):
    best = None
    for w in (40, 44):
        L = open(f'runs/rm38/p22/class{i:02d}-w{w}.txt').read().splitlines()
        assert L[0].split()[2] == reps[i], (L[0], reps[i])
        for l in L:
            m = re.match(r'\s+b=([0-9a-f]+) w=(\d+) \|Z\|=(\d+) d=(\d+) .*?;(.*) -> even radius (\d+), w\+2R = (\d+), min even ball count (\d+)', l)
            if m and int(m.group(7)) == 56 and best is None:
                best = (int(m.group(1), 16), int(m.group(2)), int(m.group(4)), int(m.group(6)), [int(x) for x in re.findall(r'uncovered (\d+)', m.group(5))])
    assert best, i
    gray, w, d, R, unc = best
    ms = digits(reps[i]) ^ {B2[z] for z in range(29) if gray >> z & 1}
    assert max(bin(m).count('1') for m in ms) == 3
    q = tt_masks(ms)
    assert sum(q) == w
    Z = [x for x in range(128) if not q[x]]
    jobs.append(f'c{i} {len(Z)} ' + ' '.join(map(str, Z)))
    info[f'c{i}'] = (w, d, R, unc)
out = subprocess.run([__import__('os').path.abspath('runs/rm38/review-bundle/rb_cover.exe')], input='\n'.join(jobs) + '\n', capture_output=True, text=True).stdout
print(out)
ok = True
for l in out.splitlines():
    t = l.split(); w, d, R, unc = info[t[0]]
    lv = [int(x) for x in t[4:]]
    even_r = max(j for j in range(len(lv)) if j % 2 == 0)
    # even syndromes = those at even levels (the all-ones word on Z is in the dual), half of all syndromes
    half = sum(lv[0::2]) == 1 << (int(t[2]) - 1)
    myunc = [(1 << (d - 1)) - sum(lv[0:r + 1:2]) for r in range(2, R + 1, 2)]
    good = t[3] == 'all' and int(t[2]) == d and even_r == R and w + 2 * R == 56 and half and myunc == unc
    ok &= good
    print(t[0], 'w', w, 'd', d, 'even radius', even_r, 'uncovered-even counts match p22:', myunc == unc, 'OK' if good else 'MISMATCH')
print('ALL TEN CLASSES OK' if ok and len(out.splitlines()) == 10 else 'PROBLEM')
