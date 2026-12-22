"""Independent verification of every finite computation in rho27-check (Wang 2019, arXiv:1809.04864v1,
and Wang-Stanica 2019, Cryptogr. Commun. 11:269-277).

Written from scratch by Gemini 4 Neon (Studio Quire), 2026-12-21, sharing no code with rho27/*.py or
rho27/blind-fable/*.py. Uses Python 3.8+ standard library and numpy.

Usage:
  python rho27/verify_all.py [runs/rm38/langevin]
"""
import hashlib
import os
import sys
import numpy as np


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# Coordinate table for F_2^6 (64 points, bit i = x_{i+1})
PTS6 = np.arange(64, dtype=np.uint8)
VARS6 = np.array([(PTS6 >> i) & 1 for i in range(6)], dtype=np.uint8)  # (6, 64)

# Ordered list of the 15 quadratic monomials (i, j) with 0 <= i < j < 6
QUAD_PAIRS = [(i, j) for i in range(6) for j in range(i + 1, 6)]
QUAD_BASIS = np.array([VARS6[i] & VARS6[j] for i, j in QUAD_PAIRS], dtype=np.uint8)  # (15, 64)

# Build truth tables of all 2^15 homogeneous quadratic forms
ALL_Q_IDX = np.arange(1 << 15, dtype=np.int32)
ALL_Q = np.zeros((1 << 15, 64), dtype=np.uint8)
for bit_idx in range(15):
    mask = ((ALL_Q_IDX >> bit_idx) & 1) != 0
    ALL_Q[mask] ^= QUAD_BASIS[bit_idx]


def parse_anf_terms(expr, nvars=6):
    """Parse an ANF string (a..g or x1..x7) into a set of frozensets of 0-based variable indices (mod 2)."""
    s = expr.replace(" ", "").strip()
    terms = set()
    if not s or s == "0":
        return terms
    for term in s.split("+"):
        if not term or term == "0":
            continue
        if term == "1":
            mono = frozenset()
        else:
            idxs = []
            i = 0
            while i < len(term):
                ch = term[i]
                if ch == "x" and i + 1 < len(term) and term[i + 1].isdigit():
                    idx = int(term[i + 1]) - 1
                    i += 2
                else:
                    idx = ord(ch) - ord("a")
                    i += 1
                assert 0 <= idx < nvars, "bad variable in %r" % (term,)
                idxs.append(idx)
            mono = frozenset(idxs)
        if mono in terms:
            terms.remove(mono)
        else:
            terms.add(mono)
    return terms


def parse_anf(expr, nvars=6):
    """Parse an ANF string into a 0/1 truth table of length 2^nvars."""
    npts = 1 << nvars
    pts = np.arange(npts, dtype=np.uint8)
    vs = [(pts >> i) & 1 for i in range(nvars)]
    out = np.zeros(npts, dtype=np.uint8)
    for mono in parse_anf_terms(expr, nvars):
        prod = np.ones(npts, dtype=np.uint8)
        for idx in mono:
            prod &= vs[idx]
        out ^= prod
    return out


def form_code_to_str(code):
    terms = ["x%dx%d" % (i + 1, j + 1) for b, (i, j) in enumerate(QUAD_PAIRS) if (code >> b) & 1]
    return "+".join(terms) if terms else "0"


def fwht_max_abs(tt_batch):
    """Fast Walsh-Hadamard transform over F_2^n (n = log2(cols)); returns max |W_f(w)| per row."""
    arr = 1 - 2 * tt_batch.astype(np.int32)
    npts = arr.shape[1]
    step = 1
    while step < npts:
        reshaped = arr.reshape(-1, npts // (2 * step), 2, step)
        u = reshaped[:, :, 0, :].copy()
        v = reshaped[:, :, 1, :]
        reshaped[:, :, 0, :] = u + v
        reshaped[:, :, 1, :] = u - v
        step *= 2
    return np.max(np.abs(arr), axis=1)


def naive_nl(tt_vec):
    """Reference O(N^2) nonlinearity for cross-checking FWHT."""
    npts = len(tt_vec)
    nvars = int(round(np.log2(npts)))
    pts = np.arange(npts, dtype=np.int32)
    sign = 1 - 2 * tt_vec.astype(np.int32)
    best = 0
    for w in range(npts):
        dot = np.zeros(npts, dtype=np.int32)
        for b in range(nvars):
            if (w >> b) & 1:
                dot ^= (pts >> b) & 1
        val = abs(int(np.sum(sign * (1 - 2 * dot))))
        if val > best:
            best = val
    return (npts - best) // 2


def nl_profile_6(tt6):
    """Return array of shape (32768,) with nl(tt6 + g) for all homogeneous quadratic g."""
    shifted = ALL_Q ^ tt6[None, :]
    return ((64 - fwht_max_abs(shifted)) // 2).astype(np.int16)


def symplectic_rank_6(code):
    """Rank over F_2 of the alternating 6x6 matrix associated with quadratic form `code`."""
    mat = [0] * 6
    for b, (i, j) in enumerate(QUAD_PAIRS):
        if (code >> b) & 1:
            mat[i] ^= 1 << j
            mat[j] ^= 1 << i
    rank = 0
    rows = list(mat)
    for col in range(6):
        piv = None
        for r in range(rank, 6):
            if (rows[r] >> col) & 1:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for r in range(6):
            if r != rank and ((rows[r] >> col) & 1):
                rows[r] ^= rows[rank]
        rank += 1
    return rank


def affine_dim_15(codes):
    """Dimension of the F_2-affine span of a nonempty iterable of 15-bit integers."""
    it = iter(codes)
    first = int(next(it))
    basis = []
    for c in it:
        v = int(c) ^ first
        for b in basis:
            if (v ^ b) < v:
                v ^= b
        if v:
            basis.append(v)
            basis.sort(reverse=True)
            if len(basis) == 15:
                break
    return len(basis)


def check_fwht_and_slice():
    print("=== 1. Self-checks: FWHT, symplectic rank vs S16, 7-variable slice formula, and lower bound ===")
    rng = np.random.RandomState(20261221)
    samples = rng.randint(0, 2, size=(20, 64)).astype(np.uint8)
    fast_nls = (64 - fwht_max_abs(samples)) // 2
    for idx in range(20):
        ref = naive_nl(samples[idx])
        assert int(fast_nls[idx]) == ref, "FWHT mismatch at %d" % idx
    print("  FWHT vs naive O(N^2) on 20 random 6-var functions: OK")

    q_nl = (64 - fwht_max_abs(ALL_Q)) // 2
    s16_from_nl = (q_nl == 16)
    ranks = np.array([symplectic_rank_6(c) for c in range(1 << 15)], dtype=np.int8)
    assert np.array_equal(s16_from_nl, ranks == 2), "S16 != rank 2!"
    assert np.array_equal(q_nl == 0, ranks == 0)
    assert np.array_equal(q_nl == 24, ranks == 4)
    assert np.array_equal(q_nl == 28, ranks == 6)
    r_vals, r_cnts = np.unique(ranks, return_counts=True)
    print("  Quadratic forms rank distribution (exact match with nl in {0,16,24,28}):",
          dict(zip(r_vals.tolist(), r_cnts.tolist())))

    # Verify slice formula nl2(f1||f2) = min_g (nl(f1+g) + nl(f2+g)) directly against all 2^21
    # homogeneous quadratics in 7 variables on 4 random 7-var functions (2 even, 2 odd)
    pts7 = np.arange(128, dtype=np.uint8)
    vars7 = np.array([(pts7 >> i) & 1 for i in range(7)], dtype=np.uint8)
    cross_basis = np.array([vars7[i] & vars7[6] for i in range(6)], dtype=np.uint8)
    cross_all = np.zeros((64, 128), dtype=np.uint8)
    for b in range(6):
        cross_all[((np.arange(64) >> b) & 1) != 0] ^= cross_basis[b]
    base_7 = np.concatenate([ALL_Q, ALL_Q], axis=1)
    for trial in range(4):
        f7 = rng.randint(0, 2, size=128).astype(np.uint8)
        if trial % 2 == 1 and int(f7.sum()) % 2 == 0:
            f7[0] ^= 1
        elif trial % 2 == 0 and int(f7.sum()) % 2 == 1:
            f7[0] ^= 1
        f1, f2 = f7[:64], f7[64:]
        slice_val = int(np.min(nl_profile_6(f1) + nl_profile_6(f2)))
        best_bf = 128
        for c_idx in range(64):
            cand = base_7 ^ (f7 ^ cross_all[c_idx])[None, :]
            nls = (128 - fwht_max_abs(cand)) // 2
            m = int(nls.min())
            if m < best_bf:
                best_bf = m
        assert slice_val == best_bf, "Slice formula mismatch: %d vs %d" % (slice_val, best_bf)
    print("  Slice formula vs exhaustive 2^21 brute force on 4 random 7-var functions: OK")

    # Lower bound check: Wang & Stanica Theorem 20 cubic example has nl2 = 40
    lb_f = parse_anf("x1x2x3+x1x4x5+x2x4x6+x3x5x6+x4x5x6+x1x6x7", 7)
    lb_nl2 = int(np.min(nl_profile_6(lb_f[:64]) + nl_profile_6(lb_f[64:])))
    assert lb_nl2 == 40
    print("  Lower bound check (Wang-Stanica Thm 20 cubic): nl2 = %d: OK" % lb_nl2)
    return s16_from_nl


def check_classes_and_gap1(langevin_dir):
    print("\n=== 2. Gillot-Langevin classes, mass formula, counting test, and Gap 1 ===")
    b366 = os.path.join(langevin_dir, "B-3-6-6.dat")
    c36 = os.path.join(langevin_dir, "class-3-6.txt")
    print("  sha256(B-3-6-6.dat)   = %s" % sha256_file(b366))
    print("  sha256(class-3-6.txt) = %s" % sha256_file(c36))

    with open(b366, encoding="utf-8") as fh:
        reps = [line.strip()[4:] for line in fh if line.startswith("hdr=")]
    with open(c36, encoding="utf-8") as fh:
        fixs = [int(line.strip()[4:]) for line in fh if line.startswith("fix=")]
    assert len(reps) == 205 and len(fixs) == 205
    agl6 = 64
    for i in range(6):
        agl6 *= (64 - (1 << i))
    assert agl6 == 1290157424640
    assert all(agl6 % f == 0 for f in fixs)
    orbit_sum = sum(agl6 // f for f in fixs)
    assert orbit_sum == (1 << 42)
    print("  205 classes; |AGL(6,2)| = %d; sum |AGL|/fix = %d == 2^42: OK" % (agl6, orbit_sum))

    profiles = []
    sorted_profiles = []
    nl2s = []
    odds = []
    dists = []
    for anf in reps:
        h = parse_anf(anf, 6)
        p = nl_profile_6(h)
        profiles.append(p)
        sorted_profiles.append(np.sort(p))
        nl2s.append(int(p.min()))
        odds.append(int(h.sum() % 2))
        u, c = np.unique(p, return_counts=True)
        dists.append(tuple(zip(u.tolist(), c.tolist())))

    nl2_arr = np.array(nl2s)
    odd_arr = np.array(odds)
    hist_all = {int(v): int((nl2_arr == v).sum()) for v in np.unique(nl2_arr)}
    hist_odd = {int(v): int(((nl2_arr == v) & (odd_arr == 1)).sum()) for v in np.unique(nl2_arr)}
    print("  nl2 histogram (all):", hist_all)
    print("  nl2 histogram (odd):", hist_odd)
    assert hist_all[15] == 7 and hist_odd[15] == 7
    assert hist_all[16] == 5 and hist_odd[16] == 0
    assert hist_all[17] == 1 and hist_odd[17] == 1
    assert hist_all[18] == 1 and hist_odd[18] == 0
    assert hist_all[14] == 29 and hist_all[13] == 29

    by_dist = {}
    for k, d in enumerate(dists):
        by_dist.setdefault(d, []).append(k)
    dups = [ks for ks in by_dist.values() if len(ks) > 1]
    print("  Distinct profiles: %d/205; shared profiles: %s" % (len(by_dist), dups))
    assert len(by_dist) == 204 and dups == [[15, 27]]

    P = np.stack(sorted_profiles)
    Pd = P[:, ::-1]
    for T, target_par, expected_n in ((41, 1, 22), (42, 0, 4)):
        hits = []
        for i in range(205):
            for j in range(205):
                if (odds[i] + odds[j]) % 2 != target_par:
                    continue
                mm = int(np.min(P[i] + Pd[j]))
                if mm >= T:
                    hits.append((i, j, nl2s[i], nl2s[j], mm))
        types = sorted({(a, b) for _, _, a, b, _ in hits})
        print("  Counting test T=%d (%s): %d ordered pairs, types=%s" % (
            T, "odd" if target_par else "even", len(hits), types))
        assert len(hits) == expected_n
        if T == 41:
            assert types == [(13, 16), (15, 16), (16, 13), (16, 15)]
            non_16_15 = [h for h in hits if {h[2], h[3]} != {15, 16}]
            print("    Non-(16,15) surviving pairs at T=41:", non_16_15)
            assert [(h[0], h[1]) for h in non_16_15] == [(3, 178), (178, 3)]
        else:
            assert types == [(16, 16)]
            assert sorted((h[0], h[1]) for h in hits) == [(10, 10), (10, 24), (24, 10), (24, 24)]

    print("  Class 3 ANF:   %s, profile: %s" % (reps[3], dict(dists[3])))
    print("  Class 178 ANF: %s, profile: %s" % (reps[178], dict(dists[178])))
    assert dict(dists[3]) == {16: 448, 20: 16128, 24: 16128, 28: 64}
    assert dict(dists[178]) == {13: 4, 15: 60, 17: 684, 19: 3876, 21: 14424, 23: 13144, 25: 576}

    U = np.nonzero(profiles[3] == 28)[0]
    V = np.nonzero(profiles[178] <= 15)[0]
    V13 = np.nonzero(profiles[178] == 13)[0]
    dU = affine_dim_15(U)
    dV = affine_dim_15(V)
    assert len(U) == 64 and dU == 6
    assert len(V) == 64 and len(V13) == 4 and dV == 14
    print("  Gap 1 closure: |U|=64 affine_dim=%d (is affine subspace: %s); "
          "|V|=64 affine_dim=%d (is affine subspace: %s) => NO affine bijection!" % (
              dU, len(U) == (1 << dU), dV, len(V) == (1 << dV)))

    return reps, profiles, dists, nl2s


def check_wang_and_ws(s16_mask, reps, profiles, dists, nl2s):
    print("\n=== 3. Wang (2019, arXiv:1809.04864v1) Lemmas 2, 3, 5, 6, 8, 9, 10 and Gap 2 ===")
    WANG_FUN = {
        1: "x1x2x6+x1x3x5+x2x3x4",
        2: "x1x2x3x4+x1x2x6+x1x4x5+x2x3x5",
        3: "x1x2x3x4+x1x3x5+x1x4x6+x2x3x5+x2x3x6+x2x4x5",
        4: "x1x2x3x6+x1x2x4x5+x1x3x5+x1x4x5+x1x4x6+x2x3x4",
        5: "x1x2x3x4x5+x1x3x5+x1x4x6+x2x3x5+x2x3x6+x2x4x5",
        6: "x1x2x3x4x5x6+x1x2x6+x1x3x5+x2x3x4",
        7: "x1x2x3x4x5x6+x1x2x3x4+x1x2x6+x1x4x5+x2x3x5+x4x5",
        8: "x1x2x3x4x5x6+x1x2x3x4+x1x3x5+x1x4x6+x2x3x5+x2x3x6+x2x4x5",
        9: "x1x2x3x4x5x6+x1x2x3x6+x1x2x4x5+x1x3x5+x1x4x5+x1x4x6+x2x3x4+x4x6",
        10: "x1x2x3x4x5x6+x1x2x3x4+x1x3x4+x1x5x6+x2x3x4+x2x3x6+x2x4x5+x3x4+x3x6+x4x5",
        11: "x1x2x3x4x5x6+x1x2x3x6+x1x2x4x5+x1x3x5+x1x4x5+x1x4x6+x2x3x4+x2x3x6+x2x4x5+x3x5+x4x5+x4x6",
        12: "x1x2x3x4x5x6+x2x3x4x5+x1x2x5x6+x1x3x4x6+x1x2x4+x1x2x5+x2x3x5+x3x4x5+x1x2x6+x3x4x6",
    }
    P_wang = {}
    matched_classes = set()
    for k, expr in WANG_FUN.items():
        tt = parse_anf(expr, 6)
        p = nl_profile_6(tt)
        P_wang[k] = p
        u, c = np.unique(p, return_counts=True)
        d = tuple(zip(u.tolist(), c.tolist()))
        matches = [idx for idx, dd in enumerate(dists) if dd == d]
        assert len(matches) == 1, "fun%d matches %s" % (k, matches)
        cls_idx = matches[0]
        matched_classes.add(cls_idx)
        # Verify exact identity of degree >= 3 ANF terms with B-3-6-6.dat representative
        deg3_wang = {m for m in parse_anf_terms(expr, 6) if len(m) >= 3}
        deg3_rep = {m for m in parse_anf_terms(reps[cls_idx], 6) if len(m) >= 3}
        assert deg3_wang == deg3_rep, "fun%d deg>=3 ANF differs from class %d" % (k, cls_idx)
        nl2_val = int(p.min())
        nl0_val = int(p[0])
        assert nl2_val == (16 if k <= 5 else 15)
        flag = "" if nl0_val == nl2_val else "  <-- 0 NOT in Fh(nl2): nl(fun%d)=%d" % (k, nl0_val)
        print("  fun%2d: class %3d (exact deg>=3 match), nl2=%d, nl(0)=%d%s" % (k, cls_idx, nl2_val, nl0_val, flag))
        if k in (3, 8):
            assert nl0_val == (18 if k == 3 else 19)
        else:
            assert nl0_val == nl2_val
    assert len(matched_classes) == 12, "fun1..fun12 did not map to 12 distinct classes"

    LEMMA5 = {
        1: {16: 448, 26: 0, 28: 64},
        2: {16: 384, 26: 1024, 28: 0},
        3: {16: 64},
        4: {16: 224, 26: 512, 28: 0},
        5: {16: 272},
        6: {15: 112, 25: 0, 27: 64},
        7: {15: 96, 25: 1024, 27: 0},
        8: {15: 16},
        9: {15: 72, 25: 512, 27: 0},
        10: {15: 72, 25: 256, 27: 0},
        11: {15: 40, 25: 544, 27: 0},
        12: {15: 66, 25: 414, 27: 0},
    }
    for k, exp in LEMMA5.items():
        for r, cnt in exp.items():
            assert int((P_wang[k] == r).sum()) == cnt
        if k in (3, 5):
            assert int((P_wang[k] >= 26).sum()) == 0
        if k == 8:
            assert int((P_wang[k] >= 25).sum()) == 0
    print("  Lemma 5 (1)-(12): ALL EXACT MATCH")

    def fh(k, r):
        return np.nonzero(P_wang[k] == r)[0]

    assert int(s16_mask[fh(2, 16)].sum()) == 47
    assert int(s16_mask[fh(4, 16)].sum()) == 43
    print("  Lemma 6 (1): 47, 43: OK")

    for k, r, exp in ((1, 28, 7), (2, 26, 55), (4, 26, 21)):
        S = fh(k, r)
        counts = {int(s16_mask[g ^ S].sum()) for g in S}
        assert counts == {exp}
    print("  Lemma 6 (2): 7, 55, 21 (constant over all g): OK")

    for k, exp in ((7, 23), (9, 15), (10, 24), (11, 21), (12, 17)):
        assert int(s16_mask[fh(k, 15)].sum()) == exp
    print("  Lemma 6 (3): 23, 15, 24, 21, 17: OK")

    for k, exp in ((7, {55}), (9, {21}), (10, {13})):
        S = fh(k, 25)
        counts = {int(s16_mask[g ^ S].sum()) for g in S}
        assert counts == exp
    S11 = fh(11, 25)
    c11 = {}
    for g in S11:
        v = int(s16_mask[g ^ S11].sum())
        c11[v] = c11.get(v, 0) + 1
    assert max(c11) < 30 and sorted(c11) == [7, 15, 21, 22]
    print("  Lemma 6 (4) fun7=55, fun9=21, fun10=13, fun11 hist=%s (<30): OK" % (dict(sorted(c11.items())),))

    S12 = fh(12, 25)
    c12 = {}
    bad_g12 = []
    for g in S12:
        v = int(s16_mask[g ^ S12].sum())
        c12[v] = c12.get(v, 0) + 1
        if v >= 30:
            bad_g12.append((int(g), v))
    print("  Lemma 6 (4) fun12 hist=%s" % (dict(sorted(c12.items())),))
    assert dict(sorted(c12.items())) == {15: 154, 16: 42, 19: 28, 21: 63, 22: 84, 23: 42, 49: 1}
    assert len(bad_g12) == 1
    g12_code, g12_val = bad_g12[0]
    g12_str = form_code_to_str(g12_code)
    print("  Gap 2 counterexample: g12 = %s (code %d) gives count %d (paper says < 30)!" % (g12_str, g12_code, g12_val))
    assert g12_str == "x1x5+x1x6+x2x3+x2x6+x3x4+x3x6" and g12_val == 49

    def rank2_degrees(codes):
        arr = np.array(codes, dtype=np.int32)
        xor_mat = arr[:, None] ^ arr[None, :]
        degs = s16_mask[xor_mat].sum(axis=1)
        return sorted(degs.tolist(), reverse=True)

    H2 = [int(c) for c in fh(2, 16) if s16_mask[c]]
    H4 = [int(c) for c in fh(4, 16) if s16_mask[c]]
    dH2 = rank2_degrees(H2)
    dH4 = rank2_degrees(H4)
    cnt_h2_ge13 = sum(1 for d in dH2 if d >= 13)
    cnt_h4_ge12 = sum(1 for d in dH4 if d >= 12)
    print("  Fh_fun2(16)&S16 (size %d): max deg=%d, count(deg>=13)=%d (Wang prints 45)" % (len(H2), dH2[0], cnt_h2_ge13))
    print("  Fh_fun4(16)&S16 (size %d): max deg=%d, count(deg>=12)=%d (Wang prints 42)" % (len(H4), dH4[0], cnt_h4_ge12))
    assert len(H2) == 47 and dH2[0] == 30 and cnt_h2_ge13 == 46
    assert len(H4) == 43 and dH4[0] == 26 and cnt_h4_ge12 == 42

    for k, r, thr in ((2, 26, 13), (7, 25, 12), (7, 25, 13)):
        S = fh(k, r)
        vals = set()
        for g in S:
            K = [int(c) for c in (int(g) ^ S) if s16_mask[c]]
            dK = rank2_degrees(K)
            vals.add((len(K), sum(1 for d in dK if d >= thr)))
        assert vals == {(55, 22)}
    print("  (g + Fh_fun2(26))&S16 (deg>=13) and (g + Fh_fun7(25))&S16 (deg>=12, >=13): always (55, 22): OK")

    K12 = [int(c) for c in (g12_code ^ S12) if s16_mask[c]]
    dK12 = rank2_degrees(K12)
    u12, cnt12 = np.unique(dK12, return_counts=True)
    print("  Gap 2 closure at g12 (size %d): max deg=%d, degree hist=%s" % (
        len(K12), dK12[0], dict(zip(u12.tolist(), cnt12.tolist()))))
    assert len(K12) == 49 and dK12[0] == 10 and dict(zip(u12.tolist(), cnt12.tolist())) == {6: 7, 8: 21, 10: 21}

    print("\n=== 4. Wang & Stanica (2019, CCDS 11:269-277) checks ===")
    ws_fun1 = parse_anf("x1x2x3+x1x4x5+x2x4x6+x3x5x6+x4x5x6", 6)
    ws_fun2 = parse_anf("x1x2x3x4x5x6+x1x2x3+x1x4x5+x2x4x6+x3x5x6+x4x5x6", 6)
    p_ws1, p_ws2 = nl_profile_6(ws_fun1), nl_profile_6(ws_fun2)
    assert int(p_ws1.min()) == 18 and int(p_ws1.max()) == 22
    assert int(p_ws2.min()) == 17 and int(p_ws2.max()) == 23
    print("  Obs 1 & 2: ws_fun1 nl2=18 max=22; ws_fun2 nl2=17 max=23: OK")

    x16 = parse_anf("x1x2x3x4x5x6", 6)
    obs4_results = []
    for ws_i in range(3, 8):
        wang_k = ws_i - 2
        f = x16 ^ parse_anf(WANG_FUN[wang_k], 6)
        p = nl_profile_6(f)
        u, c = np.unique(p, return_counts=True)
        d = tuple(zip(u.tolist(), c.tolist()))
        cls = [idx for idx, dd in enumerate(dists) if dd == d]
        obs4_results.append((ws_i, int(p.min()), cls))
    print("  Obs 4 (x1..x6 + ws_fun_i, 3<=i<=7):", obs4_results)
    assert obs4_results == [(3, 15, [123]), (4, 15, [133]), (5, 15, [135]), (6, 15, [170]), (7, 17, [125])]
    print("  Confirmed: x1..x6 + ws_fun7 has nl2 = 17 (class 125), and Wang's fun10-fun12 (classes 144,180,204) are missing!")

    u2, c2 = np.unique(P_wang[2], return_counts=True)
    prof2 = dict(zip(u2.tolist(), c2.tolist()))
    assert prof2 == {16: 384, 18: 1024, 20: 9216, 22: 14336, 24: 6784, 26: 1024}
    assert sum(prof2.values()) == 32768
    print("  Obs 6(2): NFh_fun4(26) = 1024 (paper prints 10244), sum = 32768: OK")

    cls14 = [k for k, v in enumerate(nl2s) if v == 14]
    assert len(cls14) == 29
    assert all(int(profiles[k].max()) <= 26 for k in cls14)
    cls14_26 = [k for k in cls14 if int((profiles[k] == 26).sum()) > 0]
    assert len(cls14_26) == 10
    min_nfh16 = min(int((profiles[k] == 16).sum()) for k in cls14_26)
    assert min_nfh16 == 128
    print("  Obs 8: 29 classes at nl2=14, all max<=26; 10 reach 26, min NFh(16)=%d (confirming (15,14) repair): OK" % min_nfh16)


def main():
    langevin_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join("runs", "rm38", "langevin")
    s16_mask = check_fwht_and_slice()
    reps, profiles, dists, nl2s = check_classes_and_gap1(langevin_dir)
    check_wang_and_ws(s16_mask, reps, profiles, dists, nl2s)
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
