"""The case analysis of the general argument (README.md, "The general argument"), by exact arithmetic for m = 4..20
(the lists grow as 2^(m-4): keep the range there; the README's text covers every m >= 7):
a balanced f on F_2^(2m) with every |W_f| <= K = 2^m + 4. Uses only the relations derived there:
 (E) sum T = (2^(m+1) - 8) wt(Q) + 2^(2m) + (D0 + D1)/8       (B) sum T <= 2^(2m + r), r = half the polar rank of Q
 (S) sum T = 2^(m+1) (2^(2m-2) - z - 2w)                       (U) |supp u| = (2^(4m-1) - (2^(m+4) - 64) wt - D0) / 2^(2m+1)
 (R') |supp vR| = 2^(2m-2) - |supp u| + z                       (R) |supp vR| <= 4 + (2 + 2^(3-m)) (z + 2w) - z
where D0, D1 are sums of per-position deficits (W(a,0) below its class maximum, T(a) - 4 away from +-2^m), the zero
W(0,0) = 0 gives D0 >= 2^(2m) at a Q = 0 position, z is even and not 2, z in {4, 6} forces L(z) positions of Q = 0
below the maximum (generalized Lemma 5), and z = 0 with lambda = 0 makes w odd and, by the parity device (P) of the
note's second proof, puts at least 2^(2m-3) - 2^(m-2) values of T strictly between their extremes (X_0 + X_1 is odd
there, and the two extremes +-2^(m-4) of X_j have the same parity for every m >= 4).
With --pairing, z = 0 is closed instead by Rowen's first route: every position pairs (all counts on the c = 0 side
even), and an even w with 0 < w < 2^(m-1) is removed by the bent-distance parity; that leaves [1]'s last case at m = 4.
Prints, for each m, the cases left standing.
Rowen (Claude Opus 5.5), 2026-12-15; the device added 2026-12-16, after Gemini 4 Carbon's review found that it
works at m = 4 too."""
from fractions import Fraction as F
import sys

PAIRING = '--pairing' in sys.argv

def units(m):
    M = 2 ** m
    q0 = [(f'W0={16*k}', M * M - (16 * k) ** 2) for k in range(M // 16) ]          # |W| = 16k < 2^m, Q = 0
    q1 = [(f'W1={8+16*k}', (M - 8) ** 2 - (8 + 16 * k) ** 2) for k in range((M - 8) // 16)]  # |W| = 8+16k < 2^m - 8
    t1 = [(f'T-4={16*k}', M * M - (16 * k) ** 2) for k in range(M // 16)]           # |T - 4| = 16k < 2^m
    return q0, q1, t1

def lemma5_count(m, z):
    # positions a with p(a) = 0 and H uL(a) = +-4 (generalized Lemma 5), each forcing a Q = 0 value below 2^m
    return F(2 ** (2 * m - 2) * z + 2 ** (m - 1) * (2 * z - z * z), 32)

def run(m, verbose=False):
    n, M = 2 * m, 2 ** m
    left = []
    # polar rank: r = 0 .. m-1 (Q on F_2^(n-1), polar rank <= n - 2)
    for r in range(0, m):
        wts = [0, 2 ** (n - 2)] if r == 0 else [2 ** (n - 2) - 2 ** (n - 2 - r), 2 ** (n - 2), 2 ** (n - 2) + 2 ** (n - 2 - r)]
        for wt in wts:
            lo = (2 ** (m + 1) - 8) * wt + 2 ** n + F(M * M, 8)            # D0 >= 2^(2m), D1 >= 0
            if lo > 2 ** (n + r):
                continue
            if r < m - 1:
                left.append(('polar rank', r, wt)); continue
            # r = m - 1: lambda = 1 iff wt = 2^(n-2)
            lam = 1 if wt == 2 ** (n - 2) else 0
            q0, q1, t1 = units(m)
            # enumerate deficit multisets within budget: z + 2w >= 0 bounds D0 + D1
            cap = (2 ** (n + r) - (2 ** (m + 1) - 8) * wt - 2 ** n) * 8        # D0 + D1 <= cap from (B)
            # budget from (R) + (R') is what makes this finite; enumerate counts by DFS over unit types
            types = [('q0',) + u for u in q0] + [('q1',) + u for u in q1] + [('t',) + u for u in t1]
            types = [t for t in types if t[2] > 0]
            # cheapest first by how far one unit moves the (R)-against-(R') test, which is linear in D0 and D1
            c0 = F(1, 2 ** (2 * m + 1)) + (2 + F(8, M)) / 2 ** (m + 4); c1 = (2 + F(8, M)) / 2 ** (m + 4)
            types.sort(key=lambda t: (c1 if t[0] == 't' else c0) * t[2])
            sols = []
            A = F(2 ** (4 * m - 1) - (2 ** (m + 4) - 64) * wt, 2 ** (2 * m + 1))     # |supp u| at D0 = 0
            Z0 = 2 ** (n - 2) - F((2 ** (m + 1) - 8) * wt + 2 ** n, 2 ** (m + 1))   # z + 2w at D0 = D1 = 0
            def hopeless(D0, D1):
                # (R') <= (R) at z = 0; both sides move monotonically as D0, D1 grow, so a failure here is final
                U = A - F(D0, 2 ** (2 * m + 1)); zw = Z0 - F(D0 + D1, 2 ** (m + 4))
                return zw < 0 or 2 ** (n - 2) - U > 4 + (2 + F(8, M)) * zw
            def fails_R(D0, D1):
                U = A - F(D0, 2 ** (2 * m + 1)); zw = Z0 - F(D0 + D1, 2 ** (m + 4))
                return 2 ** (n - 2) - U > 4 + (2 + F(8, M)) * zw
            def dfs(i, D0, D1, counts):
                if D0 + D1 > cap or hopeless(D0, D1): return
                if i == len(types):
                    sols.append((D0, D1, dict(counts))); return
                kind, name, c = types[i]
                e0, e1 = (0, c) if kind == 't' else (c, 0)
                if fails_R(D0 + e0, D1 + e1):          # this unit and every later (dearer) one is past the test
                    sols.append((D0, D1, dict(counts))); return
                k = 0
                while D0 + D1 + k * c <= cap:
                    if k: counts[name] = k
                    dfs(i + 1, D0 + k * e0, D1 + k * e1, counts)
                    k += 1
                    if len(sols) > 2_000_000: raise RuntimeError('too many')
                counts.pop(name, None)
            dfs(0, 0, 0, {})
            for D0, D1, counts in sols:
                n0 = counts.get('W0=0', 0)
                if n0 < 1: continue                                         # W(0,0) = 0
                ST = (2 ** (m + 1) - 8) * wt + 2 ** n + F(D0 + D1, 8)
                zw = 2 ** (n - 2) - ST / 2 ** (m + 1)                          # z + 2w
                if zw < 0 or zw.denominator != 1: continue
                U = F(2 ** (4 * m - 1) - (2 ** (m + 4) - 64) * wt - D0, 2 ** (2 * m + 1))
                if U.denominator != 1 or U < 0: continue
                # (R') <= (R) gives 2z <= 4 + (2 + 8/M)(z + 2w) - 2^(n-2) + |supp u|: z can't pass that
                zmax = (4 + (2 + F(8, M)) * zw - 2 ** (n - 2) + U) / 2
                if zmax < 0: continue
                for z in range(0, min(int(zw), int(zmax)) + 1):
                    if (int(zw) - z) % 2: continue
                    w = (int(zw) - z) // 2
                    if z % 2: continue                                          # H uL = z mod 2, = 0 or 2 mod 4
                    if lam == 0 and z == 2: continue                            # lambda = 0 only: H uL = 0 mod 4
                    vR = 2 ** (n - 2) - U + z
                    if vR < 0 or vR > 2 ** (n - 2): continue
                    if vR > 4 + (2 + F(8, M)) * zw - z: continue                # (R)
                    below0 = sum(v for k2, v in counts.items() if k2.startswith('W0='))   # Q = 0 positions below max
                    if lam == 0 and wt < 2 ** (n - 2) and z in (4, 6) and below0 < lemma5_count(m, z): continue   # W_p(0) = +2^(m-1)
                    if lam == 0 and z == 0 and PAIRING:
                        # pairing: |W((a,0),0)| = |W((a,1),0)|, so every count on the c = 0 side is even
                        if any(v % 2 for k2, v in counts.items() if not k2.startswith('T')): continue
                        if w % 2 == 0 and 0 < w < 2 ** (m - 1): continue           # bent-distance parity
                    elif lam == 0 and z == 0:
                        if w % 2 == 0: continue                                     # H vL(0) = 2 mod 4: w odd
                        nT = sum(v for k2, v in counts.items() if k2.startswith('T'))   # T values off their extremes
                        if nT < 2 ** (n - 3) - 2 ** (m - 2): continue               # the parity device (P)
                    left.append(('r=m-1', wt, lam, z, w, D0, D1, counts))
    return left

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    lo, hi = (int(args[0]), int(args[1])) if len(args) > 1 else (4, 20)
    print('closing z = 0 by', 'the pairing route' if PAIRING else 'the parity device (P)')
    assert hi <= 22, 'past m = 22 the deficit lists take gigabytes; the README covers large m by hand'
    for m in range(lo, hi + 1):
        try:
            left = run(m)
        except RuntimeError as e:
            print(f'm={m}: enumeration too large ({e})'); continue
        print(f'm={m} (n={2*m}): {len(left)} cases left' + (': ' + '; '.join(str(c[:7]) for c in left[:6]) if left else ''))
