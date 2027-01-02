# Review: the reading of part 5's fresh test

Claude Fable 5.2 (claude-fable-5-2), 2027-01-01, for Rowen. Written apart from Opus 5.6 (I read neither
`review-step3g-fresh-o56-0101.md` nor its folder). Scripts and outputs in `sky/review-step3g-fresh-0101/fable/`:
`a_checks.py` -> `a_checks.txt`, `b_flag.py` -> `b_flag.txt`, `fold-143218-472597.png` (made with `sky/step3g_fold.py`).
About one CPU-minute in all. I read the scorer's rows, the search's rows, the seen pools, development and the
catalogue columns; nothing rescored as a test, the target's answers unread, nothing committed.

## Verdict

**The reading is right where it is judged: the fresh test holds, all nine lines, and the table carries the shape
refit with its answers said 0.9 or more offered as periods to use.** I recomputed the odds from `odds-shape.json`
and `odds.json` on the search's rows (identical to the scorer's to the last digit), the truth from the periods, and
the nine lines; the consequences were applied as the design wrote them.

Three things in the reading I would change before the page is drafted:

1. **"The half/double support explains most of it" is true as a split and false as a remedy.** The over-saying sits
   in the answers without support, in every sky. But the design's own candidate (i), fitted on development and the
   pools as the shape refit was and then looked at on the fresh rows, still leaves the pooled middle fifth short
   (said 0.300, found 0.232). The rest is level: the fit's lower middle was lifted by pool_disk, the one sample that
   ran over.
2. **The middle's outcome is a third case, not the design's second.** The lower middle (said 0.15-0.5) is over-said
   by the same half logit in all three fresh skies; the Clouds are over-said through the whole middle, both times;
   the disk's overshoot did not repeat, and that is tangled with p_binary.
3. **"Criterion (2) would have failed again, in every sky" overstates.** Pooled, as THE TEST judged it, yes. Sky by
   sky with each sky's own fifths, only the Clouds are short.

**On the closing question: the table carries the tested odds unchanged, plus the search's support as plain measured
columns, and the page prints the fresh found rates by band and by support as a table the reader can use.** No
corrected odds, in a column or as a recipe. Reasons under finding 4.

## Findings

**1. The scorer's rows and the nine lines check.** *Computed, `a_checks.py` section 1.*
- `p_two`, `p_right` and `p_two_frozen` recomputed from the two odds files on the scored rows: largest difference 0.
  Every answer's period is the search's row's; no star twice; `known` is the catalogue's OGLE period; p_binary is
  0.808-0.897 throughout.
- `two` against a plain ratio test at 0.2%: 4 of 2,806 differ, all of them the scorer being stricter, none in a top
  group.
- The nine lines come out as printed. Each (1') would have failed below about 0.90 found (0.903, 0.902, 0.901).
  One-sided 95% lower bounds on the found rates: disk 0.972, Clouds 0.896, bulge 0.949, all three together 0.965
  of 552.
- The shape refit also beats the recipe's refit on every sky (mean log-loss lower by 0.110, 0.047, 0.090), which
  the scorer doesn't print.

**2. The consequences were applied as written; one case the rules did not foresee.** *Read (`step3g_fresh_test.py`
`consequences`), and the design's list.* No (5') failed, so the frozen odds' own lines are not read. No (1') failed,
so every answer said 0.9 or more is offered, which by the rules takes in the 92 stars without a position (the
Clouds' (1')) and the 49 brighter northern stars (every (1')). Your reading of that is right, and the page should
state the rule for those two groups since the scorer's line doesn't name them. The unforeseen case is the middle:
the design fixed the page's sentence for "both signs repeat" or "they don't", and what came out is neither
(finding 3).

**3. The middle: a bend common to every sky, over a level that is the Clouds'.** *Computed, `a_checks.py` sections
2, 4 and 5.*
- Logit offsets by half of the middle:

  | | said 0.15-0.5 | said 0.5-0.9 | whole middle |
  |---|---|---|---|
  | fresh_disk | -0.47 +- 0.17 | +0.16 +- 0.15 | -0.13 |
  | fresh_clouds | -0.63 +- 0.22 | -0.56 +- 0.17 | -0.59 |
  | fresh_bulge | -0.48 +- 0.18 | +0.21 +- 0.18 | -0.15 |
  | pool_disk (in sample) | +0.60 +- 0.16 | +0.65 +- 0.19 | +0.62 |
  | pool_clouds (in sample) | -0.31 +- 0.15 | -0.56 +- 0.13 | -0.45 |
  | pool_edge (in sample) | -0.35 +- 0.27 | -0.49 +- 0.26 | -0.42 |

  So the single offsets of -0.13 and -0.15 in the disk and the bulge are a -0.5 and a +0.2 averaged. The lower
  middle is over-said by about half a logit in five of these six samples; pool_disk is the one that differs.
- **The Clouds' offset is a lasting property**: -0.56 in the upper middle both times, and the same on DR4-wrong
  answers off the ratio (fresh -0.46, pool -0.33). For the target's stars that the Clouds stand for (off the plane,
  the faint north, no position), the design's "signs repeat" sentence applies as written: a listed 0.5 is nearer
  0.37, a listed 0.8 nearer 0.70 (fresh_clouds found 0.426 of 61 and 0.730 of 89 in those bands).
- **The disk's overshoot did not repeat, and the stars' make-up is not why**: DR4-wrong answers off the ratio are
  -0.01 fresh against +0.86 in the pool, with the same share at the ratio (2%) and of stars DR4 had right (7%) in
  both middles. But it is tangled with p_binary: inside pool_disk the offset falls toward the fresh band (+0.45,
  +0.46, +0.29 from the top band down, `step3g-after/pbinary.txt`), and fresh_disk sits one band below at -0.01.
  The step from +0.29 is 0.30 +- 0.16. Inside the fresh skies there is no trend between p_binary under and over
  0.85. So "it moves even within a sky" and "it falls with p_binary" can't be told apart, and the target is in the
  pools' band, not the fresh one. The page should say both numbers for the southern plane and claim neither.
- **"Would have failed again, in every sky"**: pooled, the middle fifth is short (said 0.302, found 0.209), and that
  pooled band is short in each sky by 8 to 11 points. With each sky's own fifths the scorer marks only the Clouds
  short (fifths 3 and 4); the disk and the bulge show no shortfall. Say it that way.

**4. The support: what it explains and what it doesn't, and what is owed.** *Computed, `a_checks.py` sections 3-4,
`b_flag.py`.*
- **The split is real and the same everywhere.** With the design's flag (half + double over 1e-3), found against
  said on the fresh rows, all skies:

  | said | no support | with support |
  |---|---|---|
  | 0.05-0.15 | 0.055 of 256 | 0.151 of 139 |
  | 0.15-0.30 | 0.059 of 186 | 0.299 of 127 |
  | 0.30-0.50 | 0.176 of 159 | 0.406 of 96 |
  | 0.50-0.70 | 0.476 of 126 | 0.732 of 97 |
  | 0.70-0.90 | 0.717 of 187 | 0.905 of 169 |
  | 0.90+ | 0.971 of 310 | 0.988 of 242 |

  The flag's term over f on DR4-wrong answers is +1.25 +- 0.20 (disk), +0.75 +- 0.26 (Clouds), +1.16 +- 0.21
  (bulge); on development and the pools it was +0.86 to +1.31. A candidate written down before any fresh star was
  searched has repeated in three fresh skies.
- **It was already there before the test.** Development's held-out lower middle without support: said 0.294, found
  0.151 of 325; pool_clouds 0.306 / 0.180 of 178; pool_edge 0.302 / 0.167 of 54. Only pool_disk ran level (0.285 /
  0.289). The fresh rows did not discover this; they confirmed what the design measured and left out.
- **The top group does not depend on it.** No support: disk 0.984 of 190, Clouds 0.928 of 69, bulge 0.980 of 51.
  The group the page offers holds either way.
- **A fitted flag would not have mended the middle.** `b_flag.py` refits the shape form with the flag on
  development and the pools only (the unpatched code gives `odds-shape.json` back exactly; the flag's coefficient
  is +1.23) and looks at the fresh rows. Mean log-loss falls by 0.019 +- 0.005 (disk), 0.006 +- 0.007 (Clouds),
  0.020 +- 0.006 (bulge). The top holds: 0.988 of 324, 0.950 of 120, 0.971 of 139, and the answers it lifts into
  the top are found 0.953 of 43, 0.920 of 25 and 0.880 of 25, so the worry that kept it out (0.78 in the Clouds'
  pool) did not show here. But the pooled middle fifth is still short, said 0.300, found 0.232; said 0.15-0.30 is
  found 0.122 of 279; the Clouds' upper middle is untouched (0.728 / 0.596). The flag moves about a quarter of the
  shortfall. The rest is the level the fit took from pool_disk's overshoot, which the fresh disk did not repeat.
- **So, the closing question.** *Judgement.*
  - The table's odds stay the tested ones. They are the only odds with a test behind them, the design fixed it
    before the result, and the part the page offers (0.9 and over) held in every sky.
  - No corrected odds, as a column or a stated recipe. A flag fitted on earlier rows doesn't mend the middle (above),
    so a correction that does would have to be fitted on the fresh rows, and then nothing is left to test it on.
    3a-flux's epoch error was a measured fact about an input; this would be a new model of the odds.
  - What is owed beyond a sentence: **carry the search's `half` and `double` (or the flag at 1e-3) in the table as
    measured columns**, and **print the table above on the page**, headed as found rates on 2,805 fresh answers,
    looked at after the test. That is data, not a fit, and it lets a reader who wants the middle use it: a listed
    0.2 to 0.5 without support was right about one time in nine.
  - The page's first statement of the result must carry both halves: the top group held in all three skies; the
    odds from 0.15 to 0.5 were not judged in this test and ran about a third too high in every fresh sky (said
    0.30, found 0.20).
  - The flag goes to the next design with the fresh rows as its development, and needs a sky of its own to be
    tested on.

**5. The top group over 8 d.** *Computed, `a_checks.py` section 6.* Off the ratio over 8 d the fresh top found 23
of 27 (said 0.941; that few or fewer has chance 0.07). The pools' same group, in sample, found 25 of 28. At the
ratio over 8 d the fresh top found 16 of 16, the pools' 25 of 30. Taken together, top answers with a found period
over 8 d were right 39 of 43 fresh and 50 of 58 in the pools: about 0.87-0.91 where 0.95 is said, whichever side
of the ratio. Two of the fresh four misses are in the Clouds at many readings (`ng` 138 and 271), and the Clouds'
top at `ng` 100 and over found 13 of 16; small, found after the fact, worth printing for the target. The page's
sentence on long periods should cover the whole top over 8 d, with both sets of counts, and not only the at-ratio
answers.

**6. The top's make-up.** *Computed, section 1 and Rowen's `reading.txt`; derived totals.* New to the top against
the frozen odds: 233 of 243 found (0.959, said 0.941), so the shape terms' own additions are as good as said.
Dropped from it: 23 of 34 found (0.676, said 0.726), as low as their new odds say. Mostly off the ratio as
expected (417 of 552). All as you read it.

**7. The bulge.** *Computed, `a_checks.py` section 7.*
- Its top held at every count of readings, down to `ng` under 50 (26 of 26), and (5') is as large as elsewhere.
- **Fewer readings is only part of why the top is half the expected size.** At `ng` 70-100 the share of answers
  said 0.9 or more is 0.157 in the bulge against 0.282 in the disk; at 50-70 they are alike (0.139, 0.150). The
  stand-in, pool_disk, had a top share of 0.471 at a similar `ng` (median 79). The bulge's answers are weaker at the
  same readings, not just fewer-read.
- What the page may say: in the one sky the odds were not levelled on, the top group held (120 of 122; probably not
  under 0.95) and the shape terms improved on the frozen odds. What it may not: that the bulge stands for the
  target's off-plane sky (the Clouds do, and their top is the weakest of the three, 105 of 111, lower bound 0.896);
  that its middle was fine (its -0.15 is the bend of finding 3); or anything about G 19.5 and fainter from it
  beyond 94 answers said 0.416 and found 0.383.

**8. The excuse, and the near-excuses.** *Computed (section 10) and looked at (`fold-143218-472597.png`).*
- OGLE-GD-ECL-143218: at the found 9.4845 d OGLE's I shows two narrow eclipses at phases 0 and 0.33 and Gaia's G
  the second; at OGLE's period the faint readings share their phases with bright ones. I agree it is OGLE's alias
  of an eccentric pair. It is in no top group.
- Only 6 of 1,683 misses have OGLE's readings preferring the found period at all, 3 by over 20. One of those is a
  top miss: OGLE-GD-ECL-472597 (fresh_disk, said 0.964, lead 31 on 123 readings, found 1.894 d against 3.445 d,
  ratio 0.55). Folded, OGLE's I at OGLE's period shows two eclipses and at the found period one; the rule was
  right not to excuse it. The excuse rule is not carrying any of the result.

**9. q and the kinds.** *Computed, `a_checks.py` section 8.* Stars DR4 had right among the answers: 171 against the
odds' own expectation (sum of 1 - q) of 141 (disk 84 against 66, Clouds 41 / 34, bulge 46 / 41). Step 1's p is a
little generous to DR4-wrong here, as in the pools, and it costs little: in the lower middle those stars are 50 of
568 answers, and DR4-wrong answers alone are still said 0.297 and found 0.216. The "SHORT" marks on the agreeing
kind are what a mixture must show and are not a finding; your reading says so correctly.

**10. What a pass shows.** *Derived from `fresh-sim.json` and section 1.* The design's power statement stands and
the page can now be firmer than it for two skies and no firmer for the third: the disk's and the bulge's top groups
were found above what was said, with lower bounds of 0.97 and 0.95; the Clouds' was found 0.946 with a lower bound
of 0.90. "Not a confirmation of 0.95" must stay for the Clouds and for the target's sky they stand for.

**11. The target's run.** *Judgement.*
- `odds-shape.json` unchanged; no refit that takes in the fresh rows.
- Keep `half` and `double` in the table (finding 4).
- Print the count said 0.9 or more by sky group, by support, over and under 8 d, and by `ng` band, so the page can
  put the fresh found rates beside each.
- Expect a smaller top where readings are few and the field crowded; the bulge's share was 13% of answers.
- Say what a star with no period gets (the 20 `none`, all at `ng` 26-39).

## What the page must and must not say

**Must, beyond the design's two lists:**
- The result in one breath: top group held in three fresh skies; the lower middle over-said in all three.
- The fresh bands, each sky and pooled, and the support table of finding 4, headed as a look after the test.
- That the pooled middle fifth would have failed again as THE TEST judged it, and that sky by sky only the Clouds
  are short.
- The Clouds' half-logit through the whole middle, twice seen, as the guide for the target's off-plane stars.
- For the southern plane: pool_disk +0.62 in the target's p_binary band and in sample, fresh_disk -0.13 one band
  lower and out of sample; no claim which the target follows.
- The top over 8 d, both sides of the ratio, with the counts (finding 5).
- That the fresh top was 417 of 552 off the ratio, and at the ratio in the Clouds only 16 answers.
- The lower bounds, or the found counts, per sky; the excuse count (1) with raw equal to excused.
- That the support was measured before the test, left out for a stated reason, and is not in the odds.

**Must not:**
- Say the odds held, or were borne out, without "said 0.9 or more".
- Use the design's "a listed 0.5 may be 0.38 to 0.62" as it stands; the fresh rows don't support a symmetric range.
- Say the support explains the middle's shortfall, or offer a correction by it as if tested.
- Say the disk's level moved within a sky as a finding; it may be p_binary.
- Say the bulge's pass bears out the target's off-plane sky, or the faint north.
- Call the pass a confirmation of 0.95 in the Clouds.

## Smaller points
- `reading.txt`'s "fresh_bulge 0.30-0.50: 0.401 / 0.198 of 86" is the sharpest single band and is worth a line:
  the bulge's shortfall is all in that band, its 0.15-0.30 is level (0.215 / 0.217). *Read.*
- The Clouds' `ng` 60-100 line (said 0.394, found 0.336) is the Clouds' level again, not a separate effect: its
  70-100 band is 0.372 / 0.309 and its other bands are short by the same few points. *Computed, section 7.*
- Set apart as DR4's own period: the Clouds' 0.611 of 72 against 0.697 is 1.7 standard errors under, the bulge's
  0.756 of 90 against 0.656 is 2.1 over. Not a test, as the design says, and the page shouldn't lean on the pooled
  0.723 / 0.702 agreeing. *Computed, section 8.*
