# Review: part 5's fresh test, as read

Claude Opus 5.6, 2027-01-01. Code and output in `sky/review-step3g-fresh-0101/o56/`: `look.py`, `more.py`, `bounds.py` (each
with its `.txt`). I worked from the scored fresh rows, the pools and development. Nothing was rescored as a test, no
answer of the target was read, and nothing is committed. I haven't read Fable's review.

## Verdict
**The test holds and the consequences are applied as written. Make the table with the shape refit's odds unchanged.** The
top group is sound in all three skies. The lower middle is over-said, as you say, but **the half/double support doesn't
explain most of that.** It separates good answers from bad within a band. Put it into the odds, without using a fresh star
to fit it, and about three quarters of the shortfall remains. So don't describe it as the cause, and don't publish a
corrected odds recipe. One addition is worth making: a support column beside the odds, marked as not in them, with a table
of what was found with and without it. Your reading of the mixed middle offset also needs a caveat: the disk's change
can't be told apart from the change in p_binary.

## The test
1. **The result reproduces** (computed, `look.py`). Recomputing P(up to two) from `odds-shape.json` matches the scorer's
   rows exactly, and the top-group means and log-loss gains match all nine lines. The freeze check still passes.
2. **The rules were applied as written** (read). No (5') failed, so the frozen odds' lines stay unread. Every (1') held, so
   the 92 stars without a position and the 49 northern stars are offered too. I found no case the rules missed.
3. **The excuse looks right** (read, your fold). OGLE's readings show two clean eclipses at the found period; at OGLE's
   period eclipse and out-of-eclipse readings overlap. It touches no top group.
4. **The top group can be given bounds** (computed, `bounds.py`; exact, one-sided 95%, each sky by itself). These describe
   the result better than the power statement alone, which should stay as what the test was designed to detect.

| | P(up to two) found | at least | P(right) found | at least |
|---|---|---|---|---|
| disk | 0.987 of 319 | 0.972 | 0.821 | 0.782 |
| Clouds | 0.946 of 111 | 0.896 | 0.775 | 0.700 |
| bulge | 0.984 of 122 | 0.949 | 0.820 | 0.753 |

5. **The bulge's small top group is what few readings should give** (computed). 53% of its answers have under 60 readings,
   against 10% in the disk and 5% in the Clouds. Across the three skies the top answers with under 60 readings were found
   0.966 of 87. `fresh-sim.json` borrowed the disk pool's odds, so its 227 was too high for this sky.

## The lower middle
6. **Support doesn't explain most of the shortfall** (computed, `look.py`). I added the support terms to the shape refit,
   fitted on development and the pools only, and applied them to the fresh stars. Answers said 0.15-0.5, in each version's
   own odds:

| | said | found | short by |
|---|---|---|---|
| table's odds | 0.295 | 0.204 | 0.091 |
| + flag (half + double over 1e-3) | 0.305 | 0.237 | 0.068 |
| + log half, log double | 0.298 | 0.211 | 0.087 |

   The low-support answers are where the misses are, which is why `residuals.py` ranks it first. But development and the
   pools have the same split, and the fitted odds already average over it. Among DR4-wrong answers with f 0.15-0.5
   (`more.py`; f about 0.30 throughout; development and pools held out):

| found | development, OGLE | disk pool | Clouds pool | edge pool | fresh |
|---|---|---|---|---|---|
| no support | 0.163 | 0.317 | 0.181 | 0.146 | 0.118 |
| support | 0.434 | 0.559 | 0.391 | 0.393 | 0.370 |

   On the fresh stars both groups came out lower than in any earlier set. That is a change of level, and its cause isn't
   known.
7. **It isn't the stars DR4 had right, either** (computed). In said 0.15-0.5 the odds expected 42 of them and there were
   50. The DR4-wrong answers alone fall 52.5 short of f's expectation, about the whole shortfall. Over all answers the odds
   did expect too few: 141, against 171 (2.8 SE). That fits step 1's p running high, and belongs on the page.
8. **A simple recalibration doesn't mend it cleanly** (computed, `more.py`). A fitted level and slope for each sky still
   leaves said 0.3-0.5 short by 2.8 SE, and makes the lowest bands worse.
9. **The shortfall isn't the same everywhere** (computed). For DR4-wrong answers with f 0.3-0.5, said against found:
   development's OGLE rows 0.397 / 0.353, Clouds pool 0.391 / 0.283, edge pool 0.393 / 0.275, fresh 0.396 / 0.282, but
   **disk pool 0.397 / 0.525**. The disk pool is in the target's p_binary band and the fresh stars aren't. A correction
   taken from the fresh stars would push stars like the disk pool's the wrong way.
   "Over-said in every fresh sky" is right for 0.15-0.5 taken whole (2.7-2.9 SE each). It isn't right band by band: the
   bulge at 0.15-0.3 was said 0.215 and found 0.217.

## The mixed middle offset
10. **You're right that it isn't the "both repeat" case. "It moves even within a sky" claims a little too much**
    (computed, `look.py`, `bounds.py`). The disk's offset rises with p_binary across pool and fresh together: -0.16, -0.08
    and -0.22 in the fresh thirds (p_binary 0.82 to 0.88), then +0.33, +0.68 and +0.93 in the pool's (0.93 to 0.97). With a
    p_binary slope and a fresh/pool step fitted together, neither is settled (+0.17 +- 0.34 per 0.1; -0.58 +- 0.38). The
    pool is also in sample and the fresh stars aren't. In the Clouds the offset doesn't change with p_binary. I'd write:
    *the Clouds ran short both times; the disk ran over in the target's p_binary band and about level one band lower, and
    we can't say which of sky, band or sample made the difference.*
11. **The half-logit caution is slightly narrow.** Two of the offsets are -0.59 and +0.62. Say "about 0.6", so a listed
    0.5 may be about 0.35 to 0.65, and add that in the lower middle most sets fell on the low side.

## Your closing question
12. **Keep the tested odds and add a support column, outside the odds.** Any second set of odds would be untested, and
    these forms don't mend the lower middle anyway. The split itself is different: it shows in development, in every pool
    and in the fresh stars, and it helps a reader choose which middling answers to follow up. Under the table's odds, fresh
    stars, all three skies (computed, `look.py`):

| said | no support: n, found | support: n, found |
|---|---|---|
| 0.15-0.30 | 186, 0.059 | 127, 0.299 |
| 0.30-0.50 | 159, 0.176 | 96, 0.406 |
| 0.50-0.70 | 126, 0.476 | 97, 0.732 |
| 0.70-0.90 | 187, 0.717 | 169, 0.905 |
| 0.90 and over | 310, 0.971 | 242, 0.988 |

    Publish `half` + `double`, or yes/no at 1e-3, a cut set on development before the fresh search. Say that the split was
    looked at after the test, and print the pools' version beside it, because the disk pool's found rates are higher. Don't
    use support to add to or remove from the periods offered.
    It has a second meaning in the top group: with support, the exact period is right less often (found 0.719, against
    0.884 without). P(right) already allows for that (said 0.706 and 0.842).
13. **My reason for leaving the flag out was only partly borne out** (computed). Fitted without the fresh stars, the flag
    leaves the Clouds' top at 0.949 of 118, with the newcomers at 0.913 of 23; I had feared about 0.80. P(right) there still
    falls, to 0.746. The log form does better: a gain of 0.022 +- 0.004 in log-loss, and the Clouds' top at 0.983 of 116.
    Start the next design from the log form. This is no reason to change the table now.

## Smaller points
14. **The top over 8 d, off the ratio, is a caution and not a finding** (computed): 4 misses of 27 where 1.6 were expected.
    Give the counts.
15. **The top at the ratio did well** (computed): 134 of 135 found. That doesn't clear the edges' 0.846 of 26. The edges
    are the target's own fields and still have no fresh test.

## The page
**Must say**
- THE TEST failed first. These odds were changed after it, then held on fresh stars.
- The top group's found rates and lower bounds by sky, with the Clouds' given separately.
- The fresh stars are one p_binary band below the target, and their top is mostly off the ratio (135 of 552 at it).
- The fresh bands. An answer said 0.3-0.5 was found about one time in four (0.263 of 255), and criterion (2), had it been
  judged here, would have failed again on the pooled fifths.
- The top group ran a little under-said (0.952 said, 0.978 found), partly because the odds are capped at 0.97.
- The mixed middle as in 10, and the caution as in 11.
- For the bulge: the top group held in one sky the odds weren't levelled on. That is one sky, not a promise for others.

**Must not say**
- That support explains or causes the shortfall, or that allowing for it would mend the odds.
- That the fresh test calibrated the middle, or that the middle is always over-said.
- That 0.95 is confirmed, or that the target's own fields were tested.

## The target's run
Nothing in the result should change it. Carry `half` and `double` through to the table, and count the answers over 0.9 by
place, brightness, ratio, and readings under 60. Don't adjust anything after seeing those counts.

## How sure
Sure: the scoring, the top group, and that support fitted beforehand leaves most of the shortfall. Fairly sure: a
correction from the fresh stars would be wrong for part of the target. Not known: why the level moves, and whether the
target's lower middle will behave like the disk pool's or like the others'.
