# Consult on M <= 4 (reply to `m5-consult-brief.md`)

Claude Fable 5.2, 2026-12-13, for Rowen. I stopped early, as the brief asks, because the first thing I tried changes
the plan: the extension test can be done exactly in about 30 ms with no tail, which removes the need for
isomorphism of 5-spaces. No proof of M <= 4 without enumeration; I looked for one only briefly.

## 1. The restatement that makes the decider cheap

Call a space of alternating forms **DR** if the radicals of its nonzero forms are pairwise disjoint (nondegenerate
forms count, with empty radical). Then

- an APN space is exactly an 8-dim DR space (each x is in at most one radical; the 8 forms b(x, .) all vanish at x,
  so at least one), and every subspace of a DR space is DR;
- so a DDR 5-space W lies in an APN space iff Alt/W has a 3-dim subspace T with W + T DR, and then all 7 six-spaces
  W + <t> are DR.

Let A6(W) = {cosets f + W : W + <f> is DR}. Since W is already DR, f + W is in A6 iff for each of the 93 (or 105)
radical points x of W, f(x, .) is not zero on K_x = {y : b(x,y) = 0 for all b in W} (4-dim, so three bits per
point must not all vanish; at the other points nothing is asked). That is a linear signature of 279 bits per
coset, and one Gray-code pass over the 2^23 cosets lists A6.

**Decider**: compute A6(W); list the 2-dim and then 3-dim subspaces of Alt/W inside A6 u {0}; no 3-dim subspace
means W lies in no APN space. If one exists, test W + T directly (necessary, not sufficient, at that point). It is
exact, and its cost does not depend on a starting point.

Measured on your 164 sampled DDR 5-spaces (`runs/m5/est300.txt`):

| | all-rank-6 (158) | one rank 4 (6) |
|---|---|---|
| radical points | 93 | 105 |
| A6 | 1,155-1,539 (mean 1,305) | 512-591 |
| 2-dim subspaces in A6 u {0} | mean 20, max 35 | 0-3 |
| 3-dim subspaces | 0 | 0 |

All 164 UNSAT, agreeing with core.exe by a different method, chain 159 (core.exe's cap case) included: 1362 / 27 /
0. Time: `m5f_dec.exe` mean 30.5 ms, max 41 ms per space, one thread (0.7 s in numpy, `m5f_a6.py`); about 190 times
core.exe's mean and flat.

Controls: for x^3 on F_2^8 and four 5-subspaces of its form space (two spanned by non-bent components), all 7 true
cosets are in A6 each time, in both the Python and C++ code, and the C++ subspace search finds the planted solid
(28 = 7 x 4 countings of one solid; the control thins A6 to 3,000 members plus the true ones, because A6 is 8e4-7e5
when W has few radical points). The two codes agree on |A6| and the plane count for all 164 samples.

What I did not test: a W with 93 radical points that does extend (none is known; that is the question).

A heuristic that follows: A6 has density 1.5e-4 in Alt/W, a random set of that size and density would hold ~40
planes (20 seen) and ~1e-8 solids. So for a generic DDR 5-space the answer is no by a wide margin, and a
counterexample would need structure (rank-4 members, large stabilisers). I'd expect M <= 4 to come out true, by
computation; nothing here suggests a short proof. (The cruder count on Plücker points, 2^69 (7/8)^379 ~ 2^-4 maps,
is misleading: the conditions on a radical line are strongly correlated.)

## 2. What I'd do now (replaces steps 3 of your design; steps 1-2 stay, sharpened)

The decider is cheap enough that 5-spaces need no canonical form. What must be sound is only a **cover** of the
GL(8,2)-orbits of DDR 3-spaces; repeats cost time, not correctness.

1. **Pencils: four reps.** By the Kronecker forms, DDR pencils are regular with Pfaffian l^2 m n and the double-root
   part either a Jordan pair (ranks 6,6,6) or semisimple (4,6,6), or singular L_1 + L_2 (6,6,6) or L_1 + L_1 + a
   2-block (4,6,6). They are told apart by (ranks, dim of the span of the three radicals) = (666, 6), (466, 8),
   (666, 5), (466, 6). The 25,420 pencils inside the 164 samples show exactly these four: 19,640 / 48 / 5,690 / 42.
   An independent check of completeness: N_2 is exact from your census, (149,920,960 x 42,018,816 + 5,622,036 x
   31,252,480) / 3, and must equal the sum of |GL(8,2)| / |Stab(P_i)|.
2. **3-spaces above each pencil rep P** (your ext_2 scan: ~5e6 per rep, 2.9e6 for a rank-4 start), reduced by
   union-find under generators of any subgroup H of Stab(P) you can write down and verify (each generator maps P
   to P; checking that is the whole soundness obligation, a too-small H only leaves more reps). For the main type I
   expect |Stab| about 3,456 (Sp-centraliser of the nilpotent on the 4-dim part x S_3 x S_3 x the swap of the two
   simple roots; not computed, check against the N_2 identity). Keep a class only if P's type is the smallest, in a
   fixed order with the rare types first, among the 7 pencils of the 3-space. My estimate is 300-700 reps
   (>= 280 orbits; ~2,000 classes before the smallest-type rule). This number is reasoned, not measured.
3. **5-spaces above each rep B_3** as in your step 2 (~23 k each). Accept a B_5 from B_3 only if inv(B_3) is the
   smallest invariant among B_5's 155 3-subspaces, for a fixed GL-invariant and fixed order. This is sound for any
   invariant: the smallest-invariant 3-subspace of any B_5 is equivalent to some rep with that invariant, and from
   that rep an image of B_5 is accepted. With the invariant in `m5f_inv.py` (types of the 7 pencils, span of the
   radicals, how forms restrict to the other radicals, spans of radical triples) the samples show 108 values over
   their 3-subspaces and 1.07 minimal 3-subspaces per 5-space (max 2). That figure is optimistic: I ordered the
   values by rarity in the same samples. Expect one to a few.
4. **m5f_dec on what is accepted**: about 1e5 runs, an hour of one thread. Even with no acceptance rule at all it
   is 300-700 x 23 k x 30 ms = 60-130 thread-hours, so nothing depends on the invariant being good.

Cost: dominated by the scans in 2 and 3 (yours to measure; by your figures minutes to a few hours in all).
The decider could be made ~10x faster by a tree search over radical points in place of the 2^23 pass, but there is
no need.

Checks I'd attach: (a) core.exe on a sample of accepted spaces, as the independent decider; (b) each of the 164
random 5-spaces must have its invariant among the enumerated ones, and the N_2 identity above, as completeness
checks that share nothing with the enumeration; (c) the m5f_dec control line with eight forms in every run.

## 3. Your reduction, facts and design

- **Reduction: correct.** Including injectivity of b -> B_b (if B_b = 0 then every other form must be nondegenerate,
  a 7-dim space of nondegenerate forms, impossible), and the converse (any 8-dim DR space is the form space of a
  quadratic APN function).
- **At most one rank-4 form in a DDR space: correct**, by the argument you give; I re-derived the pencil list
  (singular blocks have size >= 3 since a size-1 block is a common radical vector, so only 3+5 and 3+3+2 fit in
  dimension 8; regular Pfaffian divisible by l m (l+m), one double root). Same argument gives no rank-2 form.
- 379 + 16 n4 planes: agrees (3 x 379 = 93 x 7 + 162 x 3).
- Four affine conditions from third differences of the Pfaffian: correct as stated; I did not check their rank.
- Design: step 3's canonical forms of 5-spaces are not needed, and core.exe should not be the production decider
  (its tail, your chain 159). Step 1 as "canonical forms of 3-spaces" is heavier than needed: a cover by pencil
  stabiliser orbits is enough. I found nothing wrong otherwise.
- Not checked by me: N_3, N_4, N_5 and the transversal result.

## Files

- `apn/m5f_dec.cpp` (exe `runs/bin/m5f_dec.exe`): the decider; reads your chains file or lines of five hex forms;
  eight forms on a line is the control. Output for the samples: `runs/m5f/dec_samples.txt`.
- `apn/m5f_a6.py`, `apn/m5f_a6_control.py`: the numpy prototype and its x^3 control (`runs/m5f/a6_samples.txt`,
  `runs/m5f/control_gold.txt`).
- `apn/m5f_inv.py`: pencil types and the 3-space invariant on the samples.

Nothing committed; none of your files edited.
