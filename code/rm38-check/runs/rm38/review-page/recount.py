# Independent recount of Prop 8 coverage from the bundle's files (review of the page and letter, Fable 5.2, 2026-12-17)
import sys, re, glob, collections
cls_fn, bundle, unz = sys.argv[1], sys.argv[2], sys.argv[3]
def deg(line):
    s = line.strip().split('=',1)[1]
    c = collections.Counter(t for t in s.split('+') if t)
    return max((0 if t=='1' else len(set(t)) for t,k in c.items() if k%2 and t!='0'), default=-1)
lines = [l for l in open(cls_fn) if l.strip()]
degs = [deg(l) for l in lines]
print('classes', len(lines), 'by degree', sorted(collections.Counter(degs).items()))
quartic = {i for i,d in enumerate(degs) if d==4}
print('non-quartic indices', sorted(set(range(len(lines)))-quartic))
def certs(fn):
    out = {}
    for l in open(fn):
        t = l.split()
        if len(t)>3 and t[0]=='cert' and t[2]=='ordinary':
            kv = dict(zip(t[3::2], t[4::2]))
            i = int(t[1]); assert i not in out
            out[i] = (int(kv['w']), int(kv['d']), int(kv['rho']), kv.get('unc'), kv['b'])
    return out
def oks(fns):
    out = {}
    for fn in fns:
        for l in open(fn):
            t = l.split()
            if not t: continue
            if t[0] != 'ok': print('non-ok line', fn, l.strip()[:80]); continue
            i = int(t[1]); assert i not in out, i
            j = t.index('levels')
            out[i] = (int(t[3]), int(t[5]), int(t[7]), int(t[9]), [int(x) for x in t[j+1:]])
    return out
p8 = bundle + '/runs/rm38/p8/'
C = certs(unz + '/certs.txt'); n_main = len(C)
for f in ['certs_extra.txt','certs_high.txt','certs_32.txt']:
    c = certs(p8+f); assert not set(c)&set(C); C.update(c)
V = oks(sorted(glob.glob(unz + '/v[0-7].txt')) + [p8+'verify/'+f for f in ['v_extra.txt','v_high.txt','v_32.txt']])
print('ordinary certs', len(C), '(main', n_main, ') verified lines', len(V), 'same index sets', set(C)==set(V))
bad = nolev = 0
for i,(w,d,rho,unc,b) in C.items():
    vw,vd,vr,vs,lev = V[i]
    ok = (w,d,rho)==(vw,vd,vr) and vs==w+2*rho and vs<=54 and sum(lev)==2**d and len(lev)==rho+1 and lev[-1]>0
    if unc:
        u = [int(x) for x in unc.split(',')]
        acc = lev[0]; exp = []
        for x in lev[1:]:
            acc += x; exp.append(2**d-acc)
        ok = ok and u==exp
    else: nolev += 1
    bad += not ok
print('disagreements', bad, 'without level counts in cert', nolev)
print('d histogram', sorted(collections.Counter(v[1] for v in C.values()).items()))
print('d>=27:', sorted((i,v[1]) for i,v in C.items() if v[1]>=27))
print('(w,d,rho) histogram', sorted(collections.Counter(v[:3] for v in C.values()).items()))
M = {}
for fn in sorted(glob.glob(p8+'phaseb/m*.txt')):
    pools, pts = {}, {}
    for l in open(fn):
        t = l.split()
        if t and t[0]=='pool': pools[int(t[2])] = (int(t[4]), int(t[6]), int(t[8]))
        if t and t[0]=='mpt':
            kv = dict(zip(t[2::2], t[3::2])); p = int(kv['p']); assert p not in pts
            if 'pool' not in kv: continue
            w = pools[int(kv['pool'])][0]; inz = int(kv['inZ']); rho = int(kv['rho'])
            b = w+1+2*rho if inz else w-1+2*rho
            assert b == int(kv['bound']), (fn, l)
            pts[p] = b
    c = int(re.search(r'm(\d+)\.txt', fn).group(1))
    if pts: M[c] = pts; print('marked file', c, 'points', len(pts), 'all 0..127', set(pts)==set(range(128)), 'max bound', max(pts.values()))
full = {c for c,p in M.items() if set(p)==set(range(128)) and max(p.values())<=55}
print('fully marked', sorted(full), 'overlap with ordinary', sorted(full & set(C)))
cov = set(C) | full
print('quartic', len(quartic), 'covered', len(quartic & cov), 'uncovered', sorted(quartic-cov), 'covered non-quartic', sorted(cov-quartic))
