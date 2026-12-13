"""Checks of shittu440.cpp against the definitions, sharing no code with it.

pool   for sample (side, P, branch): the pool and the heavy forms the program dumps, against shittu440.md's conditions
       worked out from 8x8 matrices and radicals: every pool form satisfies them, a random sample of all forms is in the
       pool exactly when it does, and the heavy ones and their weights are right.
kim    the six-bit function kappa(x) = x^3 + x^10 + u x^24 (CCZ-equivalent to a permutation): its pairs of complementary
       (U, W), the shape of their first and second sides (hand steps 1 and 5, the weights' sum), and that a plain search
       for the second side from the first one finds it.
    runs/venv/Scripts/python.exe apn/shittu440_check.py pool EXE [N [SEED]] | kim
Rowen (Claude Opus 5.5), 2026-12-11."""
import itertools
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = list(itertools.combinations(range(4), 2))


def alt_rows(idx, n=4):
    """rows (as bit masks) of the alternating form with bit t of idx on the t-th pair"""
    r = [0] * n
    for t, (i, j) in enumerate(itertools.combinations(range(n), 2)):
        if idx >> t & 1:
            r[i] |= 1 << j
            r[j] |= 1 << i
    return r


def form_rows(Q, D, A):
    """the 8 rows of [[Q, D], [D^t, A]]"""
    q, a = alt_rows(Q), alt_rows(A)
    return [q[i] | ((D >> (4 * i)) & 15) << 4 for i in range(4)] + \
           [sum(((D >> (4 * i + k)) & 1) << i for i in range(4)) | a[k] << 4 for k in range(4)]


def values(rows):
    """B(p, .) for p = 0..255; rows an (N, 8) array -> (N, 256)"""
    N = rows.shape[0]
    v = np.zeros((N, 256), dtype=np.uint8)
    for p in range(1, 256):
        low = p & -p
        v[:, p] = v[:, p ^ low] ^ rows[:, low.bit_length() - 1]
    return v


def pool(exe, n, seed):
    rng = np.random.default_rng(seed)
    sides = [l.split() for l in open(os.path.join(ROOT, 'runs', 'shittu', 'p440', 'sides.txt'))]
    tmp = os.path.join(ROOT, 'runs', 'shittu', 'p440', 'dump.txt')
    done = 0
    for si in (0, 1, 5, 9, 11, 14, 15, 17):
        out = subprocess.run([exe, 'sample', str(si), str(n), str(seed), 'gold' if sides[si][0] == 'zero' else 'any'],
                             cwd=ROOT, capture_output=True, text=True).stdout
        for line in out.splitlines():
            if not line.startswith('side'):
                continue
            P = [int(x) for x in line.split()[3:]]
            A1 = [int(x) for x in sides[si][4:8]]
            C = [int(x) for x in sides[si][8:12]]
            W = []
            for b in range(16):
                q = d = a = 0
                for j in range(4):
                    if b >> j & 1:
                        q ^= A1[j]; d ^= C[j]; a ^= P[j]
                W.append(np.array(form_rows(q, d, a), dtype=np.uint8))
            rad = [values(w[None, :])[0] == 0 for w in W]
            inU = np.zeros(256, bool)
            for b in range(1, 16):
                r = rad[b].copy(); r[0] = False
                assert not (inU & r).any(), 'radicals meet'
                inU |= r
            U1 = np.arange(256) < 16
            U2 = (np.arange(256) & 15) == 0
            # which branches: the zero second side when P is nonzero on every 2-space of U_2, r0 when through r0
            def through(r):
                for y in range(1, 16):
                    if y != r and not any(values(W[b][None, :])[0][r << 4] >> 4 & 0 or _pair(W[b], r, y) for b in range(1, 16)):
                        return False
                return True
            branches = []
            if all(through(r) for r in range(1, 16)):
                branches.append(0)
            if sides[si][0] == 'alt3':
                ok = [r for r in range(1, 16) if through(r)]
                if ok:
                    branches.append(int(rng.choice(ok)))
            for R in branches:
                subprocess.run([exe, 'one', str(si)] + [str(x) for x in P] + [str(R), tmp], cwd=ROOT, check=True, capture_output=True)
                got, heavy = set(), {}
                for l in open(tmp):
                    t = l.split()
                    if t[0] == 'p':
                        got.add(int(t[1]))
                    else:
                        heavy[int(t[1])] = int(t[2])
                assert set(heavy) <= got
                # the A allowed
                As = [0] if R == 0 else [a for a in range(64) if alt_mul(a, R) == 0]
                assert len(As) == (1 if R == 0 else 8)

                def judge(keys):
                    keys = np.asarray(keys, dtype=np.int64)
                    rows = np.zeros((len(keys), 8), dtype=np.uint8)
                    Q, D, A = keys & 63, keys >> 6 & 0xFFFF, keys >> 22
                    for t, (i, j) in enumerate(P4):
                        qb, ab = (Q >> t & 1).astype(np.uint8), (A >> t & 1).astype(np.uint8)
                        rows[:, i] |= qb << j; rows[:, j] |= qb << i
                        rows[:, 4 + i] |= ab << (4 + j); rows[:, 4 + j] |= ab << (4 + i)
                    for i in range(4):
                        for k in range(4):
                            db = (D >> (4 * i + k) & 1).astype(np.uint8)
                            rows[:, i] |= db << (4 + k); rows[:, 4 + k] |= db << i
                    ok = np.ones(len(keys), bool)
                    zpts = np.zeros(len(keys), dtype=np.int64)
                    n8 = np.zeros(len(keys), dtype=np.int64); n4 = np.zeros(len(keys), dtype=np.int64)
                    u2 = None
                    for b in range(16):
                        v = values(rows ^ W[b][None, :]) == 0
                        v[:, 0] = False
                        ok &= ~(v & inU[None, :]).any(axis=1)          # meets no radical of W_1 (nor U_1)
                        in2 = (v & U2[None, :]).sum(axis=1)
                        ok &= in2 == (1 if b == 0 else 0)
                        if b == 0:
                            u2 = np.argmax(v & U2[None, :], axis=1) >> 4
                        c = v.sum(axis=1)
                        zpts += c
                        n8 += c == 0; n4 += c == 15
                    if R:
                        ok &= np.where(A == 0, u2 == R, u2 != R)
                    return ok, n8 - 4 * n4, zpts
                pl = np.array(sorted(got))
                for i in range(0, len(pl), 20000):
                    ok, sw, z = judge(pl[i:i + 20000])
                    assert ok.all(), 'a pool form fails the conditions'
                    assert (z == 48 - 3 * sw).all() and (sw % 2 == 0).all() and (sw <= 14).all()
                    for k, w, zz in zip(pl[i:i + 20000].tolist(), sw.tolist(), z.tolist()):
                        assert (k in heavy) == (w >= 12) and (w < 12 or heavy[k] == zz), (k, w)
                Ns = 120000
                ks = (rng.choice(As, Ns).astype(np.int64) << 22) | rng.integers(0, 1 << 22, Ns)
                hit = 0
                for i in range(0, Ns, 20000):
                    ok, sw, z = judge(ks[i:i + 20000])
                    inp = np.array([k in got for k in ks[i:i + 20000].tolist()])
                    assert (ok == inp).all(), 'a form satisfying the conditions is not in the pool, or the other way'
                    hit += int(inp.sum())
                done += 1
                print(f'side {si} P {P} branch {"A2 = 0" if R == 0 else f"r0 = {R}"}: pool {len(got)}, heavy {len(heavy)}, '
                      f'{Ns} random forms, {hit} of them in it: all as defined', flush=True)
    print(f'{done} pools checked')


def alt_mul(idx, z):
    r = alt_rows(idx)
    v = 0
    for i in range(4):
        if z >> i & 1:
            v ^= r[i]
    return v


def _pair(w, y, y2):
    """B((0, y), (0, y2)) for the form with rows w"""
    v = 0
    for k in range(4):
        if y >> k & 1:
            v ^= int(w[4 + k])
    return bin((v >> 4) & y2).count('1') & 1


# ---- dimension 6
def kim():
    # F_64 = F_2[t]/(t^6 + t^4 + t^3 + t + 1), t primitive
    def mul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            a <<= 1
            if a & 64:
                a ^= 0b1011011
            b >>= 1
        return r

    def pw(a, e):
        r = 1
        while e:
            if e & 1:
                r = mul(r, a)
            a = mul(a, a)
            e >>= 1
        return r
    assert pw(2, 63) == 1 and pw(2, 21) != 1 and pw(2, 9) != 1
    F = [pw(x, 3) ^ pw(x, 10) ^ mul(2, pw(x, 24)) for x in range(64)]
    B = [[F[x ^ y] ^ F[x] ^ F[y] ^ F[0] for y in range(64)] for x in range(64)]
    assert all(len({B[x][y] for y in range(64)}) == 32 for x in range(1, 64)), 'not APN'
    par = lambda v: bin(v).count('1') & 1
    pi = {}
    for x in range(1, 64):
        bs = [b for b in range(1, 64) if all(par(b & B[x][y]) == 0 for y in range(64))]
        assert len(bs) == 1
        pi[x] = bs[0]
    subs = set()
    for a, b, c in itertools.combinations(range(1, 64), 3):
        if c == a ^ b:
            continue
        subs.add(frozenset([a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c]))
    good = []
    for U in subs:
        W = {pi[x] for x in U}
        if len(W) == 7 and all(x ^ y in W for x in W for y in W if x != y):
            good.append((U, frozenset(W)))
    pairs = [(p, q) for p in good for q in good if not p[0] & q[0] and not p[1] & q[1]]
    print(f'kim: {len(good)} three-dimensional U with pi(U) a subspace, {len(pairs) // 2} complementary pairs')
    for (U1, W1), (U2, W2) in pairs:
        # radicals of W_1 meet U_2 in nothing, and the other way; each coset f + W_1, f in W_2: points and weights
        rad = {b: {x for x in range(1, 64) if pi[x] == b} for b in range(1, 64)}
        for b in range(1, 64):
            assert len(rad[b] & U1) == (1 if b in W1 else 0)
            assert len(rad[b] & U2) == (1 if b in W2 else 0)
        covered = sum(len(rad[b]) for b in W1)
        Z = {f: set().union(*[rad[f ^ b] for b in W1 | {0}]) for f in W2}
        assert sum(len(z) for z in Z.values()) == 63 - covered
        for f, g in itertools.combinations(W2, 2):
            assert not Z[f] & Z[g]
        # A_1 on U_1: each form B_b, b in W_1, restricted to U_1 is singular at u_1(b)
        for b in W1:
            (u,) = rad[b] & U1
            assert all(par(b & B[u][x]) == 0 for x in U1)
    print('kim: in every pair the radicals meet U_1, U_2 as the conditions say and the cosets partition the points')
    # a plain search for the second side of one pair from its first side: all forms on F_2^6 that pass the conditions of
    # the pool (coset of W_1 + f: radicals off the radicals of W_1, one point of U_2 in R_f and none in R_{f+b}), then
    # every 3-space of them with disjoint Z, checked against the real W_2
    found = 0
    for (U1, W1), (U2, W2) in pairs[:6]:
        ub = _basis(U1) + _basis(U2)
        pts = [0] * 64                      # coordinates -> vector
        for m in range(64):
            v = 0
            for i in range(6):
                if m >> i & 1:
                    v ^= ub[i]
            pts[m] = v
        P6 = list(itertools.combinations(range(6), 2))
        form = lambda b: [sum(par(b & B[ub[i]][ub[j]]) << j for j in range(6)) for i in range(6)]
        S = [form(b) for b in [0] + sorted(W1)]
        val = lambda rows: np.array([_xor(rows, m) for m in range(64)], dtype=np.uint8)
        VS = np.array([val(r) for r in S])
        inU = np.zeros(64, bool)
        for v in VS[1:]:
            z = v == 0; z[0] = False
            inU |= z
        on2 = np.array([(m & 7) == 0 for m in range(64)])
        # all 2^15 forms: rows by pair bits
        N = 1 << 15
        idx = np.arange(N)
        rows = np.zeros((N, 6), dtype=np.uint8)
        for t, (i, j) in enumerate(P6):
            bit = (idx >> t & 1).astype(np.uint8)
            rows[:, i] |= bit << j; rows[:, j] |= bit << i
        V = np.zeros((N, 64), dtype=np.uint8)
        for m in range(1, 64):
            low = m & -m
            V[:, m] = V[:, m ^ low] ^ rows[:, low.bit_length() - 1]
        ok = np.ones(N, bool)
        Zset = np.zeros((N, 64), bool)
        for n, vs in enumerate(VS):
            z = V == vs[None, :]
            z[:, 0] = False
            ok &= ~(z & inU[None, :]).any(axis=1)
            ok &= (z & on2[None, :]).sum(axis=1) == (1 if n == 0 else 0)
            Zset |= z
        pool6 = np.nonzero(ok)[0]
        zi = {int(k): int(sum(1 << int(m) for m in np.nonzero(Zset[k])[0])) for k in pool6}
        inpool = set(zi)
        real = set()
        for f in W2:
            r = form(f)
            real.add(sum((r[i] >> j & 1) << t for t, (i, j) in enumerate(P6)))
        assert real <= inpool, 'a real second-side form fails the conditions'
        sols = set()
        pl = sorted(inpool)
        for a in pl:
            na = [b for b in pl if b > a and a ^ b in inpool and not zi[a] & zi[b]]
            for b, c in itertools.combinations(na, 2):
                if a ^ b == c or a ^ b ^ c not in inpool or b ^ c not in inpool or zi[b] & zi[c]:
                    continue
                els = [a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c]
                tot = 0
                good7 = True
                for e in els:
                    if tot & zi[e]:
                        good7 = False
                        break
                    tot |= zi[e]
                if good7:
                    sols.add(frozenset(els))
        found += frozenset(real) in sols
        print(f'kim: pool {len(pl)}, second sides found {len(sols)}, the real one among them: {frozenset(real) in sols}')
    print(f'kim: found in {found} of {min(6, len(pairs))}')


def _xor(rows, m):
    v = 0
    for i in range(len(rows)):
        if m >> i & 1:
            v ^= rows[i]
    return v


def _basis(S):
    out, sp = [], {0}
    for v in sorted(S):
        if v not in sp:
            out.append(v)
            sp |= {v ^ w for w in sp}
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'kim':
        kim()
    else:
        pool(os.path.join(ROOT, sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
