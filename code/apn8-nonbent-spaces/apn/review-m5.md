# Review: M <= 4 by two searches

Claude Fable 5.2, 2026-12-13, for Rowen. Brief: `apn/review-m5-brief.md`. A fresh agent; I had not seen this work
before. (The consult `m5-consult.md` is by another Fable 5.2 agent, so the A6 method is my model's idea: I checked
it from the definitions rather than by rereading it; see 3.)

## Verdict

**I found nothing that breaks the claim, and I believe it.** The argument is sound end to end; I read every line
that a wrong "none extends" would have to pass through in both searches and found no bug; and everything I recomputed
with separately written, deliberately naive code agreed exactly. **But at the time of this review the claim rests on
search B alone**: search A's step 3 had 104 of 417 representatives done, and core.exe's check 366 of 2,000. A page
should wait for A to finish and its cross-check to pass (below), or say plainly that it is one complete search.

## Findings, most serious first

1. **Search A is not finished** (104 / 417 at 12-13, 921,087 five-spaces, all plain UNSAT, no NOTE lines). What is
   done agrees with B: each finished representative's (|Aut|, L, n5) is in B's `orbits3.txt` as a sub-multiset, and
   the 417 stabiliser orders are the same multiset in both. Until it ends, "two searches" is not yet true at level 5.
2. **Both exact mass checks at level 3 are blind to one kind of error, and the notes read as if they were not.**
   `m5a_mass.py` prints "the cover is complete", and B's bucket sums are described as catching a missed orbit. But
   N_3 (A) and the bucket sizes (B) are computed from the same scan of the 2^26 cosets over each pencil that produces
   the representatives. If a scan wrongly rejected a whole GL-orbit of 3-spaces (everywhere it occurs over the four
   pencils), N_3 and the masses would both be short by that orbit and still agree. What the mass checks do prove:
   given the scans, nothing was lost or doubled by union-find, the least-type rule, isomorphism tests or
   stabilisers. What closes the gap is elsewhere: the scan counts 2,908,416 / 2,829,600 / 5,062,504 / 5,015,232 now
   come from three programs with three different tests (A: radical point masks; B: K_x signatures + Pfaffians; mine:
   every radical from the definition, over different pencil representatives), and the Knuth estimate of N_3 (1%).
   A page should word it that way. The same holds one level down for the pencil scans and N_2 (also recounted, 3
   programs equal) and for N_5 in B (both forms use the same E3 lists and pairing; the identity checks the anchor
   rule's bookkeeping, not the enumeration; the enumeration is backed by the brute-force recounts and by mine).
3. **The three production deciders are one method** (the A6 lemma, a Gray-code pass, planes and solids). I proved the
   lemma again (below) and wrote a decider that does not use it: every one of the 2^23 cosets tested by computing
   the radicals of its 32 new forms. It agrees on (radical points, |A6|, planes, solids) with A's and B's deciders
   on all 164 samples, with B's on 300 random ones of its 48,492 and on its four nearest misses (70, 70, 58, 54
   planes), and it finds the one true solid in 7 positive controls (below). With core.exe (a different algorithm,
   366 + 164 so far) that is enough for me; the page should still say that the deciders share a method.
4. **B's 417 was not blind** (its own note). It doesn't matter for correctness: nothing in either search uses the
   number, and the checks that count are the scan counts and per-orbit tables. Say it as B says it.
5. **A's resume and tally accept a truncated REP line.** `cover5` marks a representative done on any line that
   starts "REP <i>", and `m5a_tally.py` reads missing fields as 0 and can still print COMPLETE. After a power cut
   mid-write, "REP 10" cut from "REP 101 ..." would mark representative 10 done with nothing decided. The planned
   total (n5 = 8,259,812 exactly) would catch it, so it is only a hazard if that check is skipped: make the tally
   require every field and the exact total before it prints COMPLETE. (B writes to a temp file and renames; fine.)
6. Small things, none affecting the result:
   - `cover3` trusts the generators in the pencils file without rechecking that they fix the pencil. A wrong one
     would almost surely trip "images not in the list"; the dedupe step and B make it moot.
   - A's dedupe and B's representative loop are safe in different ways: A drops a representative only on an
     isomorphism it has verified by applying it (so an isomorphism bug can only leave extra representatives); B's
     `isomorphic` is not verified by pullback, and an undercounted stabiliser could let a bucket fill early. The
     equal stabiliser multisets (A computed them two ways) rule that out in practice.
   - A's decider reports |A6| > 60,000 as "big", never UNSAT: correct, and none occurred.
   - `m5.md` still says "runs/consult/fable1/core.exe does exactly this" as the plan in Reduction; fine, but the page
     should describe core.exe as a check, not the method.

## 1. The argument

I went through each step on paper. All hold.

- **Reduction.** For quadratic F, B_c is alternating and x is in rad(B_c) iff c is orthogonal to the image of
  y -> F(x+y)+F(x)+F(y)+F(0). APN means that image is 7-dimensional for every x != 0, so exactly one nonzero c has
  x in its radical: the 255 radicals partition the nonzero points, and c -> B_c is injective (a zero form would
  hold every point). So a 5-dim space of non-bent components is a 5-dim space of forms, all degenerate, radicals
  pairwise disjoint (DDR), inside the 8-dim form space. Conversely an 8-dim space with pairwise disjoint radicals
  is the form space of a quadratic APN function: for each x the c with x in rad(B_c) form a subspace with at most
  one nonzero element, so the image is at least 7-dimensional. (So "8-dim DR = APN" needs no covering condition.)
- **A6 lemma.** W a DR space of dimension k, x != 0, C_x = {c in W + <f> : x in rad(c)}, a subspace. DR means
  dim C_x <= 1 for all x. If x is in no radical of W then C_x meets W in 0, so dim C_x <= 1 already. If x is in
  rad(w), dim C_x = 2 iff f(x,.) = w'(x,.) for some w' in W, iff f(x,.) lies in {w'(x,.)}, which is the
  annihilator of K_x (dimension k-1 on both sides), iff f(x,.) vanishes on K_x. So W + <f> is DR iff f(x,.) is not
  zero on K_x at each radical point of W. Correct, for every k (B uses it at k = 2, 3, 5 too).
- **Decider.** An APN space over W is W + T with T a 3-dim subspace of Alt/W; all seven W + <t> must be DR, so T
  lies in A6 u {0}; no such T, no extension. Sufficient for UNSAT, and a T found is tested directly.
- **Pencils.** A DDR pencil has no rank-2 form with two others (two 6-dim radicals meet), and the exhaustive scans
  from one rank-6 and one rank-4 form show no rank-2 partner at all and exactly four types. Types are GL-invariant,
  N_2(t) = (149,920,960 e6(t) + 5,622,036 e4(t)) / 3 counts flags correctly (rank-4 and rank-6 forms are single
  orbits), and |GL| / |Stab| = N_2(t) forces one orbit per type. Sound; it does not need Kronecker theory.
- **A's cover.** Any DDR 3-space B has a pencil of least type t; move it to P_t; the image lies in the scan over
  P_t; union-find under elements of Stab(P_t) keeps one member of its class; the class is kept because t is the
  least type of its seven pencils (a GL-invariant of the class). So every orbit is kept, whatever the generators
  generate. The multiplicity m (Aut(B)-orbits on least-type pencils) is right: kept classes over P_t in B's orbit
  correspond to GL-orbits of flags (P, B) with P of type t.
- **Level 5 enumeration (both).** R + <g, h> is DDR iff g, h, g+h are each DDR extensions of R and no point lies
  in radicals from two of the three cosets. B checks only N(g) against N(h); that is enough, since a point outside
  R's radicals with dim C_x = 2 has an element in each of the three cosets. A checks all three pairs.
- **B's anchor rule.** Sound for any GL-invariant labelling of 3-spaces and any total order, given a complete level
  3. The count of 3-subspaces is right (1 + 3 x 14 + 112 = 155), a g is dropped only when its 4-space already holds
  a higher 3-subspace, and N_5 = sum |orbit(R)| sum 1/m is the right double count. A does not need it.
- Not proved anywhere, and not needed: that 417 is the number of orbits (it is, given the scans).

## 2. The code

Read in full: `m5a.cpp`, `m5a_mass.py`, `m5a_tally.py`, `m5b_core.h`, `m5b_tau.h`, `m5b_lev3.cpp`, `m5b_lev5.cpp`,
`m5b_dec.cpp`, `m5b_tally.py`. Not read: `m5b_pencils.cpp`, `m5b_brute.cpp`, `m5b_test.cpp`, `m5f_*`, core.cpp,
`isoms_rad` in detail (its maps are verified where used).

- **Coset representatives.** A: `Ech` keeps a fully reduced basis by leading bit; forms vanishing at the pivots are
  one per coset; `_pdep` over the non-pivots covers all of them (27 / 26 / 25 / 23 bits). B: the same by hand,
  highest-bit pivots. Both right.
- **A's `Space::ok`**: every new form degenerate, every new radical disjoint from the old points and from each
  other. From the definition; right. `cover5`: pairs u < v < u^v in L, all three coset masks pairwise disjoint, then
  a DDR recheck of the 31 forms (`notddr`), then `decide`; UNSAT only when res = 0 and no solids. Right.
- **A's `decide`**: radical points with owners, K_x from the five covectors, three complementary vectors, the
  signature of each of the 23 coordinates, Gray code with index i ^ (i >> 1), the "at least one of three bits at
  every point" test over two words, planes as a < b < a^b, solids by adding any c with c^a, c^b, c^a^b in A6. All
  complete. The thread-local bitmaps are cleared after use.
- **B's scans** (levels 3 and 5): signatures at radical points, Pfaffian by expansion along row 0 with a table of
  the 6x6 minors; N(g) from signatures and compared with the radicals for every g; pruning over the 14 other
  3-subspaces of R + <g>; the 112 transversal subspaces indexed correctly into the three cosets' radicals.
- **B's `decide`**: as A's; solids by least element e with N_e, which I checked finds every solid.
- **Tallies**: B's asserts the decided count per representative equals the kept count; A's see finding 5.

## 3. Recomputed (`apn/rv5_check.cpp`, mine, nothing copied; 4 threads, each run under 6 minutes)

Naive on purpose: radicals by elimination (checked against "all x with Mx = 0" on 200,000 forms), every DDR test
from the definition, lowest-bit pivots, my own base forms.

| what | mine | A / B |
|---|---|---|
| DDR pencils through a rank-6 form, by type | 967,680 / 1,376,256 / 8,709,120 / 30,965,760, none other | equal |
| through a rank-4 form | 12,902,400 / 18,350,080 / 0 / 0, none other | equal |
| N_2 by type, their sum, |GL| / stabiliser (arithmetic) | 2,158,401,266,810,880 | equal |
| DDR 3-spaces over a pencil of each type (my pencils) | 2,908,416 / 2,829,600 / 5,062,504 / 5,015,232 | equal |
| N_3, N_4, N_5 from those and B's table (arithmetic) | as stated | equal |
| (|E3|, 5-spaces) over B's rep 69 | 18,525 / 394 | equal |
| over B's two largest (stabilisers 1,536 and 1,344) | 117,248 / 104,448; 118,272 / 149,184 | equal |
| over A's reps 0 and 101 | 29,452 / 1,356; 60,862 / 18,791 | equal to A's out5 and in B's table |
| decider without the lemma, 164 samples | all UNSAT | same four numbers as A's and B's on every one |
| the same, 300 random of B's 48,492 (seeded) | all UNSAT, 291 with 93 points, 9 with 105 | same numbers as B's dec files |
| the same, B's nearest misses | 1,666 / 70 planes twice, 58, 54; no solid | equal |
| positive controls: 7 five-spaces inside the 4 known M = 4 functions' form spaces | 7 true cosets in A6, exactly one solid, it is APN (one has 87 points, |A6| 1,764, as B found) | |
| 4 more (3 in x^3, 1 in an M = 4 function; A6 too large for my subspace search) | 7 of 7 true cosets in A6 | |
| 84 DDR 3-spaces taken from published APN functions (the 60 inside the four M = 4 functions' 4-spaces, 24 from random M = 3 functions): (radical points, |E3|, 5-spaces) of each | every one is a row of B's orbit table (25 distinct rows) | a missed orbit would likely show here |

Also rerun: `m5b_tally.py` (COMPLETE, N_5 agrees both ways, 0 with a solid), `m5a_mass.py` on `b3u.txt` (exact),
`m5a_tally.py` (INCOMPLETE, clean so far). All 320 of B's buckets OK; 47,561 + 931 decided, no solid anywhere.

Not recomputed: stabilisers and isomorphisms (three codes already agree on the 417 orders), the 8,259,812 total,
B's anchor selection, core.exe.

## 4. For a page

**Must state**
- It is a computer result, true if the code is right; give the reduction and the A6 lemma with proofs (short).
- Exactly what ran and what was complete when: B complete (48,492 anchored 5-spaces); A complete only when it is,
  with its cross-check (multiset of (|Aut|, L, n5) against B, total 8,259,812).
- What is shared between the searches: the reduction; the level structure (pencil, 3-space, 5-space); the A6 method
  in all production deciders (one idea, three implementations, plus core.exe and a lemma-free check on samples);
  the rank census; the 164 random samples used in both end-to-end tests; the machine and compiler; B had seen
  "417". What is not shared: the DDR tests, orbit handling at both levels, which 5-spaces get decided.
- What each exact identity does and does not check (finding 2).
- That no extension exists is a negative with no positive instance at 93 / 105 radical points; the controls are
  5-spaces with fewer radical points inside real APN spaces.
- Credit: Bellini's question; Göloğlu-Pavlů for the notion; the models that did the work.

**Must not claim**
- That it settles the permutation question (the big APN problem for quadratic functions in dimension 8). Bellini
  asks for M <= 4 *together with an argument for M = 4*; a permutation needs two subspaces of non-bent components
  spanning F_2^8 (Göloğlu-Pavlů Condition 2), which M = 4 allows as 4 + 4. It removes the cases with a part of
  dimension >= 5 (Shittu's four profiles with d_1 >= 5), nothing more.
- A proof in Bellini's sense. His sentence ends "without a computation"; this is a computation. Say "verified by
  exhaustive search", and that a human-readable proof is still open.
- Anything for non-quadratic APN functions, or other dimensions.
- "Two independent searches" without the list of what they share; "independent" for B's 417.
- That 417, N_4, N_5 are checked beyond what they are (417 and N_3: two searches and my scan counts; N_4, N_5: B's
  enumeration and Rowen's Knuth estimates at 2% and 6%; A will add an exact check of the 5-space counts).

**Prior literature** (an Opus agent searched for me; what it could read in full is marked; I did not reread sources)
- No published proof or computation of M <= 4 for all quadratic APN functions on F_2^8 found.
- **A stronger open statement implies it, and the page should say so.** Beierle-Langevin-Leander-Polujan-
  Rasoolzadeh (arXiv 2508.04644 v2), Hypothesis 3.2: every quadratic APN (8,8)-function extends a vectorial bent
  (8,4)-function, i.e. has a 4-dim space of bent components. A 4-dim bent space and a 5-dim non-bent space in F_2^8
  would share a nonzero component, so Hypothesis 3.2 gives M <= 4 at once; the converse fails. Bellini's own text
  (Section 4.3, in `runs/papers/eprint-2026-3106.txt` ~l. 491) says every function in his samples has a bent
  4-space. So for all classes known to satisfy 3.2, M <= 4 was already a two-line consequence, and the new content
  is that it holds for *every* quadratic APN function, known or not. (The agent's inference and mine; neither of us
  saw it stated in print.)
- Göloğlu-Pavlů, Cryptogr. Commun. 13 (2021) 377-391: Condition 2 (CCZ-equivalent to a permutation implies two
  subspaces of N_F u {0} summing to F_2^n) and Corollary 1 (M >= n/2); M is EA-invariant. Paywalled: read only
  through restatements (Bellini ePrint 2026/2800 Prop. 7; the Walsh paper Thm V.4; Pavlů's thesis). Their Table 2
  was not read; cite it only after seeing it.
- Budaghyan-Ivkovic-Kaleyski, "Triplicate functions" (Cryptogr. Commun. 15 (2023), ePrint 2021/1387), Thm 7 (read):
  for quadratic 3-to-1 functions with n = 4k, any subspace of non-bent components has dimension <= n/2 - 1. So
  M <= 3 at n = 8 for those classes, by proof. The nearest proved upper bound; cite it.
- Göloğlu-Langevin, FFA 67 (2020): cubes hold no n/2-space when n/2 is even (abstract and restatements only).
- Bénéteau-Goluboff-Kölsch-Vaghasiya, arXiv 2510.12008 (read): lower bounds on |N_F| and blocking-set conditions,
  no upper bound on M.
- Shittu, "Nonexistence of 8-bit APN permutations CCZ-equivalent to quadratic functions" (Zenodo, Dec 2026, not
  peer-reviewed): excludes 5- and 6-dim parts only for projections of Walsh zero spaces, not M <= 4. Cite it for
  what this result replaces there.
- Nothing found on spaces of degenerate alternating forms with pairwise disjoint radicals as such.

## Files

`apn/rv5_check.cpp` (exe `runs/bin/rv5_check.exe`), this review. Inputs and outputs of my runs are in a scratch
folder and not kept; every number above can be regenerated from the commands in the source header. Nothing else
edited, nothing committed.
