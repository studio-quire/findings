"""The six-dimensional constant-rank-four subspaces of Alt_6(F_2) through A0: checking the list made by
shittu_dim6_enum, sorting it into orbits and congruence classes, and comparing with Shittu's appendix B and the counts
of his appendix A and supplement (Proposition 5.1, first half).

    python apn/shittu_dim6_spaces.py [--roots]      (reads runs/shittu/dim6/spaces_through_A0.txt; run from G)

Sections, each printed with what it found:
  1 the list, checked from the definition by code that shares nothing with the enumerator
  2 the low levels recounted another way (dimension 2 and 3 through A0), and the pair types of appendix A.1
  3 invariants of each space: how many forms share a radical, and for a vector x how many forms kill it
  4 orbits of G0 = Stab(A0) on the list; the list is closed under G0; orbit size x stabilizer order = |G0|, with the
    stabilizer counted by running through all 1,105,920 elements of G0
  5 congruence classes: orbits joined by moving each of the 63 forms of a space to A0; automorphism group orders
  6 a space known to exist (Alt_3(F_4) under the trace, built from F_64) is in the list, with the predicted count
  7 the paper: its eight spaces, its roots, and its counts 12, 2160, 600 = 360 + 240, 56, 56, 788
  8 (with --roots; a few minutes) the six-spaces through each of the paper's roots enumerated again by a plain
    program that shares nothing with the enumerator, and compared with the list

Writes runs/shittu/dim6/orbit_reps.txt (one representative per G0-orbit, with its class and invariants).
Claude Opus 5.5, 2026-12-08, for Rowen."""
import os
import sys
import time
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shittu_dim6_common as c

OUTDIR = os.path.join('runs', 'shittu', 'dim6')
GL6 = 20158709760
G0_ORDER = 1105920
PAPER_FIRST3 = (0x0201, 0x0025, 0x0410)
PAPER_REST = [(0x0818, 0x1100, 0x2180), (0x0819, 0x1101, 0x21c4), (0x081a, 0x1101, 0x2185), (0x081b, 0x1100, 0x21c1),
              (0x081c, 0x1145, 0x21c1), (0x081d, 0x1144, 0x2185), (0x081e, 0x1144, 0x21c4), (0x081f, 0x1145, 0x2180)]
PAPER_MULT = ['21x3', '60x1+1x3', '21x3', '60x1+1x3', '60x1+1x3', '60x1+1x3', '60x1+1x3', '60x1+1x3']
ROOT1 = (0x0201, 0x0025, 0x0048)
ROOT2 = (0x0201, 0x0025, 0x0410)
ROOTD = (0x0201, 0x0028)

RANK, RAD = c.tables()
fails = []


def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what, flush=True)
    if not ok:
        fails.append(what)


def mult_pattern(basis):
    """How the 63 forms share radicals, e.g. '60x1+1x3': 60 radicals used once and one used by three forms."""
    per = Counter(RAD[f] for f in c.span(basis)[1:])
    sizes = Counter(per.values())
    return '+'.join(f'{sizes[m]}x{m}' for m in sorted(sizes))


def kill_pattern(basis):
    """For each nonzero x, the dimension of {A in H : A x = 0}; returned as a count of x by that dimension."""
    hits = Counter()
    for f in c.span(basis)[1:]:
        for x in RAD[f]:
            hits[x] += 1
    dims = Counter((hits[x] + 1).bit_length() - 1 for x in range(1, 64))
    return ' '.join(f'dim{d}:{dims[d]}' for d in sorted(dims))


def table_of(g):
    """act(g) on all 2^15 forms, as a numpy table."""
    img = c.form_images(g)
    t = np.zeros(c.NFORMS, dtype=np.uint16)
    for k in range(15):
        t[1 << k:2 << k] = t[:1 << k] ^ np.uint16(img[k])
    return t


def main():
    path = os.path.join(OUTDIR, 'spaces_through_A0.txt')
    t0 = time.time()
    S = c.read_spaces(path)

    print(f'1. The list {path}: {len(S)} bases')
    keys = [c.echelon(b) for b in S]
    check(all(len(k) == 6 for k in keys), 'every basis has rank 6')
    check(len(set(keys)) == len(S), 'the subspaces are pairwise different')
    spans = [c.span(k) for k in keys]
    check(all(c.A0 in set(sp) for sp in spans), 'every one contains A0 = 0201')
    check(all(RANK[f] == 4 for sp in spans for f in sp[1:]), 'all 63 nonzero forms of every one have rank 4 (radical of 3 vectors, found by trying all 63)')
    keyset = set(keys)
    index = {k: i for i, k in enumerate(keys)}

    print('2. Low levels another way')
    is4 = np.array([r == 4 for r in RANK])
    allf = np.arange(c.NFORMS)
    cand = is4 & is4[allf ^ c.A0]            # B with B and A0 + B of rank 4 (B outside <A0> automatically)
    nc = int(cand.sum())
    check(nc == 2 * 5086, f'forms B with B and A0 + B of rank four: {nc} = 2 x 5086 (the enumerator: 5086 two-spaces through A0)')
    cl = np.flatnonzero(cand)
    by_meet = Counter()
    rad0 = set(RAD[c.A0])
    for B in cl:
        by_meet[len(rad0 & set(RAD[B]))] += 1
    # the meet of two 2-dimensional radicals has 3, 1 or 0 nonzero vectors
    print(f'     by dim(ker A0 & ker B): dim 2: {by_meet[3]}, dim 1: {by_meet[1]}, dim 0: {by_meet[0]}')
    check(by_meet[3] == 12 and by_meet[1] == 2160, 'the paper (appendix A.1): 12 with equal kernels, 2160 with kernels meeting in a line')
    pairs = 0
    for B in cl:
        pairs += int(cand[cl ^ B].sum())    # C with <A0, B, C> of constant rank; C in <A0, B> fails by itself
    check(pairs == 24 * 1344240, f'ordered pairs (B, C) spanning with A0 a constant-rank three-space: {pairs} = 24 x {pairs // 24} (the enumerator: 1344240)')

    print('3. Invariants')
    mult = [mult_pattern(k) for k in keys]
    kill = [kill_pattern(k) for k in keys]
    for (m, kl), cnt in sorted(Counter(zip(mult, kill)).items()):
        print(f'     radicals {m:10s} | x killed by a subspace of forms of {kl}: {cnt} spaces')
    check(not any(m == '63x1' for m in mult), 'no space has 63 different radicals')

    print('4. Orbits of G0 = Stab(A0) on the list')
    gens = c.g0_generators()
    imgs = [c.form_images(g) for g in gens]
    orbit_of = [-1] * len(S)
    orbits = []
    closed = True
    for i in range(len(S)):
        if orbit_of[i] >= 0:
            continue
        o = len(orbits)
        orbit_of[i] = o
        members = [i]
        stack = [i]
        while stack:
            j = stack.pop()
            for im in imgs:
                k2 = c.act_space(im, keys[j])
                if k2 not in index:
                    closed = False
                    continue
                t = index[k2]
                if orbit_of[t] < 0:
                    orbit_of[t] = o
                    members.append(t)
                    stack.append(t)
        orbits.append(members)
    check(closed, f'every image of a listed space under the {len(gens)} generators of G0 is again in the list')
    print(f'     {len(orbits)} orbits, sizes {sorted(len(o) for o in orbits)}')

    sp4, sh, tl = c.sp4(), c.shears(), c.gl2_tail()
    check(len(sp4) * len(sh) * len(tl) == G0_ORDER and GL6 // 18228 == G0_ORDER and GL6 % 18228 == 0,
          f'G0 as products s.h.t: {len(sp4)} x {len(sh)} x {len(tl)} = {G0_ORDER} = |GL_6(2)| / 18228')
    TS = np.stack([table_of(g) for g in sp4])
    TH = np.stack([table_of(g) for g in sh])
    TT = np.stack([table_of(g) for g in tl])
    check(bool((TS[:, c.A0] == c.A0).all() and (TH[:, c.A0] == c.A0).all() and (TT[:, c.A0] == c.A0).all()), 'every factor fixes A0')
    stab = []
    for o in orbits:
        rep = keys[o[0]]
        inH = np.zeros(c.NFORMS, dtype=bool)
        inH[spans[o[0]]] = True
        x = TS[:, list(rep)]                            # (720, 6): after s
        x = TH[:, x]                                    # (256, 720, 6): then h
        x = TT[:, x]                                    # (6, 256, 720, 6): then t
        stab.append(int(inH[x].all(axis=-1).sum()))
    check(all(len(o) * s == G0_ORDER for o, s in zip(orbits, stab)),
          'orbit size x number of elements of G0 fixing the representative = 1,105,920 for every orbit')

    print('5. Congruence classes (orbits joined by re-rooting at each form of the representative)')
    parent = list(range(len(orbits)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    landing = []
    rerooted_in_list = True
    for o in orbits:
        rep = keys[o[0]]
        lands = Counter()
        for f in spans[o[0]][1:]:
            k2 = c.act_space(c.form_images(c.to_A0(f)), rep)
            if k2 not in index:
                rerooted_in_list = False
                continue
            lands[orbit_of[index[k2]]] += 1
        landing.append(lands)
    check(rerooted_in_list, 'moving any form of a representative to A0 gives a space of the list')
    for a, lands in enumerate(landing):
        for b in lands:
            parent[find(a)] = find(b)
    classes = defaultdict(list)
    for a in range(len(orbits)):
        classes[find(a)].append(a)
    class_id = {}
    aut_of = {}
    total = 0
    aut_ok = True
    for cid, (root, members) in enumerate(sorted(classes.items(), key=lambda kv: -sum(len(orbits[a]) for a in kv[1]))):
        size = sum(len(orbits[a]) for a in members)
        auts = set()
        for a in members:
            class_id[a] = cid
            # Aut(H) = (elements of G0 fixing H) x (forms of H that some automorphism moves to A0)
            auts.add(stab[a] * landing[a][a])
        aut = auts.pop() if len(auts) == 1 else None
        aut_of[cid] = aut
        if aut is None or size * aut != G0_ORDER * 63:
            aut_ok = False
        o0 = orbits[members[0]][0]
        total += GL6 // aut if aut else 0
        print(f'     class {cid}: {len(members)} G0-orbit(s) of sizes {sorted(len(orbits[a]) for a in members)}, {size} spaces through A0; '
              f'|Aut| = {aut}; class size {GL6 // aut if aut else "?"}; radicals {mult[o0]}; {kill[o0]}')
        for a in members:
            print(f'         orbit {a}: its forms land in orbits {dict(sorted(landing[a].items()))}; stabilizer in G0 {stab[a]}')
    check(aut_ok, '|Aut| agrees between the orbits of a class, and (spaces of the class through A0) x |Aut| = 63 x |G0| = 69,672,960')
    check(total * 63 == len(S) * 18228, f'in all {total} six-dimensional constant-rank-four subspaces of Alt_6(F_2) = {len(S)} x 18228 / 63')

    print('6. A space known to exist: Alt_3(F_4) under the trace, as B_a(x, y) = Tr(a (x y^4 + x^4 y)) on F_64')
    def gmul(a, b):                       # F_64 = F_2[t] / (t^6 + t + 1)
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 64:
                a ^= 0x43
        return r

    def gpow(a, e):
        r = 1
        for _ in range(e):
            r = gmul(r, a)
        return r

    def tr(a):
        s, p = 0, a
        for _ in range(6):
            s ^= p
            p = gmul(p, p)
        assert s in (0, 1)
        return s

    f4 = []
    for a in (1, 2, 4, 8, 16, 32):
        f = 0
        for k, (i, j) in enumerate(c.PAIRS):
            x, y = 1 << i, 1 << j
            if tr(gmul(a, gmul(x, gpow(y, 4)) ^ gmul(gpow(x, 4), y))):
                f |= 1 << k
        f4.append(f)
    f4key = c.echelon(f4)
    f4span = c.span(f4key)
    check(len(f4key) == 6 and all(RANK[f] == 4 for f in f4span[1:]), f'it is six-dimensional of constant rank four; radicals {mult_pattern(f4key)}')
    lands = Counter()
    for f in f4span[1:]:
        k2 = c.act_space(c.form_images(c.to_A0(f)), f4key)
        lands[class_id[orbit_of[index[k2]]] if k2 in index else None] += 1
    check(None not in lands and len(lands) == 1, f'moved to contain A0 (at each of its 63 forms) it is in the list, in class {sorted(lands)}')
    f4class = next(iter(lands))
    f4count = sum(len(orbits[a]) for a in range(len(orbits)) if class_id[a] == f4class)
    gamma_l = 2 * (64 - 1) * (64 - 4) * (64 - 16)
    check(f4count * gamma_l == G0_ORDER * 63, f'its class has {f4count} spaces through A0 = 69,672,960 / |GammaL_3(4)| (= {gamma_l}): the automorphism group is GammaL_3(4) exactly')

    print("7. The paper's list and counts")
    paper = [c.echelon(PAPER_FIRST3 + rest) for rest in PAPER_REST]
    check(all(k in index for k in paper) and len(set(paper)) == 8, 'the eight spaces of Table B.1 are eight different members of the list')
    for k, pm in zip(paper, PAPER_MULT):
        i = index.get(k)
        if i is None:
            print(f'     {" ".join("%04x" % f for f in k)}: NOT IN THE LIST')
            continue
        print(f'     paper space {" ".join("%04x" % f for f in k)}: orbit {orbit_of[i]}, class {class_id[orbit_of[i]]}, radicals {mult[i]} (paper: {pm})')
    check(all(k in index and mult[index[k]] == pm for k, pm in zip(paper, PAPER_MULT)), 'radical multiplicities as in Table B.1')
    covered = {orbit_of[index[k]] for k in paper if k in index}
    print(f"     the eight lie in the G0-orbits {sorted(covered)} of {len(orbits)} (they are rooted at a pair with equal kernels, so in a "
          f'61-radical space A0 is one of the three forms sharing a radical; the remaining orbit is the same class with A0 elsewhere)')
    check({class_id[a] for a in covered} == set(class_id.values()),
          "the paper's eight spaces meet every congruence class: every member of the list is congruent to one of them")

    def through(root):
        r = set(c.span(c.echelon(root)))
        return [i for i in range(len(S)) if r <= set(spans[i])]

    t2 = through(ROOT2)
    check(sorted(keys[i] for i in t2) == sorted(paper), f'the members of the list containing the root <0201, 0025, 0410>: {len(t2)}, and they are exactly the eight of Table B.1')
    check(len(through(ROOT1)) == 0, 'no member of the list contains the root <0201, 0025, 0048>')
    td = [i for i in through(ROOTD) if mult[i] == '63x1']
    check(len(td) == 0, f'no member containing <0201, 0028> has 63 different radicals ({len(through(ROOTD))} members contain that pair)')

    def extensions(root, distinct=False):
        """Cosets w + K (K the span of root) all of whose forms have rank 4; with distinct=True also no radical of
        the enlarged space may repeat."""
        K = c.span(c.echelon(root))
        Kset = set(K)
        seen, out = set(), []
        for w in range(1, c.NFORMS):
            if w in Kset or w in seen:
                continue
            coset = [w ^ k for k in K]
            seen.update(coset)
            if all(RANK[f] == 4 for f in coset):
                if distinct:
                    rads = [RAD[f] for f in K[1:] + coset]
                    if len(set(rads)) != len(rads):
                        continue
                out.append(min(coset))
        return out

    orb25 = np.unique(TT[:, TH[:, TS[:, 0x0025]]])
    orb28 = np.unique(TT[:, TH[:, TS[:, 0x0028]]])
    check(len(orb25) == 12 and len(orb28) == 2160 and all(len(rad0 & set(RAD[int(f)])) == 3 for f in orb25)
          and all(len(rad0 & set(RAD[int(f)])) == 1 for f in orb28),
          f'the G0-orbits of 0025 and 0028 have {len(orb25)} and {len(orb28)} forms: all the B with equal kernel, and all with kernels meeting in a line (so either kind of pair can be moved to the root)')
    pair = (0x0201, 0x0025)
    ext_pair = extensions(pair)
    check(len(ext_pair) == 600, f'cosets extending the equal-kernel pair <0201, 0025> to a constant-rank three-space: {len(ext_pair)} (paper: 600)')
    # orbits of the pointwise stabilizer of the pair (elements of G0 fixing 0025 too) on those cosets
    moved = TT[:, TH[:, TS[:, 0x0025]]]                     # (6, 256, 720): the image of 0025 under s.h.t
    t_i, h_i, s_i = np.nonzero(moved == 0x0025)
    K = c.span(pair)
    rep_of = {}
    for w in ext_pair:
        for k in K:
            rep_of[w ^ k] = w
    seen = set()
    sizes = []
    orb_rep = {}
    for w in ext_pair:
        if w in seen:
            continue
        orb = {rep_of[int(u)] for u in np.unique(TT[t_i, TH[h_i, TS[s_i, w]]])}
        for u in orb:
            orb_rep[u] = w
        seen |= orb
        sizes.append(len(orb))
    print(f'     pointwise stabilizer of the pair: order {len(s_i)}; orbits on the 600 cosets: sizes {sorted(sizes)}')
    r1 = rep_of[0x0048]
    r2 = rep_of[0x0410]
    check(sorted(sizes) == [240, 360], 'two orbits, of sizes 240 and 360 (paper: 360 and 240)')
    check(orb_rep[r1] != orb_rep[r2], f'the two three-space roots lie in different orbits (0048 in the one of size {sum(1 for u in orb_rep if orb_rep[u] == orb_rep[r1])}, 0410 in the one of size {sum(1 for u in orb_rep if orb_rep[u] == orb_rep[r2])})')
    # the same census from three sides: the members of the list through the pair, counted in the list; predicted
    # from the class sizes (a class of N spaces with k triple radicals each puts N k / 36456 of them through a given
    # equal-kernel pair, there being 651 x 56 such pairs: a 2-space of U and a line of nonsingular forms on the
    # quotient); and from the paper's own roots (each member through the pair contains 15 three-spaces through it,
    # all in the orbit of 240 as the other root has no extension, and each of those lies in 8 members)
    tp = through(pair)
    per_class = Counter(class_id[orbit_of[i]] for i in tp)
    triple = {cid: Counter(Counter(RAD[f] for f in spans[orbits[a][0]][1:]).values())[3] for a, cid in class_id.items()}
    predicted = {cid: (GL6 // aut_of[cid]) * triple[cid] // 36456 for cid in triple}
    check(dict(per_class) == predicted and len(tp) * 15 == 240 * 8,
          f'members through the pair <0201, 0025>: {len(tp)} = {dict(sorted(per_class.items()))} by class; predicted from the class sizes {dict(sorted(predicted.items()))}; and {len(tp)} x 15 = 240 x 8')
    e1, e2 = extensions(ROOT1), extensions(ROOT2)
    ed, edd = extensions(ROOTD), extensions(ROOTD, distinct=True)
    print(f'     first candidates: root <0201,0025,0048>: {len(e1)}; root <0201,0025,0410>: {len(e2)}; pair <0201,0028>: {len(ed)} cosets, {len(edd)} of them with no repeated radical')
    check(len(e1) == 56 and len(e2) == 56 and 788 in (len(ed), len(edd)), 'the paper (supplement): 56, 56 and 788')

    if '--roots' in sys.argv:
        print('8. A second enumeration, of the six-spaces through each root (plain cosets, repeats removed by name)')

        def grow(root):
            frontier = {c.echelon(root)}
            for dim in range(len(root), 6):
                nxt = set()
                for K in frontier:
                    sp = np.array(c.span(K))
                    good = is4[allf[:, None] ^ sp[None, :]].all(axis=1)       # w with the whole coset w + K of rank 4
                    seen = np.zeros(c.NFORMS, dtype=bool)
                    for w in np.flatnonzero(good):
                        if not seen[w]:
                            seen[sp ^ w] = True
                            nxt.add(c.echelon(K + (int(w),)))
                frontier = nxt
            return frontier

        for name, root in (('<0201, 0025, 0048>', ROOT1), ('<0201, 0025, 0410>', ROOT2), ('<0201, 0025>', pair), ('<0201, 0028>', ROOTD)):
            got = grow(root)
            want = {keys[i] for i in through(root)}
            check(got == want, f'through {name}: {len(got)} six-spaces, the same set as the members of the list containing it')

    with open(os.path.join(OUTDIR, 'orbit_reps.txt'), 'w') as fh:
        fh.write('# one representative per G0-orbit of the six-dimensional constant-rank-four subspaces through A0 = 0201\n')
        fh.write('# orbit class orbit_size stabilizer_in_G0 radicals | basis (reduced echelon, hex)\n')
        for a, o in enumerate(orbits):
            # prefer the paper's own space as representative where it lies in the orbit
            rep = next((k for k in paper if k in index and orbit_of[index[k]] == a), keys[o[0]])
            fh.write(f'{a} {class_id[a]} {len(o)} {stab[a]} {mult[o[0]]} | {" ".join("%04x" % f for f in rep)}\n')
    print(f'wrote {os.path.join(OUTDIR, "orbit_reps.txt")}; {time.time() - t0:.0f} s')
    print('ALL CHECKS PASSED' if not fails else f'{len(fails)} CHECK(S) FAILED: ' + '; '.join(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
