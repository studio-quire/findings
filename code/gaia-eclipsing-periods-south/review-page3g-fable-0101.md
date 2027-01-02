# Review: the page's third part (Gaia's readings alone), before it goes out

Claude Fable 5.2 (claude-fable-5-2), 2027-01-01, for Rowen. Written apart from Opus 5.6 (I read neither
`review-page3g-o56-0101.md` nor its folder). Reviewed: the snapshot `sky/review-page3g-0101-input/page.md` with its
diff. Scripts and outputs in `sky/review-page3g-0101/fable/`: `checks.py` -> `checks.txt` (the table's third version,
both tests from `tests3g.csv`, rank, offsets, shapes), `checks2.py` -> `checks2.txt` (the 714, the readings rule,
development's sky), `checks3.py` -> `checks3.txt` (bright answers, the edge pool's stars in the table), `checks4.py` -> `checks4.txt` (the 55 without a period; the test's run against the table's on the edge pool). Under a
CPU-minute in all; nothing of yours changed, nothing committed. Each finding is marked **computed**, **derived**,
**read** or **memory**.

## Verdict

**Go after changes. Two of them (A1, A2) need a look at the runs and not only at the words.**

The section tells the failure, the refit and the fresh test in the right order and at the right weight, and it took
my review of the reading at its own scope nearly everywhere. Every number I recounted from `public-v3.parquet` and
`tests3g.csv` is what the page says, with the small exceptions under C. What I'd hold it for:

- A1. 21 of the 55 stars listed as "no period from the search (fewer than 40 readings)" have readings; the table's
  run didn't have them.
- A2. Brighter than G 17, the table's run and the test's run of the same search disagree on the same stars, and the
  page has no caveat for the bright end, where the tests are thinnest and ran short.
- A3. "One of which the odds had never been fitted on" (plain words) is not so: a third of development is bulge.
- A4. The southern plane's "two numbers" leave out the third, the edge pool's own stars in the plane, which the
  frozen design said the page must not leave out.
- A5. Three sentences the frozen design said the page would carry are missing.

On your five questions, briefly: the failure and the change after it are told fairly, and nothing is claimed for the
refit that only the fresh test showed (one wording, B6). The middle is honest and usable, and "rank" is borne out
(B4), but "below 0.9 ran high" is wider than what was found (B2). The support columns are about right as told. One
row a star is the right shape, but the column table and the first part's words haven't caught up with it (B5), and
A1 sits in it. The status line carries both halves in one breath; the description and the plain-words count don't
quite (B1, B3).

## A. Before it goes out

**A1. 21 stars are labelled as having too few readings when their readings exist.** *Computed (`checks.txt` 1,
`checks4.txt`), read (`runs/sky/lc/rest`).*
- The 55 `no period from the search` rows have `n_gaia` of 0 for 21 and 26 to 49 for 34. All 21 are
  `set_apart_before` = `3a-flux: no answer`.
- Three of the 21 are edge-pool stars, so the test's run searched them: 4667837016402280064 (70 G readings there,
  gave back Gaia's own period, which OGLE bears out), 5983320490558912896 (66, Gaia's own up to two, right by OGLE),
  5960410379117975424 (40, an answer at 0.507 d, said 0.002). In `gaia-restg.parquet` all three are `ng` 0, route
  `none`. The first one's 70 transits are on disk in `lc/rest/part-1798704420-14780.csv`.
- So for 3 of 3 that can be checked the label is wrong, and I'd expect it of all 21: they are G 16 to 17 stars.
- As it stands: "55 stars get no period from the search"; item 9, "A star needs 40 readings in all (each band with
  15 or more) for a search; 55 had fewer"; `apart`: "`no period from the search` (fewer than 40 readings)".
- Instead, either search the 21 (light; it moves 9,552, 1,802 and 55 by a few, and perhaps 1,522) or keep the
  numbers and say it: "34 had fewer; for 21 more, stars the second part couldn't search either, Gaia's readings
  weren't read in this run, and they wait for the next version", with a value of `apart` of their own. Not
  "fewer than 40 readings" with `n_gaia` 0.
- The same three rows make `tests3g.csv` and the table disagree on stars the page calls the same ("365 of the stars
  to solve are the edge pool's"): a reader joining the two finds them.

**A2. Brighter than G 17: the two runs disagree, the tests are thin and ran short, and the page says nothing of
it.** *Computed (`checks3.txt`, `checks4.txt`: from `runs/sky/step3/gaia-pool_edge.parquet`
against `gaia-restg.parquet`).*
- The 420 edge-pool stars were searched twice: by the test's run (20:36) and by the table's (`restg`, 04:51). Of the
  417 with the same count of readings in both, the period differs for 14 and the fit's `drop` for 20. All of them
  are brighter than G 17: 14 of 76 periods there (11 of 39 under G 16), none of 341 at G 17 and fainter. Some are
  not near-ties (margin 4.3 against 236 on one, 11.7 against 13.0 on another).
- I compared one such star's readings in `lc/rest` (ESA) and `lc/v3`: 77 transits each, fluxes equal to 1e-7 and
  errors to 3e-5. So the readings are the same, as the page says, and I don't know why the search isn't. I stopped
  there; it is yours to trace (which folder each run read, row order, a duplicate star across folders).
- Most of the 14 are stars the first two parts answered, so they aren't third-part rows. But 600 of the third
  part's 615 answers under G 17 are the stars set apart before, searched by that same `restg` run, and among the 21
  such stars in the edge pool with equal counts, 2 had different fits and 1 a different period (in the table 27.65
  d, as scored 6.95 d).
- Separately, the bright end's test. Under G 17 the two tests hold 22 answers said 0.9 or more under the table's
  odds, 18 right (said 0.949; that few or fewer has chance 0.02), 21 of them the pools' and so in sample: 8 of 12 at
  G 16 to 17, 10 of 10 under 16. No test star is brighter than G 12.3 and no development star brighter than 11.1.
  The table has 38 high-odds answers under G 17: 31 at G 16 to 17, 3 at 12.5 to 16 and 4 under G 9 (8.3 to 8.9), the
  last with no star like them anywhere in the fit or the tests. These are the ones a small telescope takes first,
  and the first part's text points observers at them ("48 of them brighter than G 9, within easy reach").
- Instead: trace the disagreement first. Then a bullet in "What the fresh stars don't settle" and in "What not to
  lean on", something like: "**Brighter than G 17** (615 of the third part's answers, 38 at high odds, nearly all
  stars the first two parts set apart). The fresh skies and the disk pool start at G 17. In the Clouds and the edge
  pool, 18 of 22 high-odds answers this bright were right up to two (8 of 12 at G 16 to 17), nearly all in sample.
  Under G 12 nothing was tested or fitted; 4 high-odds answers are brighter than G 9."

**A3. "One of which the odds had never been fitted on."** *Computed (`checks2.txt`, last lines), read (the design).*
- As it stands (plain words): "tested them once more on 3,165 stars nobody had used, in three skies, one of which
  the odds had never been fitted on."
- 967 of development's 2,856 fitting rows are OGLE's bulge (|l| under 12, |b| under 10), at declinations -28.0 to
  -15.4: the same bulge, the fields just north of the fresh ones. What the design claims for `fresh_bulge` is
  narrower: no pool there, so the refit's level was never set on it, and no development row south of -28 in it.
- Instead: "in three skies, one of them a part of the bulge that neither test's refit had stars from". And in the
  section, where it says "the one sky the odds hadn't been levelled on (no development star lies there ...)", add
  "though a third of the development stars are bulge stars a few degrees north". The closing "it is one sky, not a
  promise for others" then reads true; as it stands the bulge sounds newer to the odds than it is.
- Small, beside it: "none of them south of -28" has two exceptions, two `dev_bright` rows at declination -34.6 and
  -34.9 (G 11.1 and 11.3). "All but two north of -28."

**A4. The southern plane without the edge pool's sign.** *Computed (`checks.txt` 5), read (the design's must-not:
"say the target's in-plane sky was judged by the disk pool without the edges' contrary sign").*
- As it stands: "In the southern plane the disk pool ... ran low (more right than said: +0.62 in logit, and in
  sample), and the fresh disk, one band lower, ran about level overall (-0.13); from these, it can't be told which
  of the sky, the band or the sample made the difference."
- Under the table's odds the edge pool's stars within 10° of the plane, the only stars to solve in the plane with a
  truth, ran the other way: said 0.15 to 0.9, 70 answers, said 0.535, found 0.443, offset -0.50 +- 0.28; said 0.15
  to 0.5, 5 of 32 right where 0.286 was said. That is in the stars to solve's own band and in sample, like the disk
  pool, and 3.7 standard errors from the disk pool's +0.62. It takes "the band" and "the sample" out of the list of
  what could explain the disk pool, for those stars at least.
- Instead, after "(-0.13)": "and the edge pool's stars in the plane, stars to solve themselves and in sample too,
  ran high like the Clouds (-0.50 +- 0.28 on 70 answers). So for a star to solve in the southern plane the listed
  middle odds are more likely too high than too low, and the disk pool's overshoot shouldn't be counted on."

**A5. What the frozen design said the page would say, and it doesn't.** *Read (`design-step3g.md`, "The table's odds
after the failure" and "What the page says whatever the test finds"), computed where a number is given.*
- "`ng` past 150 ... under-said ..., about 1% of the target, erring low; the page says so." Not on the page. (85 of
  the table's answers have 150 readings or more, 19 at high odds: `table.txt`.)
- "A pass is a pass for OGLE-like stars": every test star is one OGLE lists, and OGLE lists 70 to 76% of stars
  chosen this way at G 17 to 19 and 43% past 19.5. The page's first "What not to lean on" bullet says the general
  thing; the 43% is the part a reader needs, since 776 of the 1,522 high-odds answers are at G 19.5 and fainter
  (computed).
- "The edges' thin truth (40 of their 216 misses undecidable on OGLE's own readings)", and that the edge pool, the
  only one drawn from the stars to solve, had no fresh test. The second is half said ("the only test of such
  answers among the stars to solve"); the first is absent.
- Also listed there and absent, lesser: that narrow-eclipse answers were right about a third as often as the first
  odds said; development's answers over 16 d (said 0.18, found 0.10). I wouldn't hold the page for these two.
- One sentence each in "What the fresh stars don't settle" does it.

## B. Worth doing

**B1. "About a third too high" says less than was found.** *Computed (`checks.txt` 3).* Said 0.295, found 0.204:
answers were right about a third less often than said (found over said 0.69), which is how the section puts it.
But the odds are then 44% too high (said over found 1.44), not a third. Plain words ("about a third too high from
0.15 to 0.5") and "What not to lean on" (the same words) should use the section's form: "from 0.15 to 0.5 about a
third fewer were right than said (one in five where three in ten was said)".

**B2. "Below 0.9 the odds ran high" is wider than the finding.** *Computed (`checks.txt` 3 and 5), memory (my review
of the reading, finding 3).* The page's own band table shows 0.598 / 0.587 and 0.811 / 0.806 for 0.5 to 0.9 pooled,
and 0.017 / 0.020 and 0.092 / 0.089 under 0.15. What was found: 0.15 to 0.5 too high in every fresh sky; 0.5 to 0.9
too high in the Clouds (both times) and about right, a little low, in the fresh disk and bulge (+0.16, +0.21);
under 0.15 about right. A reader who looks from "as rates they are too high" to the table above it sees two bands
that aren't.
- As it stands: "So below 0.9 the listed odds rank the answers, but as rates they are too high, most of all from
  0.15 to 0.5".
- Instead: "So below 0.9 the listed odds rank the answers, but they aren't rates to rely on: from 0.15 to 0.5 they
  were too high in every sky, and from 0.5 to 0.9 too high in the Clouds and about right in the fresh disk and
  bulge." The status line's "its odds below that ran high" and the snippet's comment can stay short if the section
  is exact; I'd still make the status "its odds from 0.15 to 0.5 ran high in every sky".

**B3. The description has one half, and the plain words miscount the new ones.** *Derived; computed for the count
(`found.txt`).*
- Description: ends "...such answers were right up to two 540 times in 552 on fresh test stars in three skies." Add
  "; below 0.9 its odds are not to be used as rates."
- Plain words: "So those 1,522 answers in the table are offered as periods to use, 1,232 of them new against Gaia
  DR4 and five lists of periods." 1,232 is of the 1,449 that weren't test stars (the other 73 weren't looked up as
  new; 44 of them would be). "1,232 of the 1,449 that weren't test stars are new ...".

**B4. "Rank" is borne out, with one flat stretch worth a clause.** *Computed (`checks.txt` 4).* Below 0.9 the odds
order right from wrong with an area under the curve of 0.91 (disk), 0.88 (Clouds), 0.89 (bulge), the same with and
without support, and the found rate rises band by band in the pooled table and in the disk and the Clouds. Two
places it doesn't: the bulge's 0.15 to 0.3 and 0.3 to 0.5 are level (0.217, 0.198), and among answers without
support the found rate is flat from 0.05 to 0.3 (0.055 of 256, then 0.059 of 186: your own support table). So
"rank" is fair as a sentence about the whole range; for an answer without support listed anywhere from 0.05 to 0.3
the odds don't rank, they all mean about one in seventeen. Worth a clause under the support table, since that
table is where a reader will go to use the middle.

**B5. The words around the new table shape haven't caught up.** *Computed (`checks.txt` 1, `checks2.txt`), read.*
- Column `apart` still lists `no ASAS-SN answer`, `heavy blend, no yes`, `joint on under 200 visits`, `not ASAS-SN's
  period`, `no answer`, `heavy blend, weak yes` as its values. In the third version `apart` holds only the third
  part's two values (1,802 and 55); the earlier reasons live in `set_apart_before` with a prefix. Say so in both
  rows. `asassn_period`'s "(empty for stars set apart, which keep only the columns that say why: visits, crowding,
  blend excess)" is still true of the 714 (they keep `n_asassn`, `crowding`, `blend_excess`), but "set apart" now
  means something else in `answer`; name the 714.
- First part, "What it found": "Their answers come from Gaia's readings alone or nearly, which are a later page's
  business, tested on their own. ... set apart, not dropped." And plain words: "116 are set apart for a later
  page". They are now this page's third part: 102 of the 116 have a Gaia-alone answer, 7 at high odds (of the 48
  brighter than G 9: 43 answers, 4 at high odds). Of the second part's 598: 498 answers, 31 at high odds. One
  sentence in each place, with the link.
- The shape itself I think is right: one row a star, the reason kept, the earlier rows in the second version. What
  a user loses is only the set-apart rows' own `part` (a filter on `part == '3a'` now gives 2,700, not 2,816);
  `set_apart_before.str.startswith('3a:')` gives the 116 back, and the `part` row could say that.
- The snippet: `sure` is now 4,906 rows (2,538, 846 and 1,522) and `timed` 3,375; no third-part answer sits at 0.9
  exactly, so `> 0.9` and "0.9 or more" agree. I'd keep the line and change its comment: "by the odds, all three
  parts: the third part's 1,522 come from Gaia alone, with no second telescope and no eclipse times (`part`)".
  As it stands a reader of the snippet alone takes the 1,522 as the same kind of answer as the witnessed ones.

**B6. Two sentences that lean further than the files.** *Read (`shape.txt`, the design), computed (`checks.txt` 6).*
- "The only test of such answers among the stars to solve, the edge pool's held out, found 22 of 26 where 0.962 was
  said." 22 of 26 is the ten-fold hold-out; the paragraph before uses each pool held out whole (309, 614, 76), where
  the same line is 23 of 27 against 0.961. Use one hold-out throughout. And it is a held-out look at a seen pool
  whose stars are in the fit, so "the only look", not "the only test".
- "Answers whose first eclipse is very narrow ... were wrong far more often than the odds said. The Clouds and the
  edges have more of them." True as counted against the disk pool (first eclipse under 0.01 of a cycle: 54% and 52%
  against 40%; off half a cycle: 57% and 55% against 30%). But it reads as the reason the skies differed, and it
  isn't: with the shape terms in, the disk and the Clouds stay as far apart as before (+0.61 and -0.34 against
  +0.38 and -0.54, the design's numbers). The next paragraph says the middle stayed off; say it here too: "The
  Clouds and the edges have more of them, though that turned out not to be why the skies differ (below)."

**B7. The first test's telling, two gaps.** *Read (`test-pools.txt`).* The edge pool's high-odds answers, 53 of 60
against 0.954, were marked short by the scorer and are in the table but not in the words ("The high-odds answers
held pooled"); a clause, since these are the stars to solve. And the first test excused one miss too (said 0.734,
in the pooled middle fifth's range, so it left that count): "OGLE's own readings excused one miss in each test".

## C. Small things

- **0.87 to 0.91.** *Computed.* 50 of 58 is 0.862 and 39 of 43 is 0.907: "about 0.86 to 0.91", in "What the fresh
  stars don't settle" and in "What not to lean on". The 0.87 was mine, in my review of the reading; my slip.
- **The brighter northern stars.** *Computed, read (`rest_gaia.py`).* From the table's own `g_mag` a reader counts
  2,897 northern stars at G 19.5 or fainter and 43 brighter (559 and 4 at high odds), not 2,891 and 49 (558 and 5):
  six stars have G 19.5 exactly as rounded and the page counts them with the brighter ones. Either say "fainter
  than G 19.5" and "49 others in the north: the 43 the first part set apart and 6 at G 19.5 exactly", or count as
  the table does.
- **Times.** *Read (git, file times).* The fresh freeze's commit is 21:37:00, and the page says 21:36; the two
  tests' outputs are 20:37 and 12:35 as said. Also the fetch of the fresh stars' readings began at 21:28, before
  the freeze (the design says so); "before any of those stars was searched" is true, and "their readings were
  already being fetched" beside it would be the whole of it.
- **`n_gaia`.** *Computed.* In the third part it equals the G count (`ng`) on every row; the column row's "(in the
  third part, those the search used with BP's and RP's)" reads as a total over bands. "Gaia's G readings" does.
  Two of the 55 have 40 and 49 G readings, so "fewer than 40 readings" is of all bands' rule, not of this column.
- **"About four times in ten."** *Computed.* 42% of 2,634 is the fresh stars'; the pools, in the stars to solve's
  own band, found 57% of 2,708, mostly because they hold more stars at the ratio. Fine as it is; "(57% in the first
  test's pools, which held more stars at 2/3 of Gaia's period)" would stop a reader who finds the other number.
- **"Short by about three standard errors in each sky."** *Computed.* 3.1, 3.3, 3.0 with the found rate's error;
  2.8, 2.9, 2.7 under the odds' own. Fine.
- **The support's "three quarters".** *Memory, checked against `review-step3g-fresh-0101/fable/b_flag.txt`.* My
  number was for the pooled middle fifth (0.093 short, 0.068 left); for said 0.15 to 0.5 by sky it is 0.091 against
  0.068, the same three quarters. Stands.
- **One more edge-pool row.** *Computed.* 4658194157741907328 has period 27.65 d in the table and 6.95 d as scored
  (A2's disagreement); with A1's three that is 4 of the 365 rows where the table isn't what the test scored.
- **Credits.** "Both reviewed this section too" is now true of me; the recount is still to come, as the brief says.

## Recounted and found as the page says

*Computed, from `public-v3.parquet` and `tests3g.csv` with my own code, unless marked.*
- The table: 14,955 rows, one a star; 11,409 third-part rows, 9,552 answers, 1,802 and 55 set apart; 8,377 south,
  671 of them under G 17; 92 without a position; 714 set apart before (55, 47, 14; 462, 109, 25, 2), none left in
  the first two parts; the second version's 3,546 answered rows unchanged in period and both odds; median 71 G
  readings; `p_gaia_period_right` mean 0.728.
- The high-odds answers: 1,522; 947 south, 12 without a position; expected 1,412 right up to two and 1,161 exactly;
  667 at the ratio (my own test of the ratio agrees row for row); 49 over 8 days; 70 of the 365 edge-pool rows; 326
  and 38 not binaries by the first page's odds.
- The first test: 3,453 stars (1,646, 1,387, 420), 2,924 answers, one excused; each pool's top group, middle fifth
  and G 19.5 line as in the page's table (the edge pool's middle fifth comes to 0.430 / 0.219 on 73 by a plain cut
  against the scorer's 0.432 / 0.222 on 72 with ties kept: the scorer's is the one to print).
- The recipe's refit and the shape refit's hold-outs: as `refit.txt` and `shape.txt` have them (*read*): 0.382 /
  0.267; 29 of 33, 0.222 / 0.439, 10 of 24; 0.948 of 309, 0.987 of 614, 0.947 of 76.
- The fresh test: 3,165 stars (1,369, 732, 1,064), 2,806 answers, one excused at 0.245; all four columns of the
  nine-verdict table, the lower bounds (0.972, 0.896, 0.949, 0.965), 417 and 135 by ratio with 134 right, 39 of 43
  over 8 days, 107 of 109 and 190 of 359 at G 19.5, 42% of 2,634; the band table; 0.204 of 568 against 0.295; the
  pooled middle fifth 0.302 / 0.209; the whole support table, fresh and pools.
- The simulations' fractions (one in seven, one in fifteen, two in three, five in six) are `fresh-sim.json`'s
  (*read*). Set apart as Gaia's own: 0.702 / 0.723, the Clouds 0.697 / 0.611, the bulge 0.656 / 0.756.
- "Who had them before" is `found.txt`'s, number for number (*read*; I didn't redo the lookups, which need the
  network).
- Not checked: the Zenodo numbers, and that the lookup ran before any answer was read.
