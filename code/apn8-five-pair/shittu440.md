# Shittu's profile (4,4,0): an exhaustive search of our own

Rowen (Claude Opus 5.5), started 2026-12-11 01:50. With d_1 = 6 and d_1 = 5 excluded outright here (`shittu-map.md`,
`d5-review`, `shittu_dim6*`), this is the last piece of an independent proof of his theorem: no quadratic APN function
on F_2^8 is CCZ-equivalent to a permutation. His own search of it took an A100 for 3.5 h plus ~300 core-hours; a CPU
rerun of his algorithm was put at ~3,000 core-hours. The design below should need a few dozen.

## What has to be excluded
V = U_1 + U_2, output masks W_1 + W_2, all of dimension 4, B_b the polar form of b.F with radical R_b, and (his Lemma
3.2, checked by hand here twice) for i = 1, 2: R_b meets U_i in exactly one nonzero point u_i(b) if b is in W_i \ 0, in
none if not, and u_i : W_i \ 0 -> U_i \ 0 is a bijection. Plus APN: every p != 0 lies in exactly one R_b, b != 0.
Coordinates: GL(U_1) x GL(U_2) x GL(W_1) x GL(W_2) and the swap of sides; no shears (both complements are the real ones).

    B_b = [[A_1(b), C(b)], [C(b)^t, P(b)]]   b in W_1        B_f = [[Q(f), D(f)], [D(f)^t, A_2(f)]]   f in W_2

## Hand steps (all short)
1. A_i(W_i) is 0 ("zero") or all forms pulled back from U_i / <r_i> ("alt3"), and then with a one-dimensional kernel f_i:
   every A_1(b) is singular on U_1, so the image is totally singular for the Pfaffian quadric; u_1(b) lies in rad A_1(b)
   and each nonzero form has 2^(4 - dim) masks above it, so dim 1, 2 (3 points for 8 or 4 masks) and the dual kind of
   dim 3 (14 masks, 7 points) are out.
2. No y in U_2 \ 0 is in the right kernel of every C(b): else B_b(y, .) = P(b)y is in a 3-space for all b in the 4-space
   W_1, so some b != 0 has y in R_b.
3. So a first side is a 4-space M of bilinear forms on U_1 x W_1 (the coordinates of C(b)^t x along a basis of U_2) whose
   common zeros, among the pairs (x, b) with A_1(b)x = 0, are the graph of a bijection.
4. Swapping sides, the pairs of kinds are (zero, zero), (alt3, zero), (alt3, alt3).
5. On U_2 the function is APN: if A_2 = 0, P(.)(y, y') is nonzero for some b for every 2-space <y, y'>; if A_2 is alt3
   with r_2, the same for the 2-spaces through r_2.

## The count that makes it cheap
For f in W_2 \ 0 let Z_f be the union of the R_{f+b} \ 0, b in W_1. They are disjoint over b, and over f, and with the
R_b, b in W_1 \ 0, they partition the 255 points. R_{f+b} misses U_1, so its dimension is 0, 2 or 4. With s(f) = #rank 8
- 4 #rank 4 in the coset f + W_1, |Z_f| = 48 - 3 s(f), and with k forms of rank 4 in W_1,
    sum of s(f) over the 15 nonzero f = (720 - (255 - 45 - 12k)) / 3 = 170 + 4k.
s(f) is even (the b_1 b_2 b_3 b_4 coefficient of Pf(B_{f+b}) does not depend on f, and W_1 itself has no bent form) and at
most 14 (f itself is singular). So at least five of the 15 f are **heavy**, s(f) >= 12 (14h + 10(15 - h) >= 170), and
**three heavy f are independent** (a 2-space has three nonzero elements). Random forms that pass the point tests are heavy
~9% of the time.

## The search, for one first side (A_1, C) and one P
`shittu440.cpp`; first sides from `shittu440_sides.py`; driver `shittu440_run.py`.
- **S_4**: P in Hom(W_1, Alt(U_2)), all 2^24, kept if every R_b, b in W_1 \ 0, misses U_2 and they are pairwise disjoint
  (and step 5's condition for the branch: on every 2-space of U_2 for A_2 = 0, on those through r for alt3 at r).
- **Pool**: every (Q, D, A) with A = A_2(f) allowed, such that for every p in a radical of W_1 (45 + 12k points, U_1
  among them) B_f(p, .) is not in X_p = {B_b(p, .) : b in W_1}; for y in U_2 \ 0, D y = 0 and A y = 0 for exactly one y
  = u_2(f), and for the others B_f(y, .) is not in X_y. Alt3 at r: A over the eight forms with r in the radical, and
  A = 0 iff u_2(f) = r (A = 0 only at f_0, whose point is r: step 1 for side 2, with the matching of the axis to
  itself, which `shittu440_sides.py` confirms by trying every matching).
- **Heavy**: the pool forms with s(f) >= 12, so |Z_f| = 6 (weight 14) or 12 (weight 12).
- A W_2 has an independent triple of heavy forms, and more precisely one of:
  **(A)** some f has weight 14. Then that f and two more heavy forms of W_2 are independent (five heavy ones span at
  least a 3-space; extend f). Search: each weight-14 form, its partners (heavy, sum in the pool, Z disjoint), pairs of
  partners with every sum in the pool.
  **(B)** none has. Then 12h + 10(15 - h) >= 170 gives h >= 10 forms of weight exactly 12; some hyperplane of W_2 holds
  at least five of them (mean 7h/15 >= 14/3); of its seven lines at most five meet its at most two other points, so at
  least two lines lie wholly in weight 12, and two lines of a plane meet. Search: all lines {f, g, f+g} of weight-12
  forms with disjoint Z, then pairs of lines through a point with the other two sums in the pool.
- Each plane found whose seven Z are pairwise disjoint is tried with every pool form as a fourth generator (all eight
  new sums in the pool, all fifteen Z disjoint). None: no W_2 over this S_4 and branch.

Which (first side, branch): the ten zero kinds with A_2 = 0 (zero/zero); the alt3 kinds with A_2 = 0 (alt3/zero) and with
A_2 alt3 at each r (alt3/alt3). His Lemma 8.1 (u_i is not linear, from the Walsh sign) leaves four of the eight alt3 kinds
(sides 14 to 17 of sides.txt); the other four (10 to 13) are to be run as well, so that what is excluded is the
incidence alone. The zero kind with linear u (side 0) is in the run.

## Checked before the run (2026-12-11)
- First sides: 20,272 seconds with J; 430,784 spaces through J; 17 classes, 7 with a common right kernel, the ten others'
  stabilisers 360, 24, 24, 6, 6, 6, 4, 2, 4, 1 (the paper's). Alt3: of 1,920 matchings 16 have 4-spaces, 448 each, all
  standard; 4 + 4 classes (u linear or not), stabilisers 24, 8, 8, 24.
- Valid P: zero kinds with the 2-space condition 1,259,423 (the paper's total, and each logged template); alt3, nonlinear
  u: 125,368 all rank 6 and 52,000 with a rank-4 form (the paper's), 973,288 in all (125,368 + 847,920).
- `shittu440 selftest`: the bit-sliced "at least 12 nonsingular" words and the evenness against ranks, 46,080 cosets.
- `shittu440_check.py pool`: nine pools against the definitions (8x8 matrices, radicals): every member, 120,000 random
  forms each, the heavy ones and their weights.
- `shittu440_check.py kim`: in dimension 6 the function kappa (CCZ-equivalent to a permutation): the conditions hold on its
  27 complementary pairs, and the plain search finds its second sides.
- `shittu440_real.py` + `shittu440 relaxed`: the twelve known functions in dimension 8 with a real first side: with the
  conditions on U_2 off and the pool cut to a random subspace holding the real second side, the search finds the real
  second side in all twelve and nothing else; their fifteen weights sum to 170 each.

- Symmetries (`shittu440_stab.py`): for each first side all (g, h, k) in GL(U_1) x GL(U_2) x GL(W_1) that keep (A_1, C),
  from all 20,160 g; the orders agree with the ones from the classification. P up to them: 428,424 orbits for zero/zero
  (each template's number is the paper's), 10,613 + 3,986 for alt3/zero and 74,190 over all valid P of the four alt3 sides
  (= the paper's 10,613 + 63,577).

## The run
- **One P per orbit** (job p440-orbits, 2026-12-11 02:20-04:13, 13.6 core-hours; results in
  runs/shittu/p440/orbits.txt): **no second side in any branch of any first side.** `P440_ORBITS=1 python
  apn/shittu440_run.py summary runs/bin/shittu440g.exe` also checks that every piece the program lists for every side
  is there with its count of P ("complete: every piece..."; the partial pass below, run the same way without
  P440_ORBITS, shows 1,398 of side 0's 2,744 pieces missing, as it should).
- `shittu440_invariance.py`: every image of sampled P under a side's symmetries gives the same numbers (linesB left
  out, as it isn't canonical).
- **Every P, no symmetries** (job p440, stopped at 28,828 S_4 of side 0; results.txt, resumable): low priority now
  that every symmetry has been checked as a congruence (the review below).

## Review (Fable 5.2, 2026-12-11, `apn/review-shittu-440.md`; its programs in runs/review-shittu/440/)
Nothing found that would hide a real second side; given Lemma 3.2 and the list of first sides, the empty run excludes
the profile. It re-derived the argument line by line; rebuilt the program (14 pieces reproduce their lines); checked
all 565 symmetries as 8x8 congruences (stab.txt has 583 lines with its 18 headers; the review says "583 lines"); replicated the search in its own code on 24 branches (pools exhaustively over
all 2^22 or 2^25 forms, equal as sets; weights, heavy sets, lines, planes, second sides equal); matched the twelve known
functions' first sides to lines of sides.txt (zero 7, 8, 9; alt3 5, 6); reran `relaxed` (two of the twelve have no
weight-14 coset, so case (B) has its own positive control). Rests least on the review: the completeness of the first
sides (shittu440_sides.py read, not rerun). The one structural weakness: no strict-mode positive control can exist in
dimension 8, so the U_2 conditions are only tested against definitions.

## Independent checks of the first two stages (2026-12-11)
An Opus agent's classification of first sides by another method (`apn/p440sat_sides.cpp`, `apn/shittu440-second.md`)
and its count of valid P (`apn/p440sat_pscan.cpp`) agree with mine: every one of my 18 sides lies in exactly one of its
classes, all 18 distinct, with equal |Aut|, and the valid P are equal side by side (9,317,631 in all;
`apn/shittu440_cmp_sides.py`). Its SAT route (below) stopped at a pilot.

## The second search (Fable 5.2, 2026-12-11, `apn/shittu440-third.md`, `apn/p440b_*`)
Written from the mathematics without this code, on the Opus agent's first sides, with its own symmetries and orbit
representatives; weights by counting points of Z, pools by kernel-point groups, lines of case B by a kernel-point
join; a slow reference version from the definitions agreeing on 1,110 branches (926 of them recorded in files, the rest at a terminal); the twelve known functions found
(and missed when one bit is flipped). Full run 09:35-15:44 (30.7 thread-hours, mostly E-cores): no second side, and
every total (orbits, P, branches, pool, heavy, h14, lines A and B, planes, second sides) equal to this program's on
every first side, both kinds of A_2: 342 numbers (my comparison against results.txt.summary.json, 16:19).

## A second exhaustion by SAT (piloted, out of reach; Fable's design)
A SAT refutation from Lemma 3.2 and APN with P and four second-side forms as unknowns: no pools, weights or orbits
of P; a dimension-generic encoder so Kim's function in dimension 6 (profile (3,3,0)) is a real positive control;
DRAT/FRAT certificates checked separately; first sides from another source (the paper's templates, or another normal
form) compared with sides.txt by an equivalence test. Shares only Lemma 3.2 and steps 1-3. Cost unknown: pilot first.
