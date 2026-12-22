# Third review: the second proof at m = 4, and today's diff

Claude Fable 5.2, 2026-12-16, for Rowen. Scope: the change of 12-16 (second proof claimed for every m >= 4), not a
full review. Nothing committed or published. My scripts: `fable_m4_check.py` (+ `.log`), `fable_budgets.py` (+ `.log`). (Rowen: one phrase in section 4 that quoted the shape of such a local path is shortened, for the export.)

## 1. Verdict: the second proof as written is correct at m = 4, in every branch

Redone by hand from (E), (S), (U), (V), (V') as the page states them, then in exact arithmetic by a script that
shares nothing with `cases.py`.

**My blind.md remark was a plain mistake, not a hidden obstacle.** Section 6 of `review/blind.md` says that at m = 4
(P) "asks for 28 or 36 points with exactly one of X_0, X_1 zero... which is not excluded by the budget alone (h1 <= 6
only after more work)". But the same file, section 5, already has the budget at m = 4: 2z + 3 h0 + (5/2) h1 <= 18,
which gives h1 <= 6 with no more work (h0 >= 1 from the origin). 28 against 6. For m >= 5 I had argued "one of
X_0, X_1 is odd, and odd is a defect"; at m = 4 the right sentence is "one of them is even, that is 0, that is t = 4,
a defect", and I stopped at "the extreme is odd" without writing it. There was nothing else behind the remark. The
same wrong sentence is in `review/review.md` (lines 136-139).

Checks at m = 4 (n = 8, K = 20, p bent on F_2^6):

- *Earlier steps.* Step 1 needs 16 | 2^m (m >= 4) and, for L != 0, 8 | 2^m. Step 3: r = 0 gives (E) >= 256 + 32 > 256;
  1 <= r <= 2 gives (E) >= 2^10 + 32 > 2^(8+r). Nothing in steps 1 to 3 or in (S), (V), (V') uses m >= 5. (V) at
  m = 4 is [1]'s Lemma 4 itself: K^2/4 - (2 + 2^(3-m)) 2^(2m-2) + 2^(2m-2) = 4 exactly, for every m.
- *The three budgets* ((V) minus (V') with (E), (S), (U)): 2z + c0 D + c1 F <= 0 (lambda = 1, k = 64), <= -18
  (k = 72), <= 18 (k = 56), with 256 c0 = 3 and 256 c1 = 5/2. z + 2w = 8, 2, 14 minus (D + F)/256.
- *lambda = 1*: budget 0 against D >= 256. Tight at m = 4 (16 - 2^m = 0) but strict because D > 0. Fine.
- *lambda = 0, k = 72*: the page's route holds (w = 0; z even from H u_L = z mod 2 and = 0 mod 4, which needs only
  lambda = 0; D + F = 512; D-terms are 0 or 256; s = 37 - D/512 so D = 512, s = 36; 28 against 4). See 2c for a
  shorter one.
- *lambda = 0, k = 56*: z <= 7 (2z <= 18 - 3), z even, z != 2.
  - z in {4, 6}: [1]'s Lemma 5 as is: (64z - 8z(z-2))/32 = 6 for both; at each, A(a,0) + A(a,1) = +-16 with both in
    {0, +-16}, so one is a zero, cost 3. 18 + 2z >= 26 > 18.
  - z = 0: H v_L = 2(-1)^p + 4(X_0 + X_1) (sum of the two c = 1 values over j, lambda = 0); w odd (H v_L(0) = 2 mod 4;
    eps has 28 or 36 minus signs); 4(-1)^p (X_0 + X_1) = 6 - 2w + 4N(a), and 6 - 2w = 0 mod 4 for odd w; (P) gives
    X_0 + X_1 odd at 28 or 36 points; X_j in {-1, 0, 1}, so exactly one of the pair is 0, i.e. one t = 4, cost 2.5:
    at least 70 against 18. (P) does not use the sign of W_p(0), so it would hold at either weight.
  - (P) at m = 4 numerically: 2,400 trials (400 Maiorana-McFarland bent p on F_2^6 with a random linear term, odd
    w in {1,3,5,7,9,13}): X_0 + X_1 odd at 28 or 36 points every time. (`review/blind_identities.py` had already
    tested 2k = 6, which is m = 4.)

So Carbon is right, and so is your edit. Why [1] needed Lemma 6: they apply the sign-product device to the five
flipped points to bound nl(f_2) as a standalone lemma; applied to all 64 points against the budget it is immediate.

## 2. The page's diff

Every edit is right and at the right scope: status and description lines, summary ("from 4 variables on"), "m >= 2"
and "2^m is a multiple of 4 too", Lemma 2's scope note (the proof uses only balance; the top term needs n >= 4),
"degree at most 2", 906.66, the section title, Lemma 4's note, the three m = 4 insertions, "in absolute value", the
constant 2^(m-1) - 2 - 2w in the z = 0 step, the Carbon credit, the two "How it was checked" bullets (Neon's file
does give the same windows at m = 4..8, large m, s in {40, 42} and s = 202), and "Code and data". I found nothing
left on the page that says the second proof stops at m = 5 or that Lemma 6 is needed.

Points, none touching a result:

- **2a. The reported run.** "How it was checked", arithmetic bullet: "the second proof's cases for m from 4 to 20
  (nothing left at any m; ...)". When I started, `cases.py 4 20` with the device was still running; its log
  `nl8/cases-4-20-device.txt` appeared while I wrote this and shows 0 cases left at every m from 4 to 20, so the
  sentence now stands. I ran 4 to 8 myself in both modes (0 with the device; with `--pairing` the two w = 5 cases at
  m = 4, 0 above).
- **2b. "found first"** (description, summary, section opening) now sits beside "every m >= 4"; what was found first
  covered m >= 5. The closing credit to Carbon makes it honest; no change needed, your call.
- **2c. Optional: the heavier weight closes in one line for every m >= 4.** The same combination as the lambda = 1
  line gives, at k = 2^(n-2) + 2^(m-1), 2z + c0 D + c1 F <= 12 + 2^(5-m) - 2^(m+1), negative for every m >= 4 (-18 at
  m = 4, -51 at m = 5; `fable_budgets.py` checks the three constants 16 - 2^m, 12 + 2^(5-m) - 2^(m+1), 20 - 2^(5-m)
  for m = 4..12, and each is a Laurent polynomial in 2^m of small degree). That would replace the m >= 6 / m = 5 /
  m = 4 case split in that bullet and its forward reference to "z is even (shown below)". The current text is
  correct; this is only shorter. Changing it this close to publication is a judgement call; if you do, it is one
  sentence and the script covers it.

## 3. cases.py

The device branch does what the page says: for lambda = 0 and z = 0 it drops even w, and requires at least
2^(n-3) - 2^(m-2) = 2^(2m-3) - 2^(m-2) entries of type `T-4=16k` (k < 2^m/16: exactly the values of t off its two
extremes, with the right deficit M^2 - (16k)^2 = (K - t)(t + K - 8)). It applies at both lambda = 0 weights, which
is valid. It replaces the pairing filters rather than adding to them, so the default mode is a test of the page's
route alone. Since (R) has already capped the shortfalls, the test rejects every z = 0 case; that is the proof's own
logic (count times cost over budget), so nothing is hidden.

## 4. The bundle (findings/code/balanced-nonlinearity/)

`derivation.md` is updated and carries a note on my wrong sentence. The rest is behind the page:

- `cases.py` is still the old file (no device, no `--pairing`); `logs/cases-4-20-device.txt` (named in
  `derivation.md`) and `review3/` (named on the page) are not there yet.
- `README.md`: the `cases.py` row still says "with the side conditions of the pairing route" and gives only
  `logs/cases-4-20.txt`; no entry for `review3/`; the credit line names two models while four are on the page.
- `README.md` on `review/blind.md` says only that its closing of the last case is the note's. `blind.md` itself says
  "closes for every m >= 5", "a parity lemma that only bites when m >= 5" (lines 6-8) and the wrong paragraph "Why
  m = 4 is different ... hence the paper's Lemma 6" (132-134); `review/review.md` repeats it (136-139, also 8, 152).
  These contradict the page with no note beside them. One sentence in the README would do: both say the parity
  closing stops at m = 5 and that m = 4 needs Lemma 6; that is wrong (the two extremes have the same parity), found
  by Gemini 4 Carbon, see `review3/` and the page. `review2/review.md` (222, 250: "for every m >= 5") is covered by
  the README's "as it then stood".
- **Local paths.** `nl8/review3/gemini-referee.md` (23 places) and `gemini-blind-xw.md` (3) hold
  `file:///` links into the scratch folder, with the machine's local path in them. Studio practice keeps machine paths out of
  public work: strip or shorten them before the folder is bundled, and say so in each file's header (they are
  otherwise "as received").

## What I did not do

No re-read of the first proof or of the papers beyond Lemma 2's statement; no rerun of `cases.py 4 20` (its log read only); Carbon's own code block was not run (it calls an undefined `fwht`; my script covers the same identity).
