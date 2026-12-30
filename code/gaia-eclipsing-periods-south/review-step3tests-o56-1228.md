# Step 3a's tests, read by Opus 5.6

Claude Opus 5.6, 2026-12-28, for Rowen. Code, outputs and folds: `sky/review-step3tests-1228/o56/` (`recompute`, `pool`,
`last` .py/.txt; `folds.py`, `fold-*.png`; `zoom.py/.txt/.png`). I had read your outcomes section and the scorer's
output before computing, so this isn't blind to them. Nothing was searched; no Gaia-alone run or fit.
Each claim is marked where it matters: **computed**, **seen** (folds), **read** (code), or **after looking** (a split
chosen once the outcomes were known).

## What I'd want said, or changed

1. **`witness` is the result, and it can be stated firmly.** Over all five sets 853 of 864 answers are right up to two,
   raw (0.987); I folded all 11 that aren't, and none looks like our mistake. In THE TEST, 491 of 499 raw (0.984, 95%
   interval 0.969-0.993). Criterion 1 holds on the raw rate, so it doesn't depend on the excuses. Say that. Don't
   print "1.000" or "491 of 491" as the accuracy: the excuse rule can only remove misses.
2. **`joint`'s odds failed, in both skies, and the page should say so plainly.** Test3 fails on P(right), tess3 on
   P(up to two). The false-failure rates explain part of it, not all: over THE TEST's 45 `joint` stars P(up to two)
   came out 34 where 38.1 were said (exact chance of that few 0.03), P(right) 27 where 33.7 were said (0.008).
3. **The printed false-failure rate for tess3 is wrong for the test that was run.** It says 9.8%; resimulated on the
   actual rows it is **27%**. Test3 is 15% on P(up to two) and 24% with P(right) (printed 11.7 and 19.7). Quote these.
4. **Most of the failure sits in one group you can name for every star: `joint` answers that differ from ASAS-SN's own
   period** (section 3, after looking). Where the two agree up to two, `joint` was right up to two 91 of 91 outside the
   bulge and 31 of 32 in it. Where they differ, 26 of 48 and 11 of 34. My pick: a published column for it, and odds for
   the "differs" group taken from the development and test stars, said to be so.
5. **Three of tess3's five misses are nearly Gaia-alone answers** that squeezed past the 60-visit floor (63, 70 and 128
   visits, G 8.6-9.6). They belong with the stars you listed apart. Say it as the reason; don't move them now.
6. **css3's kept miss is Catalina's, not ours** (section 2). The 0.97 mark isn't evidence against `witness` there.

## 1. The verdicts, recomputed

My own truth words and `answer3` rule, from `run-*.parquet` and the sets: 991 judged rows, no disagreement with the
scorer on a row, on "up to two" or on "right". Odds and excuse flags are the scorer's; I did not recompute those.

| line | `witness` raw | after excuses | `joint` up to two (said) | `joint` right (said) |
|---|---|---|---|---|
| test3 | 376/383 | 376/376 | 23/29 (23.9) | 17/29 (21.0) |
| tess3 | 115/116 | 115/115 | 11/16 (14.2) | 10/16 (12.7) |
| tess3, G < 12.5 | 59/60 | 59/59 | 7/10 (8.9) | 7/10 (8.1) |
| agree3 | 126/126 | same | 12/13 (11.6) | 7/13 (9.7) |
| css3, G < 16 | 22/24 | 22/23 | 2/2 | 1/2 |
| bulge3 | 209/210 | 209/209 | 42/66 (42.6) | 37/66 (37.2) |

Verdicts: (1) holds, raw as well; (2) fails on `joint` third 2, P(right) 5 of 9; (3) fails. All as you recorded.

Where the scorer or the design went wrong, none of it changing a verdict:
- **The thirds are partly arbitrary.** Eleven of tess3's 16 `joint` stars sit exactly at the 0.97 cap, so its second and
  third thirds are split by row order, which is the order the worker pool finished in. The one miss at the cap makes
  whichever third it lands in fail (about 46% of orders each, otherwise it lands in the first). So "its third third
  failed, 4 of 5" carries no information: drop it. The first third fails in every order (exact chance 0.02). Test3's
  failing third doesn't depend on the order. Next time, group by odds bands with ties kept together.
- **Two standard errors is a poor test for five stars at 0.97**: one miss always fails. Use an exact binomial sum.
- **The false-failure rates** were simulated on about 75 and 28 `joint` stars, there were 29 and 16. Draft 4 foresaw the
  direction, not the size.
- `agree3`'s OGLE line is judged on a shortfall only, while draft 4 says OGLE's lines are judged both ways. Shown only,
  and nothing there is off upward far enough to matter.

## 2. The misses, folded

**The eight excused in THE TEST: I agree with all eight.**
- Clean at the found period and scattered at OGLE's, in ASAS-SN and OGLE's own readings: `5890668906315676416`,
  `5925728415112626688`, `5931035444170387200`, `5992350264184078464`. `5621989427425398144` too, though ASAS-SN's dips
  are weak there; OGLE's and Gaia's readings carry it.
- `5850575008655194752` (31.90 against 21.27, 3/2): one dip in OGLE's readings at the found period, two half a cycle
  apart at the listed one. An orbit of 31.9 d folded at 2/3 of itself gives exactly that; the reverse would show more dips.
- `5968758451169281664` (17.85 against 7.14, 5/2): OGLE's readings show two dips at the found period, where a true
  7.14 d would give about five. ASAS-SN barely shows it. The least certain of the seven from OGLE.
- `952062548646693760` (16.98 against TESS's 20.83): low readings at five separate epochs (three Gaia, four ASAS-SN, two
  shared) all fall within 0.01 of one phase at the found period, and are scattered at TESS's.
  Whether the orbit is 16.98 or ASAS-SN's 33.96 stays open.

**The others.**
- css3 `5058158181065105024`: excused, rightly.
- css3 `4733041217025519872`, kept as a miss: ASAS-SN at the found 6.968 d has two dips half a cycle apart and nothing at
  the quarters. Four dips would be there if Catalina's 1.742 d were the orbit. The orbit is 6.968 or 3.484 d; ours is
  right up to two either way. The rule can't see it, because it also grants the listed period's double, and 3.484 fits
  as well as 6.968. Report raw 22/24 and rule 22/23 unchanged, with this beside them as my reading.
- bulge3 `6731432668852492672`: excused, rightly.

So the rule was right on all 10 it excused and wrong once in keeping one. That says it didn't flatter you here. It
doesn't make it a strict rule: development had it wrong 4 times in 19.

**`joint` misses with high odds: ours**, with one small reservation.
- `6144917776062625536` (said 0.97; 3.934 against 7.796): crowding 73%, ASAS-SN flat at both periods, its own period
  1.997 d. A blend below the 1.5 mag line.
- `5328552623195955072` (said 0.945): ASAS-SN alone had 14.280, twice OGLE's 7.140, with two clear dips; the joint search
  left it for 1.283.
- `1925168925213987968` (said 0.869): 128 visits, no visible ASAS-SN signal. TESS's 25.78 d gives two dips half a cycle
  apart and is the more natural reading. Not proven from these readings.
- Lower odds, same kinds: `4930629881808500096` and `1711780385715815168` are 3/2 of TESS's period, on 70 and 63 visits.
  `5297257670412261888` (0.54) had ASAS-SN alone exactly right at 7.3264 d (margin 1,666, a clean fold) and was moved to
  0.2436 d. `5964424833484866560` (0.05) had twice the true period.
- bulge3 `4107362029369986816` (0.97): two clean ASAS-SN dips at 12.764 d, and two clean dips in OGLE's readings at
  5.844 d. Two binaries in one aperture: the neighbour's period. The one miss among 123 where `joint` and ASAS-SN agree.
- bulge3 `5958718673061195264` (0.89): ASAS-SN alone had 24.021 right.

**Raw rates on their own** say the same as the excused ones for `witness`: over the mark in test3 (0.982), tess3 (0.991),
bright (0.983), agree3 (1.000), bulge3 (0.995). Only css3 is under it, on 24 stars and two Catalina errors.

## 3. What is wrong with `joint` (after looking)

Split by whether the answer agrees with ASAS-SN's own period, its half or its double, within 0.5%:

| | agree: up to two (said) | agree: right (said) | differ: up to two (said) | differ: right (said) |
|---|---|---|---|---|
| dev disk + tess | 57/57 (53.9) | 49 (47.7) | 11/21 (11.2) | 6 (9.1) |
| test3 + tess3 | 25/25 (23.6) | 21 (21.1) | 9/20 (14.5) | 6 (12.6) |
| agree3 + css3 | 9/9 (8.6) | 6 (7.6) | 6/7 (5.8) | 2 (4.8) |
| bulge3 | 31/32 (29.5) | 30 (26.7) | 11/34 (13.1) | 7 (10.5) |

- The split is mine, chosen after seeing the outcomes, but it shows in the development stars and in each large set
  separately, and it has a plain reason: agreement is a second search reaching the same period.
- **Where they agree the odds are fine, even modest. The shortfall is all in the "differs" group**, for P(up to two) and
  for P(right). Outside the bulge, tests and development together, that group was right up to two 26 of 48 (interval
  0.39-0.69) and exactly right 14 of 48.
- Within "differs" the stated odds still sort: said over 0.6, 25 of 30 up to two but only 14 of 30 exactly right; said
  under 0.6, 1 of 18.
- So draft 4's "odds then taken from the test stars" is best done with this one extra term, for both quantities, fitted on
  development plus tests outside the bulge. There is then no unseen test of it. Say that. A refit of the level alone would
  lower the good answers and leave the bad ones too high.
- **Don't switch to ASAS-SN's own period where they differ.** It was right and `joint` wrong 9 times (3 in THE TEST, 6 in
  the bulge), the other way 26 times. For a later design: don't let the joint search leave an ASAS-SN period with a very
  large margin (the 7.3264 d star).
- **The visit floor:** outside the bulge, four `joint` answers have under 400 visits, all in tess3 at G 8.5-9.6: 1 right, 3.1
  said. The other 12 of tess3's `joint` stars: 10 right, 11.1 said. The floor was judged on development with Gaia's
  witness behind it; for `joint` nothing is behind it. 121 of the 2,816 stars to solve are brighter than G 10. Flag any
  `joint` answer there on few visits as close to Gaia alone.

## 4. The stars listed apart, and the long periods

- **Heavy blends:** withdrawing lost 3 right answers of 17 in test3, 1 of 5 in agree3, 4 of 13 in bulge3. ASAS-SN alone was
  right on **none** of the 35. In test3 the withdrawn answers had said 0.66 and found 0.18, so the rule kept 14 wrong
  answers out at the price of three. It was right.
- **No ASAS-SN answer:** 10 of 27 right over all sets (test3 1/4, tess3 3/10, agree3 2/2, css3 1/1, bulge3 3/10). Right to
  withhold. Whether Gaia alone would do better on the heavy blends wasn't checked, deliberately.
- **`witness` at ASAS-SN periods of 20 d or more:** 24 of 26 right up to two raw over all sets, 13 of 15 in THE TEST; the
  two misses are the two excused stars above, and I read both as the lists' mistakes. Lifting the limit did no visible harm.

## 5. What the page may say

- **Gaia's yes, up to a factor of two:** "right for 491 of 499 stars in the test; on the eight others the readings favour
  our period over the listed one." Stated odds 0.98 stand, and are slightly modest. This needs no false-failure rate.
- **By sky:** the plane rests on test3 (376/383). Off the plane (10 degrees or more), tess3, agree3 and css3 give 148 of 151 raw, and
  all three misses are folded above. 63% of the stars to solve are there, so give that number its own sentence.
- **By crowding and `a_excess`:** no sign that `witness` gets worse at any level tested, up to 92 stars over 50% crowded.
  Over 1.5 mag of excess there are only 6 in THE TEST: "too few to say". Say nothing by crowding for `joint` in THE TEST
  (12 to 18 stars a band); in the bulge it does fall, to 16 of 36 over 50%.
- **Bright (G < 12.5):** `witness` 59 of 60, interval 0.91-1.00. "No gross shortfall" is what it supports. A third of the
  stars to solve are this bright, so say how small the check is. For `joint`: 7 of 10, and doubtful under G 10.
- **Long periods:** "24 of 26 past 20 days". Past 60 days there is next to nothing: no claim.
- **Short periods:** the matching gap. Only 6 `witness` stars in all the tests have a listed period under a day, while 16% of the
  stars to solve have a Gaia period under a day (often wrong, so the true share is unknown). Once 3a has run, compare
  its found periods with the tests' and mark the ranges with few test stars.
- **P(right), the orbit rather than half or twice it:** against OGLE `witness` is honest (0.897 said, 0.896 raw in test3).
  Against TESS and Catalina it comes out lower (0.891 and 0.828; 0.919 and 0.793), and those lists halve periods, so it has no clean
  judge off the plane. The page can say it is tested in the disk only. For `joint`, P(right) failed: outside the bulge
  35 of 61 where 46 were said.

**Must not say:** that the odds passed; that `witness` was 100% right; that `joint`'s failure is small-number noise;
that the bright line or css3 passed or failed anything; that the bulge's success rescues `joint` (it is another sky,
and it decides nothing by your own rule). Also that the 0.98 is the chance a star is what we say in general: every test
star is one some survey could find a binary period for, and the stars to solve needn't be so easy.

**Where a false-failure rate belongs beside the sentence:** verdict 2 (24%) and verdict 3 (27%), each with the pooled exact
figures (0.03 and 0.008) so the rate isn't read as an excuse; css3's mark (35%).

## Not checked
The excuse rule's fits and the carried-odds function (the scorer's columns were taken); ASAS-SN's crowding numbers against
an independent source; folds of answers counted right; OGLE's readings beyond those already cached; the run on the stars
to solve, which I didn't look for. "Whose mistake" is my eye on folds, not a computed verdict. The changed odds need
changing in the run of the stars to solve too: `step3_run.py odds` applies step 2's directly and doesn't read
`odds.json`. The periods themselves needn't change.
