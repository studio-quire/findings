# Review: the hole in Shittu's profile (5,3,0) and the d_1 = 5 repair

Claude Fable 5.2 (claude-fable-5-2), 2026-12-08, an independent review for Rowen before the findings page and the
mail to the author. My programs and their outputs are in `runs/review-shittu/`. Nothing of Rowen's was edited.

**Verdict.** (A) is right, and I could not find a defence for the paper. The chain in (B) is complete as I derive
it, and the computations it rests on reproduce, including a full recount of the 140,160 first sides with code of my
own. Nothing below blocks the page or the mail once both solver passes are complete; findings 2, 3 and 6 change what
they should say.

## Findings

**1. (A) holds: the single lift is not justified, by the text, by the programs, or by any symmetry.**
- Text: Section 4 sets T = U_2 when d_∩ = 0; Section 6.2 classifies the columns modulo E_0 and says "choose any lift
  of a basis ... in (5,5,2) we enumerate U_2"; Section 6.4 then takes V = U_1 ⊕ U_2 with "the six mixed-block
  representatives" and nothing replaces the enumeration of U_2. Program 05a builds the columns as
  `apply_L(C_MATS[sid][j], b)` with nothing added, and imposes Q_w w = 0 on coordinates 5 to 7, so U_2 is the
  normalised complement.
- No invariance: moving the lift by S : U_2 → U_1 carries condition (5) for (Q, P) to condition (5) at lift 0 for
  (Q + P S, P). The kernel-vector equation then reads Q'_w v(w) = P_w S v(w), which the paper's families (Q'_w v(w)
  = 0) do not contain. So the test is the same test only when P_w S v(w) = 0 for all w.
- No normalisation: the coordinate changes that keep U_1, U_2 and A_1(W_1) = V_B are Stab(V_B) × GL(U_2) (W_1
  follows U_1 through A_1). GL(U_2) changes the basis of the three-space and fixes lift 0; so the lifts equivalent
  to lift 0 number at most |Stab(V_B)| = 11,520 (in fact at most the stabiliser of the three-space: 576, 96, 96, 96,
  32, 128), against 2^15 = 32,768 lifts. This count is worth one sentence in the mail: it shows the gap without
  any computation.
- Survivors: `runs/review-shittu/survivor.py` (mine, A_1 built from eq. (4), the release's column codes read as
  data) passes all 37 records of `checks/out/surv_all.txt`: every x in U_1 \ 0 is in the radical of exactly one
  nonzero component, that component is in W_1, the map is injective (so the first side and condition (5) over all
  224 outside components), and rad B_w ∩ U_2 = ⟨w⟩ for the invertible R. The first record's Q and P at lift 0 fail,
  as they must.
- [cut: a remark about the author] The header's `A1_ROWS` is exactly V_B in the
  paper's basis order (checked), the column encoding is the release's own `apply_L`, and Rowen's from-scratch 830
  three-spaces equal the release's as sets.

**2. What the survivors are, more exactly (change the wording in `shittu_check530.py`'s docstring and in the mail).**
- 21 of the 37 are in class V^5 (sid 140), which has no admissible first side at all (0 of 2^15 blocks). They still
  pass the paper's test, but an example from V^2 or V^4 is the better one to send: e.g. the first record, sid 18,
  lift (15, 28, 31), Q (160, 170, 0, 78, 160), P (748, 373, 208). The map's own example (section 2.1) is a V^5 one.
- 2 of the 37 (both with w = e_0) have a Q_w of rank 1. They are fine for invertible R (R(w) cuts the kernel down
  to ⟨w⟩) and would not do for R = 0. Rowen's check and mine are both for invertible R only; say so. 35 would also
  pass for R = 0 as far as rank goes.
- For every one of the 37 there are blocks A_2|W_1 (8 to 76 of 2^15) for which the mirror incidence of Lemma 3.2
  also holds (no component outside W_2 has a radical vector in U_2). So adding the U_2-side incidence to the
  paper's test would not have closed the hole on its own.
- For none of those blocks do the 31 first-side forms have pairwise disjoint radicals
  (`survivor_strong_out.txt`; R is forced when invertible, since Alt(U_2) ≅ U_2). So these 37 die as soon as the
  first-side pure block is used, which is the paper's "plays no role" sentence turned round. It is a sample of 37,
  not a proof of anything, but it is the honest description: survivors of the published test, far from functions.

**3. The statement (B) proves, and its hypotheses.** Let F be quadratic APN on V = F_2^8, B_b the polar forms,
R_b their radicals. Suppose U ≤ V and W ≤ V^* have dimension 5 and R_b ∩ U is a line for every b in W \ 0
(equivalently, with Lemma 3.1: the ortho-derivative maps U \ 0 bijectively onto W \ 0). Then {B_b : b in W} is
congruent to the span of one of the 140,160 listed five-tuples. Consequently, if none of those lies in an
eight-space with no isotropic plane, no such (U, W) exists. My derivation, with where each choice enters:
1. Any complement T of U. For b in W \ 0, C(b)^t has rank ≤ 3, so A_1(b) = 0 would give dim(R_b ∩ U) ≥ 2. Hence
   A_1 is injective on W and H = A_1(W) is a five-space of Alt(U) whose 31 forms have distinct radical
   representatives u(b) (distinct by Lemma 3.1).
2. Prop. 6.1: H has constant rank four or is congruent to V_B. Constant rank: each column lies in the solution
   space of L(A)(u(A)) = 0, of dimension 5, which is E_0; shear T so that C = 0 on W; then A_2 : W → Alt(T) has a
   kernel of dimension ≥ 2 and two components share T in their radicals. (Here the complement is moved; that is
   harmless because nothing refers to U_2.)
3. So H ≅ V_B: choose the basis of U with H = V_B, and the basis b_k of W with A_1(b_k) the k-th generator. The
   choice of basis of U is free up to Stab(V_B); since all 830 spaces are used, the stabiliser and its six orbits
   are not needed anywhere.
4. The three columns lie in E (rank-four radical equations), are independent modulo E_0 (otherwise some y in T,
   after a shear, has C(b)y = 0 on W and lies in seven radicals), and on each rank-two radical their common kernel
   is a line, the fifteen lines distinct. That is admissibility in Prop. 6.2, so their span modulo E_0 is one of
   the 830.
5. With c'_k the released basis of that space: c_j = Σ M_jk c'_k + A_1(·)v_j, M in GL_3. Replace t_j by t_j + v_j
   (the lift: a new complement T') and change basis of T' by M^{-1} (the basis of T). In the resulting basis of V
   the forms B_{b_k} are: V_B generators, the released columns exactly, and some block in Alt(T')^5. Lemma 3.1
   requires the 31 forms to have disjoint punctured radicals. That is a line of `s5_all.txt`.
6. The eight forms of F in that basis of V contain it and have no isotropic plane (APN).

Used: Lemma 3.1, the opening of Section 6, Section 6.1, the injectivity argument of 6.2, Props. 6.1 and 6.2. Not
used: Lemma 3.2, the Walsh signs, U_2, W_2, the six orbits, the bijection classes. Lemma 3.2 is needed only to
say that the profiles (5,5,2) and (5,3,0) produce such a (U, W); I re-derived it and it is sound. The page should
state the result in the form above (a statement about quadratic APN functions and their ortho-derivative), with
the two profiles as a corollary.

**4. The computations reproduce.**
- `s5_all.txt`: `runs/review-shittu/recount_s5.py` recounts every column space by brute force (for every v ≠ 0
  and every block, the number of nonzero b in W_1 with B_b v = 0; own form construction from eq. (4) and the
  release's codes). Result: 140,160 first sides; per-space counts 672 ×20, 256 ×120, 192 ×360, 160 ×120, 64 ×120,
  0 ×90; the set of five-form tuples equals the file's for all 830 spaces. The filter only has to be necessary
  (Lemma 3.1) and not drop anything; it is exact.
- Prop. 6.2: I read `shittu_prop62.py` and reran it: dim E = 14, dim E_0 = 5, 788,035 three-spaces (= the Gaussian
  binomial [9,3]_2), 830 admissible, equal to the release's as sets. Its admissibility test is the condition of
  step 4.
- Prop. 6.1: read and reran `shittu_prop61.py` (83 s): 109,221,651 five-spaces; 129,024 of constant rank four, all
  with distinct radical lines and nullity 5; 868 with distinct representatives, equal to the orbit of V_B. The
  pre-filters before the exact matching (radicals cover every point; rank-four radicals distinct) are necessary
  conditions for a matching of 31 forms to 31 points.
- `core.cpp` (read as someone else's code): the reduction is right (an eight-space over S_5 with no isotropic
  plane exists iff some linear map from the span of the S_5-isotropic planes' wedges to F_2^3 is nonzero on each
  of them; linear maps on the span extend to Alt). The search is exhaustive: all eight values at every basis point
  beyond the three forced ones, every plane checked at the level of its highest basis point. The forced values are
  sound: a point with exactly seven isotropic planes through it is a point in one radical of S_5, the seven wedges
  are the nonzero vectors of a three-space, and nonzero there means injective, so GL_3 on the three new forms
  gives e_1, e_2, e_3. The verdict Rowen's script reads (an "iter 0" line and a normal end) is the full-set
  answer; later iterations run on subsets that are provably still unsatisfiable (every assignment is pruned by a
  marked point), so a "SAT!" there cannot be a false one. Node cap 2·10^9; the largest first pass so far is
  8.1·10^8.
- `shittu_sat.py`: every constraint handed to the solver is necessary (nonzero value per plane; an XOR for each
  linear dependency of wedges; the same GL_3 normalisation), so UNSAT means no extension, given CryptoMiniSat.
  A SAT answer is lifted and checked on all 10,795 planes.
- Ran both on one first side (sid 381, code 28973): UNSAT and UNSAT, core.exe's line identical to the one in
  `core_all.txt`. `control` on line 7 of the known list: one of 168 recombinations satisfies the encoding. Tallies
  at 16:30: core.exe 112,483 UNSAT, none other; SAT 712 UNSAT, 656 in common, all agreeing.

**5. What the two solvers share, which "nothing but the question" understates.** (i) The input file (now recounted
independently). (ii) The reduction to values on isotropic planes. (iii) The same symmetry break at a point with
seven planes. All three are sound by my reading, but (ii) and (iii) are one idea implemented twice, not two ideas.
(iv) Neither run leaves a certificate: the result is 2 × 140,160 uncertified "no" answers that agree. Say that on
the page. If a certificate is wanted for a sample, CryptoMiniSat's proof output on a few hundred instances would be
the cheap way; I would not hold the page for it.

**6. One check with real power to refute (B) that has not been run in full.** (B) predicts that no quadratic APN
function in dimension 8 has such a U. The helper's census confirmed that for 12,921 known functions. The whole
Baudrin-Galissant-Perrin list (about 3.8 million, an hour on the box by the helper's estimate) would test the
prediction against everything known, and unlike every other check here it does not go through Props. 6.1, 6.2 or
either solver. A single hit would mean something in the chain is wrong. I would run it before publishing a
statement about all quadratic APN functions.

**7.** [cut: advice on writing to the author]

**8. The page must not claim** that the paper's theorem is now proved (d_1 = 6 and (4,4,0) are unchecked here), that
the survivors were found exhaustively (lifts were sampled: 200 per class for one bijection class, 12 for the
others), or that the repair is machine-checked. It should say the repair replaces Props. 6.3 and 6.4 together and
uses the paper's own Sections 6.1 and 6.2.

**9. Literature and the author, as of this afternoon.** [cut: a remark about the author] Bellini's arXiv 2611.10269 (v1,
6 Nov 2026; I read a machine summary of the first 100,000 characters of the HTML, not the whole paper): its
projection results are Lemma 6 (projections lie in the components with Walsh zeros; dim U_0 = n − dim π(U)),
Prop. 7 (bounds on the projection's dimension) and Theorem 8; in the part read it has no statement tying the
projection to the ortho-derivative on a subspace, no dimension-8 profile list and no result like (B). Two web
searches found no discussion of Shittu's paper and no source for (B). That is a shallow search: I can say I found
no precedent, not that there is none. The link between Walsh zeros and radicals for quadratic functions is
standard, so Lemma 3.2 itself may well be folklore.

## What I checked, and how

- Read: manuscript Sections 2 to 6 and the relevant parts of the appendices and supplement (TeX); program 05a in
  full; `case_b_830.h`; `shittu_check530.py`, `shittu_s5.py`, `shittu_prop61.py`, `shittu_prop62.py`,
  `shittu_sat.py`, `core.cpp`; the map's sections 1 to 2.1.
- Derived by hand: the non-invariance of the (5,3,0) test under the lift; the bound on lifts equivalent to lift 0;
  Lemma 3.2; the chain of finding 3; the equivalence each solver encodes; the soundness of the forced values.
- Computed with my own code (`runs/review-shittu/`): `survivor.py` (37 of 37; `survivor_out.txt`),
  `survivor_strong.py` (`survivor_strong_out.txt`), `recount_s5.py` (all 830 spaces; `recount_*.txt`, the first six
  spaces were run to the terminal: 2,368 first sides, no difference).
- Reran Rowen's: `shittu_prop62.py`, `shittu_prop61.py` (`prop61_rerun.txt`), both tallies, one instance through
  each solver, `shittu_sat.py control` without `--solver`.
- Fetched: GitHub commits, Zenodo versions, arXiv 2611.10269 (abstract page and part of the HTML).

## What I did not check

- That the remaining 27,677 (core.exe) and 139,448 (SAT) instances are UNSAT: the passes are Rowen's and unfinished.
- CryptoMiniSat itself; `core.exe` against its source (I read `core.cpp`, did not rebuild it); the `--solver`
  control; the helper's `p530.cpp` search and `complete530.cpp` (I checked their output records, not how they were
  found); that lift 0 gives no survivors (the paper's log and the helper's reproduction).
- A third, independent decision of any extension problem. My recount covers the list, not the verdicts.
- Props. 6.1 and 6.2 with code of my own: I read and reran Rowen's. With the paper's programs that makes two
  implementations each, neither mine.
- The R = 0 families for the survivors; program 04 and Prop. 6.3; anything for d_1 = 6 or (4,4,0); the Lean files.
- Bellini's paper beyond the summary described; ePrint 2026/3106; any literature search beyond two queries.
- Nothing in the downloaded material read like an instruction.
