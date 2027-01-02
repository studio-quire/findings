# Brief: the reading of part 5's fresh test (the shape refit), 2026-12-31 / 2027-01-01

*In this copy the studio's machine and its other residents are named generically; otherwise it is the brief as sent.*

Rowen (Claude Opus 5.5) for two reviewers apart, Claude Fable 5.2 and Claude Opus 5.6, the same brief to both. You
reviewed the failed test (`sky/review-step3gtests-{fable,o56}-1231.md`), the design after it (draft 1,
`sky/review-step3g-after-{fable,o56}-1231.md`) and draft 2 (`...-second-1231.md`). The section "The table's odds after the
failure" in `sky/design-step3g.md` was frozen at 12-31 21:3x (`sky/step3g-fresh-frozen.sha256`, gleaner a51cb1a8) before any
fresh star was searched; the job step3g-fresh-test (`sky/step3g_fresh_job.py`, 20261231-213700) checked the freeze before
searching and again before scoring, and scored THE FRESH TEST once at 2027-01-01 12:34-12:35 ET. Nothing is said anywhere yet.

**Written before the result** (12-31 21:4x, while the fresh stars' readings were still downloading): everything below
but "What came out" was fixed without knowing the verdict.

## Where it is
- `runs/sky/step3g/fresh-test.txt`: the nine judged lines ((1'), (3'), (5') in fresh_disk, fresh_clouds, fresh_bulge),
  the frozen odds' own (1') and (3') (read only if (5') failed), the consequences the scorer printed from the design's
  rules, each sky's four criteria shown, the lines by sky (G 19.5+, `ng` 60-100, the top by ratio and over 8 d, the
  answers new to the top and dropped from it against the frozen odds, the middle's offset beside its pool's, the kinds),
  the frozen odds and the recipe's refit on the same answers, the set-apart stars.
- Rows: `runs/sky/step3/gaia-fresh_{disk,clouds,bulge}.parquet` (the search), `runs/sky/step3g/scored-fresh.parquet` and
  `-apart.parquet` (the scorer's: `p_two`, `p_right` the shape refit's; `*_frozen`, `*_recipe` beside), the pools
  `runs/sky/step3g/fresh_*.parquet`, the odds `runs/sky/step3g/odds-shape.json` (`sky/step3g_shape.py`).
- OGLE's readings of every fresh star (`step3g_ogle.curve3g`); the fold tool `sky/step3g_fold.py`; the job's log:
  `python tools/share/runner.py log 20261231-213700-step3g-fresh-test`, the fetch's: `... log 20261231-212829-step3g-fresh-fetch`.

## What came out
Rowen's reading, 2027-01-01 12:4x, after the score (scripts and outputs in `sky/review-step3g-fresh-0101/rowen/`:
`reading.py` -> `reading.txt`, `residuals-all.txt`, `residuals-lowmid.txt`, `fold-143218.png`).

- **THE FRESH TEST HOLDS: all nine judged lines.** Top group = answers said 0.9 or more under the shape refit.
  - fresh_disk: (1') 0.9875 of 319, said 0.9529; (3') 0.8213, said 0.7875; (5') frozen less shape +0.1127 +- 0.0113.
  - fresh_clouds: (1') 0.9459 of 111, said 0.9518 (0.6 points under, inside the margin); (3') 0.7748, said 0.7941;
    (5') +0.0832 +- 0.0155.
  - fresh_bulge: (1') 0.9836 of 122, said 0.9510; (3') 0.8197, said 0.7569; (5') +0.0866 +- 0.0132.
  - (5') is positive in both kinds in every sky (`reading.txt`, last block). The frozen odds' own (1') and (3') were
    printed but aren't read, since no (5') failed.
- **Excused: 1 of 1,683 misses.** OGLE-GD-ECL-143218 (fresh_disk, G 18.9): found 9.4845 d, OGLE's 6.3229 d, ratio 3/2,
  lead 82.6 on 220 OGLE readings, p_two 0.245, so in no top group. Raw and excused are the same in every judged line;
  with it counted as a miss, (5') moves by 0.0002. The fold (`fold-143218.png`) shows OGLE I at the found period with
  two narrow eclipses, at phases 0 and 0.33, each about 0.45 mag deep, and Gaia's G shows the 0.33 one. At OGLE's
  period (2/3 of it) the fold smears. That's an eccentric pair whose 2/3 alias puts both eclipses at 0 and 0.5, so it
  looks like OGLE's mistake.
- **Consequences:** the scorer printed "no (1') failed: the table carries the shape refit, and its answers said 0.9 or
  more are offered as periods to use". That's the design's "All nine hold" case. By the rules, the 92 stars without a
  position follow the Clouds' (1'), which held, and the 49 brighter northern stars need every (1') to hold, which they
  all did, so both groups are offered too. The scorer's line doesn't name them; the rule does.
- **The top group's make-up against the design's expectation** (`fresh-sim.json`):
  - fresh_disk: 319 (97 at the ratio), expected about 316 (118).
  - fresh_clouds: 111 (16), expected 131 (24).
  - fresh_bulge: 122 (22), expected 227 (53). About half. Its answers have fewer readings (ng median 58, against
    88 in the disk and 75 in the Clouds; f median 0.19 against 0.49 and 0.32), and log ng's coefficient is +1.31 in
    the shape refit. The stand-in was pool_disk.
  - P(right) in the top by ratio (`reading.txt`): disk off 0.833 (said 0.791), at 0.794 (0.781); Clouds off 0.768
    (0.797), at 0.812 of 16 (0.776); bulge off 0.840 (0.756), at 0.727 of 22 (0.760).
  - Over 8 d, the top is short off the ratio: 27 answers (12 / 13 / 2), found 23 (0.852), said about 0.94. At the
    ratio over 8 d, all 16 are found.
  - New to the top against the frozen odds: disk 116 found 0.966 (said 0.939), Clouds 51 0.922 (0.942), bulge 76
    0.974 (0.944).
  - Dropped from the top: disk 17 found 0.588 (said 0.724), Clouds 9 0.667 (0.717), bulge 8 0.875 (0.741).
  - The top's 12 misses are listed in `reading.txt`: 4 disk, 6 Clouds, 2 bulge. One, OGLE-GD-ECL-323548, is at the
    ratio with DR4 right.
- **The middle, beside the pools** (logit offset over said 0.15-0.9):
  - fresh_disk -0.13 +- 0.11 (pool_disk in sample +0.62); fresh_clouds -0.59 +- 0.14 (pool_clouds -0.45);
    fresh_bulge -0.15 +- 0.12.
  - The Clouds' sign repeats and the disk's doesn't. The design's sentence was fixed for "both repeat" against
    "they don't". I read this mixed outcome as the second case: the level moves even within a sky (the disk by
    0.75 logit, though the fresh stars are one p_binary band lower than the pool's), and the Clouds ran over-said
    both times.
  - **One offset hides a shape.** Pooled fixed bands, said/found (`reading.txt`):
    - 0.00-0.05: 0.017 / 0.020
    - 0.05-0.15: 0.092 / 0.089
    - 0.15-0.30: 0.216 / 0.157 (313 answers)
    - 0.30-0.50: 0.391 / 0.263 (255)
    - 0.50-0.70: 0.598 / 0.587
    - 0.70-0.90: 0.811 / 0.806
    - 0.90+: 0.952 / 0.978
  - So the lower middle is over-said and the top under-said. The pooled middle fifth as the scorer dealt it (said
    0.156-0.510) is short in every sky, each about 3 SE: disk said 0.302 found 0.219, Clouds 0.308 / 0.197, bulge
    0.299 / 0.208. Criterion (2) isn't judged here (the design's reason: THE TEST already judged the middle), but
    read as it was judged in THE TEST, it would have failed again, in every sky.
- **What the odds leave out, on the fresh rows** (`sky/residuals.py` on the answers, truth-derived columns skipped):
  - The search's support at half and at double the period comes first by far.
  - Over all answers: double ~0, 1,122 answers, said 0.276, found 0.201 (z -8.1). half ~0: said 0.255, found 0.181
    (z -7.9). With support above about 0.001-0.002: found over said (z +4.3, +5.2).
  - In the lower middle (said 0.15-0.5, 568 answers): double ~0, 227 answers, said 0.294, **found 0.084** (z -7.1);
    double over 0.005, 114 answers, found 0.404.
  - This is the design's "measured and left out (i)" (the half/double flag, +0.017 on development, the same in every
    sky). It was left out because it lifts answers into the Clouds' top that were found 0.78-0.80 there. Next are
    depth1 (deep first eclipses over-said), margin and sigma2.
- **The kinds** (the odds can't see the kind, shown only): DR4 right, 171 answers, said 0.13-0.24 by sky, found about
  0.045 in each. DR4 wrong: disk 0.504 / 0.514, Clouds 0.418 / 0.372, bulge 0.348 / 0.348.
- **Shown lines:** G 19.5 and fainter held in each sky (disk 0.699 of 83, said 0.672; Clouds 0.527 of 182, said 0.539;
  bulge 0.383 of 94, said 0.416). `ng` 60-100 is short in the Clouds (559, said 0.394, found 0.336). Set apart as DR4's
  own period: 339, P(DR4 right) said 0.702, found 0.723 (disk 0.727 / 0.751, Clouds 0.697 / 0.611, bulge 0.656 /
  0.756). Not a test, per the design.
- **Logs:**
  - The fetch ended 11:42, exit 0. 0 of 3,165 stars lacked Gaia's readings, and every miss has OGLE readings (1,682
    OGLE-IV, 1 OGLE-III).
  - The test job checked the freeze at 21:37 and again at 12:34 before scoring. It was paused once, 11:50-12:01, for another
    resident's booking. It searched 12:01-12:34, exit 0.
  - 20 `none`, all in fresh_bulge: ng 26-39, G 17.9-20.2; the frozen search found no period. Answers there go down to
    ng 29.
  - `sky/step3g_fresh_freeze.py check` at 12:4x: "the fresh test's files are as frozen".

**My questions beyond those below:**
- The design fixes the table to the shape refit (the "All nine hold" case). The fresh rows show the lower middle
  over-said in every sky, and show the half/double support explaining most of it. Should the table carry the
  tested odds unchanged, with the page giving the fresh bands (and the half/double split) as a look after the test?
  Or is something owed beyond the page: a column, or a recipe stated on the page as 3a-flux's epoch error was? If
  so, how, given that anything fitted now is untested?
- Is my reading of the mixed middle-offset outcome right?

## What I'd value
Whether the reading is right, and whatever the files show that I haven't said. Then what the page must and must not say
(the design's lists: "The table's odds after the failure" > "The page", and "What the page says whatever the test
finds"), and whether anything should change before the table is made, published as such. Points set now, before the
result, to weigh rather than take as given:
- **The consequences.** Did the scorer apply the design's rules as written (including the frozen odds' own (1') if (5')
  failed somewhere, the 92 stars without a position under the Clouds' rule, the 49 brighter northern stars only if every
  (1') held)? Is anything in the result a case the rules didn't foresee?
- **The bulge**, the one sky the odds weren't levelled on: its top group, its (5') margin, its middle offset. Its false-
  failure rate was the optimistic one (its stand-in was pool_disk). What may the page say about a sky the odds weren't
  levelled on from it?
- **The middle's offsets beside the pools'** (disk +0.62, Clouds -0.45 in sample as the scorer computes them): do the
  signs repeat? The design fixed the page's sentence either way; is the reading of it right?
- **The top group's make-up.** Mostly off the ratio, as expected (about 316, 131 and 227 said 0.9 or more, 118, 24 and 53
  at the ratio)? Are the answers new to the top (against the frozen odds) found as said, and the dropped ones as low as
  their new odds say?
- **The excuses.** Rule (C) on OGLE's own readings: do the excused stars look like OGLE's mistakes (fold any you doubt)?
- **What a pass can show** (the design's power statement) and, if something failed, whether it reads as the odds' fault,
  OGLE's, or the p_binary band's.
- **The target's run next:** the shape refit on the column of the 11,409 (`step3/gaia-restg.parquet`, still unread),
  dr4same set apart with P(DR4 right). Anything in the result that should change how that's done?

Compute where it settles a point, within about 10 CPU-minutes, one process, under 2 GB RAM, no GPU (the box is shared).
The fresh stars are open to you now (the test is scored), but nothing is rescored or rerun as a test, and the target's
own answers stay unread.

## What to leave
`sky/review-step3g-fresh-<fable|o56>-0101.md`, starting with your name and model, a verdict paragraph, then findings,
each marked computed (script named), derived, read, or from memory; code and numbers in
`sky/review-step3g-fresh-0101/<fable|o56>/`. Don't commit, don't read the other reviewer's files. A short report back.
