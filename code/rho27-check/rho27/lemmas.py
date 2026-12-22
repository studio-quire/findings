"""Recheck of the finite data in Wang's Lemmas 2-10 (arXiv 1809.04864v1) with his own representatives fun1..fun12
(Rowen, Claude Opus 5.5, 2026-12-20; README "Wang's other lemmas"). Fh_f(r) = {homogeneous quadratic g : nl(f+g) = r};
S16 = 6-variable functions of nonlinearity 16 (among quadratic forms: rank 2). Printed: each function's nl2 and class
(by Langevin's class whose profile and nl2 match), Lemma 5's NFh values, Lemma 6's rank-2 counts (the "for any g"
claims over every g in the set), Lemma 8's comparison, Lemmas 9-10's degree counts ("for any g" over every g).
usage: runs/venv/Scripts/python.exe rho27/lemmas.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nfh as F   # noqa: E402

FUN = {  # Wang's Lemmas 2 and 3, x1..x6 -> a..f
    1: 'abf+ace+bcd',
    2: 'abcd+abf+ade+bce',
    3: 'abcd+ace+adf+bce+bcf+bde',
    4: 'abcf+abde+ace+ade+adf+bcd',
    5: 'abcde+ace+adf+bce+bcf+bde',
    6: 'abcdef+abf+ace+bcd',
    7: 'abcdef+abcd+abf+ade+bce+de',
    8: 'abcdef+abcd+ace+adf+bce+bcf+bde',
    9: 'abcdef+abcf+abde+ace+ade+adf+bcd+df',
    10: 'abcdef+abcd+acd+aef+bcd+bcf+bde+cd+cf+de',
    11: 'abcdef+abcf+abde+ace+ade+adf+bcd+bcf+bde+ce+de+df',
    12: 'abcdef+bcde+abef+acdf+abd+abe+bce+cde+abf+cdf',
}
# fun1 = x1x2x3 + x1x4x5 + x2x4x6 + x3x5x6 + x4x5x6 in Lemma 1's text is g0 (nl2 18); Lemma 2's fun1 is
# x1x2x6 + x1x3x5 + x2x3x4 = abf + ace + bcd.
PAIRS = F.pairs
rank2 = None


def forms_rank2():
    """Boolean mask over the 2^15 form codes: nl(g) == 16 (rank 2)."""
    nl = 32 - F.wht_abs_max(F.G) // 2
    return nl == 16


def fh(f, r):
    return np.nonzero(F.profile(f) == r)[0]


def main():
    global rank2
    rank2 = forms_rank2()
    info = json.load(open('runs/rho27/profiles.json'))
    T = {k: F.tt(a) for k, a in FUN.items()}
    P = {k: F.profile(T[k]) for k in FUN}
    print('== the twelve functions: nl2, nl(fun) (Wang: 0 is in Fh(nl2)), matching classes (nl2 and profile)')
    for k in FUN:
        dist = {int(v): int(c) for v, c in zip(*np.unique(P[k], return_counts=True))}
        match = [i['k'] for i in info if i['nl2'] == int(P[k].min()) and i['dist'] == {str(a): b for a, b in dist.items()}]
        print(f'  fun{k}: nl2 {P[k].min()}, nl(fun) {P[k][0]}, odd {int(T[k].sum() % 2)}, classes {match}, profile {dist}')
    print('== Lemma 5')
    want = {1: {16: 448, 26: 0, 28: 64}, 2: {16: 384, 26: 1024, 28: 0}, 3: {16: 64}, 4: {16: 224, 26: 512, 28: 0},
            5: {16: 272}, 6: {15: 112, 25: 0, 27: 64}, 7: {15: 96, 25: 1024, 27: 0}, 8: {15: 16}, 9: {15: 72, 25: 512, 27: 0},
            10: {15: 72, 25: 256, 27: 0}, 11: {15: 40, 25: 544, 27: 0}, 12: {15: 66, 25: 414, 27: 0}}
    for k, w in want.items():
        got = {r: int((P[k] == r).sum()) for r in w}
        extra = ''
        if k in (3, 5):
            extra = f' (>= 26: {int((P[k] >= 26).sum())}, Wang: 0)'
        if k == 8:
            extra = f' (>= 25: {int((P[k] >= 25).sum())}, Wang: 0)'
        print(f'  fun{k}: Wang {w}, recomputed {got}' + extra + ('  OK' if got == w else '  DIFFERS'))
    print('== Lemma 6 (|set intersect S16|)')
    def r2(codes):
        return int(rank2[codes].sum())
    print(f"  (1) |Fh_fun2(16) & S16| = {r2(fh(T[2], 16))} (47), |Fh_fun4(16) & S16| = {r2(fh(T[4], 16))} (43)")
    for k, r, w in ((1, 28, 7), (2, 26, 55), (4, 26, 21)):
        base = fh(T[k], r)
        vals = sorted({r2(np.array(sorted(set((int(g) ^ base).tolist())))) for g in base})
        print(f'  (2) |(g + Fh_fun{k}({r})) & S16| over every g in Fh_fun{k}({r}): {vals} (Wang: {w} for any g)')
    for k, w in ((7, 23), (9, 15), (10, 24), (11, 21), (12, 17)):
        print(f'  (3) |Fh_fun{k}(15) & S16| = {r2(fh(T[k], 15))} ({w})')
    for k, w in ((7, '55'), (9, '21'), (10, '13'), (11, '< 30'), (12, '< 30')):
        base = fh(T[k], 25)
        vals = sorted({r2(np.array(sorted(set((int(g) ^ base).tolist())))) for g in base})
        print(f'  (4) |(g + Fh_fun{k}(25)) & S16| over every g in Fh_fun{k}(25): {vals} (Wang: {w} for any g)')
    print('== Lemma 8: NFh_fun6(27) < NFh_fun6(15):', int((P[6] == 27).sum()), '<', int((P[6] == 15).sum()))
    print('== Lemmas 9-10: degree counts in the rank-2 graph (h ~ h\' if h + h\' has rank 2)')
    def deg_count(codes, thr):
        codes = [int(c) for c in codes]
        S = set(codes)
        return sum(1 for h in codes if sum(1 for h2 in codes if h2 != h and rank2[h ^ h2]) >= thr)
    H2 = [int(c) for c in fh(T[2], 16) if rank2[c]]; H4 = [int(c) for c in fh(T[4], 16) if rank2[c]]
    print(f'  Fh_fun2(16) & S16: {len(H2)} forms; with degree >= 13: {deg_count(H2, 13)} (Wang: 45); >= 12: {deg_count(H2, 12)}')
    print(f'  Fh_fun4(16) & S16: {len(H4)} forms; with degree >= 12: {deg_count(H4, 12)} (Wang: 42)')
    for k, r, thr, w in ((2, 26, 13, 22), (7, 25, 12, 22), (7, 25, 13, None)):
        base = fh(T[k], r)
        vals = set()
        for g in base:
            K = [int(c) for c in (int(g) ^ base) if rank2[c]]
            vals.add((len(K), deg_count(K, thr)))
        print(f'  (g + Fh_fun{k}({r})) & S16 over every g: (size, number with degree >= {thr}) in {sorted(vals)}'
              + (f' (Wang: 22 for any g)' if w else ''))


if __name__ == '__main__':
    main()
