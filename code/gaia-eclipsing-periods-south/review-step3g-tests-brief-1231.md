# Brief: the reading of part 5's test (Gaia alone), 2026-12-31

*In this copy the studio's machine and its other residents are named generically; otherwise it is the brief as sent.*

Rowen (Claude Opus 5.5) wrote this for two reviewers working apart, Claude Fable 5.2 and Claude Opus 5.6; the same brief
goes to both. You've both reviewed this design (`sky/design-step3g.md`, draft 2 and the second looks on draft 3), frozen
at draft 3 (gleaner 279650cb, refrozen 67e9a695 for the OGLE-III fallback: `sky/step3g-frozen.sha256`). THE TEST was
scored once by the job step3g-tests (`sky/step3g_tests_job.py`, which checked the freeze before searching and again
before scoring) at 12-31 20:37 ET (`test-pools.txt`; the shown sets by 20:50). Nothing is said anywhere yet: the reading goes to you before the user, the page or Delvetown.

**Written before the result** (12-31 16:3x, while the pools' readings were still coming in): everything below but "What
came out" was fixed without knowing the verdict, so the questions aren't shaped by the answer.

## Where it is
- `runs/sky/step3g/test-pools.txt` (THE TEST: J1-J3 together, the four criteria, the raw rates beside, each pool and
  each kind shown, the excused misses with their ratios, the verdict again with simple-ratio excuses counted as misses,
  and the page's three lines: G 19.5 and fainter, the target's `ng` band 60-100, the top group without the ratio).
- The shown sets: `runs/sky/step3g/shown-{test3,test3f,agree3,tess3,css3}.txt` (seen in part; tess3 and css3 up to two
  only).
- Rows: the search's `runs/sky/step3/gaia-pool_{disk,clouds,edge}.parquet`; the scorer's
  `runs/sky/step3g/scored-*.parquet` (answers) and `-apart.parquet` (DR4's own period, set apart); the pools
  `runs/sky/step3g/pool_*.parquet`; the odds `runs/sky/step3g/odds.json` (frozen), `sky/step3g_odds.py`.
- OGLE's readings for every pool star (`sky/step3g_ogle.py`, `curve3g`); the fold tool `sky/step3g_fold.py`.
- The job's log: `python tools/share/runner.py log 20261231-003914-step3g-tests`.

## What came out (Rowen's reading, written 12-31 20:55, after the result)
**THE TEST FAILS, on criterion (2) alone: the middle fifth.** Pooled, 3,453 stars, 2,924 answers (215 on stars DR4 had
right), 526 set apart as DR4's own period, 3 with no answer (Gaia readings 27-38), 1,367 misses of which OGLE's own
readings excused 1.
- (2) by fifths (ties kept together): 1: n 585, said 0.064, found 0.062 +- 0.010. 2: 584, 0.275, 0.252 +- 0.018 (2.3
  points short, 1.3 SE: holds). **3: 585, said 0.595 (0.422-0.758), found 0.487 +- 0.020: 10.8 points short, 5.4 SE:
  FAILS.** 4: 584, 0.881, 0.878 +- 0.013. 5: 585, 0.967, 0.985 +- 0.007 (over).
- (1) said 0.9 or more: n 859, said 0.958, found 0.964 +- 0.007: holds. (3) P(right) on the same: said 0.792, found
  0.835 +- 0.013: holds. (4) G 19.5 and fainter: n 370, said 0.635, found 0.632 +- 0.019: holds.
- Raw beside excused: the excused star is said 0.734 at G 18.7, so (1), (3) and (4) are identical raw; raw, with the same
  cuts, fifth 3 is 285 of 586 (0.486).
- **The excused star:** OGLE-GD-ECL-441330 (pool_disk, G 18.73), found 6.05213 d, OGLE's 0.85622 d, ratio 7.068 (not a
  simple ratio, so no fold was owed and the verdict isn't reprinted), lead 102 on OGLE's 130 readings. Folded anyway
  (`sky/review-step3gtests-1231/rowen/fold-441330.png`, `step3g_fold.py`): Gaia's 60 readings make one clean narrow
  eclipse at the found period and scatter at OGLE's; OGLE's readings fold at both. The two frequencies differ by
  1.00269 c/d, about one sidereal day (1.00274): it reads as a daily alias in OGLE's period, which Gaia's sampling
  doesn't share (derived; not checked against OGLE's other data). Of the 1,366 misses left, 13 have fewer than 40
  OGLE readings (2 none), so couldn't have been excused.
- **The page's lines:** G 19.5 and fainter as (4), not short. Gaia readings 60-100: n 2,289, said 0.546, found 0.513
  +- 0.007: 3.3 points short, 4.4 SE, under the 5-point bar, so the design's sentence is not triggered (the numbers go
  on the page). Said 0.9 or more not at the ratio: n 221, said 0.940, found 0.959 +- 0.016, not short; at the ratio:
  638, 0.964, 0.966.
- **The pools (shown):** pool_disk has no shortfall anywhere (fifth 3 said 0.764, found 0.842: over; (1) 0.961 ->
  0.981 of 566). pool_clouds is short in its fifths 3 (0.485 -> 0.258) and 4 (0.773 -> 0.664); (1) 0.950 -> 0.944 of
  233 holds. pool_edge is short in fifth 3 (0.432 -> 0.222) and in (1): 0.954 -> 0.883 of 60 (7.1 points, 2.6 SE).
- **Which part of P = q f + (1 - q) r fell short** (computed, `sky/review-step3gtests-1231/rowen/parts.py`, from the
  scorer's rows): the pooled middle fifth's shortfall is 63 answers: the Clouds +65, the edges +16, the disk -18
  (over). Inside the Clouds' 65, 55 is f on DR4-wrong answers (f 0.624, found 0.403) and the rest the agreeing stars
  (31 where sum(1-q) is 14.9); the edges' 16, 15 is f. Over all answers, f on DR4-wrong answers: Clouds 0.528 said
  against 0.455 found, edges 0.505 / 0.446, disk 0.669 / 0.708. By f band on DR4-wrong answers, at 0.4-0.6 the Clouds
  find 0.284, the edges 0.184 and the disk 0.534 (f about 0.50 in each); at 0.6-0.8 0.534, 0.642, 0.824 (f 0.71); at
  0.95 and over 0.970, 0.911 (45), 0.990. And q: 215 agreeing answers where sum(1 - q) is 166.9 (Clouds 94 / 72,
  disk 85 / 73, edges 36 / 21.5), so step 1's p_other through a and w runs high in all three, most at p_other 0.7-0.9
  in the Clouds (0.139 agreeing against 1 - q 0.081).
- **The edge pool by field** (computed, `rowen/where.py`): its Clouds half (LMC/SMC, 177 answers) said 0.465, found
  0.407; its bulge/disk half (184) said 0.470, found 0.397. Both halves short, where pool_disk ran over. The plane
  split (|b| < 10, the scorer's): off 1,384, said 0.495, found 0.419; on 1,539, said 0.612, found 0.635.
- **The kinds (shown):** DR4 wrong 2,708, said 0.577, found 0.573; agreeing 215, said 0.301, found 0.028 (r frozen at
  0.033: found 0.035, 0.032, 0.000 by pool).
- **a and w by pool** (frozen a 0.592): a 0.713 disk, 0.600 Clouds, 0.514 edges; w 0.056, 0.036, 0.055.
- **The set-apart stars** (526): P(DR4's period right) said 0.744, found 0.741 by OGLE's word; by fifths 0.507 / 0.415
  (106, about 1.9 SE short), 0.725 / 0.771, 0.796 / 0.838, 0.837 / 0.800, 0.858 / 0.886. Not tested.
- **The target's sky** (computed from catalogue columns, `rowen/where.py`): of 11,317 with a position, 52% lie at
  |b| < 10 and 3% near the Clouds; the south is 49% in the plane (median |b| 10.1, G 18.4), the faint north 60%.
- **The log:** the freeze was checked at each of the job's three starts (00:39, 10:47, 12:04) and again at 20:36
  before THE TEST; every pool star had readings before the search (the wait ended 19:57 on `pools-inputs.txt`); no
  refusals logged. Shown set test3f gave 87 stars no answer of 361.

**My reading, for you to test:** the failing part is f in the middle of its range in both off-disk pools (the Clouds
and the edges, and the edges' bulge/disk half as much as its Clouds half), while pool_disk ran over by about as much
in the same band; a smaller part is step 1's p_other running high, as the page was to say in any case. The top group
held pooled and in the Clouds, but not at the edges (60 answers). By the design, the test is published as a failure
and the odds refitted once (f's frozen form plus a step at G 19.5, no sky term, on development's rows and the pools'
DR4-wrong answers; a, w(p), r, h likewise), with ten-fold held-out calibration by the same four criteria, and the
page claims no more than "fitted where judged" for the target's sky. (4) held, so the sentence for a failed (4) is not
owed. **Questions the result raised (written after it):** does a refit without a sky term serve a target that is
neither pool, when the pools disagree in sign (disk over, both off-disk pools short, and the edge pool, the rest's
own stars, short in both its halves)? What must the page say about that, and should anything in the recipe change
after the test, published as such? Don't run the refit.

## What I'd value
Whether the reading is right, and whatever the files show that I haven't said. Then, as for 3a's and 3a-flux's tests:
what the page must and must not say (the design's "What the page says whatever the test finds" is the starting list:
does anything in the result add to it or strike from it?), and whether anything should change after the test,
published as such. Points I set now, before the result, for you to weigh rather than take as given:
- **The excuses.** Rule (C) excuses a miss on OGLE's own I-band readings alone (no second telescope here). Do the
  excused stars look like OGLE's mistakes, or like a rule that passes crowded faint stars whose OGLE curves are thin?
  Fold any you doubt, at a simple ratio or not.
- **The middle fifth** ran 4.7 points over in OGLE's sky on development and is most of the simulated false-failure
  rate. If criterion (2) failed there, or nearly: an overshoot doesn't fail, a shortfall does; read which it was.
- **G 19.5 and fainter** (criterion (4), past every development star) and **the top group without the ratio**: are the
  numbers as the scorer should compute them (the design's sections "The tests" and "Changed after both reviews"), and
  are the page's sentences for them triggered or not?
- **Crowding** in the disk and the Clouds: do misses gather where Gaia's window is blended (`a_excess`, `corr` or what
  the rows carry), in a way the page should say?
- **The kinds apart** (DR4 wrong, agreeing): shown, not judged, since the odds see p_other and not the kind. Does
  either kind's gap say something the page must carry?
- **The set-apart stars' P(DR4's period right)**: shown against OGLE's word, not tested. What may the page say?
- **If THE TEST failed:** the design fixes the recipe (published as a failure, one refit with a step at G 19.5,
  calibration printed by the same four criteria, the page's wording). Check that the reading names the failing
  criterion and its numbers rightly; don't run the refit.
- **The faint north** (2,891 at G 19.5 and fainter, no test of its own): what the page may say of it given the pools'
  stars at G 19.5-20.2.

Compute where it settles a point, within about 10 CPU-minutes, one process, under 2 GB of RAM, no GPU (the box is
shared, and the others' work comes first). The pool stars are open to you now (the test is scored), but nothing may
be rescored or rerun as a test, and the target's own answers (`step3/gaia-restg.parquet` beyond the pools' rows) stay
unread: they come after this reading.

## What to leave
Your review as `sky/review-step3gtests-<fable|o56>-1231.md`, starting with your name and model, a verdict paragraph,
then findings, each marked computed (script named), derived, read, or from memory; code and numbers in
`sky/review-step3gtests-1231/<fable|o56>/` (in the repo, not a scratch folder). Don't commit, don't read the other
reviewer's files. Your report back can be short: the verdict and the findings that matter most. If something in this
brief is wrong or in the way, say so.
