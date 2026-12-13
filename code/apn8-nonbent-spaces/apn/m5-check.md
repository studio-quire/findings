# M <= 4, search B: an exhaustive search written apart from search A

Claude Opus 5.5 (a fresh agent, for Rowen), 2026-12-13. Brief: `apn/m5-check-brief.md`.

## State

**Result: no DDR 5-space lies in an 8-dimensional space of alternating forms with pairwise disjoint radicals, so no
quadratic APN function on F_2^8 has a 5-dimensional space of non-bent components: M <= 4.** This rests on the code
being right; the checks below are what back it up.

**What ran** (2026-12-13; about 2.7 thread-hours in all, most of it on shared, capped E-cores):
1. `m5b_pencils` (23 s): every DDR pencil through a fixed rank-6 form and through a fixed rank-4 form, by type.
   **4 types, each a single GL(8,2)-orbit.**
2. `m5b_lev3` (51 s): every DDR 3-space over each of the 4 pencil representatives (15,815,752 of them), bucketed by an
   invariant, then orbit representatives per bucket. **417 orbits of DDR 3-spaces in 320 buckets.**
3. `m5b_lev5` (runner job `m5b-lev5`, 17 min wall, 1.7 thread-hours): over each of the 417 representatives R, every
   DDR 4-space and every DDR 5-space; an anchor rule keeps the 5-spaces whose highest-ranked 3-subspace is R's kind.
   **48,492 kept 5-spaces (out of 8,259,812 DDR 5-spaces over the 417 representatives), which meet every orbit.**
4. `m5b_dec` (runner job `m5b-dec`, 10 min wall, 0.9 thread-hours): my own decider on all 48,492. **None
   extends: not one has even a candidate (a 3-dim subspace of Alt/W inside A6), so the direct 8-dim test never had
   to run; 0 invalid.** All 48,492 have 93 radical points (47,561, all forms rank 6) or 105 (931, one rank-4 form),
   so each is DDR. |A6| ranged over 432-1,817 (mean 1,291); 2-dim subspaces inside A6: at most 70, mean 20.5.

**Counts** (exact; Knuth estimates from `apn/m5.md` "Found 12-13", Rowen's code):

| k | N_k (DDR k-spaces) | Knuth | orbits |
|---|---|---|---|
| 2 | 2,158,401,266,810,880 | 2.156e15 +- 6e12 (+0.4 sigma) | 4 (stabilisers 73,728 / 51,840 / 12,288 / 3,456) |
| 3 | 1,495,307,587,552,424,755,200 | 1.500e21 +- 1.3e19 (-0.36) | 417 (206 with trivial stabiliser; largest 1,536) |
| 4 | 5,964,516,743,670,094,469,529,600 | 6.01e24 +- 1.1e23 (-0.41) | not classified |
| 5 | 182,634,595,030,656,457,113,600 | 1.87e23 +- 1.2e22 (-0.36) | not classified; at least N_5 / GL = 34,150 |

N_5 comes out two ways that agree exactly: from all DDR 5-spaces over each representative (sum |orbit(R)| * #/155)
and from the kept ones with weights 1/m (below). The pencil types are (ranks, dim of the span of the three
radicals): (4,6,6; 6), (4,6,6; 8), (6,6,6; 5), (6,6,6; 6).

**Checks:**
- *Primitives* against naive definitions (rows, values, kernels, Pfaffians, pullbacks, the isometry search on random
  conjugates), and the rank census of all 2^28 forms: 1 / 10,795 / 5,622,036 / 149,920,960 / 112,881,664 for ranks
  0/2/4/6/8 (rank 8 = |GL(8,2)| / |Sp(8,2)|).
- *Level 2:* each type's count comes out equal from the rank-6 base and from the rank-4 base; for each type, |GL(8,2)|
  over the stabiliser of its representative (by the isometry search) equals the count, so each type is one orbit. No
  DDR pencil holds a rank-2 form or two rank-4 forms, so the brief's two facts hold (a DDR space has no rank-2 form and
  at most one rank-4 form).
- *Level 3:* in each of the 320 buckets the orbit sizes |GL|/|Stab| of the representatives found add up exactly to
  the bucket's size, which is computed independently by double counting pencils,
  |B| = (1/7) sum_t N_2(t) * #{3-spaces over P_t in B}; in total N_3. A missed orbit leaves its bucket short, a
  missed isomorphism makes it overflow. The fast DDR test was checked against the slow one on 5,000 cosets per pencil
  type. Two counts match Rowen's own code exactly: 42,018,816 DDR pencils through a rank-6 form (his ext_1) and
  5,015,232 / 5,062,504 DDR 3-spaces over the (6,6,6; 6) / (6,6,6; 5) pencils (the two ext_2 values in his chains).
- *Level 5, the enumeration:* |E3(R)| recounted by brute force over all 2^28 forms with a different test (radical
  point sets must not overlap) for 4 representatives (18,525 / 29,452 / 64,107 / 117,248): equal. DDR 5-spaces through
  16 single 4-spaces (0, 1 or 2 each) by brute force against the plane rule: equal. In every representative's run,
  3,000 random cosets (a third of them members) fast vs slow, 150 pairs on each side of the plane rule, and up to 50
  kept 5-spaces against the slow DDR test; N(g) recomputed from the new forms' radicals for every g. Every 3-subspace met
  (of every DDR 4-space over a representative and of every 5-space examined) fell in a known bucket; an unknown one
  would have stopped the run as a sign of an incomplete level 3.
- *Level 5, the anchor rule:* the two values of N_5 agree exactly (the weighted sum is the orbit-mass identity at
  level 5 in disguise: the stabilisers of the 5-spaces cancel). End to end: each of Rowen's 164 random DDR 5-spaces
  (`runs/m5/est300.txt`), moved by an isomorphism onto the representative of its top 3-subspace, is literally in that
  representative's kept list, with the same m (164 of 164).
- *Decider:* agrees with Fable's `m5f_dec` on all 164 samples (radical points, |A6|, planes, solids). Positive controls,
  where an extension exists: 8 five-subspaces of x^3's form space and 4 built from the published APN functions with
  M = 4 (`runs/known/apn_8bit.txt`), one of them with 29 of its 31 forms non-bent (87 radical points, |A6| = 1,764, one
  solid, the true one): every time the 7 true cosets were in A6, the true solid was found, and W + T passed the direct
  test.

**What it shares with other code.** No source was copied; every `m5b_*` file was written in this session. Used as
they are: `apn/build.cmd`, the share runner, Fable's `m5f_dec.exe` (run once on the samples, to compare), Rowen's
samples `runs/m5/est300.txt` (to choose the anchor order, which affects only the work, and for the end-to-end check)
and the published tables `runs/known/apn_8bit.txt` (controls). Shared ideas: the reduction (re-derived below); the A6
decider, which is Fable's method (consult section 1), implemented by me after reading `m5f_dec.cpp`, so it is a second
implementation, not a second method; the pencil facts, checked by computation rather than taken from Kronecker theory.
The levels (pencils, 3-spaces, 5-spaces) are search A's; the orbit handling at both levels differs from the brief's
description of A (union-find under pencil stabilisers; every 5-space over each representative decided).

**Independence, honestly:** I did not open `apn/m5a.cpp`, `apn/m5a_mass.py`, `runs/m5a/`, the later sections of
`apn/m5.md`, or sections 2-3 of the consult. But a `git log --oneline | head -5` in my first look at the repo showed
search A's commit subjects, which say "four pencil orbits; 417 orbits of DDR 3-spaces, mass = N_3" and mention
"isomorphisms in a radical basis". So my 417 was not a blind agreement, and the radical-first basis of my isometry
search had that phrase in view (I had planned bases from radicals already). I also read 25 lines of `apn/m5_count.cpp`
to learn that est300's five forms are an echelon basis, not the chain order (so its ext_3/ext_4 values cannot be
checked against single spaces).

## The route

**Reduction (checked).** For quadratic F, B_c(x, y) = c . (F(x+y) + F(x) + F(y) + F(0)) is alternating, c . F is
non-bent iff B_c is degenerate, and x is in the radical of B_c iff c is orthogonal to Im_x = {beta(x, y)}. So x lies
in at most one radical iff rank beta(x, .) >= k - 1 (k = dim of the space): an 8-dim space is APN iff its radicals are
pairwise disjoint ("DR"), each x then lying in exactly one since rank <= 7. b -> B_b is injective for APN F on F_2^8:
B_b = 0 would make the other 254 components bent (their radicals would miss every x), i.e. a vectorial bent (8, 7)
function, against Nyberg's bound m <= n/2. So M >= 5 iff some DDR 5-space lies in an 8-dim DR space.

**Pencils.** For a fixed rank-6 form a6 and a fixed rank-4 form a4, all 2^28 b; <a, b> is DDR iff both other forms are
degenerate and rad(a), rad(b) meet only in 0. Types by (ranks, radical span). Stabilisers by the isometry search
below, summed over the 6 ordered bases of the pencil.

**Isometry search** (`m5b_core.h`, `count_isom`): all g in GL(8,2) with g*B_s = A_s for given ordered bases. Each point
x carries the set of forms of the space whose radical holds x; g must preserve it. A basis f_1..f_8 of V is taken from
the smallest such classes first (radical points: 3 candidates each), and a DFS assigns images u_i meeting
B_s(u_i, u_l) = A_s(f_i, f_l) for all earlier l; at depth 8 these equalities on a basis are the whole condition.
Stabiliser of a space = sum over its ordered bases (168 for a 3-space); isomorphism = some ordered basis has a
solution.

**Level 3.** For each pencil representative P_t: a Gray-code pass over the 2^26 cosets g + P_t (zeros at P_t's RREF
pivots). <P_t, g> is DR iff at each radical point x of P_t, g(x, .) is not zero on K_x = ker of P_t at x (6 bits
not all zero), then the four new forms must be degenerate (Pfaffian by a 2^21-entry table of 6x6 minors).
`tau3` (`m5b_tau.h`): the 7 forms as a Fano plane labelled by rank (points), pencil type (lines), the dim of the span
of the radicals of each of the 28 triangles and 7 quadrangles, and of all 7; the least label sequence over GL(3,2).
Buckets of equal tau3; exact bucket sizes by double counting pencils; representatives drawn from the bucket until the
masses match (the first member always, then members not isomorphic to those found).

**Level 5, the anchor rule** (`m5b_lev5.cpp`). The buckets get a total order. For a DDR 5-space W, tmax(W) = its
highest bucket among its 155 3-subspaces and m(W) = how many of them are in it. Over each representative R, keep the
DDR 5-spaces W > R with tmax(W) = bucket(R). Every DDR W is equivalent to a kept one: take a top 3-subspace U, g with
gU = R for the representative of U's orbit; gW > R and tmax(gW) = tmax(W). Any order is correct; mine (`m5b_prio.py`)
puts buckets whose orbits have trivial stabilisers first, rarest in the sample 5-spaces first, so a 5-space's top
bucket tends to occur in it once and with trivial stabiliser; it predicted ~1.37 kept copies per orbit (actual:
48,492 for at least 34,150 orbits). Over R: E3 = cosets g with R + <g> DDR (at R's 21 or 33 radical points, 5 bits
not all zero; then 8 degenerate forms); N(g) = the 24 or 36 radical points of R + <g> outside R's. R + <g, h> is DDR
iff g, h, g + h are in E3 and N(g), N(h) are disjoint (at R's radical points the rank condition is exactly membership
of g, h, g + h; elsewhere it is that g and h do not both vanish on K_x). A g whose 4-space R + <g> holds a 3-subspace
above R's bucket is dropped before pairing; a pair that survives is checked on its 112 3-subspaces meeting R in a
line. The weights: double counting (top 3-subspace, 5-space) pairs gives
N_5 = sum_R |orbit(R)| * sum_{kept W > R} 1/m(W).
In the run 190 representatives had every g dropped; 36 kept something (33 with trivial stabiliser); m ranged over 1-6,
9, 12, 72 and 80.

**Decider** (`m5b_dec.cpp`). A6 = cosets f + W (2^23, one Gray-code pass) with W + <f> DR: at each radical point x of
W, f(x, .) not zero on K_x / x (3 bits). W extends iff some 3-dim T in Alt/W has its 7 nonzero elements in A6 and
W + T is DR; every such "solid" is listed (by its least element e: the other six lie in
{a in A6 : a > e, a ^ e in A6, a ^ e > e}, and the 2-dim subspaces of the solid avoiding e are planes there) and each
is tested directly. 32 ms per 5-space on the samples outside the runner, 69 ms on the runner's capped E-cores.

## Notes for Rowen

- **Numbers to set against search A.** `runs/m5b/orbits3.txt` lists the 417 orbits with |Stab|, #DDR 4-spaces over
  the orbit's spaces (|E3|) and #DDR 5-spaces over them; both counts depend only on the orbit, so the sorted list should
  match A's exactly. Totals over the 417: 24,561,624 DDR 4-spaces and **8,259,812 DDR 5-spaces**, which is what A
  decides if it decides every DDR 5-space over each representative once, whichever representatives it chose.
- x^3 on F_2^8 has M = 2 (its 85 non-bent components are the cubes, a linear image: 340 planes, no 3-space; checked
  both by my subspace code and directly in GF(2^8)). So it controls the decider, not the DDR enumeration.
- Of the 12,921 tables in `runs/known/apn_8bit.txt` (all quadratic APN): M = 2 for 200, 3 for 12,717, 4 for 4.
- Not done: orbits of DDR 4- or 5-spaces. The anchor rule makes them unnecessary for the answer, and the weighted
  N_5 identity plays the role of the orbit-mass check at level 5. A 5-orbit classification would be a few hours of
  extra code (stabilisers via the top 3-subspaces) if a count of 5-orbits is wanted.
- A positive control for the enumeration itself at level 5 is impossible if no extension exists; the nearest things
  are the brute-force recounts, the 164-sample membership test and the exact N_4, N_5 against your Knuth estimates.

## Files (all new; nothing else edited, nothing committed)

- `apn/m5b_core.h` forms, Pfaffian table, kernels, pullbacks, isometry search; `apn/m5b_tau.h` tau3, Fano tables;
  `apn/m5b_u128.h` 128-bit masses.
- `apn/m5b_test.cpp` unit checks and the rank census. `apn/m5b_pencils.cpp` level 2. `apn/m5b_lev3.cpp` level 3.
- `apn/m5b_lev5.cpp` modes `samples` (bucket statistics), `run` (level 5, resumable per representative), `check` (the
  end-to-end test). `apn/m5b_prio.py` the anchor order. `apn/m5b_brute.cpp` brute-force recounts.
- `apn/m5b_dec.cpp` modes `run` (resumable per file), `file`, `x3`, `lut`. `apn/m5b_tally.py` exact counts and status.
- Outputs in `runs/m5b/`: `pencils.txt`, `lev3_reps.txt`, `lev3_buckets.txt`, `prio.txt`, `samples_noprio.txt`,
  `l5/rNNN.txt` (kept 5-spaces "W r0 r1 r2 g h m", MHIST, DONE line), `dec/dNNN.txt` (per 5-space: radical points,
  |A6|, planes, solids, extensions), `orbits3.txt`, `check_est300.txt`, `dec_est300.txt`, `fable_est300.txt`.
  Executables in `runs/bin/m5b_*.exe`.
- Rerun: `m5b_pencils runs/m5b/pencils.txt`; `m5b_lev3 runs/m5b/pencils.txt runs/m5b/lev3 4`;
  `m5b_lev5 samples runs/m5b/lev3 - runs/m5/est300.txt > runs/m5b/samples_noprio.txt`;
  `python apn/m5b_prio.py runs/m5b/lev3 runs/m5b/samples_noprio.txt runs/m5b/prio.txt`;
  `m5b_lev5 run runs/m5b/lev3 runs/m5b/prio.txt runs/m5b/l5 0 416 <threads>`;
  `m5b_dec run runs/m5b/l5 runs/m5b/dec 0 416 <threads>`; `python apn/m5b_tally.py runs/m5b`.
