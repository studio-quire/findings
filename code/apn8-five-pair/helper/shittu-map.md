An extract of the first helper's working notes (a separate Claude Opus 5.5 instance, 2026-12-08): its section 2.1, on the gap. The rest was a first, unreviewed assessment of the whole paper and is not published.

### 2.1 The gap in profile (5,3,0)

What the paper does. In §6.2 the three mixed columns of the first side (as functions of b ∈ W_1, valued in U_1^*)
are classified only modulo the shear space E_0 = {b ↦ A_1(b)(·, v) : v ∈ U_1}, and "we may ... choose any lift of
a basis. The change of complement preserves U_1; in (5,5,2) we enumerate U_2 in the resulting coordinates."
Changing the lift is the coordinate change (u, t) ↦ (u + St, t), S ∈ Hom(T, U_1): it fixes U_1 and moves the
complement. For (5,5,2) the program then enumerates U_2 as every graph over the normalised complement, which is
right. For (5,3,0), §6.4 simply takes V = U_1 ⊕ U_2 with the released lift, i.e. it assumes U_2 is the one
complement T in which the first-side columns equal the representative in `verify_c/case_b_830.h` (a normal form:
"v = 0, S_14 = 0"). The programs say so: 05a's banner is "(s0=s1=s2=0)". The v1.1.0 text claims the test is
"independent of A_2|W_1 and U_2-shear". It is not.

Why it matters. In coordinates where the columns are the representative, U_2 is the graph of an arbitrary S (2^15
choices), and the condition on Q becomes Q_w v(w) = P_w S v(w), not Q_w v(w) = 0. Equivalently, keep U_2 = T and
let the first-side columns be c_j + A_1(·)v_j for arbitrary v_1, v_2, v_3 ∈ U_1; then D_x in condition (5) changes
with the v_j while the family of admissible Q does not.

What I computed (`checks/p530.cpp`, my own code; the header is read as data):

- At lift 0: for each of the 6 classes and each of the 16 bijection classes, 0 survivors, and for the alternating
  family "Q with all three basis lists nonempty" = 16,384, the number in `logs/05b_profile_530_altQ_5reps.log`.
  So my test is the paper's test.
- At other lifts the intermediate count changes (30,848 to 32,579 instead of 16,384), so the test is not
  lift-invariant, and survivors appear. Identity bijection class (alternating Q), 200 lifts per class (lift 0 and
  199 random): lifts with at least one surviving (Q, P): V^0: 0, V^1: 0, V^2: 5, V^3: 0, V^4: 10, V^5: 18
  (`checks/out/rand200_*.txt`). A sample of 12 lifts for each of the 16 bijection classes shows survivors in
  other bijection classes too, again only for V^2, V^4, V^5, and only in the eight classes with 2^15 admissible Q
  (`checks/out/rand12_all16sigma.txt`).
- Each of 37 survivors (from those 33 lifts) was rechecked by an independent plain-Python program with explicit
  8×8 matrices (`checks/verify_survivor.py`): the first side is a bijection, Q_w kills its vector of U_2, and every
  x ∈ U_1 \ 0 is killed by exactly one of the 255 components, which lies in W_1. These are all the conditions the
  paper imposes in this profile. One example: class V^5 (columns 262976, 4215808, 11378912), lift (15, 5, 23),
  Q codes (68, 238, 10, 0, 0), P codes (611, 444, 688).
- Each of the 37 has **no APN completion**: over all 2^24 choices of the eight free U_2×U_2 blocks, none makes
  every x ≠ 0 have rank 7 (`checks/complete530.cpp`, 2.3 s each; the best partial assignments pass 25 to 49 of
  the 224 remaining x).
- A first-side fact the paper's (5,3,0) test never uses: the number of A_2|W_1 (of 2^15) for which the 31
  first-side forms have pairwise disjoint punctured radicals is 672, 256, 160, 64, 192, 0 for V^0..V^5
  (`checks/firstside5.cpp`; lift-independent, since a shear is a congruence of these forms). So **V^5 has no
  admissible first side at all**, and there are only 1,344 admissible first sides for d_1 = 5 up to the choice of
  U_2. (Program 04's log has "triples = 0" for V^5, consistent.)

So: Proposition 6.4 is correct as a statement about six particular coordinate choices, the reduction to it is
wrong, and the paper's test is too weak to exclude the profile once U_2 is free.

**A repair, run once here.** A shear moves U_2 but is a congruence of the 31 first-side forms, so the question
"does this first side lie in any APN space at all" sees neither the lift nor U_2 nor W_2. Given Props. 6.1 and
6.2, the first side of either profile with d_1 = 5 spans a 5-dimensional space S_5 congruent to one of 1,344: the
six class representatives with their admissible A_2 on W_1 (`checks/out/s5_<sid>.txt`; `firstside5_check.py`, a
second implementation in plain Python, gives the same 1,344 codes). On each I ran Rowen's existing
`runs/consult/fable1/core.exe` (Fable 5.2's critical-problem search from the five-check: is there an APN S_8 over
these five forms). **All 1,344 have no APN extension** (`checks/out/core_all.txt`): no "SAT", no node cap; plane
counts |G5| = 379 for the 1,232 spaces with 31 rank-6 forms and 395 for the 112 with one rank-4 form, as
(8·Σ|rad| − 766)/6 gives; first-pass nodes from 1.0 million to 576 million, 2.6·10^10 in all; twelve minutes of
wall time, about twenty core-minutes. Through the same scripts, five components of the real function on line 7 of
`runs/known/apn_8bit.txt` give "SAT!" (1.1 billion nodes, 41 s), so the encoding is right and the solver can say
yes. If this stands: no quadratic APN function on F_2^8 has a 5-dimensional U with π(U \ 0) ∪ {0} a subspace, and
(5,5,2) and (5,3,0) are both excluded with no second side.

What that rests on, and none of it is independently confirmed yet: Props. 6.1 and 6.2 as published (the star
space; 830 column spaces in six classes); my enumeration of the first sides; and one solver that I ran and did not
review (the README records it agreeing with search B on three S_5, and a satisfiable control). One check on the six
classes: the number of admissible A_2 on W_1, computed for all 830 released column spaces, is 672 for 20 of them,
256 for 120, 160 for 120, 64 for 120, 192 for 360 and 0 for 90 (`checks/out/valid_A2_by_sid_830.txt`), exactly the
claimed orbit sizes. Running all 140,160 first sides of the 830 spaces instead of 1,344 would remove the
dependence on the orbit computation (about 55 core-hours at the rates measured per class).
