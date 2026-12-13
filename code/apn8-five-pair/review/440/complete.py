"""Is orbits.txt complete? For each side: the (P0, P1, n) pieces the program lists (orbit mode) against the result lines."""
import os, subprocess, sys, time
ROOT = os.getcwd()
exe = os.path.join(ROOT, 'runs', 'bin', 'shittu440g.exe')
res = {}
for line in open('runs/shittu/p440/orbits.txt'):
    assert line.endswith(' .\n') and ' valid ' in line, line
    t = line.split()
    key = (int(t[0]), int(t[1]), int(t[2]))
    assert key not in res, key
    res[key] = (int(t[4]), line)
env = dict(os.environ, P440_ORBITS='1')
bad = 0
for s in range(18):
    t0 = time.time()
    o = subprocess.run([exe, 'list', str(s)], cwd=ROOT, capture_output=True, text=True, check=True, env=env).stdout
    want = {}
    for l in o.splitlines():
        p0, p1, n = map(int, l.split())
        want[(s, p0, p1)] = n
    have = {k: v[0] for k, v in res.items() if k[0] == s}
    miss = set(want) - set(have); extra = set(have) - set(want)
    diff = [k for k in want if k in have and want[k] != have[k]]
    spaces = 0
    for k in have:
        l = res[k][1]
        spaces += sum(int(x.split()[-1]) for x in l.split('|')[1:4])
    print(f'side {s}: listed {len(want)} pieces, {sum(want.values())} P; results {len(have)}; missing {len(miss)} extra {len(extra)} count differs {len(diff)}; spaces {spaces}; {time.time()-t0:.1f}s', flush=True)
    bad += len(miss) + len(extra) + len(diff)
print('problems:', bad)
