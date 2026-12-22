"""Second-order nonlinearity profiles of the 205 classes of B6 modulo RM(2,6) (Gillot-Langevin's B-3-6-6.dat) and the
counting test for f = f1 || f2 in 7 variables (Rowen, Claude Opus 5.5, 2026-12-20; README "The gap").

For a class representative h in 6 variables: nl(h + g) for every homogeneous quadratic g (2^15 of them): the profile
P_h (the multiset is a class invariant; Wang's NFh). nl2(h) = min P_h. For f = f1 || f2 (f = (x7+1) f1 + x7 f2):
nl2(f) = min over homogeneous quadratic g of nl(f1 + g) + nl(f2 + g). With f1 ~ h1 and f2 ~ h2 (mod RM(2,6), up to
affine maps), the quadratic shifts of the two halves are matched by a bijection of the 2^15 forms; any bijection
can do at most min_i (P_h1 ascending [i] + P_h2 descending [i]). So nl2(f) >= T is possible for some f with halves
in the classes of h1, h2 only if that max-min is >= T: the counting test (a necessary condition).
Also checks the mass formula over class-3-6.txt's fixator sizes: sum |AGL(6,2)| / fix = 2^42.
usage: runs/venv/Scripts/python.exe rho27/nfh.py [runs/rm38/langevin]"""
import itertools, json, os, sys
import numpy as np

D = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else 'runs/rm38/langevin'
N = 6
X = np.array([[(x >> i) & 1 for i in range(N)] for x in range(64)], dtype=np.uint8)   # x_i = bit i of the point


def tt(anf):
    """Truth table (64,) of an ANF over letters a..f = x1..x6 ('0' or '' is zero)."""
    t = np.zeros(64, dtype=np.uint8)
    for mono in anf.replace(' ', '').split('+'):
        if mono in ('', '0'):
            continue
        if mono == '1':
            t ^= 1
            continue
        v = np.ones(64, dtype=np.uint8)
        for ch in mono:
            v &= X[:, ord(ch) - ord('a')]
        t ^= v
    return t


def wht_abs_max(T):
    """T: (k, 64) 0/1 -> max |Walsh| per row (k,), Walsh over all 64 linear functions."""
    W = 1 - 2 * T.astype(np.int32)
    h = 1
    while h < 64:
        W = W.reshape(-1, 64 // (2 * h), 2, h)
        a, b = W[:, :, 0, :], W[:, :, 1, :]
        W = np.stack([a + b, a - b], axis=2).reshape(-1, 64)
        h *= 2
    return np.abs(W).max(axis=1)


pairs = list(itertools.combinations(range(N), 2))                      # 15 monomials x_i x_j
Qmono = np.stack([X[:, i] & X[:, j] for i, j in pairs])               # (15, 64)
codes = np.arange(1 << 15)
G = np.zeros((1 << 15, 64), dtype=np.uint8)                           # every homogeneous quadratic
for b, row in enumerate(Qmono):
    G[((codes >> b) & 1).astype(bool)] ^= row


def profile(h):
    nl = 32 - wht_abs_max(G ^ h[None, :]) // 2
    return nl.astype(np.int16)


def main():
    reps = [line.strip()[4:] for line in open(os.path.join(D, 'B-3-6-6.dat')) if line.startswith('hdr=')]
    fix = [int(line.strip()[4:]) for line in open(os.path.join(D, 'class-3-6.txt')) if line.startswith('fix=')]
    AGL = 64 * np.prod([64 - 2 ** i for i in range(6)], dtype=np.int64)
    print(f'{len(reps)} classes, {len(fix)} fixator sizes; |AGL(6,2)| = {AGL}')
    mass = sum(int(AGL) // f for f in fix)
    print(f'mass: sum |AGL|/fix = {mass} against 2^42 = {2 ** 42}: {"OK" if mass == 2 ** 42 and all(int(AGL) % f == 0 for f in fix) else "MISMATCH"}')
    prof, info = [], []
    for k, r in enumerate(reps):
        h = tt(r)
        p = profile(h)
        prof.append(np.sort(p))
        vals, cnt = np.unique(p, return_counts=True)
        info.append({'k': k, 'anf': r, 'odd': int(h.sum() % 2), 'deg_le5': int(h.sum() % 2 == 0), 'nl2': int(p.min()),
                     'max': int(p.max()), 'dist': {int(v): int(c) for v, c in zip(vals, cnt)}})
    json.dump(info, open('runs/rho27/profiles.json', 'w'), indent=0)
    nl2s = np.array([i['nl2'] for i in info]); odd = np.array([i['odd'] for i in info])
    print('nl2 histogram (all / odd classes):', {int(v): int((nl2s == v).sum()) for v in np.unique(nl2s)},
          {int(v): int(((nl2s == v) & (odd == 1)).sum()) for v in np.unique(nl2s)})
    P = np.stack(prof)                                                    # (205, 32768) ascending
    Pd = P[:, ::-1]
    res = {}
    for T, par in ((41, 'odd'), (42, 'even')):
        hits = []
        for i in range(len(reps)):
            for j in range(len(reps)):
                if (odd[i] + odd[j]) % 2 != (1 if par == 'odd' else 0):
                    continue
                mm = int((P[i] + Pd[j]).min())
                if mm >= T:
                    hits.append((i, j, int(nl2s[i]), int(nl2s[j]), mm))
        res[T] = hits
        print(f'T = {T} ({par} f): {len(hits)} ordered class pairs pass the counting test; by (nl2 of f1, nl2 of f2): '
              + str(sorted({(a, b) for _, _, a, b, _ in hits})))
        for h in hits[:40]:
            print('   ', h, info[h[0]]['anf'], '||', info[h[1]]['anf'])
    json.dump({str(k): v for k, v in res.items()}, open('runs/rho27/counting.json', 'w'))


if __name__ == '__main__':
    main()
