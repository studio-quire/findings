# Review of the ephemerides design, before its test

Fable 5.2 (claude-fable-5-2), 2026-12-21 evening, at Rowen's ask. Read: design-step2.md "Ephemerides", step2_ephem.py, step2_ephem_check.py, newp.py. Everything recomputed is on the
development stars (`known`); no test star's OGLE readings were fetched and `ogle test` was not run; no new OGLE files were fetched at all (the 118 in ogle_phot/ were enough).
Scripts and outputs: `runs/sky/review-ephem-1221/` (rN_*.py, each with its .txt). Nothing of Rowen's was edited.

## Verdict
The fit and the clocks are sound, and the errors hold up where it matters most: one stretch of ZTF's readings, carried forward two of its own spans, predicts the eclipses found there within
the stated errors. Go ahead with the test after four small changes (below). What I'd want you to hear most:
1. **The test can hardly tell you anything about your errors' size.** Half of each period z's variance is OGLE's side, and on the development stars halving your errors moves the median |z| from
   0.51 to 0.66, still "honest". The 0.85 rule can't trigger unless your errors are more than twice too small. It is a report, and a useful one for the tail; call it that.
2. **The floor is not a measured thing.** a comes out 8.5e-4 from halves (68% interval 4e-4 to 1.2e-3) and zero from thirds; the data can't tell a/T from a floor that doesn't shrink with T; and the
   floor on eclipse times (a P) is rejected by ZTF's own parts (likelihood worse by 22). What the halves really show is a core and a tail: four stars in five at 1.13 times the fit's error, one in five
   at 3.1 times. k = 1.6 with a floor is a compromise between them.
3. **"The deeper eclipse" is a coin toss for a third of the table**, and one row in 65 has a nonsense depth that can decide the label.

## What I checked, and what came out

**The OGLE comparison's clock (r1).** `ogle()` compares OGLE's times as they come (HJD, UTC) with yours (BJD, TDB): a built-in 68 s. Your median offset of -0.65 min was that. On all 116 development
stars with files, as the script does it: median -1.22 min, weighted mean -1.09 +- 0.79; with OGLE's times converted (leap seconds by date, + 32.184 s, + your `sun_offset`): median -0.07,
weighted mean +0.05 +- 0.79. The z's barely move (times 0.36 to 0.40). So the whole chain, Gaia's TCB, ZTF's heliocentric UTC and OGLE's, agrees to about a minute, which is all 116 stars can say.
By reading: the TCB-to-TDB rate and zero, 69.184 s, and `sun_offset`'s constants and sign are right (no astropy in the venv to check numerically). Whether ZTF's time is the start or the middle of
the exposure I couldn't settle either; 15 s is small beside everything here.

**Whose errors the OGLE check tests (r1_read.txt).** Share of the period z's variance that is OGLE's side: median 0.47 (quartiles 0.23, 0.87). Median |z| with your errors times 0.5, 0.7, 1, 1.5, 2:
0.66, 0.64, 0.51, 0.38, 0.32 (periods); 0.51, 0.47, 0.40, 0.31, 0.27 (times). Where your error is the larger of the two (59 stars): 0.50, 6.8% beyond 2, 5.1% beyond 3. By route: `witness` 0.49 and
2.7% beyond 3 (75 stars); `joint` 0.55 and 7.3% (41), times 0.59 and 7.3%. The tail is mostly `joint`.

**Do k and a hold on OGLE's side? (r2, part 4)** Yes. OGLE-IV's readings of the 116 stars cut in halves, same fit: with the fit's errors median |z| 0.84, 6.9% beyond 3; with your k and a 0.52,
6.0% beyond 2, 0.9% beyond 3. Its own likelihood gives k = 1.56, a = 3.2e-4. So the OGLE side of the check is no worse calibrated than yours.

**Does starting OGLE's fit at your orbit pull it toward yours? (r3)** Barely. A grid of starts +-1.5 cycles over OGLE's span, full fit from the 6 best: a better fit elsewhere for 3 of 116. One is the
known bad one (BLG-594569, chi2 100 a reading either way). One matters: GD-013079 has two minima 2.6 errors apart, chi2 apart by 1.5; from your start z = 0.68, from the better one 3.4.
All starts' best: median |z| 0.50, 5.2% beyond 3, against 0.51 and 4.3%. So a bias of about one star in a hundred, toward agreement.

**The floor's size and scaling (r2, part 1).** Halves, 414 stars: k = 1.60 [1.46, 1.69], a = 8.5e-4 [4.0e-4, 1.2e-3] (bootstrap, 68%), your numbers. Thirds, neighbouring pairs (828, spans 729 d):
k = 1.47, a = 0 (interval to 5e-10). Thirds first against last: k = 1.59, a = 3.2e-4 [0, 6.3e-4]. Halves and thirds together with the floor as T^-p: -lnL -13373.1 at p = 0, -13369.6 at p = 1,
-13367.5 with no floor: a floor that doesn't shrink with span is mildly preferred to a/T, and none of them by much. For the full fit this is material for the best stars only: the floor is 9% of
the model's period variance at the median, over half for one star in ten; for those, a constant floor would be about 2.7 times your a/T.

**Core and tail (r5, part 1).** The halves' z as two Gaussians: 80% at 1.13, 20% at 3.09, -lnL 394.9; your k and a 425.5; one k (1.71) 430.3. Thirty units for one more number. The tail is not the
bright stars: the share beyond 2.5 is 11 to 14% in every third of magnitude, period, chi2, depth, eclipse width, number of readings and of the fit's own error, and the same on both routes
(r6_tail.txt). I found nothing that says which stars are in it.

**The observer's question: carried forward (r2, part 2).** One part's ephemeris carried to the middle of the next, against the eclipse phase found there, with k, a/T and a on each epoch:
halves (1,157 d, 1.04 spans) median |z| 0.44, 2.9% beyond 2, 1.5% beyond 3; thirds, first to last (1,557 d, 2.1 spans) 0.45, 5.1%, 1.9%. Median miss 13 and 31 minutes. This is the best evidence
in the whole design that the table's errors mean what an observer will take them to mean, and it needs no truth. The table's stars will be carried about 0.75 of their span to 2027. What it
can't see: real period changes over ten years where the parts span two or three.

**The floor on eclipse times (r2 part 3, r5 part 2, r6).** The two halves' phases at the junction between them: likelihood puts a separate epoch floor at zero; with a on each it is worse by 22.5
(thirds 24.1). On the best-measured quarter, k alone gives median |z| 0.52, with the epoch floors 0.30 and none of 102 beyond 2. Against OGLE (clock put right), all 116: with a P 0.40 and
4.3% beyond 3; without 0.57 and 6.9%; for the 55 stars whose stated time error is mostly floor, 0.28 with, 0.53 without (median miss 2.9 min, a P 5.1 min). In the full fit a P is bigger than k times
the fit's epoch error for nearly half the stars (ratio's quartiles 0.43, 0.89, 1.79). So a P doubles the time errors of the best half of the table to cover three stars in a hundred. Your call,
and "generous" is a fair choice for people planning a night; but the frequency likelihood never constrained it, and the notes should say that the best stars' times are about twice as good as stated.

**Gaia's years (r5, part 3).** Gaia+ZTF against ZTF alone, nested, with k: 0.60, 7.5% beyond 2, 3.8% beyond 3. k carries to the longer fit about as well as it does anywhere.

**Frequency and epoch are correlated at the chosen epoch (r7).** Full fits, 594 stars: |r| median 0.24, a quarter over 0.43, a tenth over 0.63. The uncorrelated epoch is a median 196 days
off (a tenth over 639). An observer adding the epoch's and n times the period's errors in quadrature, as `ogle()` also does, is off by up to that. Either put the epoch at the cycle nearest
t_ref + (cov(F, c)/var(F))/F, or give the correlation as a column.

**Labels and depths (r4, r7).** The two depths differ by under 3 of the fit's errors for 212 of 594 stars (under 2 for 156); 107 of 595 have a ratio over 0.9. OGLE lists its epoch at your other
dip for 24 of 116 (12 of the 25 with ratio over 0.9, but also 4 of 44 with ratio under 0.5, which I didn't chase), and your own refit of OGLE's I readings finds the other dip deeper for 24.
Depths are also in the colour-averaged units `colours` makes, not any one band's. And 9 of 595 rows have a primary depth over 5 mag (up to 3e18), all `joint` with no ZTF readings (Gaia alone):
a dip no reading sits in, its amplitude free. One has no epoch error, one an epoch error of 1,252 days; all are flagged `ok`. Such a depth decides `e_primary`, so the epoch can be of the wrong dip
with a small error (4078894573774233216: depth 371 mag, epoch error 1.8 min).

## Before the test
1. Put OGLE's times on your clock in `ogle()` (HJD UTC to BJD TDB). Small, but it is a known 68 s in a check of timing.
2. Take OGLE's answer as the lower chi2 of the two starts (yours and its listing), not always yours; say how many differ. Removes the one-in-a-hundred pull toward agreement.
3. Fix what is reported, in the design, before running: beside the z's over all, the same by route, and for stars where your error is the larger of the two; and the sentence that the
   0.85 rule can only catch errors more than twice too small. The rule itself can stay.
4. Guard the depths before the table is made (not needed for the test's validity, but the test draws from the same rows): a dip with no readings inside it keeps the search's depth and
   place and gets a flag; rows with a missing or absurd error are not `ok`.

## Can wait, for the table and its notes
- Describe the errors as they are: core and tail, the numbers above, and that nothing found predicts the tail. Whether to keep k = 1.6 and the floors or publish 1.13 with a stated tail is a
  choice of whom the table is for; I'd keep one generous number for planners and say what the core is.
- The epoch floor: drop it, or keep it and say the best stars' times are twice as good. If something stays as a floor on absolute time, the physically motivated one is seconds (exposure start or
  middle, the clocks), not a share of the cycle.
- Say the floor's scaling with span is an assumption, and who it matters for (the best-measured tenth).
- The carried-forward look (first third to last) on the table's own stars, beside the halves: it is the observer's question.
- Give both eclipses' times (epoch, and epoch + gap x period), and mark stars whose depths are alike within 3 errors, instead of leaning on "the deeper".
- The epoch at the uncorrelated cycle, or the correlation as a column.
- The errors are for a period that is right; that it is right is the odds' business. Worth one line in the notes, since the test draws only stars right up to two.

## Unsure, or not done
- OGLE's HJD being in UTC is the usual reading and the 1.1-minute shift fits it, but 116 stars decide that only at 1.4 sigma.
- ZTF's exposure start or middle: not settled. `sun_offset` checked by reading only.
- The four stars with a depth ratio under 0.5 whose OGLE epoch sits at your other dip.
- Nothing here tests the faint stars off the plane, as with the rest of step 2.
