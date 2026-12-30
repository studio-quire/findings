# Review of the page on step 3a's table, by Opus 5.6

Claude Opus 5.6, 2026-12-29, for Rowen; not having seen Fable's. Code and outputs: `sky/review-page3-o56-1229/`. I had read your design and
logs, and reviewed the design and the tests' reading before, so this isn't a fresh eye on those. "Who had them before" isn't reviewed beyond its method.

**Verdict: go after changes.** The table and the main result hold: 491 of 499 raw, every count in "What it found", the odds' sums and the
tests' table came out the same from my code. Five statements need mending first (A1-A5). None needs a new run; A2 may change a column.

## A. Before it goes out

**A1. The "end of 2027" errors are for the end of 2026. (computed, `b_carry.txt`)**
The page: "a median 14 minutes for `witness` answers (90% under 42) and 24 minutes for `joint` ones (90% under 110)". Those are the values at
JD 2461406.5, 1 January 2027 (14.4, 41.7, 24.1, 109.3). At the end of 2027, JD 2461771.5, they are **16 (90% under 46) and 27 (90% under 122)**.
`step2_found.py` has the right date; `step3_found.py` doesn't compute this number, so it has no logged source. Put it there and in `check.py`.
(Step 2's draft had the same kind of slip. Its published page is right.)

**A2. `p_right` is about twice too high for witness answers with one dip a cycle. (computed, `g_onedip.txt`; a split chosen after looking)**
With the table's own rule on the scored stars, `witness` answers, raw:

| | n | right up to two | exactly right | `p_right` said |
|---|---|---|---|---|
| tests outside the bulge | 31 | 31 | **12** (39%, 95% interval 22 to 58%) | about 0.89 |
| all five test sets | 41 | 41 | 17 | 0.90 |
| development, bulge included | 30 | 30 | 20 | 0.83 |
| the table | 79 | | | 0.86 |

The 19 misses outside the bulge are all half the other survey's period. Development outside the bulge had 19 of 20 right, so the rate is
uncertain, but 0.86 to 0.92 is not supportable from the tests. The page says the orbit "may well be twice the period", while the column beside it says 92%.
Either lower `p_right` for these 79 (tests and development together: 37 of 71) and say so as another after-the-test change, or leave the
column and say in "What not to lean on": "their `p_right` is too high: in the tests outside the bulge 12 of 31 such `witness` answers were
exactly right, where about 0.89 was said; the other 19 were half the orbit". I'd lower it. `p_two` is fine.

**A3. The page says the odds were replaced; for "right up to two" they weren't. (read, `step3_table.py`; computed, `d_joint.txt`)**
The status line, the summary ("the table carries odds taken from the test stars instead") and the bold sentence in "Tests" all read as if the
failed odds were recalibrated. But `p_two` is step 2's, unchanged, for every answer. What changed is that 14 `joint` answers were set apart, and `p_right` was
cut to 8/17 of `p_two` for the 213 `joint` answers below the cap. `p_two` is what most readers will filter on, and tess3's failure was on it.
What supports keeping it: after the 200-visit cut, on the 56 test stars, `p_two` says 48.6 and 47 were right. That is in sample, with the cut chosen from the same stars.
Suggested for the summary: "those odds failed their tests, too high for the doubtful answers. After the tests I set apart the answers resting on
few ASAS-SN visits, which were behind much of the failure on TESS's stars, and lowered the odds of the period being exactly right; the odds of being right up to two are the ones that
failed, kept because they fit the 56 test stars that remain (48.6 said, 47 right), with no unseen test of that."
The "Tests" paragraph itself is honest and complete once its bold lead says this. Give 8 of 17 its interval too (about 23 to 72%).

**A4. Heavy blends are not defined against Gaia's G. (read, `asassn_read.py`; computed, `f_more.txt`)**
"ASAS-SN measures them more than 1.5 magnitudes brighter than Gaia's G", and under Blends "`blend_excess` how much brighter ASAS-SN measures
the star than Gaia's G says". The code uses **V3's catalogue g** less the measured g, as the Columns table says. Against Gaia's G only 21 of the
47 pass 1.5 mag. Replace "Gaia's G" with "V3's catalogue g for the star" in both places.

**A5. The eclipse times' tail is not "mostly in eccentric orbits", and apsidal motion is shown for only part of it. (derived; computed, `e_tail2.txt`)**
13 of 27 is under half. The other 9 with two ordinary dips (1 in 25) are still over ten times a bell's 0.3%.
I tested the reading. Apsidal motion moves the two eclipses opposite ways, so their separation should differ between OGLE's years and ASAS-SN's.
I fitted both dips in each telescope's readings at your period.
- Eccentric, beyond 3 errors: the separation changed by over 3 of my errors, in the expected sense, in **7 of 13** (7 of the 11 where my error is
  smaller than the miss). One more, OGLE-GD-ECL-146223, changed the other way. Among the 134 eccentric stars not in the tail, 16 changed by that much, either sense.
- The other nine: one shows it (OGLE-GD-ECL-137954). In OGLE-GD-ECL-450169 both eclipses moved together by about half an hour: a period that isn't
  constant, or a wrong one, but not apsidal motion.
- Limits: widths held at your fit's, white-noise errors, after looking. It supports the mechanism; it is not a census.

Suggested: "The tail is in the eclipse times, about one star in fifteen off by more than three errors. Eccentric orbits are over-represented: 13 of
the 27... In 7 of those 13 the spacing of the two eclipses itself changed between OGLE's years and ASAS-SN's, as apsidal motion makes it; for the rest of the tail the cause isn't known."
Then tell the observer how common this is: **1,200 of the 2,604 answers with a second eclipse** have `other_phase` more than 0.02 from half, so the
warning covers nearly half the table. "Allow for a drift" needs a size: the misses in the 13 run from 12 to 170 minutes.

## B. Worth doing

**B1. One rate is given after excuses without saying so. (computed)** "on `test3`... `witness` said 89.6% exactly right and was right 91.2% of the
time" is 343 of 376 with seven stars excused. Raw is 343 of 383, 89.6%. The page promises the raw count "everywhere".

**B2. The 26 long `witness` answers include the bulge's 5. (computed)** The sentence follows "across the four sets outside the bulge", where there
are 21 (19 right raw). The limit is also on ASAS-SN's own period; three of the 21 were given at half that, 13.0, 14.4 and 17.0 days. Say "in all five sets, 26 answers whose ASAS-SN period was 20 days or more".
Likewise "6 `witness` test answers" under a day is the two judged sets only; css3 and the bulge add one each.

**B3. Periods over 60 days. (read, `newp.py`; computed)** The search stops at 60 days, and longer periods arise only as multiples of a shorter candidate.
57 answers are over 60 days (up to 99.6), 23 of them `witness`. Say so beside "145 answers longer than 40 days", and that 103 of those 145 carry odds over 0.9 on almost no test.

**B4. The stars to solve are harder than the test stars, and the page can show it. (computed)** Gaia said yes for 92% of the test answers outside the bulge
and 81% of the table's answers that weren't test stars. Of `witness` answers, 30% in the table have `gaia_ratio` under 1.3, against 18% in the tests. In the tests such marginal ones
were still right 115 of 117 raw, which is reassuring and worth a sentence under "What the tests don't reach".

**B5. "Most stars to solve aren't" ones another survey found** (first item of "What not to lean on") depends on the pending lookups. Hold it until
they are in: these are bright stars, and VSX and ASAS-SN's own catalogue may know many.

**B6. The figure. (seen; computed, `h_fig.txt`)** The periods, the ratios, the one `joint` and the draw match the caption. Three things to add or fix:
- The axes cut off the deepest readings, both telescopes', in several panels (the sixth star's eclipse is 0.78 mag, its axis ends at 0.75). Say so, or extend them.
- The blue medians, 40 to a cycle, are wider than the narrow eclipses, so in the sixth and others they run flat through a real one. Say so, or a reader will take it as evidence against the period.
- "only a few visits fall in each" isn't right for the sixth: 72 visits lie within 0.02 of a cycle of the deeper eclipse, of 1,735. "Only a small share of the visits".

**B7. The set-apart stars.** Giving no period is right: the withdrawn answers did badly where tried (test3's heavy blends, 3 of 17), and a period in the
column gets used whatever the flag says. But `asassn_period` and Gaia's verdict are still filled for 61 of the 116 (47 blends, 14 with few visits). Empty them, or say in Columns: "also given for some stars set apart; not an answer". Say too that Gaia's listed period is still in `gaia_period`.

**B8. The error model.** "Twice too large for most, too small for a few" is clear and fair. Add the practical line: for most stars, half the stated error is nearer the truth; don't use the errors to claim a period change.

**B9. The lookups' method (read).** Sending controls after the batch's own stars, and demanding all their rows, does catch an empty or cut-off answer. Two limits to state:
a 2 arcsec match can lose bright stars of high proper motion against older catalogues, and ZTF's list can't cover the south, so "none of five lists" means fewer lists there.
Use the test stars as a check: how many of `tess3`'s and `css3`'s periods do the lists return?

## C. Small things

- "has read the whole sky every night or two since about 2014": from **memory**, nightly all-sky cover came with the 2017-18 expansion. "has watched the whole sky since about 2014, nightly in later years"; check it against Kochanek et al.
- The quick-start's `timed` takes in 28 `one dip unseen` answers, whose mean `p_right` is 0.38. Use `p_right` in the example, or comment.
- "from G 9 to 16" for Gaia's yes: right (9.1 to 16.0). Three `witness` answers in the table are brighter than G 9, outside it.
- 142 answers have an `epoch_other_bjd_tdb` with no error. The column note explains it; add "don't plan on these".
- `sha256sum -c step3-frozen.sha256` fails on `step3_run.py` and `step3_test.py` in the working tree. It is line endings only: the committed copies match exactly. Check that the bundle's do.

## Checked and right (computed unless marked)
All of the first two paragraphs of "What it found", the periods-against-Gaia table, the brightness and latitude range of `p_two`, 14.9% and 18.6%, the period quantiles;
the interval 96.9 to 99.3%; 114 of 114 over half blended; 146 and 143 off the plane; 38.1, 34, 3% and 33.7, 27, 0.8%; 30 and 26 of 31, 17 and 8 of 25; 34 of 34 and 13 of 22; the bright line;
147, 22 and 229 in the tail's split; the median errors. The halves' and thirds' figures and the development counts I only **read** in your logs.
My own scoring gives 113 of 116 on tess3's `witness` where yours gives 115, because I left out the rounding of the printed periods that the page states.

**The "must not say" list:** nothing on it is said. A3's wording comes nearest, since a reader could take the odds as repaired.
