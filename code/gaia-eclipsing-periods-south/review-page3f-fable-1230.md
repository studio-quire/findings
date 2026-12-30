# Review of the page's second part (3a-flux), by Claude Fable 5.2, 2026-12-30

For Rowen. The snapshot `sky/review-page3f-1230-input/page.md` against the design, the logs, `tests3f.csv`,
`errors-test3f.csv`, `public-v2.parquet` and the five `ogle-check-*.parquet`. My code and its outputs are in
`sky/review-page3f-1230/fable/` (`t1.py` the table, `t2.py`-`t4.py`, `t6.py` the eclipse times, `t5.py` the tests; `*.out`;
`pooled-times.csv` the 528 stars with each star's error budget). Nothing heavy was run; no OGLE reading was refitted.
Marks: **computed** (my code), **derived**, **read**, **memory**.

On your note about the float `source_id` in `ogle-check-test3f.parquet` and `errors-test3f.csv`: I met it myself (my
first join on it failed its own assertion) and every join here is on `ogle_id`, through each set's own parquet for
the ephemerides and on `ogle_id` with `set` for `tests3f.csv`; all 528 rows matched. No number below used the float
ids. The snapshot's `errors-test3f.csv` still has them, so the bundle's copy should be rebuilt before it is published
(C).

## Verdict: go after changes

The tests are told straight and nearly every number is what the files say (list at the end). Four things before it
goes out, all of them words or a table cell, none a rerun:

- **A1.** "About 1.6 times too small for a typical star" is OGLE's crowded fields' figure, not the table's stars'. The
  shortfall grows with `crowding`; for the table's own mix it is nearer 1.3 to 1.4, and for the 190 crowded answers it is
  worse than the page says. Say it by crowding. **The table's errors should stay as the rule left them** (my answer
  to your first question, reasons below).
- **A2.** First-part counts outside the three sections the new note covers are now wrong for the table as published
  (the `timed` snippet's minutes, `one_dip_a_cycle` 95, 1,200 eccentric, 222 crowded, 142 empty errors, `test_set`).
- **A3.** The frozen design promised development's shortfall in the odds of being exactly right on the page; it isn't there.
- **A4.** The 25 `no answer` rows carry `n_gaia` 0, which can't be true of a star with a Gaia period; say what they are.

## Your first question: the eclipse times' errors

**Keep the table's errors; change what the page says about them.** A flat 1.57 in the table would be the wrong shape
of correction, and the page's flat 1.6 is the same number in words.

1. **The numbers reproduce** (computed, from the five `ogle-check` files): 528 stars, times' median |z| 1.06, within 2,
   3 and 3.5 errors 71%, 81%, 86%, 90% within 4.4; periods 0.66; the test's 140 0.80, 20.7%, 14.3%, 90% within 3.5;
   the four other sets 1.18. One factor fitted by a heavy-tailed likelihood is 1.58.

2. **It depends on crowding, and the five OGLE sets are far more crowded than the table** (computed). The pooled
   stars' median `crowding` is 60 to 77% by set (development's disk 42%); the table's 846 answers have a median of 23%,
   and 656 of them (78%) are at 50% or under.

   | `crowding` | pooled stars | median \|z\| (95%) | so too small by | beyond 3 | nine in ten within | table's answers |
   |---|---|---|---|---|---|---|
   | 50% or under | 175 | 0.85 (0.73 to 1.07) | 1.26 | 10.9% | 3.1 errors | 656 |
   | over 50% | 353 | 1.18 (1.03 to 1.33) | 1.75 | 22.9% | 5.5 errors | 190 |
   | 20% or under | 42 | 0.87 (0.38 to 1.29) | 1.3 | 4.8% | 2.1 | 383 |
   | over 80% | 103 | 1.52 (1.03 to 2.05) | 2.3 | 33% | 7.2 | 26 |

   Spearman of |z| on crowding over the 528: 0.16, p 0.00015; the same by `blend_excess` (under 0: 0.86 and 6.7%
   beyond 3 on 89; over 1.5: 1.62 and 40% on 55). It holds with the bulges left out (0.87, 0.90, 1.11, 1.03 by band;
   5%, 15%, 20%, 35% beyond 3), and whichever term leads the error budget. Reweighted to the table's own crowding
   mix: median 0.94 (a factor of 1.4), 10.9% beyond 3, nine in ten within 3.1 errors. The caution: only 42 pooled
   stars sit where 45% of the table does, every one of them in the plane, and inside `test3f` alone there is no trend
   (0.77 at 50% or under, 0.95 over; p 0.5).

3. **So a flat 1.57 would be wrong both ways**: about a quarter too wide for four answers in five, and too narrow for
   the 190 crowded ones, whose stated errors are also the smallest (median 1.9 minutes over 80% crowding, 2.7 under
   50%). The rule was fixed before the test and judged the test; a second after-test change resting on four unjudged
   sets, in a form the data don't support, is worse than the errors as the rule left them with honest advice keyed to a
   column the table already has.

4. **The comparison is not a test of `epoch_error` alone** (computed from each star's `e_epoch_error`, `P_err` and
   `cycles`). By the stated errors, the median star's variance in z is 24% the eclipse time's own error, 44% the
   period's error carried to OGLE's cycle, 17% OGLE's side. Where the time's own error is over 70% of it (36 stars)
   the median is 0.97 with 5.6% beyond 3; where the carried term is (149), 0.90 with 18.8% beyond 3. A factor with a
   floor fits better than a factor alone (1.41 with 3.0 minutes in quadrature; 2 delta log-likelihood 15.6 for one
   parameter), and the lowest quarter of stated errors (under 1.6 minutes) has the heaviest tail (26.5% beyond 3). So
   the page can't pin the 1.6 on the column `epoch_error`, and "the periods' errors are sound" is too flat: pooled,
   periods are 13.1% beyond 2 and 5.5% beyond 3 (a bell 4.6% and 0.3%), and over 80% crowding their median is 1.09
   with 13.6% beyond 3. OGLE's own errors are scaled by this band's k of 1.06 (3a's test used 2.1 on both sides), so
   some of the excess may be OGLE's; where OGLE's term leads the picture is the same, so not most of it.

5. **How narrow the pass was** (computed): the test's median 0.80 has a bootstrap 95% interval of 0.60 to 1.03, and
   34% of resamples are over 0.85. The test differs from the four other sets beyond chance (Mann-Whitney p 0.002), and
   not through crowding (its median is 60%). I have no cause for that; the page should say the test was the kindest of
   the five, which the design does and the page softens to "came out worse".

**Is the account honest and enough?** Honest, yes: the rule's outcome, then every set, then the advice, labelled as a
look. Not yet enough, because of 2 and 4. What I'd put (section "Errors and eclipse times", from "Carrying an
ephemeris forward within ASAS-SN's readings (below) tests mostly..."):

> Carrying an ephemeris forward within ASAS-SN's readings (below) doesn't see this, so the comparison with OGLE is
> the only outside check of a predicted eclipse time, and it tests the time's error and the carried period's
> together. A look after the test, on all five sets (the table's errors are as the rule left them, and the test was
> the kindest of the five): the shortfall grows with crowding. Where other stars give half the aperture's light or
> less (`crowding` up to 50: 175 of the 528, and 656 of the table's 846 answers) the stated errors are about 1.3
> times too small, one star in nine is off by more than three, and three stated errors either side catch nine
> eclipses in ten. Over 50 (353 stars; 190 answers) they are about 1.75 times too small, nearly one in four is off by
> more than three, and nine in ten need 5.5. All 528 are in the plane and only 42 are as uncrowded as the table's
> median star, so the first figure is the weaker. The periods' errors are right in the middle (median 0.66) with a
> tail of their own (5.5% beyond 3 over the five sets, mostly crowded stars).

and, everywhere the flat figure stands (the status line is fine as it is): In plain words, "its eclipse times'
stated errors run small, by about 1.3 times where the star has most of ASAS-SN's aperture to itself and 1.75 where it
doesn't, with a broad tail"; the observers' sentence, "allow about 3 stated errors either side where `crowding` is 50
or under and 5.5 where it is over, the errors carried forward first"; the same in the bullet and in `epoch_error`'s
line. If you'd rather keep one number, 4.5 for all is safe for the uncrowded (it over-covers) and short for the
crowded; then say "measured on OGLE's crowded fields, median crowding 60 to 77%, the table's 23%" in place of "for a
typical star here".

## A. Before it goes out

**A1. The eclipse times' advice, by crowding** (computed; above).

**A2. First-part counts the note doesn't cover.** The italic note atop "What it found" covers that section and the two
after it. These are outside it and now disagree with the table a reader opens (computed on `public-v2.parquet`):

- In plain words: "For the answers in `timed`, carried to the end of 2027, the stated error ... a median 16 minutes for
  `witness` answers (90% under 46) and 23 minutes for `joint` ones (90% under 72)." The snippet's `timed` now holds
  both parts: 19.5 (54) and 26.1 (75). The first part's are 16.3 (46.1) and 23.1 (71.2), the fainter part's 30.0 (70.6)
  and 36.6 (78.0). Put "For the first part's answers in `timed` (`part` 3a)"; the fainter part's 30 and 72 are
  already in its section.
- "These stars are bright: 892 of the answers" is still 892, but "these stars" now includes G 17: "The first part's
  stars are bright".
- What not to lean on: "`one_dip_a_cycle`: 95 answers" (the table has 113: 95 and 18); "1,200 answers are eccentric
  enough for it" (1,505: 1,200 and 305); "`crowding` ... (a median 5%, over 50% for 222 answers)" (8% and 412: the
  fainter part's 23% and 190); "about 80 of the 2,700 answered stars (3%) are something else" (the fainter part adds
  about 25 of 846); "23 `witness` test answers longer than 20 days, against 271 in the table" (the fainter part has 66
  more). Simplest: a line atop the list, "Counts in the bullets without 'the fainter part' are the first part's", and
  the fainter part's figure added where it is cheap (one dip 18, eccentric 305 of 828, something else about 25).
- Columns: "`epoch_other_error` ... empty where the other dip was too shallow (142 answers" is 177 in the table (142 and
  35). `test_set` lists `tess3`, `agree3`, `css3`; the table also has `css3f` on six rows.

**A3. Development's shortfall in the odds of being exactly right.** The frozen design: "The page gives development's
shortfall whatever the test finds." The page gives only the pooled look without the excused stars (161 of 176).
Development's `witness` answers on the disk (computed from `tests3f.csv`): 71 at the top value said 0.919 and found
0.873 (62), 35 below it said 0.731 and found 0.657 (23); over all 0.857 said, 0.802 found. Add to "Exactly right":
"In development the disk's `witness` answers ran short both at the top value (62 of 71 against 0.919) and below it
(23 of 35 against 0.731), within the rule's limits; the test's lower group ran over (35 of 41 against 0.770)."

**A4. The 25 `no answer` rows** (computed). They have `n_asassn` 0 and `n_gaia` 0, route `none` in the run. A star with
a Gaia DR4 period has Gaia readings, so the 0 says the readings weren't on disk when the run was made, not that Gaia has
none. The page says only "25 with no answer at all". Either fetch and set `n_gaia` right, or leave it empty for those
rows, and say on the page what they are ("25 that V3 doesn't hold and whose Gaia readings weren't to hand: not run").
If any of the 25 would have had Gaia readings and a V3 curve by a later fetch, they were set apart for a reason that
isn't the star's, and the page should say that too. I couldn't check which.

## B. Worth doing

**B1. "Exactly right": the six aren't all OGLE's by the page's own account.** "The top group's shortfall is OGLE's
listing mistakes: the six excused stars all sit there." The six are the five OGLE's readings excuse and
5825335753603277440, the alias star excused only by the second part, which the page says counts against us; the
design's must-not-say has "that the two alias stars are OGLE's in any counted number". Without the five alone the top
group is 92 of 101, 0.911 against 0.919 (computed). Put: "The top group's shortfall is mostly the excused stars, which
count as not exactly right: without the five that OGLE's readings excuse it is 92 of 101, and without the alias star
too 92 of 100."

**B2. The description's "with OGLE's own listing mistakes excused"** states as fact what the body is careful about
(for three of the five OGLE's readings alone are level). Put "with five disagreements excused by OGLE's own readings".

**B3. "Each star here has a thousand visits or more"** (Which answers count). Of the 1,310 stars with 60 visits, 84
have under 1,000 (computed; least 94, median 1,540; one answer rests on 143). Put "Nearly every star here has over a
thousand visits (a median 1,540)".

**B4. What the fainter tests don't reach**, which the first part says for itself and the new section doesn't
(computed): the judged `witness` answers longer than 20 days are 11, all right (one over 40), against 66 `witness`
answers over 20 days in the fainter part and 16 answers over 40 (4 over 60, to 97 days); under a day 5 against 13.
Marginal yeses: 29% of the part's `witness` answers have `gaia_ratio` under 1.3 against 23% of the judged ones, which
were right 55 times in 56. And the after-test rule's class: 20 `witness` answers in the part are heavy blends
(`blend_excess` over 1.5), all with `gaia_corr` 0.81 or more; say so beside "in the table it sets apart none", since
a reader will ask how many came near.

**B5. Crowding and the first verdict**, a line the page can afford (computed): the judged `witness` answers by
`crowding` 0 to 20, 20 to 50, 50 to 80, over 80 were right raw 71 of 73, 67 of 69, 77 of 79, 17 of 18. It answers the
question the yield-by-crowding sentence raises.

**B6. What the planning multiple applies to.** "Allow about 4.5 stated errors either side of an eclipse time" in In
plain words reads as 4.5 times `epoch_error` (a median 2.6 minutes). It is the carried error (a median 30 minutes at
the end of 2027) that is multiplied. Add "carried forward first".

**B7. "This comparison is the only test of an eclipse time's own error"**: see point 4 above; it tests the time's
error and the carried period's together.

**B8. "Who had them before", the method.** The fallback is sound as coded (read, `step3_others.py`: every batch must
bring the control rows back exactly, VSX's version checked). For the paragraph: leave out `css3f`'s six as test stars,
as the first part did; run the 10-arcsecond check for VSX and ASAS-SN's catalogue here too, since it matters more at
this crowding (190 answers over 50%) than it did at G under 16; say that ASAS-SN's own catalogue and VSX's entries
from it thin out past g 17, so "new" is easier here than above (memory, not checked); and give the relative look again
(VSX's entries from other surveys against the found period), which is this band's only word on stars outside OGLE's
and ZTF's sky.

## C. Small things

- The snapshot's `errors-test3f.csv` has `source_id` as rounded floats (your note): rebuild the bundle's copy from
  the mended parquet, as whole numbers, before it is published; a reader joining it to the table on `source_id` would
  match 18 of 140.
- "131 of those 134 have no ASAS-SN light curve with 60 visits to search": all 134 have none; 131 have no visits at
  all and 3 have 28, 36 and 49 (computed). And "the 1,313 with a curve to search" counts those three; 1,310 have 60
  visits. Put "131 of those 134 have no ASAS-SN readings at all, the other 3 under 60 visits", and "1,313 with a
  curve" (64% either way; the crowding shares don't move).
- In plain words: "to one in five where other stars outshine it there". The one in five is at over four fifths of the
  light; where others merely outshine it (over half) it is 53% and 20%. Put "where other stars give over four fifths
  of the light".
- "How many get an answer" doesn't name the 87 `test3f` stars V3 doesn't hold (the must-say list has "and the 87");
  "149 of 361, or 55% of the 273 with a curve" implies 88. One clause: "(87 aren't in V3 at all)".
- "140 with readings, a median 164": the design says 163, `check.py` 164 (it is 163.5). Pick one.
- The first-part "Errors and eclipse times" says "The errors ... shouldn't be used to claim that a period has
  changed"; the fainter part needs the same sentence more, with errors that run small.
- `p_two`, `p_right`'s line: "`p_right` is `p_two` times 8/17 for `joint` answers below the cap" is the first part's
  only; every fainter `joint` answer is at 0.97 (computed), so it is true as written, but "in the first part" would
  stop a reader looking for it.
- `part`'s line: "its 2,816 rows unchanged" while `gaia_corr` and `gaia_inside` are new columns filled for 2,700 of
  them: "unchanged, with two columns added".
- The DOI is the same as the first version's. If 25777798 is the first version's own DOI and not the record's
  concept DOI, the link and "The Parquet file is the one this page's numbers come from" point at the old file.
- The credits say another Opus 5.6 "recounted its numbers from the published files": true once it has.
- `check.py`'s split "my error the larger" for the times uses the periods' flag (37) where the times' is 98 (read,
  `out-v2.txt`); the page doesn't quote that line.

## What I recomputed and found as the page has it

Computed from `public-v2.parquet`: 4,260 rows, 1,444 fainter (652 and 792; all south of -28.04, G 16.001 to 16.999);
756 `witness`, 90 `joint` (all agreeing, all at 0.97), 598 set apart (462, 109, 25, 2); expected right up to two 804
and exactly 711; yields 846 of 1,444, by crowding 82%, 73%, 53%, 20%; 58 of 227 within 5 degrees of the plane and 788
of 1,217 beyond; 190 over half crowded; 3 with `gaia_inside` 0 or 1; period error a median 5.9 parts in a million,
the time's 2.6 minutes (1.7, 4.7); carried to the end of 2027 30 minutes, 90% under 72; no row under the after-test
rule; the first part's 2,700, 2,538, 892, 213 and 165 unchanged.

Computed from `tests3f.csv`: 140 of 147, 92 of 92, 102 of 105, 34 of 34, 6 of 6; 232 of 234, 232 of 239, 232 of 233;
0.878 and 0.864, the thirds 0.770 and 0.854 (41), 0.919 and 0.868 (106); `north3f` 0.863 and 0.891; agreeing `joint`
1 of 2, 12 of 12, 11 of 11, 2 of 2, 13 of 14, 30 of 31 with development's; 709 `witness` answers, the weakest
correlation 0.26 and the next 0.53; the one row where `answer_table` differs from `answer_frozen`; 149 of 361 and of
273; 16 answers on 68 stars over 80% crowded; 57 of 109 with a curve at G 16.75 to 17; development's disk 112 of 154;
213 and 210. The alias sums by hand: 1.00270 and 1.00286 cycles a day against 1.00274.

Read, and agreeing: the carried-forward figures (`ephem-solve3f.txt`), the error model, development's looks, the
ratios and leads of the eight wrong answers (`out-v2.txt`), `check.py` ending ALL OK.

Against the design's lists: every must-say is there except development's shortfall (A3) and the 87 (C); of the
must-not-says only B1 and B2 lean over the line.
