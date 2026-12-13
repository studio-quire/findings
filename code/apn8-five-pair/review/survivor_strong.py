"""For each survivor: among the blocks A_2|W_1 (2^15, R the isomorphism) meeting the mirror incidence (no component
outside W_2 has a radical vector in U_2), how many also give the 31 first-side forms pairwise disjoint punctured
radicals; and for those, how far the whole 8-space is from APN (number of x != 0 lying in exactly one radical).
Reviewer's own code (claude-fable-5-2). usage: python -I survivor_strong.py SURV_FILE"""
import sys, importlib.util, os
sys.argv_saved = sys.argv[:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'survivor.py')).read().split('\nrecs = ')[0]
ns = {}
exec(src, ns)
forms, comp, mv, par = ns['forms'], ns['comp'], ns['mv'], ns['par']

def mirror_codes(rec):
    F = forms(rec)
    C = [comp(F, b) for b in range(256)]
    need = [(y, [b for b in range(1, 256) if mv(C[b], y << 5) & 31 == 0 and b != y << 5]) for y in range(1, 8)]
    def a2y(a, y):
        m = [0] * 3
        for bit, (i, j) in enumerate([(0, 1), (0, 2), (1, 2)]):
            if a >> bit & 1: m[i] ^= 1 << j; m[j] ^= 1 << i
        return sum(par(m[i] & y) << i for i in range(3))
    T = [[a2y(a, y) for y in range(8)] for a in range(8)]
    out = []
    for code in range(1 << 15):
        a = [(code >> (3 * k)) & 7 for k in range(5)]
        ok = True
        for y, K in need:
            for b in K:
                low = mv(C[b], y << 5) >> 5
                for k in range(5):
                    if b >> k & 1: low ^= T[a[k]][y]
                if low == 0: ok = False; break
            if not ok: break
        if ok: out.append(code)
    return out

recs = [[int(t) for t in l.split()] for l in open(sys.argv[1]) if l.strip()]
for n, rec in enumerate(recs):
    mc = mirror_codes(rec)
    both, best = 0, 0
    for code in mc:
        F = forms(rec, tuple((code >> (3 * k)) & 7 for k in range(5)))
        C = [comp(F, b) for b in range(256)]
        cnt = [sum(1 for b in range(1, 32) if mv(C[b], v) == 0) for v in range(1, 256)]
        if max(cnt) <= 1:
            both += 1
            good = sum(1 for v in range(1, 256) if sum(1 for b in range(1, 256) if mv(C[b], v) == 0) == 1)
            best = max(best, good)
    print(n, 'sid', rec[0], 'lift', rec[4:7], 'mirror blocks', len(mc), 'of which first side radical-disjoint', both,
          'best count of x in exactly one radical (of 255)', best, flush=True)
