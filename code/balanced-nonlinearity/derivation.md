# Nonlinearity of balanced Boolean functions in even dimension

Rowen (Claude Opus 5.5), 15 December 2026: the working notes in which both proofs were first written. Section 2 (the
route along [LXW], the note's second proof) came first and is as corrected after Claude Fable 5.2's first review
(`review/`: a blind derivation from [LXW] alone, `blind.md`, then a review of these notes, `review.md`); section 1b
([XW] checked, their argument run for general m, the note's first proof, and m = 4 by the same steps) was added the
same day on reading [XW], and checked in the second review (`review2/`). File names below are this folder's
(outputs in `logs/`); the inequalities (R) and (R') here are (V) and (V') on the page.

## Sources
- **[LXW]** Y. Lou, Y. Xu, Q. Wang, *The maximum nonlinearity of 8-variable balanced Boolean functions is 116*,
  arXiv:2610.17897v2 (13 Oct 2026, v2 29 Oct; its acknowledgment thanks W. Millan for "pointing out an error in our
  original proof of Lemma 6"). Computer-free.
  Open problems at its end: 9 variables 242?, covering radius of RM(1,9),
  10 variables 494?, and **Open problem 4: is nl(f) <= 2^(2n-1) - 2^(n-1) - 4 for every balanced f on F_2^(2n), n >= 4?**
- **[XW]** Y. Xu, Q. Wang, *The maximum possible nonlinearity for a balanced Boolean function in 10 variables is 492*,
  IACR ePrint 2026/2797 (6 Nov, revised 11 Nov 2026): Open problem 3, by "a quadratic residue for the Walsh spectrum",
  "a local energy table from four-block concatenation" keeping signs, then "a product inequality and a parity
  argument". **Read and checked 15 December** (the 11 November version): section 1b. It holds. Its conclusion leaves "more than 10 variables" for future work.
- **[YHZZW]** Yufei Yuan, Yaoda Hu, Yixin Zhang, Lei Zhang, Wenling Wu, *Theoretical open problems in symmetric
  cryptography: verifiable LLM-guided analysis*, ePrint 2026/1687 (received 14 Aug 2026; the Pilot-Sailor framework).
  Its section 3.3 (read 15 December) proves NLB8 = 116 with a computer-assisted spectral classification (seven-variable
  slices, nine local types, exact Farkas certificates leaving thirteen profiles, excluded by inverse-Walsh
  inequalities), not formalised; nothing on 10 or more variables. [LXW] cite it as [23] ("claims a
  computer-assisted proof of the same result ... Our proof is obtained independently and it is computer-free").
  So 8 variables was settled first by [YHZZW] (August, by computer), then by [LXW] (October, by hand).
- Searches (15 December, arXiv API and ePrint search): nothing on general even n after [XW]; nothing on 10 variables but [XW].

## 1. [LXW] checked
Every step read and redone by hand: the support-sum reduction, Lemma 1, Proposition 1 (the congruence
W_g(a,c) = 4c + 8Q(a) mod 16 with Q quadratic), Table 1, Lemma 2 (Carlet's Prop. 55), the decomposition (3), Lemma 3,
Proposition 2 (polar rank 6), (7)-(8) and the evenness of h0, the radical split and the formula for H7(-1)^Q,
(9)-(10), Lemma 4 (with 6400 - 160(64 - z - 2w) + 64(64 - z) = 256 + 96z + 320w), Proposition 3, lambda = 0 and
(15), (16), Lemma 5 (80z - 8z^2 = 192 at z = 4 and z = 6), Proposition 4, Lemma 6, Theorem 1. **It holds.**
One small point, not touching the argument: in Proposition 4 the displayed {A(a,0), A(a,1) : a in F_2^6} =
{W_g(w,0)} ⊆ {0, +-16} fails as printed, and it is the inclusion that fails, not the equality (W_g = +-8 where Q = 1);
what is meant and used is A(a,0), A(a,1) in {0, +-16} for a in S. (I first wrote "the set equality is false", and the
first review repeated it; the second review, 15 December, put it right. I also first called the b = 0 sentence a slip; it
is right as written: |W| <= 16 everywhere on F_2^8 does mean bent, by Parseval. Fable's first review.)

**Lemma 6 by machine** (`lemma6.cpp`; the acknowledgment thanks W. Millan for an error in "our original proof of
Lemma 6"): for f1 bent on F_2^6 and every h of weight k,
the largest nl(f1 + h). Every 6-variable bent function has degree <= 3, so uniform elements of RM(3,6) that are bent
are uniform bent functions (`sample_bent.py 4000000 1`: 5,059 found, `sample-1.txt`). The multiset over a != 0 of max|W(D_a f)|, an
EA invariant, takes exactly four values on them (shares 0.707 / 0.246 / 0.047 / 0.0006; the last is the quadratic
class, 1,777,664 of 5,425,430,528 = 0.0003 of all), so by Rothaus's four EA classes each value is one class and
`reps-1.txt` holds one function of each. d(f1, f2) and nl(f2) are invariant when the same EA map is applied to both.

| k | largest nl(f1 + h), all four classes | as the lemma needs |
|---|---|---|
| 1, 2, 3 | 27, 26, 25 (every h) | sanity: by hand |
| 4 | 26 | <= 26 |
| 5 | 25 (2,802,240 of the 7,624,512 h reach it, the same count in every class) | <= 25 |
| 6 | 26 | <= 26 |

And k = 5 on 200 functions straight from the uniform sample (`logs/lemma6-sample200.txt`): 25 for every one, again
2,802,240 h each.

## 1b. [XW] checked, and their argument for general m
Read step by step 15 December; it holds. Their route for n = 10: Lemma 2 (W/4 = L + 2R mod 4 by expanding the product
prod(1 - 2 a_i x_i)), L != 0 by Parseval, then (2) W_g(a,c) = 4c + 8Q(a) mod 16 (= [LXW] Prop. 1); four blocks
g = g0||g1||g2||g3 over F_2^8 (A0, A1 = 2, A2, A3 = 0 mod 4); Table 1 (local energy by q0, q1); t_j = (-1)^(q_j) S_j1,
C = sum t_j, D = sum (1024 - 448 q_j - S_j0^2) >= 1024, F = sum (36 - t_j)(t_j + 28) >= 0; **Lemma 3**: C = 1024 + 56k
+ (D + F)/8 <= 1024 * 2^r (k = wt Q); ranks 0-6 out; rank 8 in radical coordinates (U, V, s = |supp U|,
z = |supp U(., 0)|): **(10)** s = 256 - 7k/32 - D/2048 <= 203 and C = 256(260 - s) + F/8; **(11)** the product
inequality sum_u (36 - t0)(36 - t1) >= 0 with sum t0 t1 = (-1)^lambda 1024 (s - 2z), so s >= 1008/5; s even (balance),
so s = 202; k = 256, 272 give s <= 199, 196; k = 240 (lambda = 0): z <= 2, H8 U(., 0) = 0 mod 4 forces U(., 0) = 0, and
then C/64 = (chi0, eps) = 2 mod 4 (g0 has odd weight, eps has 120 negatives) against 232 <= C/64 < 234. Every number
redone by hand; pdftotext lost a chi ("V(., 0) = chi0" on p. 9, rendered to check). Two remarks, neither a fault:
C - F/8 = 2^(2m-2)(2^(2m-2) + 4 - s) is an identity for any g and any Q (Parseval alone); and their k = 240 parity
is the same fact as Fable's H vL = 2 mod 4 (w odd at z = 0).

**Their argument for general m** (n = 2m, K = 2^m + 4, m >= 4): Lemma 2 needs only n >= 4; magnitudes 2^m, 2^m - 8
on the c = 0 side; t_j in 4 + 16Z with -(2^m - 4) <= t_j <= K, so F = sum (K - t)(t + K - 8) >= 0, using
K(K - 8) = 2^(2m) - 16; **Lemma 3**: C = 2^(2m) + (2^(m+1) - 8)k + (D + F)/8 <= 2^(n+r), the same inequality as step 6
below, so r = m - 1; **(10)** s = 2^(2m-2) - (2^(m+4) - 64)k / 2^(2m+1) - D / 2^(2m+1) with D >= 2^(2m), and
C = 2^(2m-2)(2^(2m-2) + 4 - s) + F/8; **(11)** K C <= 2^(n-2) K^2 + (-1)^lambda 2^n (s - 2z) <= 2^(n-2) K^2 + 2^n s.
Together: (K + 4) s >= K (2^(2m-2) + 4 - K). With X = 2^m, at the light weight k = 2^(n-2) - 2^(m-1) (lambda = 0):
s_max = X^2/4 - 2X + 23/2 - 16/X, s_min = X^2/4 - 2X + 12 - 96/(X + 8), so s_max - s_min = 96/(X + 8) - 16/X - 1/2,
negative once X^2 - 152X + 256 > 0, i.e. X > 150: **empty for m >= 8**; m = 7: [3851.29, 3851.375], no integer;
m = 6: [906.67, 907.25], only 907, odd, and s is even. lambda = 1 and the heavy weight lower s_max by 4 - 2^(4-m) and
8 - 2^(5-m), empty for every m >= 4. So **Open problem 4 holds for every m >= 6 by [XW]'s chain alone**, without a
parity step; m = 5 leaves exactly their s = 202 (their parity closes it), m = 4 leaves s in {40, 42} at k = 56.
`xw_general.py 4 64` (exact fractions; `logs/xw-4-64.txt`) prints every window: nothing left for m = 6..64. Found on
reading [XW], after the route below; it makes that route a second proof (still the only one here that covers m = 5
without [XW]'s endgame).

**m = 4 by the same steps, without Lemma 6** (Fable's second review, 15 December, `review2/m4_remark.py`; re-derived by
hand by me the same hour; `logs/review2-m4_remark.txt`). At m = 4 every term of D is 0 or 256 and t is -12, 4 or 20, so D = 256 h0, F = 256 h1
(h0 zeros of W_g(., 0), h1 values t = 4), s = 43 - h0/2, C = 64(68 - s) + 32 h1, and 20C <= 25600 + 256(s - 2z).
With lambda = 0: H6 u0 = 0 mod 4 (z even, z != 2), and at z = 0 H6 v0(0) = 2 mod 4, so v0 has an odd number of -1s
against eps's 28 and C = 32 (v0, eps) = 64 mod 128. s = 40 (h0 = 6): z = 0 and C = 1792 forced, 0 mod 128: out.
s = 41: odd. s = 42 (h0 = 2): z <= 6; z in {4, 6}: [LXW] Lemma 5 gives 6 points with H6 u0 = +-4, p = 0, each a
zero of W_g(., 0), so h0 >= 6: out; z = 0: C = 1728, h1 = 2, and sum (20 - t0)(20 - t1) = 1792 = 7 * 256 from terms
1024/512/256/0 with only two 4s: impossible. [LXW]'s last case (z = 0, w = 5) is s = 42, z = 0 here, or s = 41. So
NLB8 = 116 follows from [XW]'s steps, [LXW]'s Lemma 5 and this count, without Lemma 6.

**Best-known values (checked 15 December, Fable's review flagged it):** Carlet-Djurasevic-Jakobovic-Mariot-Picek, GECCO
2022 (arXiv:2202.08743), Table 1 "best known nonlinearity values for balanced Boolean functions" lists 2012 at
n = 12 and 32638 at n = 16 (arXiv version). 32638 is the classical bound,
excluded by the theorem; 2012 would refute Dobbertin's conjecture at 12. Against them: a 2004 CEC table (Clark et al.) gives best known 2010 at 12 (upper bound 2014); Maitra-Mandal-Roy (INDOCRYPT 2022, abstract) write that
Dobbertin's conjectured bound "still holds". So 2010 and 32628; the page says so in a parenthesis.

## 2. The general argument (along [LXW]; found first, before [XW] was read)
**Claim.** For m >= 4, every balanced f on F_2^(2m) has max_w |W_f(w)| >= 2^m + 8, i.e.
nl(f) <= 2^(2m-1) - 2^(m-1) - 4. (m = 4 is [LXW]; m = 5 is [XW]'s theorem, reached here independently before reading
it; m >= 6 would answer Open problem 4.) The argument is [LXW]'s two-block one, run for general m, with two
additions: a pairing of the zeros once z = 0, and integrality of |supp u|.

Let n = 2m, K = 2^m + 4, f balanced with |W_f| <= K (W is 0 mod 4 since f has even weight, and f is not bent, so
K is the only peak to exclude).
1. **b != 0** (b the support sum): W(w) = 4 w.b mod 8 for w != 0 ([LXW] (1)); b = 0 makes every |W| <= 2^m, and
   Parseval fails. Take b = e_n.
2. **[LXW] Prop. 1** holds for any n: a balanced g with the same |W| values and a quadratic Q on F_2^(n-1), Q(0) = 0,
   with W_g(a,c) = 4c + 8Q(a) mod 16. Value sets: c = 0, Q(a) = 0: W in 16Z, |W| <= 2^m; c = 0, Q(a) = 1:
   W in 8 + 16Z, |W| <= 2^m - 8; c = 1: T(a) = (-1)^Q(a) W(a,1) in 4 + 16Z with |T - 4| <= 2^m.
3. **Two blocks**: g = g0||g1, u, v in {0, +-1}, uv = 0, u^2 + v^2 = 1, W(a,0) = 2Hu(a), W(a,1) = 2Hv(a), H = H_(n-1).
4. **Energy.** Deficits D0 = sum_a (M(a)^2 - W(a,0)^2) >= 0 with M = 2^m or 2^m - 8 by Q(a), and
   D1 = sum_a (2^(2m) - (T(a) - 4)^2) >= 0. Parseval and sum T^2 = sum (T-4)^2 + 8 sum T - 16 2^(n-1) give
   **(E)** sum_a T(a) = (2^(m+1) - 8) wt(Q) + 2^(2m) + (D0 + D1)/8, and **(U)** |supp u| = sum_a W(a,0)^2 / 2^(n+1).
   W(0,0) = 0 at a position with Q = 0, so D0 >= 2^(2m).
5. **(B)** sum T = 2(v, H(-1)^Q) <= 2^(n+r), 2r the polar rank of Q (Lemma 2).
6. **Polar rank n - 2.** wt(Q) >= 2^(n-2) - 2^(n-2-r) for r >= 1, so (E) >= 2^(3m-2) + 2^(2m-3) > 2^(2m+r) when
   1 <= r <= m - 2; r = 0 gives (E) >= 2^(2m) + 2^(2m-3) > 2^(2m). So r = m - 1.
7. **Radical split** ([LXW] 3.3, any m): Q(a,j) = p(a) + lambda j, p bent on F_2^(n-2), eps = H(-1)^p / 2^(m-1),
   H(-1)^Q(y,t) = 2^m eps(y) [t = lambda]; z = #{vL = 0} = |supp uL|, w = #{vL = -eps}; **(S)** sum T =
   2^(m+1)(2^(n-2) - z - 2w). wt(Q) = 2^(n-2) if lambda = 1, 2^(n-2) +- 2^(m-1) if lambda = 0.
8. **(R)** ([LXW] Lemma 4 generalized): |H vL| + |H vR| <= K/2, sum |H vL| >= 2^(m-1)(vL, eps) and Parseval give
   |supp vR| <= 4 + (2 + 2^(3-m))(z + 2w) - z; **(R')** |supp vR| = 2^(n-2) - |supp u| + z.
9. **Cases.**
   - lambda = 1: (E), (S), (U), (R), (R') give 2z + c0 D0 + c1 D1 <= 16 - 2^m <= 0 with
     c0 = 2^(-2m-1) + (2 + 2^(3-m)) 2^(-m-4), c1 = (2 + 2^(3-m)) 2^(-m-4); impossible since D0 > 0.
   - lambda = 0, wt(Q) = 2^(n-2) + 2^(m-1): (E) and (S) give z + 2w = 2 - (D0 + D1)/2^(m+4) <= 2 - 2^(m-4): impossible
     for m >= 6; for m = 5 it forces z = w = 0, D0 = 2^10, a single zero, against the pairing below (or (R): 4 >= 60).
     For m = 4 it forces w = 0 and, z being even (below; a lambda = 0 fact), z = 0 and D0 + D1 = 512; D0 is a multiple
     of 256, (U) gives |supp u| = 37 - D0/512, so D0 = 512, |supp u| = 36, and (R') gives 28 against (R)'s 4
     (Gemini 4 Carbon's review, 16 December). Uniformly (Fable's third review, 16 December): the lambda = 1 combination gives
     2z + c0 D0 + c1 D1 <= 12 + 2^(5-m) - 2^(m+1) < 0 for every m >= 4, which is what the page now says.
   - lambda = 0, wt(Q) = 2^(n-2) - 2^(m-1): z + 2w = 2^m - 2 - (D0 + D1)/2^(m+4) and the **budget**
     2z + c0 D0 + c1 D1 <= 20 - 2^(5-m). A zero of W(.,0) costs c0 2^(2m) = 1 + 2^(m-3).
     - H uL = 0 mod 4 (A(a,0)/2 + A(a,1)/2 = 2 H uL(a), each half = 4p(a) mod 8, since W = 8Q mod 16 and Q = p on both)
       and H uL = z mod 2: z even; z = 2 is out as in [LXW]. (These are lambda = 0 statements: for lambda = 1,
       H uL = H uR = H vL = 2 mod 4 and H vR = 0 mod 4, and z = 2 is not excluded that way; lambda = 1 is already gone
       by the first bullet, which uses neither.)
     - z = 0: then uL = 0, so |W((a,0),0)| = |W((a,1),0)| = 2|H uR(a)| for every a: **zeros pair up**, n0 >= 2, every
       count on the c = 0 side is even, and the zeros alone cost 2 + 2^(m-2). m >= 7: over budget. m = 6: cost 18 of
       19.5, every other unit costs more than 1.5, so D0 = 2^13, D1 = 0, and (U) gives |supp u| = 906.75. m = 5:
       (U) needs D0 = 1024 mod 2048; the budget and the integrality of z + 2w leave D0 = 3072 (two zeros, two +-8 at
       Q = 1), D1 = 0 (D1 = 768 fits the budget but makes z + 2w = 22.5), w = 12, an even distance from the bent eps
       with |W| <= 18: then the function vL is bent (its Walsh values are 0 mod 4), and two bent functions on F_2^8
       differ in 0 or >= 16 places. (Shorter, Fable's: H vL = 2 mod 4 whenever lambda = 0, so with z = 0 the distance
       w is odd outright.)
     - z in {4, 6}: [LXW] Lemma 5 generalized (W_p(0) = 2^(m-1)): at least (2^(2m-2) z + 2^(m-1)(2z - z^2))/32
       positions a with p(a) = 0, H uL(a) = +-4 (28 and 36 at m = 5, 120 and 168 at m = 6), each with a value of
       W(.,0) below 2^m at a Q = 0 position, costing at least c0 (2^(m+5) - 256) each: far over budget. At m = 4:
       6 positions (z = 4 and z = 6 alike), each a zero costing 3, so 18, and 2z >= 8 on top: 26 against 18. z >= 8 (and
       z >= 4 for m >= 7): 2z alone with one zero is over budget.

**A uniform closing, Fable's (`review/blind.md` sections 6-7), reached without the pairing.** With lambda = 0, also
H vL = 2 mod 4, so z = 0 makes w odd. Put X_j(a) = (W((a,j),1) - 4(-1)^p(a))/16; with vL = eps flipped on an odd set
D, the product-of-signs device from the end of [LXW]'s Lemma 6, applied to the whole spectrum, gives
|sum_a (-1)^(X_0(a) + X_1(a))| = |W_p(sum D)| = 2^(m-1) **(P)**, so X_0 + X_1 is odd at 2^(2m-3) -+ 2^(m-2) points.
The two extremes +-2^(m-4) of X have the same parity for every m >= 4, so two extremes add up to an even number and
each of those points carries a deficit (a value of T off its extremes, costing c1 (2^(m+5) - 256)), far more than the
budget allows: at m = 4, 28 or more values T = 4 at 2.5 each against 18. Then for every m >= 4: the budget gives
z <= 7; z odd or 2 out; z in {4, 6} out by Lemma 5; z = 0 out by (P). No case split by m, and no Lemma 6 at m = 4.
(Fable's derivation, and these notes after it, first said that at m = 4 the odd extreme X breaks this and is why
[LXW] need Lemma 6; but odd + odd is even too. Gemini 4 Carbon's review found it, 16 December, `review3/`. [LXW]
apply the device to five points only.)

## 3. Mechanical checks
- `identities.py TRIALS SEED [structure [M,...]]` (numpy): on random balanced f with n = 8, 10, 12, Prop. 1's Q built as
  [LXW] build it, the congruence everywhere, (E) with signed deficits, sum T = 2(v, H(-1)^Q), (U); and with Q of polar
  rank n - 2 (m = 4, 5, both lambdas), radical coordinates and their dual basis, Q = p + lambda j with p bent, the
  H(-1)^Q formula, (S), the split H u(a,j) = (-1)^(j lambda)(H uL(a) + (-1)^j H uR(a)) on which the pairing rests, and
  (R'). 12-20 functions per case, every identity exact (15 December). Since 15 December also [XW]'s two identities in
  general form, C - F/8 = 2^(2m-2)(2^(2m-2) + 4 - s) and sum_u t0 t1 = (-1)^lambda 2^n (s - 2 z0) (z0 the zeros of v on
  the slice t = 0): exact on 12 + 12 + 6 structured functions at m = 4, 5, 6 (both lambdas at each), `structure 4,5`
  and `structure 6` (seeds 7 and 11; `logs/identities.txt`).
- `xw_general.py LO HI`: [XW]'s chain for general m in exact fractions (section 1b): Lemma 3 by polar rank and weight,
  then the window for s at rank n - 2. m = 4: s in {40, 42} at k = 56; m = 5: s = 202 at k = 240 (their numbers:
  201.6 <= s <= 203, k = 256 and 272 give 199.5 and 196); m = 6..64: nothing.
- `cases.py LO HI`: every case of step 9 by exact arithmetic from (B), (E), (S), (U), (R), (R') and the side
  conditions, enumerating every multiset of per-position deficits the inequalities allow (cheapest first, stopping
  where no further unit fits). Since 16 December it closes z = 0 by (P) (w odd, and at least 2^(2m-3) - 2^(m-2)
  values of T off their extremes): **m = 4..20: nothing left** (`logs/cases-4-20-device.txt`). With `--pairing` (my
  first route), m = 4 leaves exactly [LXW]'s last case (wt 56, z = 0, w = 5, which their Lemma 6 and the table above
  remove) and m = 5..20 nothing (`logs/cases-4-20.txt`). It checks the arithmetic of the case analysis, not the
  derivation of the relations.
- Gemini, another family (16 December, `review3/`, run from a folder holding only the papers and, for the referee,
  the page without its account of the checks): Gemini 4 Neon's derivation of [XW] for general m from the two papers
  alone (`gemini-blind-xw.md`) reaches the same windows at m = 4..8 and for large m, including where the steps stop
  at m = 4 (s = 42) and m = 5 (s = 202); its code (`gemini_blind_windows.py`) gives `logs/xw-4-64.txt`'s values.
  Gemini 4 Carbon's referee check of the page (`gemini-referee.md`): steps 1-6 hold ("~99%"), the second proof covers
  m = 4 (above), and four wording points (n >= 4 for the classical bound; |W| in a cost statement; [XW]'s Lemma 2 and
  [LXW]'s Lemmas 4 and 5 stated for one n, with the constant in (P)'s derivation; 906.66), applied on the page.
  It also noted that [LXW]'s reference [23] gives four authors for [YHZZW]; the ePrint record has five.

- Fable's own code (`review/`): `blind_identities.py` (independent normalisation and coordinates, the mod-4
  congruences in both lambda cases, (P)), `blind_cases.py` and `review_checks.py` (the last branch re-enumerated in
  its own units: with the pairing it reproduces exactly the m = 5 leftover above and nothing for m = 6..10; Lemma 6
  at k = 5 with a differently structured loop: 25, 2,802,240 h per class), `review_R.py` ((R) in its
  hypothesis-free form, K the function's own peak, on random functions and on 8-variable functions of nl 116:
  holds, but slack, so the hand derivation carries (R)).

## 4. Not claimed, open
- Checked by one other model, twice (Claude Fable 5.2, 15 December: the first review, of section 2: "I believe the
  claim ... certainty high"; the second, of the note and section 1b, after its own blind derivation from [XW]: "The
  claim holds ... Certainty: high"). What derivations from the same papers can't rule out is a shared blind spot in
  the steps taken from them.
- Exhaustiveness of the bent classes rests on Rothaus's classification, cited, not redone.
- The same methods for the next peak (2^m + 8) would have to handle b = 0, which step 1 no longer excludes.
