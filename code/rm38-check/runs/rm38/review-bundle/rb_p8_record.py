"""Reviewer's recount of the Prop 8 record from the files (Fable 5.2, 2026-12-17). Own parser; no rm38/ code.
For every exact-quartic line of B-3-4-7.dat: is there (a) an ordinary certificate (cert line in certs.txt,
certs_extra.txt, certs_high.txt or certs_32.txt) with a p8v 'ok' line for the same class with the same w, d, rho,
w + 2 rho <= 54, level counts summing to 2^d with rho + 1 positive levels, and equal to the certificate's 'unc'
counts where it has them; or (b) a marked file whose p8v log says all 128 points verified."""
import sys, glob, re, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from rb_common import parse, deg
P8 = 'runs/rm38/p8/'
cls = [l.strip() for l in open('runs/rm38/langevin/B-3-4-7.dat') if l.strip()]
raw = sum(1 for _ in open('runs/rm38/langevin/B-3-4-7.dat'))
P = [parse(l) for l in cls]
degs = collections.Counter(deg(p) for p in P)
print('B-3-4-7.dat lines', raw, 'nonempty', len(cls), 'by degree', sorted(degs.items()), 'distinct', len({frozenset(p) for p in P}),
      'min term degree', min(min(bin(m).count('1') for m in p) for p in P if p))
quartic = [i for i, p in enumerate(P) if deg(p) == 4]
print('exact quartics', len(quartic), '; others at lines', [i for i, p in enumerate(P) if deg(p) != 4])
certs = collections.defaultdict(list); kinds = collections.Counter(); main_kind = {}
for fn in ['certs.txt', 'certs_extra.txt', 'certs_high.txt', 'certs_32.txt']:
    for l in open(P8 + fn):
        t = l.split()
        if not t or t[0] != 'cert': continue
        i = int(t[1])
        if fn == 'certs.txt':
            assert i not in main_kind; main_kind[i] = t[2]; kinds[t[2]] += 1
        if t[2] == 'ordinary':
            f = dict(zip(t[3::2], t[4::2]))
            b = parse(f['b']); assert deg(b) <= 2, l
            certs[i].append((int(f['w']), int(f['d']), int(f['rho']), [int(x) for x in f['unc'].split(',')] if 'unc' in f else None, fn))
print('certs.txt: lines for', len(main_kind), 'classes; kinds', dict(kinds), '; equals the quartic set:', sorted(main_kind) == quartic)
print('  ordinary by (w,d,rho):', sorted(collections.Counter(c[0][:3] for i, c in certs.items() if main_kind.get(i) == 'ordinary').items()))
print('  lemma7:', sorted(i for i, k in main_kind.items() if k == 'lemma7'), ' none:', sorted(i for i, k in main_kind.items() if k == 'none'))
ok = collections.defaultdict(list); bad = []
vfiles = sorted(glob.glob(P8 + 'verify/v*.txt'))
for fn in vfiles:
    for l in open(fn):
        t = l.split()
        if not t: continue
        if t[0] != 'ok' or 'levels' not in t: bad.append((fn, l.strip()[:80])); continue
        f = dict(zip(t[2:10:2], t[3:11:2]))
        ok[int(t[1])].append((int(f['w']), int(f['d']), int(f['rho']), [int(x) for x in t[t.index('levels') + 1:]], os.path.basename(fn)))
print('p8v files', [os.path.basename(f) for f in vfiles], '; ok lines', sum(len(v) for v in ok.values()), '; lines not ok or malformed', len(bad), bad[:5])
marked = {}
for fn in glob.glob('.share/logs/*p8vm-*.log'):
    for l in open(fn):
        m = re.match(r'mclass (\d+) points-verified (\d+) bad (\d+) points-without-exactly-one (\d+) (\w+)', l)
        if m: marked[int(m.group(1))] = (m.group(2), m.group(3), m.group(4), m.group(5)) == ('128', '0', '0', 'OK')
status = collections.Counter(); notyet = []; how = collections.Counter(); lvl_only = 0
for i in quartic:
    good = None
    for (w, d, rho, unc, cfn) in certs.get(i, []):
        for (vw, vd, vrho, lv, vfn) in ok.get(i, []):
            if (vw, vd, vrho) != (w, d, rho): continue
            if w + 2 * rho > 54 or sum(lv) != 1 << d or len(lv) != rho + 1 or min(lv) <= 0: continue
            vunc = [(1 << d) - sum(lv[:j + 1]) for j in range(1, rho + 1)]
            if unc is not None and unc != vunc: continue
            good = (w, d, rho, unc is None)
    if good:
        status['ordinary, p8 and p8v agree'] += 1; how[good[:3]] += 1; lvl_only += good[3]
    elif marked.get(i):
        status['marked, all 128 points verified by p8v'] += 1
    elif i in marked:
        status['marked, NOT verified'] += 1
    else:
        status['no verified certificate (yet)'] += 1; notyet.append(i)
print('STATUS over the', len(quartic), 'exact-quartic classes:', dict(status))
print('  verified ordinary by (w,d,rho):', sorted(how.items()), '; of them compared on (w,d,rho) only (no unc in the cert):', lvl_only)
print('  marked classes:', sorted(marked.items()))
print('  without a verified certificate:', len(notyet), notyet[:20])
dupe = [i for i in ok if len(ok[i]) > 1]
print('  classes with more than one ok line:', len(dupe), dupe[:10], '; ok lines for non-quartic or uncertified classes:', [i for i in ok if i not in certs][:5])
