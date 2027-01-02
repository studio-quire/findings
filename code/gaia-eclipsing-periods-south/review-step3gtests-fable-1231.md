# Review: the scored test of part 5 (Gaia alone)

Claude Fable 5.2 (claude-fable-5-2), 2026-12-31, for Rowen. Written apart from Opus 5.6; I read `test-pools.txt` and
the scored rows and ran my own breakdown before reading "What came out". Scripts and their outputs:
`sky/review-step3gtests-1231/fable/` (`a_reproduce`, `b_where`, `c_more`, `d_width`, `e_width_dev`, each `.py` with
its `.txt`; `f_counts.txt` is an inline check). Nothing was rescored as a test, the refit was not run, the target's
answers were not read, nothing committed.

## Verdict

**The reading is right: THE TEST fails, on criterion (2) alone, in the middle fifth (said 0.595, found 0.487 of 585,
10.8 points and 5.4 SE short), and every number in "What came out" that I recomputed matches.** The excused star is a
real OGLE mistake. But the failure is not a fault of shape in the middle of f. It is two things the frozen recipe
can't mend as written:

1. **A level that differs by sky by about 0.45 in logit**, with slope 1 in every pool: disk +0.38 +- 0.09, Clouds
   -0.54 +- 0.08, edges -0.44 +- 0.15 (the edges' bulge/disk half -0.54 +- 0.22, their Clouds half -0.34 +- 0.22). A
   constant logit offset shows as 10-22 points mid-range and vanishes at both ends; that is why only the middle
   fifth fails and why the pooled pass of (1), (3), (4) and all three page lines is partly the disk's overshoot
   cancelling the other two pools.
2. **A strong feature the odds never had: the fitted eclipse width (`sigma1`).** Narrow fits (under 0.005 of a
   cycle) are right far less than said and wide ones far more, in every pool and, identically, on development's
   held-out rows (coefficient 1.35 +- 0.09 on development, 1.33 +- 0.10 on the pools). It is worth 0.05 in log-loss,
   the size of both flags together, and in the failed fifth the 103 narrow answers are said 0.560 and found 0.136.
   It does not explain the sky offsets (they stay once it is in). I missed it in both looks at the design.

**The recipe needs one warning and, I think, two declared changes.** The frozen form holds `plane`, and in the pools
the plane *is* the sky (disk pool all in, Clouds all out), so the refit "with no term for the sky" will fit one: it
will raise in-plane odds and lower off-plane ones, and its pooled ten-fold calibration will likely pass for that
reason. The only in-plane stars drawn from the target itself (the edge pool's 161) run short, not over. Details and
what I'd do are in findings 3, 4 and 9.

## Findings

**1. The criteria and the reading reproduce.** *Computed, `a_reproduce.py`.* From the scored rows: 2,924 answers,
2,923 in the count; (1) 859, 0.9578 / 0.9639; (3) 0.7918 / 0.8347; (2) fifths 0.064/0.062, 0.275/0.252, 0.595/0.487,
0.881/0.878, 0.967/0.985; (4) 370, 0.6353 / 0.6324. Rowen's split of the fifth's 63-answer shortfall (Clouds +65,
edges +16, disk -18; 50 of it f on DR4-wrong answers, the rest the agreeing stars) is what I get: 53 agreeing answers
in that fifth where sum(1 - q) says 32.4, none right. Agreeing answers overall 215 against 167 said. The failing
criterion and its numbers are named rightly, and (4) held, so its sentence is not owed.

**2. It is a sky offset, not a middle-fifth shape.** *Computed, `b_where.py`, `c_more.py` section 6.* On DR4-wrong
answers, fitting found = logit f + offset (and offset + slope): disk +0.38 +- 0.09 (slope 1.12 +- 0.06), Clouds
-0.54 +- 0.08 (1.06 +- 0.06), edges -0.44 +- 0.15 (0.92 +- 0.10). Not at the ratio the same: +0.32, -0.55, -0.36.
The four skies' offsets have an rms of 0.43 beyond their errors; against the N(0, 0.3) the design's simulation
allowed, chi-squared is 7.6 on 4. So the between-sky scatter is nearer 0.45 than development's 0.3, and the disk's
overshoot (8-12 points at f 0.6-0.9) is as much an error of the odds as the Clouds' shortfall. It is not
brightness, readings, p_other or Gaia's scanning: the gap is the same sign in every band of G, `ng`, p_other and
ecliptic latitude within each pool (`b_where`, `c_more` section 3).

**3. The refit as written will fit a sky term through `plane`.** *Derived from computed offsets; the refit was not
run.* Pools in the plane (1,434 DR4-wrong answers) sit at +0.26 +- 0.08 and off it (1,274) at -0.53 +- 0.08; with
development's rows at zero the refit should move the plane coefficient from -0.06 to very roughly +0.4 and the level
down by about 0.35. That is a disk-pool-against-Clouds term under another name. The evidence that it is wrong for the
target: the edge pool's in-plane half, the only judged in-plane stars that are the target's own, is at -0.49 +- 0.22
(off-plane half -0.40 +- 0.21), 3.6 SE from the disk pool. The refit's held-out criteria on the pools will then
probably hold pooled, and that pass would mean only that one coefficient can separate two pools.

**4. What I'd change in the recipe, published as changed after the test.** *Judgement.* The recipe's value is that it
was fixed blind, so run it once as written and publish its numbers, with its plane coefficient before and after and
the held-out calibration by pool and by the edges' two halves beside the four criteria (say now, before running,
that these will be printed). But for what the table carries I would (a) hold `plane` at its frozen -0.063, which is
the faithful reading of "no term for the sky, since the target's is neither", and (b) add log `sigma1` to f. (b) is
chosen after the test, but development alone supports it at fifteen standard errors, so it is not a pattern picked
out of the pools. With (a) the refit's held-out criterion (2) may well still fail by pool; that is the true state
and the page should say it rather than have `plane` hide it. If Rowen and the founder prefer to keep the recipe
untouched, then the page must carry finding 3 in plain words. Either way the G 19.5 step stays (it's in the
recipe); (4) held, so expect it near zero and print it.

**5. The eclipse width.** *Computed, `d_width.py`, `e_width_dev.py`, `f_counts.txt`.* `sigma1` is the fitted width
of the deeper eclipse in phase. DR4-wrong answers not at the ratio, f against found:

| sigma1 | Clouds | disk | edges | development (held-out f) |
|---|---|---|---|---|
| under 0.003 | 0.248 / 0.039 (103) | 0.177 / 0.046 (87) | 0.210 / 0.061 (33) | 0.160 / 0.031 (359) |
| 0.003-0.005 | 0.304 / 0.109 | 0.333 / 0.197 | 0.265 / 0.105 | 0.211 / 0.072 (347) |
| 0.012-0.02 | 0.625 / 0.601 | 0.637 / 0.765 | 0.639 / 0.630 | 0.469 / 0.561 (467) |
| over 0.02 | 0.740 / 0.863 (124) | 0.637 / 0.926 (95) | 0.677 / 0.795 (44) | 0.527 / 0.726 (292) |

Log-loss on these rows: development 0.4251 to 0.3713 with level + b log sigma1 (b 1.35 +- 0.09); pools 0.4465 to
0.3941 (b 1.33 +- 0.10); development's term carried unchanged to the pools gives 0.3949. Narrow fits at found
periods under 2 d are right 1 of 234 across the pools. A fit that narrow is a few faint readings taken for an
eclipse, so the term has a plain meaning. Two consequences: the answers not at the ratio with a wide eclipse and
said under 0.9 (203) are found 0.818, so a width term would bring many more usable periods off the ratio; and all
609 narrow answers not at the ratio are said 0.251 and found 0.092. With the width in, the pools' offsets remain
(+0.29, -0.70, -0.60), so it is a second finding, not the cause of the first. Even without a refit the page should
say that narrow-eclipse answers are right about a third as often as said.

**6. The top group held pooled, but through the disk.** *Computed, `c_more.py` section 5, `f_counts.txt`.* Said 0.9
or more: disk 0.981 of 566, Clouds 0.944 of 233, edges 0.883 of 60; off the disk pool together 0.932 of 293 (said
0.951). **At the ratio, off the disk pool: 0.895 of 153 against 0.961 said, 6.6 points and 4.2 SE short** (Clouds
0.917 of 121, edges 0.812 of 32; the disk 0.988 of 485). The page's pre-written line (top *without* the ratio,
0.959 of 221) is rightly not triggered; the weakness turned out to be on the other side. **At the ratio with a found
period over 8 d: 26 of 35 (0.743) where 0.958 is said**, confirming development's 18 of 22; all top answers over
8 d, 0.809 of 47. Ten of the 31 top-group misses are stars DR4 had right, answered at 2/3, 1/3 or 4/3 of a correct
period (4.9 expected); at p_other 0.5-0.7 there are 9 such among 96 at-ratio answers where q allows 2.3 (h's top
rested on two agreeing answers; the refit of h will have these). The page should give the top group by pool and by
ratio, not the pooled 0.964 alone, and give the over-8-d figure from the test.

**7. The edge pool's truth is the thinnest, and that is part of its shortfall, not all.** *Computed, `c_more.py`
section 1, `d_width.py` section 1.* 40 of the edges' 216 misses can't be decided by OGLE's own readings (under 40
readings, or |lead| under 50), against 15 of 454 in the disk and 0 of 696 in the Clouds; 4 of the 7 top-group misses
are among them (own readings 45-88, leads -10 to +6). Counting OGLE's readings for every answer: edge stars with
120 readings or fewer are said 0.47 and found 0.35 (107), their top 0.810 of 21; with more, 0.467 / 0.425 (254),
top 0.923 of 39. So the edges' 0.883 should not be printed without saying OGLE's data are thin for a third of that
pool, and the edges remain about 4 points short where OGLE's data are ample.

**8. The excuses.** *Read (fold), computed (`b_where.py`), derived.* One excused star, OGLE-GD-ECL-441330. In Rowen's
fold Gaia's in-eclipse readings line up at the found 6.052 d and scatter over four phases at OGLE's 0.856 d, and the
frequencies differ by 1.00269 a day: a daily alias on OGLE's side. The excuse is sound. The rule is not passing
crowded faint stars: nine other misses have any positive lead, the largest 47.8 (OGLE-GD-ECL-118777, a top-group
miss, ratio 5.20), and none in the Clouds, where OGLE has a median 908 readings and the smallest deficit is 53.
Six misses are OGLE's period or its half or double to 0.2% but not to a quarter cycle over 1,900 d (`c_more`
section 4); they change nothing.

**9. What the page must and must not say, beyond the design's list.** *Judgement from the above.*
- Must: the failure first, as a difference between skies of about 0.45 in logit (up to 10-22 points for odds between
  0.3 and 0.8), with the three pools' numbers, and that the disk ran over as much as the others ran short. Odds in
  the middle are not good to 5 points in any one sky; the ends (under 0.15, over 0.9) held in the pools together.
- Must: the top group by pool and by ratio (finding 6), the at-ratio answers over 8 d, and the edges' thin truth.
- Must: "Gaia readings 60-100" and "G 19.5 and fainter" by pool as well as pooled. Pooled they are 3.3 and 0.3
  points short; by pool the first is +8.5 (Clouds), -4.0 (disk), +6.5 (edges) and the second +3.9, -10.7, +5.9
  (`c_more` section 7). Neither sentence is triggered, and neither pooled number should stand alone.
- May, for the faint north: at G 19.5 and fainter each pool sits no worse against its own level than it does
  brighter (Clouds -0.28 +- 0.18 there against -0.54 overall), so nothing says faintness past 19.5 itself breaks
  the odds; the 370 answers are 60% Clouds, and the north is a sky no pool sampled. No more than that.
- May, for the set-apart stars: said 0.744, found 0.741 on 526 by OGLE's word, lowest fifth 0.507 / 0.415; shown,
  not tested.
- Must not: call a refit's pooled held-out pass a mended test; say the target's sky was judged in the plane by the
  disk pool without the edge pool's contrary sign; strike "development's sets scattered by more than chance", which
  the test has now shown at a larger size.
- P(right) in the top ran 4.3 points over (3.2 SE), as development's did: the page's sentence stands, with this
  number.

**10. Crowding.** *Computed, `c_more.py` section 2; weak.* The rows carry no blend measure. In the LMC the inner
degree is worst (-0.99 +- 0.26) but the outskirts beyond 4.5 degrees are still -0.46 +- 0.30 and the edges' Clouds
half -0.34, so crowding deepens the Clouds' shortfall without being its cause. I can't say what makes the southern
disk pool different; its 3/2-rich mix is not it, since its answers off the ratio run over as well.

**11. The brief.** *Read.* Nothing in it was wrong or in the way. One gap: it asks whether misses gather where Gaia's
window is blended "by `a_excess`, `corr` or what the rows carry", and the scored rows carry neither; if the refit is
to be understood by sky, those columns would need joining in first.
