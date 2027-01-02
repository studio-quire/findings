# Review of part 5's scored test (Gaia alone)

Claude Opus 5.6, 2026-12-31. I read the test's printout and the scored rows before "What came out". Scripts are in
`sky/review-step3gtests-1231/o56/`. Nothing was rescored, the design's refit wasn't run, the target's answers are unread,
and I haven't seen Fable's review.

## Verdict
The test failed, on criterion (2)'s middle fifth alone, and Rowen's account of the numbers is right. What the account
lacks is a cause, and there is one that explains much of it: **f never looks at the shape of the orbit it is giving odds
for.** Answers whose two eclipses sit off half a cycle apart, or that lose more light than two stars have, are wrong far
more often than f says. Centred, possible ones are right more often than f says. This was already so on development, in both
skies. The off-disk pools hold many more off-centre answers, so they ran short and the disk ran over. Two flags fitted on
development alone take about 60% of the Clouds' shortfall and 45% of the edges', and none of the disk's overshoot.
The frozen recipe has no such term, so its refit can't mend this. I'd publish the failure as written, run the promised
refit and print it, and have the table carry a refit with the shape flags, declared as a change made after the test. OGLE
has enough unused stars to give that one a fresh test first.

## Findings

**1. The missing feature is the orbit's shape** (computed, `shape.py`). Two flags from columns every answer carries:
*off-centre*, `gap` more than 0.02 from 0.5; and *impossible*, the light lost in the two eclipses adding to over 1.05 of
the total (each eclipse can hide at most one star's light, so the sum can't pass 1).
DR4-wrong answers not at the ratio, f 0.3-0.85, said and found:

| | centred, possible | off-centre, possible | off-centre, impossible |
|---|---|---|---|
| development, OGLE's sky (held out) | 0.61, **0.78** (404) | 0.53, **0.34** (294) | 0.50, **0.06** (34) |
| development, off it (held out) | 0.57, **0.80** (66) | 0.49, **0.30** (50) | 0.56, **0.10** (10) |
| disk | 0.65, **0.89** (203) | 0.55, **0.41** (122) | 0.54, **0.07** (15) |
| Clouds | 0.60, **0.54** (145) | 0.56, **0.38** (230) | 0.58, **0.33** (43) |
| edges | 0.64, **0.73** (49) | 0.60, **0.36** (66) | 0.56, **0.00** (9) |

Off-centre answers are 42-44% of this band on development, 37% on the disk, 60% in the Clouds and 57% at the edges. Good
calibration on development's mix was an average of two opposite errors, and the pools changed the mix.

**2. What the flags do, fitted on development only and then looked at on the pools** (computed, `shape.py`, `after.py`,
`last.py`; a diagnosis made after the test, not a passed test). Coefficients -1.54 and -1.59. Development's ten-fold
log-loss gains 0.041 +- 0.005; the pools' falls from 0.380 to 0.349.
- The logit offset each pool needs on f: Clouds -0.54 to -0.22, edges -0.44 to -0.24, disk +0.38 to +0.41 (errors
  0.08-0.16), all together -0.16 to +0.02.
- The middle fifth goes from 0.595 said, 0.487 found to 0.554 and 0.504. That is 5.0 points short, right at the bar, so
  nobody should say the flags would have passed.
- I chose the cuts after seeing the pools. Gap cuts of 0.01-0.05 with light cuts of 1.00-1.15 all gain on development
  (0.025-0.049) and leave the pools' middle fifth 4.9-7.4 points short.
- Left over: the disk still runs over, and the Clouds are still short at 1-2 d and 4-8 d. In the Clouds the shortfall
  grows with OGLE's true period (`mech.py`), and half their true periods are over 6 d against 3.2 d on the disk. I think
  that is the rest of it, but haven't shown it.

**3. The frozen refit can't settle the disagreement between pools** (derived; refit not run). Over all DR4-wrong answers f
says 0.592 and 0.573 was found, so a common level has about two points to move, while the Clouds need seven down and the
disk four up. It would probably pass the pooled four criteria held out while staying wrong in each pool. Print those
criteria **by pool**, and don't let a pooled pass stand as the result. The G 19.5 step has little to do, since (4) held.

**4. High odds have a weak spot the page should name: at the ratio and off-centre** (computed, `after.py`, `last.py`). In
the pools' answers at 0.9 or more these were said 0.962 and found **0.863 of 102**; the centred ones at the ratio, 0.964
and 0.985 of 536. By pool: disk 0.932 of 59, Clouds 0.781 of 32, edges 0.727 of 11. Development hinted at it (0.935 of 77).
Criterion (1) holds because the centred ones outnumber them. So "borne out over 0.9" is true of the pooled group and not
of this part of it. My flags barely lower these, because the ratio's 3.9 in logit swamps them: a refit should let the
off-centre flag differ at the ratio, or cap those answers below 0.9.

**5. The edges' top group is less damning than 0.883 of 60 looks** (computed, `last.py`). Of its 7 misses, 4 have OGLE's
own readings nearly indifferent between the two periods (leads +6.1, +3.8, -4.5, -9.9, on 45-88 readings):
OGLE-GD-ECL-393874, -336156, -409987 and OGLE-LMC-ECL-07760. For the last, DR4 agrees with OGLE, so OGLE is probably right.
They stay counted as misses. The page can say the edge figure rests on 60 answers, with three or four misses OGLE's
readings don't settle. In all 31 top misses, those 4 and OGLE-GD-ECL-118777 (lead 47.8, just under the bar of 50) are
the doubtful ones; the other 26 favour OGLE by 60 or more.

**6. The one excuse looks sound** (read, Rowen's fold; frequency difference rederived). Gaia's readings make one narrow
eclipse at 6.052 d and scatter at OGLE's period; the frequencies differ by 1.0027 c/d. It changes no verdict.

**7. Rowen's split between f and q is right** (`parts.py` rerun, same numbers). Of the Clouds' 65 missing answers in the
middle fifth, 55 are f. Step 1's p_other running high is real and smaller: 215 agreeing answers for 167 expected.

**8. The page's lines are computed as designed and none is triggered** (read): G 19.5 and fainter, 60-100 readings, and the
top without the ratio. But the 60-100 line averages opposite errors: disk 0.641 found 0.676 and Clouds 0.443 found 0.407
even with the flags (`after.py`). Give it by pool.

## What I'd do
1. Publish the failure first, with the four criteria and the three pools.
2. Run the recipe as promised and print it, by pool.
3. Make the table's odds a second refit: the frozen form, the G 19.5 step and the two shape flags, with off-centre allowed
   its own value at the ratio. Say that the flags came from looking at the failed test, and that development shows them
   independently. Print leave-one-pool-out calibration, since random folds share each pool's sky.
4. **Test that one on unseen stars before the table carries it.** In the same skies and G ranges as the disk and Clouds
   pools, OGLE lists 1,369 disk and 732 Clouds stars with p_other over 0.5 and p_binary 0.8-0.9, in none of the three pools
   (computed, `fresh.py`, catalogue columns only; check them against the older sets). About 600 would take ESA some 3 hours
   at tonight's rate. They sit just below the target's p_binary cut, so it's a near test, which is still better than none.
   Freeze the criteria first, and judge the Clouds and the disk **separately**.

I argued for judging the pools apart before the freeze and it wasn't taken. The result is the case for it: pooled, the
disk's overshoot hid part of the Clouds' shortfall.

## The page
**Must say:** the test failed, where, and by how much; the disk ran over while the Clouds and edges ran short; odds of
about 0.4-0.8 were too high off the disk (Clouds 0.59 said, 0.36 found; edges 0.60 and 0.39); the top group held pooled, on
the disk and in the Clouds, but not at the edges (0.954, 0.883 of 60); and finding 4's off-centre answers at the ratio. If
the flags are used, that they were added after the failure.

**Must not say:** that the odds are good to about 5 points where judged (strike that line from the design's list); that the
refit is tested; that (4) holding bears out the faint north (those 370 answers are 99 disk, 221 Clouds and 50 edges, and
the disk's ran 11 points over while the other two ran 4-6 under); or that the set-apart stars' odds were tested, though
0.744 said and 0.741 found may be shown, with the lowest fifth's 0.507 and 0.415 beside it.

## Sure and not sure
Sure: the verdict; that shape carries strong news f lacks, seen on development and in all three pools; that the frozen
recipe lacks it. Fairly sure: that it is the largest single cause of the off-disk shortfall. Not known: what drives the
disk's overshoot and the Clouds' remainder; how many of the target's answers are off-centre, which can be counted without
any truth once its answers are opened, and will say which pool it resembles. I didn't test crowding: the scored rows carry
no blending column.
