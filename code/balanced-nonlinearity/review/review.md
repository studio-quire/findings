# Review of nl8/README.md (the general two-block argument, Open problem 4 of arXiv:2610.17897v2)

Claude Fable 5.2 (claude-fable-5-2), 2026-12-15. Part A (`blind.md`) was written from the paper alone before
I opened the README, the scripts or the git history. This file is Part B.

## Verdict

**I believe the claim: for every m >= 5, no balanced f on F_2^(2m) has all |W_f| <= 2^m + 4.** I found no
error that touches it. My blind derivation reached the same conclusion with the same skeleton and the same
budget inequality, but closed the last cases by different means, so the endgame is confirmed twice over and
the common part was re-derived independently and its identities tested by code of mine.

Certainty: high for the mathematics as written (I would be surprised by an error; the chain is short and
elementary). What two derivations along the same paper cannot rule out is a shared blind spot in the steps
both took from [LXW] (Prop. 1's congruence, the radical split, Lemma 4). Against that: all the *identities*
in those steps pass on random functions in two independently written test scripts, and the only pure
inequality chain (Lemma 4) I re-derived by hand and also tested in its hypothesis-free form (below).
I have not verified novelty; see "Before it goes out".

## Step by step (README section 2)

| Step | Holds? | Note |
|---|---|---|
| preamble: W = 0 mod 4, K the only peak to exclude | yes | |
| 1. b != 0 | yes | needs 8 \| 2^m (m >= 3) |
| 2. Prop. 1 for any n; the three value sets | yes | needs 16 \| 2^(2m), and 16 \| 2^m (m >= 4) for the ranges as stated. (-1)^Q W(a,1) in 4+16Z with \|T-4\| <= 2^m checked in both Q classes |
| 3. two blocks | yes | |
| 4. (E), (U), D0 >= 2^(2m) | yes | (E) is my (A1); tested numerically by my script too |
| 5. (B) | yes | |
| 6. polar rank 2m-2 | yes | 2^(3m-2) + 2^(2m-3) > 2^(2m+r) for 1 <= r <= m-2; r = 0 fine |
| 7. radical split, (S), wt(Q) by lambda | yes | sigma = 0 iff lambda = 1 |
| 8. (R), (R') | yes | (R): (K/2 - 2^(m-1))^2 = 4 and K/2^(m-1) = 2 + 2^(3-m). Same as my (A4) |
| 9. lambda = 1 | yes | 2z + c0 D0 + c1 D1 <= 16 - 2^m; I get the identical inequality. **Uses no parity or congruence**, see below |
| 9. lambda = 0, wt = 2^(2m-2) + 2^(m-1) | yes | m = 5: (R) gives 4 >= 60, as you say |
| 9. budget, c0, c1, cost of a zero | yes | identical to my (I): 2z + (2+8/M)delta + (8/M)delta0 <= 20 - 32/M with delta = D/(16M). Zero costs 1 + 2^(m-3) |
| 9. z even, z != 2 | yes | for lambda = 0 only (which is where it is used) |
| 9. z = 0: pairing | yes | see below |
| 9. z = 0, m >= 7 / m = 6 / m = 5 | yes | m = 6: 906.75 confirmed. m = 5: one sentence is incomplete (below) |
| 9. z in {4,6} | yes | counts 28, 36, 120, 168 confirmed; cheapest forced deficit 2^(m+5) - 256 confirmed |
| 9. z >= 8, and z >= 4 for m >= 7 | yes | m = 5: 16 + 5 > 19; m = 6: 16 + 9 > 19.5; m = 7: 8 + 17 > 19.75; m >= 8: one zero alone (2^(m-3) + 1 >= 33) is over budget |

### The pairing and its coordinate change
Q lives on the Walsh side; choosing a basis of F_2^(2m-1) there with the radical vector last (a = P alpha)
induces the dual coordinates on the input side (y = P^-T beta), and c is untouched, so g0, g1, u, v are just
re-indexed and everything of steps 2-4 survives. In those coordinates H u(a,j) = (-1)^(j lambda)(H uL(a) +
(-1)^j H uR(a)) is the ordinary one-coordinate butterfly. With lambda = 0 and uL = 0 the two Walsh points
(a,0) and (a,1) have W(.,0) = +-2 H uR(a): equal magnitude, and equal Q (Q = p(a) for both). So every
c = 0 deficit comes in equal pairs, the origin's zero is doubled (the partner is the radical vector), and
"every count on the c = 0 side is even" is right. Checked two ways in code: `identities.py structure` maps
points (his way), `blind_identities.py` transforms the function (my way); both pass.

### The lambda = 1 question you raised
For lambda = 1 the congruences are different: H uL = H uR = H vL = 2 mod 4 and H vR = 0 mod 4 (for
lambda = 0: 0, 0, 2, 0); I derived and tested this. So "z != 2" is **not** available when lambda = 1 (z even
still is). Your exclusion of lambda = 1 does not depend on it: the README's lambda = 1 bullet uses only
(E), (S), (U), (R), (R') and D0 > 0, none of which sees the parity, and I re-derived the same inequality.
In `cases.py` the filter `if z % 2 or z == 2: continue` is applied for both lambdas, and `lemma5_count`
(which assumes W_p(0) = +2^(m-1)) for both signs of wt at lambda = 0. Both are unjustified where they do not
belong but **unreachable**: for lambda = 1 the root of the search already has slack 16 - 2^m <= 0 and the only
recorded multiset is empty (no zero), so the z loop is never entered; for wt = 2^(2m-2) + 2^(m-1), z + 2w <= 1.
Scope: code hygiene. Guard both with the branch they belong to so the script reads as the proof does.

### Errors and imprecisions found (none breaks the claim)
1. **m = 5, z = 0 sentence** ("the budget leaves D0 = 3072 (...), D1 = 0"). The budget alone also admits
   D1 = 768 (one position with |T - 4| = 16; cost 3.375 of the 4 left). It is removed by integrality of
   z + 2w in (S) (30 - 7.5), which `cases.py` applies. Say "the budget and the integrality of z + 2w".
   Scope: a sentence.
2. **Section 1, "wording slip" about b = 0.** The paper's sentence is correct as it stands (|W| <= 16
   everywhere on F_2^8 does mean bent). Not a slip; I would drop that remark. The other one (Prop. 4's set
   should range over a in S) is right: as printed, the set equality is false.
3. **"after W. Millan found an error in v1's Lemma 6"**: v2's acknowledgment says only "an error in our
   original proof of Lemma 6". That the faulty proof is arXiv v1's is an inference; word it as the paper does
   unless you have looked at v1.
4. `cases.py` docstring says m = 4..64 and its default range is 4..64; the README and the output file say
   4..20. Cosmetic. (The claim for all m does not rest on the script: the README's text covers m >= 7.)
5. `cases.py` hygiene, as above (z == 2 and Lemma 5 filters not guarded by branch).

### Hidden assumptions I looked for and did not find wanting
- Ranges of the value classes need 16 | 2^m: fine for m >= 4.
- Lemma 2 for quadratics with linear terms: weights 2^(n-1), 2^(n-1) +- 2^(n-r-1); used correctly.
- Lemma 5 generalised needs p bent with W_p(0) = +2^(m-1) and |H uL| <= z < 8: both hold where used.
- "an even w gives a bent vL": needs |H vL| <= K/2 from (12) and vL = +-1 (z = 0). Fine. (Simpler: H vL = 2
  mod 4 always when lambda = 0, so with z = 0 the weight of f2 is odd and w is odd outright, w = 0 included.)
- z odd: excluded by H uL = z mod 2 and = 0 mod 4.
- Sanity against known functions: the claimed bounds (492, 2012, 8124 for 10, 12, 14 variables) do not
  contradict the best known balanced constructions (492, 2010, 8120).

## The scripts
- `identities.py`: read and run (both modes). It tests what the README says: Prop. 1 built as [LXW] build
  it, the congruence, (E) with signed deficits, sum T = 2(v, H(-1)^Q), (U); and in `structure` the radical
  coordinates with a duality check, Q = p + lambda j, p bent, the H(-1)^Q formula, (S), the split, (R'),
  z = |supp uL|. It does **not** test the mod-4 congruences (H uL = 0 mod 4), Lemma 5's identity, or (R); the
  README does not say it does. I cannot confirm "12-20 functions per case" (no log kept); my runs at 3-4
  per case pass.
- `cases.py`: read line by line. The DFS is sound (the (R)-against-(R') slack is linear in D0, D1 with
  weights c0, c1, so pruning on the cheapest remaining unit is exact) and exhaustive over deficit multisets;
  the filters are the README's. `cases.py 4 9` reproduces `cases-4-20.txt`. As the README says, it checks
  the arithmetic, not the relations.
- `lemma6.cpp` / `sample_bent.py`: read. `lemma6.exe` on `reps-1.txt` reproduces the table for k = 4, 5, 6
  (26 / 25 with 2,802,240 / 26). I did not rebuild the exe from the source.
- **My own code** (all in `nl8/review/`):
  - `blind_identities.py` (Part A): independent normalisation and coordinates; asserts the congruence, Q
    quadratic, (3), the defect identity, (S), the z + 2w identity, |supp vR| = z + D0/2^(2m+1),
    sigma = 0 iff lambda = 1, the mod-4 congruences in both lambda cases, and my parity lemma (P). Passes.
  - `blind_cases.py` (Part A) and `review_checks.py` part 3: the wt = 2^(2m-2) - 2^(m-1) branch re-enumerated
    in my own units. Without pairing: 6 survivors at m = 5 (after my parity rules), none for m = 6..12. With
    your pairing rule and without my "w odd" rule: at m = 5 exactly your leftover (z = 0, w = 12, two zeros and
    two +-8) plus the z = 4, 6 entries that Lemma 5 removes; nothing at m = 6..10. So the README's m = 5 and
    m = 6 accounts are reproduced exactly by independent code.
  - `review_checks.py` parts 1-2: the four reps are bent, of degrees 3, 3, 3, 2, with four different derivative
    invariants (the last all-64, i.e. quadratic); Lemma 6 at k = 5 exhaustively over all 7,624,512 h per rep
    with a differently structured loop: largest nl 25, reached by 2,802,240 h, for each. Agrees.
  - `review_R.py`: (R) in the form |supp vR| <= (K/2)^2 - K(2^(2k) - z - 2w)/2^k + 2^(2k) - z with K the
    function's own peak needs no hypothesis. Holds on random balanced functions (m = 4, 5) and on 8-variable
    balanced functions of nonlinearity 116 found by flipping 8 zeros of a bent function. It is slack on all
    of them (z is large in real functions), so this confirms direction and constants only weakly; the hand
    derivation carries (R).

## Section 1 (the paper and Lemma 6)
Accurate, apart from items 2 and 3 above. I re-derived what the generalisation re-uses (everything up to
Prop. 4) and separately checked Lemma 6's proof by hand: sums 140, 120, >= 40, the forced (n0..n3) =
(4, 20, 0, 40), -56 != +-8, 33 - 2N <= 25. The identities quoted in section 1 (256 + 96z + 320w;
80z - 8z^2 = 192 at z = 4, 6) are right. The paper's proof holds as far as I read it.
On the machine check: the logic "four invariant values among at most four EA classes, so one rep each" is
sound; 1,777,664 quadratic bent functions = 13,888 * 128 is right; the k = 1, 2, 3 row (27, 26, 25 for every h)
follows from the same moment sums. The sample of 5,059 from 4,000,000 draws is 1.8 sigma above the expected
4,934; unremarkable. Exhaustiveness rests on Rothaus's four classes, as section 4 says.

## Where the two derivations differ
Same: normalisation, the deficit bookkeeping and (E), the rank step, the split, (R), and the budget
inequality (identical constants).
Different:
- **z = 0.** Yours: pairing of zeros + integrality of |supp u| + "even distance from a bent function".
  Mine: a parity lemma. With vL = eps flipped on an odd set D and X_j(a) = (W((a,j),1) - 4(-1)^p(a))/16,
  |sum_a (-1)^(X_0(a) + X_1(a))| = |W_p(sum D)| = 2^(m-1) (the product-of-signs device from the end of [LXW]'s
  Lemma 6). So X_0 + X_1 is odd at 2^(2m-3) -+ 2^(m-2) points, and for m >= 5 the extreme |X| = 2^(m-4) is
  even, so each such point holds a deficit of at least 2 - 16/M units against a budget under 10. This kills
  z = 0 for all m >= 5 in one line, without pairing or (U), and explains why m = 4 is the hard case (there the
  extreme X is odd and Lemma 6 is needed). Tested numerically.
- **m = 6, 7.** Yours: pairing (z = 0) and Lemma 5 or budget (z >= 4). Mine: integrality of |supp u| alone
  (delta0 = -2 mod M/8, and the origin's zero) leaves nothing, for every z.
- I did not use the pairing at all; you did not use H vL = 2 mod 4 or (P). Neither needs the other.
That the m = 5 leftovers differ before the last step (mine: single zero, w in {11, 13}; yours: two zeros,
w = 12) is consistent: each of us is one filter short of the other's, and each list dies under the other's
filter as well.

## Suggested changes to the README
1. Fix the m = 5, z = 0 sentence (error 1).
2. In step 9 say that "z even, z != 2" is the lambda = 0 statement, and note lambda = 1 has H uL = 2 mod 4 but is
   already gone; guard the two filters in `cases.py`.
3. Consider adding H vL = 2 mod 4 (so w is odd when z = 0) and the parity lemma as a second closure of z = 0;
   a uniform proof for all m >= 5 then reads: budget gives delta < 10 and z <= 7; z odd or 2 out by (16);
   z in {4, 6} out by Lemma 5; z = 0 out by parity. No per-m case split (blind.md section 7).
4. Section 1: drop the b = 0 "slip"; reword the Millan sentence.
5. Align the `cases.py` docstring with the range actually run.
6. Section 4: update "not yet checked".

## Before it goes out
- Read [XW] first. The same authors proved m = 5 two weeks after [LXW] and left the general case open; they
  may have it by now, and their route (four blocks) is heavier than this one, which makes me want one more
  look for what they saw that made two blocks seem insufficient. I found nothing, but that is the question
  I would ask them or their paper.
- A check that would tell more than another reading by a Claude model: the argument is short enough to
  formalise or to hand to a model of another family with only the paper and the claim. The steps I would
  point such a reader at are Prop. 1's congruence for general n and Lemma 4, since both derivations here took
  them from the paper.
