"""Rowen's first sides for (4,4,0) (runs/shittu/p440/sides.txt, apn/shittu440_sides.py) against the second agent's
(runs/shittu/p440sat/sides_m4.txt, apn/p440sat_sides.cpp), both ways, with the agent's own isomorphism test; then the
valid P of each side (shittu440g.exe list, no orbits) against the agent's pscan counts.
    runs/venv/Scripts/python.exe apn/shittu440_cmp_sides.py        (from the gleaner root; about a minute)
2026-12-11: every one of the 18 in exactly one class, all 18 distinct, |Aut| equal; valid P equal on all 18 (9,317,631).
Rowen (Claude Opus 5.5), 2026-12-11."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, 'apn'))
import p440sat_sides_check as A
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
mine = []
for line in open(os.path.join(ROOT, 'runs', 'shittu', 'p440', 'sides.txt')):
    t = line.split()
    fs = []
    for j in range(4):
        a, c = int(t[4 + j]), int(t[8 + j])
        M = [[0] * 4 for _ in range(4)]
        for m, (p, q) in enumerate(PAIRS):
            if a >> m & 1:
                M[p][q] = M[q][p] = 1
        fs.append([sum(M[k][l] << l for l in range(4)) | sum(((c >> (4 * k + n)) & 1) << (4 + n) for n in range(4))
                   for k in range(4)])
    mine.append(dict(kind=t[0], id=int(t[1]), stab=int(t[2]), ulin=int(t[3]), fs=fs))
hits = A.classify_list([s['fs'] for s in mine], 4, 'mine')
aut = {s['id']: s['aut'] for s in A.load_sides(4)}
print()
for s, h in zip(mine, hits):
    print(f"mine {s['kind']} {s['id']} (stab {s['stab']}, u linear {s['ulin']}) -> agent's class {h}, its |Aut| {[aut[x] for x in h]}")
flat = [x for h in hits for x in h]
print('each of mine in exactly one class:', all(len(h) == 1 for h in hits))
print('distinct classes hit:', len(set(flat)), 'of', len(mine))
print('stabiliser orders agree:', all(len(h) == 1 and aut[h[0]] == s['stab'] for s, h in zip(mine, hits)))
need = {0, 1, 2, 3, 4, 5, 6, 7, 8, 16, 21, 25, 28, 32, 18, 26, 27, 34}
print("the agent's 18 classes without a common right radical, each hit once:", sorted(set(flat)) == sorted(need) and len(flat) == 18)

# valid P per first side: mine (shittu440g.exe list, no orbits: the sum over pieces) against the agent's pscan
import subprocess
env = {k: v for k, v in os.environ.items() if k != 'P440_ORBITS'}
theirs = {}
for line in open(os.path.join(ROOT, 'runs', 'shittu', 'p440sat', 'pscan_classes.txt')):
    t = line.replace(':', ' ').split()
    theirs[int(t[1])] = int(t[4])
same = 0
for i, (s, h) in enumerate(zip(mine, hits)):
    o = subprocess.run([os.path.join(ROOT, 'runs', 'bin', 'shittu440g.exe'), 'list', str(i)], cwd=ROOT, env=env,
                       capture_output=True, text=True, check=True).stdout
    n = sum(int(l.split()[2]) for l in o.splitlines() if l.strip())
    ok = n == theirs[h[0]]
    same += ok
    print(f"side {i} ({s['kind']} {s['id']}): mine {n} valid P, agent's class {h[0]}: {theirs[h[0]]}  {'same' if ok else 'DIFFERENT'}")
print(f'valid P equal on {same} of {len(mine)} sides; totals {sum(theirs.values())} (agent)')
