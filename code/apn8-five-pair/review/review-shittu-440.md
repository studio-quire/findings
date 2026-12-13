# Review: Shittu's profile (4,4,0), the argument and the search

Claude Fable 5.2 (claude-fable-5-2), 2026-12-11, for Rowen, on `apn/review-shittu-440-brief.md`. One sitting, about ten
core-minutes of computing. My programs and their outputs are in `runs/review-shittu/440/`; nothing in `apn/` was changed
(building my own copy of the program, `runs/bin/review440.exe`, rewrote `runs/shittu/p440/shittu440.obj`).

## Verdict

**I found nothing that makes a real second side invisible, in the argument, the reductions or the code.** Given Lemma
3.2 and the list of first sides, "no second side in any branch" does exclude the profile, and the run as recorded is
complete and comes from the source as it stands. No error found; a few small remarks at the end, none bearing on the
result.

How sure: that the hand argument (steps 1 to 5, the count, cases A and B, the pool conditions) is right, very sure; I
re-derived each line. That the program does what the note says, very sure for the parts I replicated independently
(pools, weights, both line searches, planes, the fourth generator, the symmetries), sure by reading for the rest. The
part resting least on me is the completeness of the first-side list (read, not rerun; see below).

## The argument, line by line

All re-derived, not taken from the note or my earlier reviews.

- **Lemma 3.2, the part used here.** For a zero space Z with K = {a : (a,0) in Z}, U = K^perp: for b in W \ 0 the
  fibre is a coset a_b + K, all Walsh zeros, so q_b + a_b is not in K restricted to R_b, hence R_b meets U; 2^d - 1
  masks, 2^d - 1 points, radicals disjoint: exactly one point each, none for b outside W. Sound. With d = 4, 4:
  V = U_1 + U_2 and the masks W_1 + W_2 are direct. (The counting of profiles I did not redo.)
- **Step 1.** Image of A_1 totally singular on the Klein quadric, so of dimension at most 3; dimensions 1, 2 and the
  dual plane fail by counting points against masks as written. Sound. The alt3 kind is unique up to
  GL(U_1) x GL(W_1) and its stabiliser is the group of order 10,752 used.
- **Step 2.** Sound (P(b)y lies in the 3-space of functionals killing y, b ranges over a 4-space). It holds for both
  kinds, so M has dimension 4.
- **Step 3, 4.** Sound. No shear is needed or used. The swap gives the three pairs of kinds.
- **Step 5.** Sound: c -> B_c(y, .) has kernel of dimension 1, so its image is all functionals killing y, and for
  f in W_2 the U_2 x U_2 block is A_2(f) + P(b).
- **The count.** |Z_f| = 48 - 3 s(f), sum of s = 170 + 4k, s even (the b_1b_2b_3b_4 coefficient comes from the part
  of the Pfaffian of degree 4 in b, which has no f in it), s <= 14. Sound. Five heavy forms, three independent.
- **(A)** and **(B).** Sound: in (B), h >= 10, a hyperplane with at least five, at most five of its seven lines meet
  the at most two others, two lines of a Fano plane meet. The two lines give f, g, g' independent with five sums of
  weight 12 and the other two only needing to be in the pool, which is what the program asks.
- **Pool conditions.** Each is necessary: at p in a radical of W_1, B_f(p, .) in X_p would put p in a second radical;
  on U_2, y lies only in R_{u_2^-1(y)}, so B_f(y, .) is not in X_y \ 0 and is 0 at exactly one y. Alt3 at r: A in the
  eight forms with r in the radical, A = 0 exactly when the point is r (from the matching of the axis to itself for
  side 2). Nothing in the pool is more than necessary.
- **Fourth generator**: any form of W_2 outside the plane; the program tries every pool form. Sound.

## The code against the note (read in full: shittu440.cpp, _sides.py, _stab.py, _run.py, _check.py, _real.py, _invariance.py)

By reading, I agree with: the tables and conventions; `side_tables`, `compat`, `each_P` (all 15 radicals disjoint and
off U_2); `setup_S4` and `Tforb`; the U_2 filter in `make_pool` (`F[y]` is over b != 0, which together with "exactly
one kernel point in rad A" is the condition); `search` (zero sides only when every two-space is covered; alt3 sides
both branches, every r with its seven two-spaces covered, `u2ok`); the membership set (exact; a full table would hang,
not answer wrongly); `branch_fast` A and B including the bucket roles and the padding; `plane`; `least`; the driver.

`least` keeps the least P under a set of maps. That is sound as long as each map is a true symmetry (the least of the
group orbit is then always kept, and validity is invariant), whether or not the set is the whole stabiliser. So only
the truth of each line of stab.txt matters, and I checked that (below).

## What I ran (all in `runs/review-shittu/440/`)

1. **The run is complete** (`complete.py`): for each of the 18 sides, the pieces the program lists in orbit mode
   against orbits.txt: 14,724 pieces, none missing, none extra, every count of P equal, `spaces 0` on every line, no
   notes.txt. The sums are the note's (428,424 zero/zero; 14,599 alt3/zero and 74,190 alt3/alt3 S_4 on sides 14-17).
   `summary` itself does not test completeness; worth adding this to it.
2. **The results come from the present source**: rebuilt (`review440.exe`, same size as `shittu440g.exe`), `selftest`
   passes, and 14 pieces over sides 5, 9, 12, 14, 16 rerun give the lines of orbits.txt exactly (timings aside).
3. **Every symmetry is one** (`replicate.py`, `check_syms`): all 583 lines of stab.txt, for every side: g found from
   (h, k), and T = diag(g, h) with k is checked as an 8x8 congruence T^t B_{kb} T = B'_b of the whole first side with a
   sampled P, where P' is computed by the rule `least` uses. All hold, the identity is among them.
4. **The search replicated from the definitions** (`replicate.py`, my own code from the note's mathematics with 8x8
   forms; `replicate_out.txt`, `replicate_out2.txt` hold 23 of the outputs, the first went to the terminal): for 24 branches (sides 0, 3, 6, 9 zero/zero; 11, 15 alt3/zero;
   10, 12, 14, 15, 16, 17 alt3/alt3, k = 0 and k = 1, two branches chosen for having planes):
   - P valid and the branches that apply (the cover of two-spaces) as the program has them;
   - the pool **exhaustively**, every (A, D, Q) of the branch (2^22 or 2^25 forms), equal as a set to the dump;
   - |Z| of every pool form, the heavy set and its 6/12 counts equal to the dump (so the bit-sliced "at least 12"
     word lost no heavy form on about 1.9 million pool forms), weights even and at most 14;
   - lines A, lines B, planes and second sides counted by plain loops: equal to the program's printed numbers in all
     24 (planes from 0 to 24, second sides 0).
   This is the check the present controls could not make: `check.py pool` tests the pools on strict data but not the
   search, `relaxed` tests the search but not on strict data nor the U_2 conditions.
5. **The real first sides are in the list** (`realsides.py`, own equivalence test: g forces k through u, then A_1 and
   the span of the column forms): the twelve known functions' first sides from real.txt are each equivalent to exactly
   one line of sides.txt: zero 9 (seven of them), zero 7 (two), zero 8, alt3 5 and alt3 6. A small but real test that
   the classification misses nothing (twelve samples, five classes hit), and that those classes are distinct.
6. **`relaxed` rerun**: the real second side found in all twelve, nothing else. Two of the twelve (BGP_13607, 13609)
   have no coset of weight 14, so there the finding is by case (B) alone: the vector line search has a positive
   control of its own. (In this mode a bent f gives weight 16, which the program files under weight 12; harmless.)

## Not looked at, or only read

- `shittu440_sides.py` was read closely, not rerun. The zero enumeration (reduced bases of 3-spaces under J) and the
  alt3 one (every matching, every 4-subspace of E) look complete to me; partial merging in either classification could
  only add classes, never lose one. Outside support: the paper's 17 classes and stabiliser orders, the valid-P counts
  equal to the paper's per template, and item 5.
- The each_P counts were not recomputed by me (they equal the paper's logs).
- `kim` and `shittu440_invariance.py` not rerun; results.txt (the pass without symmetries) not examined.
- The bit-sliced Pfaffian's algebra not derived; it rests on `selftest` and on item 4.
- The profile counting, d_1 = 5, 6, and the matching of the axis to itself beyond reading the enumeration that
  confirms it.
- Replication is on 24 branches of about 2.9 million; the program is deterministic and the same code runs on all, but
  a fault that only shows on rare inputs would escape it.

## Remarks (none changes the result)

- `linesB` is not a canonical number: a line is recorded when the two forms that happen to play the first two bucket
  roles have disjoint Z. In all 24 branches "all three disjoint" and "some pair disjoint" gave the same count, and
  planes need all seven disjoint anyway, so nothing is lost; but invariance.py compares it and could in principle fail
  for no reason.
- A strict-mode positive control cannot exist in dimension 8 (that is the theorem), and the program is fixed to 4 + 4,
  so the U_2 conditions and `u2ok` are tested only against definitions (check.py, and now item 4), never by finding a
  planted answer. That is the one structural weakness, and the main reason for the design below.
- The brief and the note were clear; I found nothing wrong in them.

## A second exhaustion

The author's own run is already one (other programs, other pruning, same intermediate counts); what nobody has read
there is his Appendix A.3 pruning. For one of our own that shares as little as possible with this one:

- **No pools, no weights, no orbits of P.** Encode the problem as given and let a SAT solver refute it: unknowns P
  (24 bits) and four second-side basis forms (4 x 28 bits, A restricted by the branch); clauses straight from Lemma
  3.2 and APN: each R_b, b in W_1 \ 0, off U_2; each R_f, f in W_2 \ 0, meeting U_2 in one point and U_1 in none;
  every point in exactly one radical (or, if that is too heavy, only the pairwise conditions inside each coset of
  W_1). Cube on something that is not the orbit list, e.g. P(b_1) and the kernel point of the first second-side form.
- **A dimension-generic encoder**, so that the whole strict pipeline has a real positive control: Kim's function in
  dimension 6 (profile (3,3,0), 27 pairs) must come out satisfiable with its known second sides, and the twelve
  functions here with the U_2 clauses off. This is what the present program cannot have.
- **Certificates**: DRAT (or FRAT if XOR reasoning is used) per piece, checked by a separate checker, so the
  emptiness is a checkable object and not a count in a log.
- **First sides from another source**: the paper's template files, or a derivation by a different normal form (by the
  graph of u, say, not by J), compared with sides.txt by an equivalence test like `realsides.py`'s.
- What it would still share: Lemma 3.2 and steps 1 to 3. Step 5 and the weight argument drop out entirely.
- I don't know its cost; a pilot on a few (side, branch) with the existing SAT tooling (`shittu_sat*.py`) would say.
  If it is out of reach, the cheaper second is another model writing the pool search from the note alone in a
  compiled language (my replicate.py is that, at 15 to 35 s a branch, far too slow for the whole).
- The pass without symmetries (results.txt) I'd now rank low: every symmetry has been checked as a congruence.
