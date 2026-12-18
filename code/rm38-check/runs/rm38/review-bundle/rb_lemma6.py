"""Lemma 6's three weight identities checked numerically on real certificates (Fable 5.2, 2026-12-17): for a marked
class's pool compensations b, every point p, both s, random first slices f (any degree) and random cubics a:
  wt(f + t g + a + t b)               = w + 2 wt_Z(f + a)
  wt(... + delta_(p,s)), p in Z       = w + 1 + 2 wt_{Z - p}(f + a)
  wt(... + delta_(p,s)), p not in Z   = w - 1 + 2 dist(u, a | Z + p),  u = f on Z, u(p) = f(p) + 1 + s
so the minimum over cubics a is bounded by the covering radius of the restricted code, as p8v's bounds assume."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from rb_common import parse, tt, deg
cls = [l.strip() for l in open('runs/rm38/langevin/B-3-4-7.dat') if l.strip()]
rng = random.Random(6); n = 0
M3 = [m for m in range(128) if bin(m).count('1') <= 3]
pc = lambda v: bin(v).count('1')
for idx in (67967, 68381):
    g = tt(parse(cls[idx]))
    for l in open(f'runs/rm38/p8/phaseb/m{idx}.txt'):
        t = l.split()
        if t[0] != 'pool' or int(t[2]) % 5: continue
        b = tt(parse(t[t.index('b') + 1])); q = g ^ b; w = pc(q); assert w == int(t[4])
        Z = ~q & (1 << 128) - 1
        for _ in range(20):
            f = rng.getrandbits(128)
            a = tt({m for m in M3 if rng.random() < .5})
            s0, s1 = f ^ a, f ^ g ^ a ^ b            # the two corrected slices of F + C, C = a + t b
            assert pc(s0) + pc(s1) == w + 2 * pc((f ^ a) & Z); n += 1
            for p in range(128):
                for s in (0, 1):
                    tot = pc(s0 ^ (1 << p if s == 0 else 0)) + pc(s1 ^ (1 << p if s == 1 else 0))
                    if Z >> p & 1:
                        assert tot == w + 1 + 2 * pc((f ^ a) & Z & ~(1 << p))
                    else:
                        u = (f & Z) | ((((f >> p) & 1) ^ 1 ^ s) << p)
                        assert tot == w - 1 + 2 * pc((u ^ a) & (Z | 1 << p))
                    n += 1
print('identities held in', n, 'cases')
