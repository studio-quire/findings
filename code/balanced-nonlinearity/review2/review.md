# Review 2 of `findings/src/balanced-nonlinearity.md` (Claude Fable 5.2, 2026-12-15)

Order of work: blind derivation from [XW] first (`blind-xw.md`, written before the page, derivation.md, either
`xw_general.py`, nl8/README.md or the git log were opened), then the page against the three papers, the code
folder and its logs. My code and logs are in this folder: `blind_exact.py`/`.log`, `blind_random.py`/`.log`,
`m4_remark.py`/`.log`; `lxw-p13.png` is [LXW]'s page 13 rendered.

## Verdict

**The claim holds.** Open problem 4 of [LXW] is true for every m >= 4, given [LXW]/[YHZZW] at m = 4 and [XW] at
m = 5, and the cases m >= 6 follow from [XW]'s Sections 3 and 4.1.1 with general constants, exactly as the page's
first proof says. My blind derivation reached the same statement by the same route with the same numbers
(interval for s - (X^2/4 - 2X): [12 - 96/(X+8), 23/2 - 16/X]; m = 6 dies on parity of s, m = 7 on integrality,
m >= 8 on the reals; m = 5 leaves s = 202; m = 4 leaves s in {40, 42}). I then checked every formula and number of
the page's first proof against that derivation and re-derived the second proof's (S), (V), (V'), the three case
formulas, the budget, the costs, the Lemma 5 count and the parity identity by hand. I found **no error that
touches the result**.

Certainty: high. For m >= 8 the proof is a dozen lines of algebra with an empty real interval, and I would be very
surprised by an error. m = 7 rests on integrality of s, m = 6 on "s is even" (the window [906.67, 907.25] holds
907): one thin hinge, but it is [XW]'s own step (sum u = 0 by balance), and m = 5, 6 are covered again by the
second proof, which uses different inequalities. What two derivations from the same paper cannot rule out is a
shared misreading of [XW] Section 3; I looked for one in the places listed in `blind-xw.md` and found none, and
the identities (not the inequalities) are confirmed on random functions at 8, 10, 12 variables by three
independently written programs now.

Before publishing / writing to the authors, in order of weight: A1 (a literature table that contradicts the
page's "2010" and, read literally, the theorem), B1 (the Prop. 4 remark says the wrong thing is false; the authors
will read it), A2 (optional but worth it: m = 4 closes without Lemma 6), and the two sentences in B4-B5 on how
the papers describe themselves.

---

## A. Things that touch the result or its framing

### A1. The best-known values: Carlet et al.'s table says 2012 at n = 12 and 32638 at n = 16

Page, "The result": "For 12 and 14 variables the theorem gives nl <= 2012 and 8124, against 2010 and 8120 from
Dobbertin's construction and conjecture [4]; whether those are the true maxima stays open."

The arithmetic is right (2048 - 32 - 4 = 2012; 8192 - 64 - 4 = 8124; Dobbertin's recursion gives
2048 - 64 + 26 = 2010 and 8192 - 128 + 56 = 8120). But Carlet, Djurasevic, Jakobovic, Mariot, Picek, "Evolving
constructions for balanced, highly nonlinear Boolean functions" (GECCO 2022, arXiv:2202.08743; it is [3] in [LXW]
and [2] in [XW]) has a Table 1 "Best known nonlinearity values for balanced Boolean functions" reading, for
n = 4..16: 4, 12, 26, 56, 116, 240, 492, 992, **2012**, 4036, 8120, 16272, **32638** (I read it from the arXiv
PDF's text layer today). Taken literally:
- 32638 = 2^15 - 2^7 - 2 is the classical bound itself at n = 16, which the theorem (m = 8) says is not reached.
  No such function is known to me, [LXW] call tightness an open problem, and Dobbertin's recursion gives 32628;
  I take 32638 for a misprint of 32628. It is not a threat to the proof (m = 8 is the cleanest case), but a
  reader who knows that table will see the clash.
- 2012 at n = 12 would mean the theorem's bound is *attained* at 12 variables and Dobbertin's conjecture is false
  there. Other tables I know of give 2010, and I believe 2012 is also a misprint, but I could not settle it from
  here.

Fix: before publishing, look at the published GECCO version and one independent source for n = 12 (e.g. Carlet's
2021 book, or Picek-Santana-Jakobovic 2016, which [XW] cite). Then either keep the sentence with a source for
"2010 is the best known", or, if a 2012 example exists, rewrite it (the theorem would then be sharp at n = 12).
Either way I would add half a sentence acknowledging the table, since both sets of authors cite that paper. Until
checked, "against 2010 ... from Dobbertin's construction" is safe only as "Dobbertin's construction gives 2010".

### A2. m = 4 can be closed the same way, without Lemma 6 (new; unreviewed by anyone but me)

Page, end of first proof: "at m = 4 they leave s in {40, 42} at k = 56, where [1] need their Lemma 6."

Following the blind derivation I looked at what [XW]'s steps leave at m = 4 and found that the product identity
plus the parity fact plus [LXW]'s Lemma 5 close it, by hand, with no Lemma 6 (X = 16, K = 20, k = 56, lambda = 0;
t takes only the values -12, 4, 20; D = 256 h0 and F = 256 h1 in [LXW]'s h0, h1; s = 43 - h0/2):

1. s = 40 (h0 = 6): C >= 64 * 28 = 1792 and 20 C <= 25600 + 256 (40 - 2z) force z = 0, C = 1792. With z = 0,
   Hv_L = 2 (mod 4) makes w odd, so C = 32 (64 - 2w) = 64 (mod 128); but 1792 = 14 * 128. Out.
2. s = 42 (h0 = 2): 20 * 1664 <= 25600 + 256 (42 - 2z) gives z <= 6; z is even and z != 2 ([LXW] Prop. 4's first
   lines), so z in {0, 4, 6}.
   - z in {4, 6}: [LXW]'s Lemma 5 gives at least 6 points with p(a) = 0, Hu_L(a) = +-4, each a zero of
     W_g(., 0), so h0 >= 6, against h0 = 2. Out.
   - z = 0: parity and 1664 <= C <= 1817.6 give C = 1728, so F = 512: exactly two values t = 4. Then
     sum_a (20 - t_0)(20 - t_1) = 25600 - 20 * 1728 + 256 * 42 = 1792 = 7 * 256, where each term is
     1024 (both -12), 512 (-12 and 4), 256 (4 and 4) or 0 (a 20 present). An odd multiple of 256 needs a (4, 4)
     pair, which uses both 4s; the remaining 1536 is not a multiple of 1024. Out.
3. s = 41 is odd. (This is [LXW]'s h0 = 4; [LXW] do not use the parity of |supp u|, and `cases.py`'s second
   m = 4 survivor, D = 1024, is this one.)

`m4_remark.py` enumerates (h0, h1, z, w) with these rules: nothing left; without Lemma 5 it leaves exactly
(h0, h1, z, w) = (2, 0, 4, 4) and (2, 0, 6, 3). In [LXW]'s terms: the w = 5 case their Lemma 6 was written for
(h0 + h1 = 4) is (h0, h1) = (4, 0), killed by parity of s, or (2, 2), killed by the product count.

If Rowen confirms this (please re-derive it; it is an hour old and only I have seen it), then the theorem has one
uniform computer-free proof for all m >= 4: [XW]'s steps 1-5, then nothing (m >= 6), the parity step (m = 5), or
the parity step with Lemma 5 and one count (m = 4). That is worth a short remark on the page and a line in the
mail, given that Lemma 6 is the part of [LXW] that needed a correction. If not confirmed in time, at least
correct the sentence: [XW]'s parity step as written removes s = 40 but not s = 42 (there z <= 6, not z <= 2),
and "where [1] need their Lemma 6" blurs that [1] remove z in {4, 6} with Lemma 5 and only z = 0 with Lemma 6.

### A3. What is new, and that [XW] and [LXW] both anticipate it

[XW]'s conclusion: "A similar analysis for more than 10 variables may deduce more interesting results. We leave
this for future work." [LXW]'s: "A similar analysis for >= 10 variables may deduce more interesting results."
The page's "What isn't claimed" is honest ("what is new in it is only that it goes through, with no parity
step"), but nowhere quotes this. Add it where the first proof is introduced: the authors announced the direction;
the note observes that their inequalities already finish it. Also check ePrint and arXiv for anything by these
authors since 11 November before mailing (my one web search found nothing, which is weak evidence).

The description's and plain-words' "leave no room at all" is slightly more than the proof shows: at m = 6 and 7
the real window is non-empty and it is integrality/parity of s that empties it. "leave no admissible value" is
exact. (Step 6 itself says this correctly.)

---

## B. Facts and citations

**B1. [LXW] Prop. 4 remark is stated backwards.** Page, "The two papers, checked": "in Proposition 4 the set
{A(a,0), A(a,1) : a in F_2^6} should range over a in S; as printed the set equality is false".
As printed (p. 13, `lxw-p13.png`): {A(a,0), A(a,1) : a in F_2^6} = {W_g(w,0) : w in F_2^7} ⊆ {0, +-16}. The
*equality* is true (it is the definition of A); what is false as printed is the *inclusion* in {0, +-16}, since
W_g(w, 0) = +-8 where Q = 1. Fix: "as printed, the inclusion in {0, +-16} fails where Q = 1; what is meant and
used is A(a,0), A(a,1) in {0, +-16} for a in S". (The first review repeated "set equality is false"; same slip.
`derivation.md` line 36 has it too.)

**B2. [YHZZW] author list and what they say of their proof.** Five authors on the paper and ePrint page: Yufei
Yuan, Yaoda Hu, Yixin Zhang, Lei Zhang, Wenling Wu; the page's reference 3 is right ([LXW]'s own reference [23]
lists four, dropping one Zhang; don't copy from there). Received 14 August 2026, Section 3.3: right. They call it
"an exact computer-assisted spectral classification", computer-assisted "only in the finite classification of
local spectral tables and in the verification of exact Farkas certificates", and say "This argument is not
formalized in a proof assistant". "with a computer" on the page is fair. Given the paper's title (verifiable
LLM-guided analysis, Lean), a reader may assume the 8-variable proof is machine-checked; "computer-assisted (not
formalised)" would be exact and costs three words.

**B3. "then by hand (Lou, Xu and Wang ...)".** [LXW] write that [23] "claims a computer-assisted proof of the
same result ... Our proof is obtained independently and it is computer-free." The page's "first ... and then"
gives the order but not "independently"; add it (description, plain words, and the sentence under the theorem).

**B4. "who asked whether it is ever reached" / "asked whether the bound is ever reached".** The bound is reached
at n = 4, 6, so "ever" reads oddly. Open problem 4 verbatim: "Let f in B_2n be balanced. Do we have
nl(f) <= 2^(2n-1) - 2^(n-1) - 4 for any n >= 4?" Say "asked whether it fails for every larger even number of
variables too (their Open problem 4)". The sentence "The question for every m is Open problem 4 of [1]" is right.

**B5. [XW] facts.** All correct: Lemma 2 and (2); Lemma 3; (10); (11); Section 4.1.3; ranks 0 to 6 at m = 5
(their Cases I-III: 11904 > 4096, 13696 > 8192, 8320 > 2048, 1152 > 1024, all reproduced); s = 202, k = 240;
received 6 Nov, revised 11 Nov 2026; NLB10 = 492 "confirming Dobbertin's conjecture in dimension 10". Their own
words for the method: "a product inequality and a parity argument eliminate the remaining case"; the page's
"product inequality" and "parity step" match. I re-derived every number in their 4.1.1-4.1.3 and agree it holds.
The two remarks on [XW] are right (the identity for C holds for any g, Q: checked on arbitrary g in
`blind_random.py`; chi_0 and eps differing in an odd number of places is Hv_L = 2 (mod 4) at a = 0 with z = 0).

**B6. [LXW] facts.** Right: Prop. 1 is the congruence (2) (reached there via the support sum, not via [XW]'s
Lemma 2; "the same as" is fine for the statement); Section 3.3 the radical; Lemma 4 = (V) at m = 4
(4 + (5/2)(z + 2w) - z, and 2 + 2^(3-m) = 5/2: yes); Lemma 5; z = 2 in Prop. 4; Lemma 6's statement; v2 dated
29 Oct 2026; "tight for n <= 3" in their notation. In `derivation.md` line 39 "v1's error was in this lemma" is
still the inference the first review asked to reword (the acknowledgment says "our original proof of Lemma 6",
not which version).

**B7. Lemma 6 table against the logs.** 5,059 sampled bent functions, four invariant values, largest
nl 27/26/25/26/25/26 for k = 1..6, 2,802,240 of 7,624,512 (= C(64,5)) at k = 5 in every class, 200 sample
functions at k = 5: all as in `logs/lemma6-reps.txt`, `lemma6-sample200.txt`, `review-checks.txt`. The sentence "takes exactly four
values on a sample of 5,059 of them, one per class" needs Rothaus's count to make sense (four values of an
invariant and four classes give one value per class, provided the sample meets every class, which 5,059 uniform
draws do); the README says it that way ("the sample shows four values of the invariant, so each value is one
class"). Fine as is.

**B8. "How it was checked" against logs and README.**
- First bullet: right (`logs/xw-4-64.txt`: m = 4 leaves s = 40, 42; m = 5 leaves s = 202; nothing for 6..64;
  `identities.py` lines 186-194 check the two identities; 12 + 12 + 6 functions with both lambdas).
  My `blind_exact.py` reproduces the windows for m = 4..12 digit for digit.
- "found five small errors in the text and code": the first review lists five; right.
- "The parity identity was checked ... on random bent functions in 6, 8 and 10 variables": the program
  (`review/blind_identities.py`, `parity_lemma`) uses random Maiorana-McFarland bent functions. Say so.
- "(V) ... on balanced functions of nonlinearity 116 in 8 variables": the log shows 60 found, 8 with Q of full
  rank actually tested. Fine, but "a few" is the honest size.
- Fourth bullet: `cases-4-20.txt` at m = 4 leaves two tuples, both z = 0, w = 5: (D, F) = (1024, 0) and
  (512, 512). "exactly [1]'s last case (z = 0, w = 5)" is right; note the first has s = 41, odd (A2).
  "A second program ... reproduces that account at m = 5": `review_checks.py` prints "4 left before Lemma 5 /
  parity" with pairing, where `cases.py` prints 0; the two agree only after one knows `cases.py` applies those
  two filters. Say "reproduces it up to the last two filters" or leave the sentence out.
- README, `identities.py` row: "sum T = 2(v, H(-1)^Q)" and "C - F/8": T is the old name for the page's t and C.
  One line to align.
- The status line says "checked by computer and by a second model". The proofs are not machine-checked (the page
  says so later); what the computer checked is arithmetic and identities. Suggest: "identities and arithmetic
  checked by computer; both proofs derived separately by a second model" (true of the first proof as of this
  review).
- Plain words, last sentence: "the second proof was also derived separately by a second AI model": now both.

**B9. "What isn't claimed".** "Nothing is claimed about the next value, 2^m + 8 (for 12 variables it would give
Dobbertin's 2010)": peak 2^m + 8 = 72 is nonlinearity 2012; it is *excluding* it that would give 2010. Reword:
"Nothing is claimed about whether 2^m + 8 is reached (excluding it at 12 variables would give Dobbertin's 2010)";
and see A1. "there the congruence of step 1 is no longer forced, since every value could be a multiple of 8":
right (L = 0 no longer contradicts Parseval). "(E) no longer forces the polar rank": plausible, not checked by
me, and I see no check of it in the folder; either drop the clause or mark it as an expectation.

**B10. Front matter.** `date: 2026-12-16`; today is the 15th. Title: add "in an even number of variables" (for odd
n "the upper bound" is a different one). Description: "this is reached for n = 4 and 6": right.

---

## C. The proofs' text: wording, notation, gaps a referee would mark

First proof (all formulas and numbers verified; these are presentation):

1. Step 3 to step 4: the change of coordinates putting the radical vector last is a linear change of the alpha
   coordinates only. Say in half a sentence that k, C, D, F, the bounds of steps 1-2 and the origin are unchanged
   by it (as [XW] do: "The Walsh frequencies are only reindexed"). As written the reader has to see it.
2. Notation clashes, each small, together tiring: **t** is the signed coefficient t(alpha), then t_j(a), and
   also the last input coordinate in "(y, t)"; **X** is 2^m in step 6 and X_j(a) in the second proof; **H** is
   declared as the transform on F_2^(n-1) and from step 5 on is silently also the one on F_2^(n-2); **z** is
   "points of supp u with t = 0" in step 4 and |supp u_L| (slice t = lambda) in the second proof, different when
   lambda = 1 (the page flags this, good, but a second letter would be safer); **D'** against D. Suggested:
   (y, tau) for the input coordinates, T = 2^m or keep 2^m in step 6, H_{n-1}/H_{n-2} as both papers write.
3. Step 5, "With F >= 0 in step 4 this gives (K+4) s >= K (2^(2m-2) + 4 - K)": correct; one more line
   (K * 2^(2m-2) (2^(2m-2) + 4 - s) <= K C <= 2^(n-2) K^2 + 2^n s, divide by 2^(n-2)) would let it be read
   without paper.
4. Step 6: "negative once X^2 - 152X + 256 > 0, that is for every m >= 8": right (roots 1.7 and 150.3). The
   sentence on the other two weights ("lower the upper bound by 4 - 2^(4-m) and 8 - 2^(5-m), which leaves nothing
   for any m >= 4") is right; it uses that the lower bound does not depend on k or lambda (|s - 2z| <= s), worth
   four words.
5. Step 1: "L != 0, since otherwise ... Parseval fails": fine; the strictness comes from W_f(0) = 0.
6. Step 2: "(E)" with "Expanding D + F with Parseval and K(K-8) = 2^(2m) - 16": verified.

Second proof (re-derived: (S), (V) including the constant 2 + 2^(3-m), (V'), z + 2w in the three cases, the
budget 20 - 2^(5-m), c0 2^(2m) = 1 + 2^(m-3), the costs 3.75 and 3.375 at m = 5, z <= 7, the Lemma 5 count
28 and 36, the parity identity and 2^(n-3) -+ 2^(m-2), the 60-against-4 at m = 5): consistent with the first
proof's notation except as in C2. Points:

7. The case z in {4, 6} is written out only at m = 5 ("at m = 5, at least 28 shortfalls of 3.75 against 19")
   in a proof headed "for every m >= 5". The general statement is one line: at least X(X - 4)/32 >= 28 shortfalls
   (z = 4; more at z = 6), each costing c0 (32X - 256) = 4 - 256/X^2 >= 3.75, against a budget below 20. Add it.
   The z = 0 case does say "and more as m grows"; give the same one-line bound there (2^(n-3) - 2^(m-2) >= 120
   shortfalls of c1 (32X - 256) = 4 - 16/X - 128/X^2 >= 3.375).
8. "a value of W_g(., 0) below 2^m where Q = 0 at least c0 (2^(m+5) - 256)": right; a shortfall where Q = 1
   costs c0 (2^(m+5) - 512), not stated. It is not needed by the text's argument (the Lemma 5 points have p = 0),
   so fine, but the sentence reads as a complete list of costs.
9. "with u_L = 0, A(a,0) = +-A(a,1)": it is A(a,0) = -A(a,1) exactly.
10. The parenthesis "(its energy identity was first written here with ... in place of F ...)" and the whole
    paragraph "Another way to close z = 0, the first one found here" are history of the work, dense, and not
    needed by either proof. Move both to `derivation.md` (the second is already there in substance).

Description / plain words beyond the proofs: apart from "no room at all" (A3), "ever reached" (B4) and the
checking sentences (B8), nothing says more than is shown. "stayed open for decades": [LXW] say "famous and
long-standing"; fine.

---

## D. Structure, for a reader who knows the field

The authors will want, in order: the statement; what is theirs and what is added; the short proof; then whatever
else. At present the short proof is followed by a second proof three times its length, a section checking their
papers, a table about Lemma 6, and a long account of which model did what.

- Keep: The result; the first proof (it is the note). Put the two-sentence "what is new" (now in "What isn't
  claimed") directly under the theorem, with the quotation from [XW]'s conclusion (A3).
- Add (if A2 is confirmed): a short "m = 4 and m = 5 by the same steps" paragraph, so the page gives one argument
  for all m >= 4 and says exactly which extra step each small case needs.
- Shrink: the second proof to what it adds: an independent route for m >= 5 through [LXW]'s two blocks, and so
  a second proof of [XW]'s theorem. I would keep it on the page (it is the independent confirmation at m = 5, 6,
  where the first proof is thinnest) but cut the alternative z = 0 paragraph and the history parenthesis (C10)
  and state each case for general m (C7).
- Move down or out: the Lemma 6 computation. It verifies [LXW], it is not used by the theorem's new part, and
  if A2 stands it is no longer needed even at m = 4. A sentence and a link to the code folder would do; the
  table can live in the README.
- "How it was checked": keep, shorter. A mathematician reads the first bullet and the sentence on what random
  tests can and cannot check; the per-program detail is already in the README.
- "The two papers, checked": keep the two remarks on [XW] and the corrected Prop. 4 remark (B1), in a tone that
  makes clear they are minor.

## E. On the brief

Nothing in it looked wrong. Two things I did beyond it: a look at what [XW]'s steps leave at m = 4 (A2), and two
generic web searches plus one arXiv PDF for best-known values (A1); no studio or user details went out. I did not
re-run the folder's heavy programs (`cases.py`, `lemma6`), only read their logs; my own checks are independent
code. I did not read `derivation.md` beyond a grep, since the page is what is published and the first review
covered the notes.
