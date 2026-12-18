"""Reviewer's third verification of a sample of Prop 8 certificates with rb_cover (own parser, own dual as the
dependencies among evaluation vectors, own bitset search). Fable 5.2, 2026-12-17.
Sample: N random ordinary certificates of certs.txt (seed 20261217), the phase-B ordinary ones with d <= 27, and K
random points of each marked class (those with d <= 27). Compares exact rho and level counts with p8's 'unc'."""
import sys, os, random, re, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from rb_common import parse, deg, tt
N, K = int(sys.argv[1]), int(sys.argv[2])
P8 = 'runs/rm38/p8/'
cls = [l.strip() for l in open('runs/rm38/langevin/B-3-4-7.dat') if l.strip()]
rng = random.Random(20261217)
main = [l.split() for l in open(P8 + 'certs.txt') if ' ordinary ' in l]
pick = rng.sample(main, N) + [l.split() for fn in ('certs_extra.txt', 'certs_high.txt') for l in open(P8 + fn)]
jobs, info = [], {}
def qtt(i, banf):
    g, b = parse(cls[i]), parse(banf)
    assert deg(g) == 4 and deg(b) <= 2
    return tt(g ^ b)
for t in pick:
    i = int(t[1]); f = dict(zip(t[3::2], t[4::2]))
    if int(f['d']) > 27: continue
    q = qtt(i, f['b']); w = bin(q).count('1'); assert w == int(f['w'])
    Z = [x for x in range(128) if not q >> x & 1]
    tag = f'o{i}'
    jobs.append(f'{tag} {len(Z)} ' + ' '.join(map(str, Z)))
    info[tag] = ('ord', w, int(f['d']), int(f['rho']), [int(x) for x in f['unc'].split(',')] if 'unc' in f else None)
for fn in sorted(glob.glob(P8 + 'phaseb/m*.txt')):
    L = open(fn).read().splitlines()
    pool = {}
    for l in L:
        t = l.split()
        if t[0] == 'pool': pool[int(t[2])] = (int(t[4]), t[t.index('b') + 1])
    pts = [l.split() for l in L if l.startswith('mpt ')]
    if not pts or any('none' in t for t in pts): continue
    assert sorted(int(t[3]) for t in pts) == list(range(128)), fn
    for t in rng.sample([t for t in pts if int(t[t.index('d') + 1]) <= 27], K):
        i, p, k = int(t[1]), int(t[3]), int(t[5])
        f = dict(zip(t[4::2], t[5::2]))
        w, banf = pool[k]
        q = qtt(i, banf); assert bin(q).count('1') == w
        inZ = 1 - (q >> p & 1); assert inZ == int(f['inZ'])
        S = [x for x in range(128) if (not q >> x & 1) != (x == p)]
        tag = f'm{i}p{p}'
        jobs.append(f'{tag} {len(S)} ' + ' '.join(map(str, S)))
        info[tag] = ('mark', w, int(f['d']), int(f['rho']), inZ, int(f['bound']))
print(len(jobs), 'instances'); sys.stdout.flush()
out = subprocess.run([os.path.abspath('runs/rm38/review-bundle/rb_cover.exe')], input='\n'.join(jobs) + '\n', capture_output=True, text=True).stdout
nok = 0
for l in out.splitlines():
    t = l.split(); inf = info[t[0]]; d = int(t[2]); lv = [int(x) for x in t[4:]]; rho = len(lv) - 1
    if inf[0] == 'ord':
        _, w, cd, crho, unc = inf
        vunc = [(1 << d) - sum(lv[:j + 1]) for j in range(1, rho + 1)]
        good = t[3] == 'all' and d == cd and rho == crho and w + 2 * rho <= 54 and (unc is None or unc == vunc)
    else:
        _, w, cd, crho, inZ, cb = inf
        bound = w + 1 + 2 * rho if inZ else w - 1 + 2 * rho
        good = t[3] == 'all' and d == cd and rho == crho and bound == cb and bound <= 55
    nok += good
    print(t[0], inf[:4], 'rho', rho, 'OK' if good else 'MISMATCH ' + l)
print(f'{nok} of {len(jobs)} agree')
