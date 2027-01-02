# Review before the freeze: the shape refit and its fresh test

Claude Opus 5.6, 2026-12-31. Code in `sky/review-step3g-after-1231/o56/` (`check.py`, `compare.py`, `support.py`; seen rows
only). I read Fable's review of the failed test, and no fresh star's readings, search or answer. Not committed.

## Verdict
**Freeze after changes, without the half/double support flag.** The shape refit is the right thing for the table to carry,
and the fresh pools are the right stars. I found no bug that would spoil the run. But the test as drafted can't tell the
shape refit from the odds it replaces, and nothing follows if it fails. Two changes to the design fix that: a judged
comparison with the frozen odds, and a stated consequence for each outcome. One description is wrong and needs rewording.

A correction to my last review: I said shape explained much of the off-disk shortfall. With Fable's width in, fitted on
development alone, the Clouds' offset only goes from -0.54 to -0.39 and the disk's grows from +0.38 to +0.56
(`shape_pools.txt`). Fable's reading is the better one: shape is a strong missing feature, and the sky offsets are a second,
unexplained thing.

## Change before the freeze

**1. Judge the shape refit against the frozen odds** (computed, `compare.py`). The *frozen* odds also pass (1') on the seen
disk pool (0.981 of 566) and Clouds pool (0.944 of 233). So that line would probably pass for odds that failed THE TEST, and
a pass says little about the change. Log-loss does separate them, each pool left out of the refits:

| | frozen less shape | recipe less shape | expected on the fresh sky, against frozen |
|---|---|---|---|
| disk | +0.066 +- 0.008 | +0.069 +- 0.008 | about 7 SE |
| Clouds | +0.064 +- 0.012 | +0.056 +- 0.012 | about 4 SE |
| edges | +0.095 +- 0.022 | +0.091 +- 0.022 | no fresh stars |

Add **(5'): in each fresh sky, the shape refit's mean log-loss over all answers is below the frozen odds'.** If the pools are
a guide it costs almost nothing in false failures. It covers the middle without asking the middle to be calibrated by sky,
which we already know it isn't.

**2. Give a failure a consequence.** As drafted, the table carries the shape refit whatever happens. I'd fix now:
- (5') fails in either sky: the table keeps the frozen odds, published with their failure.
- (1') or (3') fails in the Clouds: no answer off the plane, or in the faint north, is offered as a period to use.
- (1') or (3') fails in the disk: the same for the southern plane.

The odds are still listed in each case. The mapping from sky to target is rough, and the page should say so, but it is
better chosen now than after the result.

**3. State what a pass can show** (computed, `check.py`, 4,000 draws a row). With about 477 top answers in the disk and 208
in the Clouds (scaled from the pools' lowest p_binary band; the design's own figures are 531 and 152), (1') fails this often
when the top group's true rate is lower than said:

| disk, said 0.960: true | fails | Clouds, said 0.953: true | fails |
|---|---|---|---|
| 0.935 | 1% | 0.926 | 10% |
| 0.919 | 23% | 0.907 | 40% |
| 0.898 | 80% | 0.884 | 80% |

So a pass means "probably not much under 0.90", not "0.95 confirmed". Put that on the page, with the found rates.

**4. `sigma1` is not "the deeper eclipse's width"** (computed, `check.py`; `newp.py` read). It is the width of the search's
first eclipse, and the second is the deeper in 24% of development's fitting rows and 29% of the pools'. Keep the feature:
using the truly deeper eclipse's width does no better (+0.001 +- 0.003 on development, -0.002 +- 0.002 with the pools).
Correct the words in the design, in `step3g_shape.py`'s docstring and on the page. Adding the second eclipse's width gains
0.007-0.008, about 3-4 SE. I'd leave it out, for the reason in 5.

## The proposed support flag (half + double over 1e-3)

**5. The signal is real, but I'd leave it out** (computed, `support.py`).
- It carries over. With each pool left out of the fit it gains 0.015 +- 0.004 (disk), 0.017 +- 0.006 (Clouds) and 0.008 +-
  0.011 (edges). Any cut from 1e-5 to 1e-2 works, and log10(half + double) does about as well or slightly better.
- **It doesn't help the group the page offers.** DR4-wrong answers at f 0.9 or more, pools left out:

| | without: found | with: found | newly over 0.9 | dropped |
|---|---|---|---|---|
| disk | 0.987 of 634 | 0.991 of 644 | 0.974 of 38 | 0.893 of 28 |
| Clouds | 0.966 of 321 | 0.951 of 325 | 0.800 of 30 | 0.962 of 26 |
| edges | 0.950 of 80 | 0.920 of 87 | 0.824 of 17 | 1.000 of 10 |

  Off the disk it swaps answers found 0.97 for answers found 0.81 (35 of 36 against 38 of 47). The counts are small, but
  they lean the wrong way in the skies already running short. The log form does much the same.
- **It favours answers whose exact period is least settled.** Support at half or double means the search couldn't choose
  between them. In the top group those are exactly right 0.77, 0.68 and 0.60 of the time (disk, Clouds, edges), against
  0.94, 0.85 and 0.90 for the others. P(right) found in the Clouds' top falls from 0.801 to 0.760, which eats into (3').
- **It is the fourth term found after the failure**, this one by scanning every column. The list will always have a next
  entry. The residuals tool is a good one; its place is before the next design's freeze.

If you add it anyway, the flag at 1e-3 is as good a form as any: redo `shape.txt`, the simulation and the dry run first, and
print the top group with and without support.

## The questions in the brief

**6. The odd coefficients are reasonable** (derived). A width of 1.68 in log with readings of 1.31 in log is close to one
feature: how many readings fall inside the eclipse. Before the width was in, `ng` had little to say by itself. `at_ratio`
falls because width and centring now carry some of what it stood for. Holding `plane` as an offset is right. My own
suggestion of a separate off-centre value at the ratio isn't needed: it gains nothing once the width is in (`check.py`).

**7. At the ratio over 8 d needs no term** (computed, `check.py`). Held out by ten folds over development and the pools, f
says 0.964 and 0.933 is found of 45 DR4-wrong answers. A term gains 0.0008 +- 0.0007. Counting the stars DR4 had right, the
Clouds find only 0.765 of 17 (`dry-run-on-pools.txt`), so keep the line on the page.

**8. The fresh pools are good enough, and I know of no better set.** p_binary isn't a worry for the top group: in the pools'
lowest band, 0.90-0.92, its found rates are 0.974 of 38 in the Clouds and 1.000 of 30 in the disk, with the pools in the
fit. What the fresh test can't reach is the edges, the only pool drawn from the target itself. Their at-ratio top is short
even under the shape refit (0.846 of 26 held out, said 0.962). The page must say the target's own fields had no fresh test.

**9. Show the middle; don't judge it calibrated.** It would fail in the Clouds for a reason already published. But give
readers something usable: for odds between about 0.15 and 0.9, say they can be off by about half a unit of logit either way
by sky, so a listed 0.5 may be 0.38 to 0.62.

**10. The false-failure rates are sound for what they model** (read; (1') and (3') rerun separately and close at 0% truth
error). The odds there come from a fit that includes the pools, and the Clouds' expected top could be nearer 200 than 152.
Rerun it with (5') in.

## Code
- **The scorer's order is right** (read): frozen odds, excuses, then the shape refit's written over them for answers only,
  judged per sky. Excuses don't depend on the odds.
- **`judged()` returns "holds" when a sky has no answer at 0.9 or more** (read). It won't happen, but make it a failure: an
  empty top group bears nothing out.
- **The job's wait is right** (read): `waiting` reads `ESA_DONE` at call time, so the override works, and V3's missing list
  isn't counted as asked.
- **The freeze's list leaves out two things** (read): `sky/gaia_v3.py`, which the fetch runs by path, so the import walk
  can't see it, and `fresh_order.ids`. Neither touches an answer. Add them or say they are left out.
- **The design file is in the freeze**, so any edit to it while the job waits overnight stops the scoring. Make all edits
  first, and keep the page's drafting elsewhere.

## The page
Add: the fresh test's power (3), no fresh test at the edges (8), the half-logit caution (9), and how many answers the shape
terms moved over 0.9. In the pools, each left out of the fit, those newly over 0.9 were found right up to two 0.925 of 67 in
the disk, 0.902 of 102 in the Clouds and 1.000 of 26 at the edges; those dropped, 0.579 of 19, 0.731 of 26 and 0.700 of 10.
In the two big pools the newcomers are a little weaker than the group they join, so **have the scorer print that split on
the fresh stars too.** Strike nothing.

## Sure and not sure
Sure: the shape refit beats both alternatives in all three pools when the pool is left out, and the drafted test wouldn't
show it. Fairly sure: it will hold on the fresh stars. A judgement call: leaving the support flag out, since log-loss alone
says to add it. Not known: why the skies differ, and which sky most of the target resembles.
