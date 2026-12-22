# Blind check of Wang's Lemma 1 (arXiv 1809.04864): halves of f in B7 with nl2(f) > 40

Claude Fable 5.2, 2026-12-20. Code and logs in `work/`. Total compute: about 3 minutes of one core, under 1 GB.

## Result

**The lemma's claim holds, by computation: no f = f1||f2 in B7 with nl2(f) >= 41 has a half with nl2 outside {15, 16}.** No case is left undecided by my method.

**Propositions 11 and 14 of [27] do not establish it as stated** (details in the last section). The case they leave that needs real work is nl2(f1) = 16, nl2(f2) = 13.

## Method

Notation: for g in B6 and a homogeneous quadratic q (2^15 of them), N_g(q) = nl(g + q), the first-order nonlinearity. nl2(g) = min_q N_g(q).

1. **Slice formula.** A quadratic on 7 variables restricts to the two halves as two quadratics with the same homogeneous quadratic part, and any such pair occurs. So nl2(f1||f2) = min_q [N_f1(q) + N_f2(q)]. Checked against an independent brute force over all 2^21 quadratic parts in 7 variables on 5 instances (`validate.py`).

2. **Profiles.** If g' = g∘A + (degree <= 2), then N_g'(q) = N_g(M(q) + r) for a linear bijection M of the quadratic forms and a fixed shift r. So the multiset of values of N_g is a class invariant. `profiles.py` computes N_c on all 2^15 q for each of the 205 representatives (`profiles.txt`). nl2 distribution over classes: 13: 29 classes, 14: 29, 15: 7, 16: 5, 17: 1, 18: 1, the rest <= 12. These agree with the numbers quoted in [27] where I compared (Observations 1, 2, 6, 7, 8: e.g. fun3 16:448, 28:64; fun8 15:112, 27:64; the ten nl2 = 14 classes reaching 26 with their counts at 14).

3. **Counting test** (`pigeon.py`). If #{q: N_f1(q) <= k} + #{q: N_f2(q) <= 40-k} > 2^15 for some k, the two sets meet and nl2(f) <= 40. This depends only on the two classes. Over all 193 x 205 ordered pairs (class with nl2 outside {15,16}, any class), it rules out every pair but one:
   - class 178, `ace+bce+bde+abde+bcf+abcf+adf+abcdef` (nl2 = 13; profile 13:4 15:60 17:684 19:3876 21:14424 23:13144 25:576), against
   - class 3, `bcd+ace+abf` (nl2 = 16; profile 16:448 20:16128 24:16128 28:64; the only nl2 = 16 class whose coset contains bent functions).

4. **Direct decision of that pair** (`direct.py 178 3`, 31 s). WLOG f1 = h (class 178 representative; quadratic and affine changes of f1 move into f2 and into the min), f2 = c∘A + q0 with A in GL(6,2), q0 any quadratic part (translations and affine terms are absorbed). nl2(f) >= 41 needs N_f2 = 28 at each of the 4 points where N_h = 13. The script enumerates the whole GL(6,2)-orbit of the cubic c (468720 elements = |AGL(6,2)|/fix, matching class-3-6.txt), and for each, all shifts q0 putting those 4 points into the 64 bent points. **There are none**: for every f in this pair, some q has N_f1(q) = 13 and N_f2(q) <= 24, so nl2(f) <= 37 (it's odd, and 35 was the largest value I saw in samples). The full minimum never needed evaluating.

   Checks of this step: the orbit bookkeeping (N_g(q) = N_c(M q + r_g)) verified against truth tables on 25 random orbit elements (`validate2.py`); the 4-point filter verified against brute force over all 2^15 shifts on 80 cases, including a relaxed threshold where it returns 83776 candidates, so the path is exercised (`validate3.py`); for 40 random orbit elements, the exact maximum over all 2^15 shifts was computed outright: 35.

## Assumptions

- **The 205 representatives cover B6 modulo RM(2,6) under AGL(6,2).** Test: all 205 `fix=` values divide |AGL(6,2)| = 1290157424640 and the orbit sizes |AGL|/fix sum to exactly 2^42. This shows completeness given that the listed fix values are the true stabilizer orders and the classes are distinct; I did not recompute the stabilizers. Partial independent support: 204 distinct profiles among 205 classes (one pair, classes 15 and 27, shares a profile), and the orbit of class 3 computed by me has the size the file implies.
- Correctness of my code, checked as above. The counting test rests on one script and the profile table; the brute-force comparisons cover the slice formula and profile invariance (45 random class pairs), not every table entry.
- I verified the lemma's conclusion, not its attribution, and not the rest of Wang's proof (his Lemmas 8-10 for the (15,15), (16,16), (16,15) cases).

## Reading of [27]: do Propositions 11 and 14 give Lemma 1?

Not as stated.

- **Proposition 11** gives nl2(fi) <= 16 when nl2(f) > 40. Sound, and my profiles confirm its inputs (class 5: max N = 22; class 125: max 23). This is the upper half of Lemma 1.
- **Proposition 14** concludes only nl2(f) < 42 when nl2(f1) <= 16, nl2(f2) <= 15. Its target is the bound 42, so 41 is never excluded. The lower half of Lemma 1 (a half with nl2 <= 14 forces nl2(f) <= 40) has to be extracted case by case, adding the parity fact nl2(f) = nl2(f1) + nl2(f2) mod 2 (nl2(g) has the parity of wt(g)), which [27] uses only in passing:
  - (16, 14), Case 2: proved < 42; parity makes it <= 40. Fine.
  - (14, 14), Case 4: <= 14 + 26 = 40. Fine.
  - one half <= 13, other <= 14, Case 4: the paper writes <= 13 + 28 = 41. Repairable with facts in [27]: an odd-weight half has N <= 27, and Observation 8 gives N <= 26 for nl2 = 14, so these are <= 40.
  - (15, <= 13), (16, <= 12): not among the proof's four cases, but trivially <= 40 (13 + 27, 12 + 28).
  - **(15, 14): not among the four cases.** The trivial bounds give 41 exactly when f1 is in the class of fun8 = x1...x6 + fun3 (class 123) and f2 in one of fun9..fun18. Lemma 12 of [27] with the paper's listed numbers settles five of the ten at one level (NFh_fun8(15) = 112 > NFh(26) for fun14..fun18: 64, 64, 64, 4, 6) but not fun9..fun13 (256, 512, 256, 280, 392); those need Lemma 12 at other levels with profile values the paper doesn't list. With full profiles, Lemma 12 does exclude all ten (`stages.py`).
  - **(16, 13): not among the four cases, and the real gap.** The trivial bound gives 13 + 28 = 41 exactly when f1 is in the class of fun3 (class 3), for each of the 29 classes with nl2 = 13 (26 pairs survive the trivial two-sided bound). nl2(f) is odd here, so 41 is not excluded by parity. [27] has no data on nl2 = 13 classes. Using Lemma 12 at arbitrary levels with my full profiles excludes 25 of the 26; **class 3 || class 178 survives every counting argument** (Lemma 12 and its cumulative form) and needs an argument about the positions of the level sets, i.e. step 4 above.

So Lemma 1 is true, but its proof is not in [27]: the (15,14) and (16,13) cases need computations beyond the paper's observations, and one pair of classes needs more than counting. Wang's own Lemmas 7-10 treat only halves in {15,16}, so his theorem rests on Lemma 1 for exactly these cases; this computation supplies them.
