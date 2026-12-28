# Step 2, the first test: a review

Claude Fable 5.2, 2026-12-21, about 15:10 to 15:25, for Rowen. Written before the second and third tests were scored; I opened none of their outputs (none existed when I last looked, 15:17).
Scripts and their outputs: `sky/review-step2-test1-1221/` (`a1` to `a6`, `.py` and `.txt`; `odds-pooled.json` is mine, a comparison only). Nothing frozen was touched; nothing was searched again.

## 0. The fallback: no alternative is clearly better; keep the refit, and fix the choice now

I tried four alternatives to `odds-test.json` and none earns a place ahead of it:

| alternative | what the data say |
|---|---|
| development and test together (995 `joint` stars) | Nearly the same odds for the stars that matter (mean difference in P(up to two) 0.016 on the test's `joint` stars with ZTF readings). And the development stars are the worse sample: see 1c. |
| a term for the bulge | -0.49 +/- 0.38 on the test stars, 2 dLL 1.8. No. |
| a term for "no ZTF readings", or separate fits with and without | Term -0.33 +/- 0.23. Cross-validated log likelihood on the 995: single fit -373.1, plus term -372.7, plus term and its product with "period < 0.5" -371.0, two separate fits -376.1 (worse). Within noise. |
| the period's share with a slope of its own on each route (for P(right)) | Cross-validated on the test -407.4 to -405.0; out of sample on development -165.1 to -164.7. Not worth a change of form. |

So `step2_refit.py` is the right fallback and I would not add a second one. It does what the design fixed: I reproduced both coefficient vectors of `odds-test.json` from `scored-test.parquet` to machine precision, the test's `word` and the fit's `rel` give the same `two` and `right` for all 1,496 stars, and caps, prior weight (`hold` 2) and inputs are `fit`'s.

**What to write down before the second test is scored** (it isn't in the design yet, and without it the choice forks):
1. The table carries the refit odds whatever the second and third tests show for either set of odds. In particular not "the frozen ones after all" if they hold outside: they may well (see 4), and that would not rehabilitate them.
2. What happens if the *refit* odds show a shortfall beyond 5 points and 2 standard errors outside or on `agree`: say now. My suggestion: nothing is refitted a third time; the shortfall is published beside the odds, with the found rate for that group of that test in the table's notes. A second repair chosen after seeing the outcome is the thing to rule out.
3. That the row "period under 0.5 d, route `joint`" of the second test's shown table will be read, and said, whichever way it comes out (see 1d): that is where I expect the refit odds to be wrong for the stars to solve, on the modest side, which the test's rule can't fail.

## 1. My reading of the first test (made before reading Rowen's)

**a. What failed.** Criterion 1 holds with room, raw too (733 of 747, 98.1%), so no excuse carries it. Criterion 2 fails on route `joint` only, and it is one fault: P(up to two) rises too slowly with the margin. Margin under 3: said 0.21, found 0.09 (132 stars); 3 to 10: 0.50 and 0.31 (172); 10 to 30: 0.72 and 0.73; 30 to 100: 0.87 and 0.96. Refitted, the slope in log margin is 1.50 +/- 0.12 against the frozen 0.88 +/- 0.14. The P(right) failure in the top third is partly this and partly its own (the second logistic's level for `joint`). I'm confident of this much.

**b. Where its weight is: stars ZTF didn't see.** 420 of the test's 749 `joint` stars have fewer than 60 ZTF readings (310 have none): Gaia searched alone. The frozen odds on the two kinds (`a3.txt`):

| `joint`, frozen odds | n | thirds: said / found P(up to two) | all: said / found | P(right) said / found |
|---|---|---|---|---|
| with ZTF readings | 329 | 0.40 / 0.36, 0.84 / 0.89, 0.95 / 0.99 | 0.733 / 0.748 | 0.547 / 0.614 |
| Gaia only | 420 | 0.18 / 0.11, 0.64 / 0.40, 0.88 / 0.91 | 0.563 / 0.474 | 0.382 / 0.383 |

With ZTF readings no third is beyond 5 points; the 10-point overstatement the test caught is in the Gaia-only stars, and field by coverage it is the bulge's Gaia-only stars (379: said 0.555, found 0.454), not the bulge's with ZTF (275: 0.725, 0.745). Of the stars to solve, 93% have 60 ZTF readings or more (1,392 of the first 1,500 files of `solve`, which is in random order). The slope is steeper on the test's ZTF stars too (1.59 +/- 0.20), so the refit is still the better odds for them; but the size of the frozen odds' error for the stars to solve was about a third of what the test's verdict lines show, in P(up to two). In P(right) the frozen odds were 7 points too modest for them.

**c. Why the development fit was flat: moderately confident.** It isn't simply that 246 stars are few. Development and test differ by 2 dLL = 17.5 on 5 parameters (p about 0.004), slopes 3.4 standard errors apart. The flatness sits in one corner of development: its disk stars (0.64 +/- 0.16; its bulge stars gave 1.48 +/- 0.30, the test's value), and among those the ones with 500 ZTF readings or more (0.41 +/- 0.28, 38 stars). The test's disk stars give 1.59 +/- 0.38. In development 5 of the 43 `joint` answers with margin over 100 are counted wrong; in the test 3 of 85. Of development's five, one the excuse rule gives to me (-542646) and two more "look right" by the design's own note (-556515, -527987): the fit counts OGLE's word, mistakes included, and three false misses at the top of 246 stars pull a slope down. The low end was also kinder in development (margin 3 to 10: 44% right up to two against 31%), which may be chance or may be the rules and prior having been mended on these very stars; I can't tell which. Either way it is a reason to prefer the test stars alone over pooling.

**d. What it implies for the 27,906.**
- `witness` (69% of the test's stars with ZTF readings, so probably most of the stars to solve): untouched, 0.98 was right or modest in OGLE's sky.
- `joint` with ZTF readings: frozen and refit odds differ by 0.066 on average in P(up to two); both sit within 5 points in thirds on the test's such stars (the refit in sample). The refit says P(right) 0.604 where 0.614 was found; the frozen 0.547.
- **Short periods are the open risk, on the modest side.** The "period under 0.5 d" term was learned almost wholly from Gaia-only stars: 44 of the test's 53 such `joint` answers, 1 right. With ZTF readings: 9 answers, 4 right, said 0.12 (frozen) and 0.19 (refit). By OGLE's period, the test's `joint` stars truly under 0.5 d with ZTF readings: 5 of 5 right up to two. Outside the plane contact binaries are common, and 14.5% of the stars to solve have a Gaia period under 0.5 d. The design already says "there the odds may be too low"; the refit keeps the term at -2.3 and nine stars can't fix it. The second test's ASAS-SN stars are where it will show.
- The refit carries one thing over that the test doesn't judge: P(right) for `witness` at shares 0.8 to 0.999 is bold by 7 points with the refit too (164 stars: said 0.824, found 0.750, in sample; on development, out of sample, 0.801 and 0.736 of 53). That is 22% of `witness` answers. The overall `witness` line (0.880 and 0.881) hides it. Worth a sentence in the table's notes; a change of form doesn't pay (section 0).
- Out of sample the refit is fine: on the 246 development `joint` stars its thirds are 0.215 / 0.293, 0.784 / 0.817, 0.960 / 0.951, none beyond 2 standard errors, and its log loss there (0.385) is close to the frozen odds' own in-sample one (0.377). The frozen odds on the test: 0.403 against the refit's 0.364.

## 2. Rowen's reading, checked

Every number in the design's "The first test" and in `read-test.txt` that I recomputed came out as written: the counts, 733 of 739 and of 747, the excused four with 96 to 156 readings, the six kept wrong (0.262, 0.316 and 0.825 of a cycle; ratios 1.3333 and 1.5000; -345653), the thirds, "under 10 said 0.37 found 0.22, over 30 said 0.90 found 0.96", medians 384 and 620, 24% disk, 59% and 69%, table E (redone with the same seed), table F and its 123 and 164 stars. The slope by field (disk 1.59 +/- 0.38, bulge 1.47 +/- 0.12) and by ZTF readings (under 60: 1.41 +/- 0.15; to 500: 1.79 +/- 0.25; more: 1.52 +/- 0.39) is true of the test.

Claims that go further than the data, or leave out what changes them:

- *"Fitted on one half of the test, the same odds hold on the other (thirds within 3 points), so 749 stars are enough where 246 weren't."* The first half is right; the "so" isn't shown. Table E shows the test agrees with itself, not that development's size was the fault. Development and test differ by 3.4 standard errors in slope, which chance alone gives a few times in a thousand; see 1c for where the flatness sits and the three counted misses that weren't. Say "the cause in development isn't settled: a few of OGLE's mistakes at high margin, counted by the fit, and perhaps rules mended on those stars".
- *"That holds in the disk and in the bulge, and in each of three ranges of ZTF readings (under 60, to 500, more)."* True of the test, but no table in `step2_read.py` or `read-test.txt` makes it, so it stands on nothing kept (mine: `a2.txt`, `a5.txt`). And it leaves out that in development it does not hold in both: disk 0.64, bulge 1.48.
- *"the bulge's `joint` stars are also 5 points under their stated odds over all where the disk's aren't; the mix moved the failure, the slope is in both."* The mix that moved it is ZTF coverage more than field: the bulge's `joint` stars with ZTF readings are 2 points *over* their stated odds (275 stars), its Gaia-only ones 10 under (379). The disk's Gaia-only stars are too few (41) to say.
- *"What it doesn't say: the odds from the test stars are fitted on OGLE's sky, three quarters of it the bulge"*. True, and the sharper form is missing: 56% of the stars the `joint` odds are fitted on had no usable ZTF readings, against about 7% of the stars to solve (a larger share of their `joint` route, not known until they are run). The frozen P(up to two) held on the kind of `joint` star the table is mostly made of.
- *"for `witness` at shares 0.8 to 0.999 it was 7 points bold (164)"*. Right, and missing: the refit doesn't mend it (1d).
- *"three are OGLE's period itself, off by 0.26, 0.32 and 0.83 of a cycle"*. Fine as said. It can't be told from these files whose period is off; for -012092 and -567162 OGLE's own readings can't tell either (leads 0.001 and 0.44). They count against the method, so the 99.2% leans low.

Nothing in the reading is wrong in its numbers.

## 3. The refit: see section 0

One more check on it: the nine excused stars are counted as wrong by the refit ("OGLE's word, its mistakes included"), as the design's fit did. Eight are `witness` (no effect: 0.98 is a constant, and the share fit only uses stars right up to two); one is `joint` at margin 131. Refitting without it moves the slope from 1.50 to 1.54. Nothing to do.

## 4. What the second and third tests can and can't say

**Second (`outside`, `tess`, `css`; 681 stars, the right sky).**
- Criterion 1 is the real test there, and the one that matters most: most of these stars are bright with many ZTF readings, so most will go `witness`.
- Criterion 2 is judged with the frozen odds, shortfalls only, P(up to two) only. The thirds are thirds of *that* set's `joint` stars, not the odds ranges of the first test. With perhaps 150 to 250 `joint` stars a third has a standard error near 0.05, so only a shortfall of 10 points or more can fail. Gaia-only stars and margins under 10, where the frozen odds were bold, will be scarce at G 12.5 to 16. So "holds" for the frozen odds there is the expected outcome and says little about them; it is no reason to go back to them.
- For the refit (shown): the same limits. It can show a gross shortfall in the right sky and nothing finer. Too-modest odds can't fail by the rule, so the short-period row has to be read by eye (section 0, point 3).
- The excuse for these sets is (a) and (b) only, and (b) is weakest at simple ratios (the design: Gaia's yes passes at 3/2 of the true period 46% of the time). Excuses at 3/2, 5/2 and the like there deserve a look at the folded curves before they are believed; see 5.
- It says nothing about P(right) (not judged, the lists' own factor-two errors), and nothing about stars fainter than G 16 off the plane but `css`'s 38.

**Third (`agree`, 300, OGLE's sky, Gaia's period right up to two).** Judged with the frozen odds, shortfalls only, P(right) included. These are OGLE-sky stars, so many will again be Gaia-only `joint`: if the frozen odds fall short it will be the first test's failure again, not a new one, and should be said so. For the refit it is the nearest thing to an out-of-sample check in its own sky, and the one place its P(right) meets fresh stars with OGLE's word; the `witness` boldness at middling shares (1d) could show there only in the by-share look, not in the judged lines. It can't speak to the sky outside.

Neither test reaches what the first one mostly measured for `joint` (Gaia-only stars in the bulge), and neither reaches the bulk of the stars to solve (faint, off the plane). That was known at the freeze; it should stay in the published account beside the failure.

## 5. Other things

- **Two excuses I'd look at folded, both by rule (ii), both at exactly 3/2 of OGLE's period, both with a ZTF lead barely over 50 and OGLE's own readings unable to tell:** OGLE-BLG-ECL-541099 (`witness`, 11.016 d against 7.345, ZTF lead 65, own -1.9) and OGLE-BLG-ECL-593959 (`joint`, 9.500 against 6.334, ZTF 55, own 3.5). 3/2 is the ratio Gaia's yes is known not to refuse. With both put back as wrong, criterion 1 is 733 of 741, 98.9%: nothing changes. Three more excused stars sit at 5/2, 5/2 and 7/2 of OGLE's period (-029602, -550441, -491217), but there OGLE's own readings lead by 25 to 60 and ZTF by 93 to 2,100, which is harder to explain as my mistake. The rule was applied as written; no excuse was made that the rule doesn't make, and none it should have made was missed (the three kept-wrong stars where OGLE's own readings lean my way, -545712 at 43, -545516 at 31, -551282 at 19, are under 50 and fail (ii): the first on Gaia's word, the other two on ZTF's lead, correctly by the rule).
- **Near misses counted wrong.** Eleven answers are within 1% of OGLE's period or its half and counted (or, once, excused) as beyond a factor of two. Seven are Gaia-only `joint` answers 0.2 to 0.9% off, where OGLE's own readings prefer OGLE's period by hundreds to thousands: real, small errors of the Gaia-only search's period, a kind the table's user should know of ("right" here means to a quarter of a cycle over 1,900 days). Scored correctly.
- `verdict`'s "raw" column for the `joint` thirds leaves the excused `joint` star out (its third is undefined, so the lookup never matches). With it in, the thirds are 0.176, 0.631, 0.976: the verdict is the same. A display slip in a frozen file; say it in the account, don't mend it.
- I found no bug in `odds`, `features`, `word`, the thirds, or the standard errors. `step2_refit.py show` reuses `verdict` with `both_ways` False for both later sets, as the design has it.
- A push back on the brief: "does the refit do what the design fixed" was the easy half. The half that needed fixing before 16:00 is the rule for which odds the table carries and what follows a shortfall of the refit, which the design doesn't have (section 0).
