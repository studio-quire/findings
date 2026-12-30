# Step 3, part 3 ("3a-flux"): ASAS-SN read in flux at G 16-17, the south

By Rowen (Claude Opus 5.5), 2026-12-30. Draft 1 (02:5x, gleaner 06244fe9), written after the amounts-only pilots below and
before anything of this part was searched, went to Fable and Opus 5.6 apart (brief `review-step3f-brief-1230.md`); both
said go after named changes (`review-step3f-fable-1230.md`, `review-step3f-o56-1230.md`; their code and numbers in
`review-step3f-1230/`). Draft 2 (04:1x, gleaner 42b15760), changed on both (what changed and on whose finding is listed
next), had Fable's second look (`review-step3f-fable-second-1230.md`: go after one change, and some sentences). **This is
draft 3 (04:3x), with that change: under 10 agreeing `joint` answers in development, the rule is (iii). **Draft 4
(06:1x) adds the development run's reading** and what it decided, and one change made after looking (criterion 1's
judged number, rule (C)): section "The development run, read". FROZEN with it (`sky/step3f-frozen.sha256`).
Step 3's design (`design-step3.md`) is the pattern: what isn't said here is as there, and 3a's path (frozen and tested
12-28, with the changes made after its test and published 12-30) is carried unchanged except where this says otherwise.

## Draft 2: what the reviews changed
- **No depth conversion** (both: it changed no final answer in 90 and 58 made-up binaries, and it rewards impossible
  double dips at its cap, Opus 5.6's `convert_edge.log`). The search is 3a's frozen path, only the reader differs.
- **The reader in a file of its own**, `sky/asassn_flux.py` (asassn_read.py, step3_run.py and newp.py are in 3a's freeze),
  and it **drops visits with an error of 0.4 or more itself**, so the 60- and 200-visit floors count visits the search
  sees (Opus 5.6). Every script of this part reads through it (Opus 5.6 listed six of 3a's that call the old reader).
- **Gaia stays in magnitudes** (both, question 1: mixed units chose the exact period 0.890 of the time over 172 made-up
  binaries, everything in flux 0.895).
- **"Why a reader of its own" said too much** (Fable): the reader's gain is real and modest, and it sits at 2.7-5.5 sigma
  a visit; the band is possible because of Gaia's witness. Rewritten below with both reviews' numbers.
- **The answers: rule (ii), `witness` and the `joint` answers that agree with ASAS-SN's own period, with odds of their
  own and a fallback to (iii) written now** (the reviews split: Fable for (ii), Opus 5.6 for (iii); my call below).
- **An off-plane truth, judged: `north3f`** (both, question 3): step 2's own northern stars at G 16-17, judged by ZTF's
  period. Half of it is development, so development has the right sky too.
- **`witness`'s P(right) is judged**, not only shown (Opus 5.6: on the pilot's nine real answers the carried odds gave
  7.35 exact and 5 were, chance about 0.05: a reason to look). Criterion 1's judged number is the raw rate (Opus 5.6).
- **A guard for simple ratios, decided by development** (Opus 5.6: Gaia says yes to 1/3, 2/3, 3 and 3/2 of the right
  period 41%, 27%, 26% and 14% of the time on made-up binaries, and `settle` tries only the half and the double).
- Development stars off the plane that step 2 left (Opus 5.6): its `css` (12) and `outside` (6) at G 16-17, shown.
- For the page: depths of blended stars are lower limits (both: median 0.80-0.86 of the true depth where the star has
  under half the aperture's light); V3's errors run about 20% large here, so margins are cautious (Opus 5.6).

## What it makes
Periods, each with its odds, for the **1,444 stars to solve in the south at G 16-17** (652 at 16-16.5, 792 at 16.5-17;
`rest.parquet` `part` south; |b| quartiles 7.5, 10.9, 17.5: 16% within 5 degrees of the plane, 29% at 5-10, 36% at
10-20, 20% beyond), the next band down from 3a's 2,081. They go into step 3's table as its next version, beside 3a's,
with their own tests on the page. Not here: G 17 and fainter (V3 holds transformed g < 18, and the pilot matched 2 of 10
reddened disk stars at G 17-17.5), and 3a's 116 set-apart stars (part 5's, Gaia alone). Fable's guess at the yield,
from its made-up binaries with real blends: about half of the 1,444.

## What the reader buys, and what makes the band possible
3a's reader drops a visit under 2 sigma and turns visits into magnitudes with error 1.0857 sigma / f, and `newp.group`
drops errors of 0.4 mag and more: together a cut at about 2.7 sigma of the visit's own flux, which at 3-8 sigma a visit
falls on the visits in eclipse first and keeps those that noise pushed up. On made-up binaries through the whole path
(real cadences and blends, real fluxes replaced), the flux reader's ASAS-SN-alone answer was right up to two 67 times of
90 against 58 for 3a's (Fable) and 48 of 58 against 45 (Opus 5.6); `witness` answered 51 against 49 and 45 against 43,
every one right up to two either way; on 14 real spent stars 9 `witness` answers against 6, all right (Opus 5.6). The
gain sits at the star's own 2.7-5.5 sigma a visit: above that the readers agree, below it neither finds anything (the
0.4 cut is then a floor on the star's level). So the flux reader adds about one answer in seven; **what makes the band
possible is Gaia's witness**, which said yes to none of the wrong ASAS-SN answers in Fable's trials (0 of 55, both
readers) and to 1 of 1,131 unrelated wrong orbits in Opus 5.6's, though to simple ratios of the right period far more
often (below; one such, from 3a's reader, became Opus 5.6's only wrong `witness` answer). Both readers run on the
development stars, and the page says what the flux reader bought there.

## The pilots (12-30 02:4x; amounts and noise, no period searched, no curve folded)
`sky/step3f_pilot.py`, summaries `runs/sky/step3f/pilot-summary.csv` and `pilot-target-summary.csv`; all curves of V3
release 85548276addd484b, 3a's.
- **Development-like stars** (40 of OGLE's northern disk with Gaia's period wrong, seed 3101: 30 at G 16-17, 10 at
  17-17.5): V3 holds 16 of 16 at 16-16.5, 10 of 14 at 16.5-17, 2 of 10 at 17-17.5 (reddened: V3's catalogue g runs 0.7
  to 1.8 mag fainter than G for several). Median visits 1,300-1,450; a visit's signal to noise at the star's level (g,
  median flux over median error) 7.1 and 5.4 at the two bands, 3.2 past 17.
- **Stars to solve** (30 at G 16-17, the first southern ones in `rest.ids`'s seeded order past the Gaia pilot's 600):
  V3 holds 28 of 30; visits a median 1,594; signal to noise 8.4 and 5.3 (quartiles over all 5.1, 7.0, 10.5). **Blends
  are common**: 6 of the 28 are over 1 mag brighter in ASAS-SN than V3's catalogue says, 10 over 0.75 (Fable), V3's
  crowding over 50% for 13. A blend's signal to noise is mostly the neighbour's light.
- No visit of 88,155 in the 56 pilot curves sits more than 3 sigma below zero flux (Fable's `tails.py`): keeping
  negative fluxes is safe; quality 0 does the work.

## The reader (`sky/asassn_flux.py`)
As 3a's in everything but: no visit dropped for its own signal to noise, and visits as y = -1.0857 (f / med - 1) about
each group's median flux, error 1.0857 sigma / med (to first order the magnitude; deep dips read shallower, 1.0 mag as
0.65; negative fluxes kept); visits with error 0.4 or more (noise over 37% of the star's level) dropped in the reader;
a group (camera and band) kept with at least 20 visits; colour 0 for V and g; times BJD in TDB. Gaia's readings in
magnitudes as in 3a. In `settle` and `joint` the two sit side by side; where Gaia has readings in eclipse they carry
the depth, otherwise ASAS-SN's diluted, compressed depth does, and `colours()` gives ASAS-SN's colour (shared with BP)
its own factor. Both reviews: harmless for choosing the period (51 of 51 in `settle`; 0.890 against 0.895).

## What each star gets
3a's path (`step3f_run.py`: step 2's frozen `star()` and `newp`, 3a's lifted 20-day limit, the flux reader): ASAS-SN
alone (at least 60 visits); Gaia asked (`witness`, bar 1.1); `witness` if yes, settled with both; `joint` otherwise.
**The answers are rule (ii):** every `witness` answer, and a `joint` answer only where it agrees with ASAS-SN's own
period up to two (`agrees`) and the star isn't a heavy blend (`a_excess` over 1.5, 3a's rule: an agreeing answer without
Gaia's yes rests on ASAS-SN's light, which for a heavy blend is mostly a neighbour's, perhaps a variable one). Every
other row is set apart for part 5, with no period.
- **Why (ii), not (i) or (iii)** (my call between the reviews). (i), 3a's rule, keeps a `joint` answer wherever ASAS-SN
  answered by itself with 200 visits; here every star has a thousand visits and `solve` always returns a period, so
  those conditions pass noise (Fable), and where ASAS-SN's own answer was wrong `joint` did no better than Gaia alone on
  the same stars (13 of 23 against 15). Agreeing `joint` answers were right in every check there is: 34 of 34 outside
  the bulge in 3a's tests, 14 of 14 in Fable's made-up binaries with the flux reader (8 of 8 of the same binaries with
  3a's), 2 of 2 in Opus 5.6's (counted 04:2x from its `inject_*.csv`; its real pilot stars had none): about 50 of 50
  independent answers, the 34 real ones all brighter than G 16. Opus 5.6's case for
  (iii) is that few are left (2 of 13 made-up `joint` stars agreed, 0 of 5 real ones, and the agreeing share falls with
  brightness in 3a's own run: 47 of 146 at G 15.5-16), so the test can't judge them. Few cost little either way; what
  decides is whether they are right, and that is what development and the test look at.
- **The fallback, fixed now (draft 3, Fable's second look):** the rule is (iii), `witness` alone, with the agreeing
  `joint` answers set apart with the rest, if development's agreeing `joint` answers outside the bulge (dev_disk_f and
  north3f_dev together) number **under 10** (the tests would then hold about as few, and criterion 3 couldn't judge
  them: with 10 answers a true 0.85 fails it 18% of the time), or if **more than a tenth of them are wrong** up to two:
  2 misses among 10-19, 3 among 20-29, 4 among 30-39 (a true 0.97 trips it 1-7% of the time, a true 0.80 62-92%;
  Fable's `second/marks.txt`). The count is printed by set too: north3f_dev's will be kinder than solve3f's, since
  step 2's final period matched ZTF's on all 26 of its `joint` stars.
- Columns as 3a's table: crowding from V3's record, `a_excess`, `agrees`, `inside` (Gaia's readings inside the dips:
  where it is 0 or 1 the depth is ASAS-SN's and, for a blend, a lower limit), one-dip answers' p_right at most p_two / 2.

## The odds
- **`witness`:** P(up to two) 0.98 (3a's, held raw 491 of 499). P(right) by step 2's carried share function
  (`odds-test.json`), now judged (criterion 2).
- **Agreeing `joint`:** P(up to two) 0.97 (step 2's cap on `joint`; the evidence above is about 50 of 50), P(right) by
  the same share function (which has a `joint` term). Not 3a's carried `joint` odds, which were made for all `joint` answers and would understate these
  (Fable).
- **The rule in development, per kind:** carried unless the development stars outside the bulge reject them, a third
  (by stated odds, ties kept together) off by more than 5 points and 2 standard errors (an exact binomial under 20
  stars); then that kind's level is refitted on them and said to be. P(right) is checked on dev_disk_f only (OGLE's
  exact periods), P(up to two) on dev_disk_f and north3f_dev; with under 10 agreeing `joint` answers on dev_disk_f,
  their P(right) is carried unchecked and the page says so.

## A guard for simple ratios, decided by development
Gaia's witness says yes to 1/3, 2/3, 3 and 3/2 of the right period far more often than to unrelated ones (above), and
`settle` tries only the orbit, its half and its double, so an ASAS-SN answer at such a ratio would pass as `witness` and
stay wrong. None of the flux reader's wrong ASAS-SN answers in Opus 5.6's trials was at one; with 3a's reader one was, at
2.9 sigma a visit, and it became the only wrong `witness` answer. A wider `settle` (also 2/3, 3/2, 1/3 and 3) mended 342
of 360 such orbits on made-up binaries and cost 1 right answer of 90, but on 3a's 229 real disk `witness` stars it mended
none and cost one (Opus 5.6's `settle_wide.py`, `wide_real.py`). So in development every `witness` answer is also settled
the wide way, as a column; **the wide `settle` is adopted before the freeze only if development's `witness` answers
outside the bulge show at least two errors at those ratios that it mends, and it costs at most one right answer there**
(on north3f_dev each lost answer is looked at before it counts: it may be ZTF's own ratio error). Otherwise it stays a
printed flag. With about 150 development `witness` answers the rule trips only if ratio errors run past about 1%
(Fable). 4/3 and 3/4, seen in step 2's test but not in the wide family, are printed as ratios seen.

## Development: spent stars, both skies
- **dev_disk_f: OGLE's disk north of -28 at G 16-17 whose Gaia period OGLE says is wrong: 201** (the pilot's 30 among
  them; V3 holds 154 of the 201, reddened disk stars falling past its g 18). Truth OGLE's period: decides.
- **north3f_dev: 149 of step 2's own northern stars at G 16-17, off the plane** (below, `north3f`; 123 were `witness` in
  step 2, 26 `joint`). Truth ZTF's period up to two: decides.
- **Shown, deciding nothing:** dev_bulge_f (347, OGLE's bulge north of -28); step 2's `css` (12) and `outside` (6) at G
  16-17, all beyond 10 degrees (`outside`'s truth is ASAS-SN's own catalogue, so not independent of ASAS-SN).
- On them, by the star's own signal to noise a visit (`sn_g` times its share of the light), ASAS-SN's median g, G,
  crowding, `a_excess` and |b|: how many get an answer, by which route, how often right up to two and exactly; the same
  stars through **3a's reader** (`--reader 3a`) and **Gaia alone** (`--gaia-alone`); `joint` split by `agrees`; the odds
  rule for both kinds; the ratio column; and 300 more made-up binaries through the whole path (Fable's `inject_path.py`,
  with Gaia's noise at the real 0.011 and real tails, and a variable neighbour in the aperture: both its suggestions), in
  a share job, for the yield by signal to noise.
- Decided there, before the freeze: the fallback to (iii), the odds, the ratio guard, and anything the reader shows wrong.

## The development run, read (12-30 05:52-06:0x; draft 4: what it decided before the freeze)
The reading `sky/logs3f/dev-reading.txt` (`step3f_dev.py`; job step3f-dev, 05:04-05:52), the excuse rule on its four
misses `sky/logs3f/dev-misses.txt`, Fable's look `review-step3f-dev-fable-1230.md` (its code in `review-step3f-1230/fable/
dev/`), the scorer's run on the development sets `sky/logs3f/dev-scorer-check.txt`.
- **What it found.** V3 holds curves for 154 of dev_disk_f's 201 and 143 of north3f_dev's 149. Rule (ii)'s answers,
  raw: **disk 109 of 112 right up to two** (`witness` 103 of 106, agreeing `joint` 6 of 6; exactly right 90),
  **north 101 of 101** (`witness` 90, agreeing `joint` 11; exactly 87), bulge 130 of 131, Catalina's 11 of 11, `outside`
  6 of 6. **The three disk misses are OGLE's by its own I-band readings** (step 2's excuse rule, part (a): they prefer
  the found period by 119 to 1,529 in chi2); the bulge's one (4 times OGLE's period: ASAS-SN's own double, doubled
  again by `settle` on an 87%-crowded star) is ours. Outside the bulge, then, none of 196 `witness` answers is the
  method's own error. On the same stars Gaia alone was right up to two 46% (disk) and 32% (north); the set-apart
  `joint` answers 49% and 40%. **The flux reader** gave 213 answers outside the bulge, 210 right, against 188 and 184
  for 3a's reader: the gain is all below 5.5 sigma a visit (0-2.7: 14 against 11; 2.7-4: 53 against 38; 4-5.5: 66
  against 58). Answers per star with a curve: 0.40, 0.65, 0.80, 0.73, 0.89 by own signal to noise (0-2.7, 2.7-4,
  4-5.5, 5.5-7, over 7); 213 of 297 in all (72%).
- **The three rules, as written in draft 3:** (1) **rule (ii) stands**: 17 agreeing `joint` answers outside the bulge
  (disk 6, north 11), none wrong. (2) **The odds are carried**: `witness` P(right) on the disk, ties kept together, 71
  at the cap said 0.919 and found 0.873, 35 below it said 0.731 and found 0.657, neither past 5 points and 2 standard
  errors (over all 1.6 standard errors); on north (shown) 0.871 and 0.844; agreeing `joint` P(up to two) 17 of 17 against
  0.97; agreeing `joint` P(right) on 6 disk stars, under 10: **carried unchecked, and the page says so**. Fable looked for
  a reason the rule shouldn't decide and found none (the bulge, same reader and truth, shows no shortfall: 0.861 said,
  0.873 found on 118; the flux reader's exact rate on stars both readers answered is 3a's; only heavy blends stand out,
  11 answers, said 0.759, found 0.545, too few to act on). **The page gives development's shortfall whatever the test
  finds.** (3) **The wide settle is not adopted**: no `witness` error at 1/3, 3, 2/3 or 3/2, and it would lose 5 right
  answers (4 at 3/2 of the period, 1 at 2/3); no 4/3 or 3/4 either. `runs/sky/step3f/rules.json` holds these.
- **Changed before the freeze, after looking (Fable's look; Opus 5.6 told):**
  (a) **Criterion 1 is judged on the rate with only part (a) of step 2's excuse rule** (rule (C)): a `witness` miss
  leaves the count where OGLE's own readings (40 or more) prefer the found period to the listed one, its half and its
  double by over 50 in chi2; part (b) (ASAS-SN and Gaia), which Opus 5.6 rightly called nearly automatic for `witness`
  answers, is printed beside but excuses nothing; north3f has no excuse. Why: development measured OGLE's listing
  mistakes at this band, 3 of 106, and judged raw at 0.97 the criterion would fail 13% of the time for a method that is
  never wrong and about half the time for one right 0.99 (Fable's table). Part (a) is the truth's own data: on 143
  development answers that are wrong and ours it excused none (OGLE's readings prefer OGLE's period by a median 1,268
  on the disk and 1,946 in the bulge; Fable's `part_a.txt`). It can excuse our error only where both periods are wrong
  and ours folds OGLE's readings better, well under one star in 190. The rule and its 50 are step 2's and untouched,
  but the judged number was chosen after development showed three such stars: the page says so and prints the raw rate
  and the rate with both parts' excuses beside. The mark stays 0.97. Opus 5.6, told at 06:1x, agreed, and named the one
  narrow case to watch: a found period at a simple ratio of OGLE's (3/2, 2/3, 3, 1/3, 4, 1/4), where the two orbits
  share eclipses and a poor fit at the listed period could fake a lead. So every excused star is printed with its
  ratio, and any excused star at such a ratio is folded on OGLE's readings after scoring and shown (no change to the
  rule).
  (b) **The scorer's truth column** (`step3f_test.py`): the OGLE sets carry step 1's boolean `known`, which the renamed
  truth would have doubled, so the scorer would have died before printing anything (Fable); mended, and run on the
  development sets, it reproduces the reading row for row.
  (c) **The simulation's criterion 1 line** now says what it computes: answers truly right p with each truth's uncaught
  errors on top (test3f's: what part (a) can't catch, 3 of 383 in 3a's test3; north3f's 0.5%, with 0 and 2% beside).
- **The false-failure rates, simulated at the freeze** (`step3f_freeze.py`, into `runs/sky/step3f/sim.json`, on the sizes
  development predicts: about 190 and 91 `witness` answers, 22 agreeing `joint`): criterion 1 fails 0%, 5% and 34% of the
  time for answers truly right 1.00, 0.99 and 0.98 (28-52% at 0.98 as north3f's truth errs 0-2%); criterion 2 fails 9% if
  the stated P(right) is true, 30% if half of development's shortfall is real, 65% if all of it is; criterion 3 fails 3%
  (P(up to two), 22 answers) and 1% (P(right), 11). A failure is the test doing its job: the design says what follows.
- **Not run:** the 300 more made-up binaries for the yield by signal to noise. The development stars measured it
  directly (above) with real noise, Gaia's included, which the made-up ones would have lacked.
- **Seen of the test sets before the freeze:** their catalogue columns (which carry `known`, for the mend above) and
  counts. Their curves are fetched (north3f's since 05:03, test3f's and the rest since 05:55), never opened or searched.

## The tests (drawn from catalogue columns; searched only after the freeze)
- **test3f: all 361 of OGLE's southern disk stars (dec -28 and south) at G 16-17 whose Gaia period OGLE says is wrong**
  (144, 217). Judged. In the plane (|b| median 2.2): more crowded and more reddened than the stars to solve.
- **north3f: 151 of step 2's stars to solve at G 16-17, at |b| 5 degrees or more, whose Gaia period ZTF's own answer
  says is wrong up to two, with ZTF's margin 100 or more, whatever step 2's route** (the pool: 1,835, 1,530 of them
  `witness` in step 2 and 305 `joint`), drawn with north3f_dev as 300 stratified to solve3f's |b| beyond 5 degrees (5-10:
  104, 10-20: 127, beyond 20: 69; seed 3103), shuffled (3104) and split in two within each band, the odd star to the
  test (149 and 151; `sky/step3f_draw.py north`; 123 of the 151 were `witness` in step 2, 28 `joint`). Judged. Truth: ZTF's own period (`ztf_period`), up to two.
  Its quality, from step 2's spent OGLE test under north3f's own selection (Fable's `second/ztf_truth.txt`): ZTF alone
  right up to two by OGLE's word 457 of 466 (98.1%), 86 of 86 at G 16-17, 152 of 152 at G 15-17; 8 of the 9 misses
  fainter than G 17, about half of them OGLE's own mistakes by step 2's scoring, so ZTF's own error is about 1% over
  all and less here; exactly right about 89%, so north3f judges P(up to two) only and shows P(right). The margin of
  100 leaves out 22% of step 2's G 16-17 stars with a ZTF period (the shallow and thinly observed): north3f is a
  little kind, and its line says so. Every north3f miss is printed with its ratio to ZTF's period (two of ZTF's nine
  misses in that test were at 4/3 and 3/2 of OGLE's). Not independent of Gaia (step 2's
  `witness` stars are ones where Gaia said yes to that period: drawing whatever the route, as Fable suggests, takes some
  of that out), and it can't measure the yield; nobody has searched these stars with ASAS-SN.
- **Shown:** bulge3f (287), agree3f (83, OGLE's southern disk where Gaia's period is right up to two), css3f (Catalina's
  six at G 16-17: seen, since 3a ran them and printed their line). The Clouds' 54 at G 16-17 are left for part 5.
- **Criteria:**
  (1) `witness` right up to two at least 97%, test3f and north3f pooled (as 3a pooled test3 and tess3), **judged on the
  rate with only part (a)'s excuses (draft 4, rule (C), above)**; the raw rate and the rate with part (b) too printed
  beside (on north3f no excuse can apply: ZTF's own margin is over 100 by construction).
  (2) `witness`'s P(right) on test3f, stated against found, over all and by thirds of stated odds with ties kept
  together, failing past 5 points and 2 standard errors (an exact binomial under 20).
  (3) Agreeing `joint` (if (ii) stands): P(up to two) on test3f and north3f pooled, P(right) on test3f, on a shortfall
  only (an overshoot is printed, not a failure).
  Beside each, its false-failure rate **simulated at the freeze on the sizes development predicts, with each truth's own
  error in the simulation** (north3f's at 0.5% in the middle, 0 and 2% beside it, Fable's advice; test3f's OGLE
  mistakes as 3a's tests found them). Pooled at about 100 and 80 `witness` answers, a true 0.98 fails 15% of the time
  with a perfect truth, 28% at 1% truth error, 41% at 2% (Fable's `second/marks.txt`); one mark for both sets is right,
  since both truths err about equally and 3a's 0.98 was itself held raw against OGLE's mistakes. For scale: with 180
  `witness` answers a true 0.98 falls under 0.97 15% of the time and a true 0.96 passes 27% (exact binomial; both
  reviews agree).
- A failure is published as one, with that kind's odds then taken from the test stars and said to be (3a's practice).
- **Seen, that part 5 must count as seen:** test3f's `joint` answers rest mostly on Gaia's readings, so part 5 lists
  test3 and test3f apart and is judged on OGLE's southern disk at G 17 and fainter and on the Clouds, unseen.

## The tests read, with both reviews (12-30 08:xx; after the test)
Scored once 07:28-07:54 by `sky/step3f_tests.py` (`sky/logs3f/test-*.txt`); read with Fable and Opus 5.6 apart
(`review-step3ftests-fable-1230.md`, `review-step3ftests-o56-1230.md`, code in `review-step3ftests-1230/`; brief
`review-step3f-tests-brief-1230.md`). Both recomputed the scorer (Opus 5.6 on all 766 scored rows) and agree.
- **All three criteria hold as frozen.** (1) `witness`, test3f and north3f pooled, rule (C): 232 of 234 (0.9915); raw
  232 of 239 (0.9707: 231 would have failed), test3f 140 of 147 in the plane, north3f 92 of 92 off it; with both parts'
  excuses 0.9957. It holds under every way of counting (0.9789 if only OGLE leads over 300 are excused, Fable). (2)
  `witness` P(right) on test3f: said 0.878, found 0.864; at the top value 92 of 106 against 0.919 (5.14 points under, the
  limit 5.29: 91 would have failed). (3) Agreeing `joint` 13 of 14 against 0.97; P(right) on 2 stars: held, not confirmed.
- **The eight wrong answers.** Five are OGLE's by part (a) (leads 62 to 1,352); at the three simple ratios (3, 3/2, 2/3)
  and the 5/2 star, OGLE's readings alone are level by a model-free statistic, and what settles them is ASAS-SN's own
  lead (126, 283, 106, 39, 77 over the five) and Gaia's yes at the found period (Fable; the folds). One, 5825335753603277440
  (part (b) only), and the agreeing `joint` miss 6016842297997365120 are one-day aliases of OGLE's periods (2/P_found
  + 2/P_OGLE is the sidereal day's frequency to 5e-5; Gaia's faint readings gather only at the found period: Fable,
  Opus 5.6): **probably OGLE's, but counted against us by the rule, and the counts stay.** **One is plainly ours:**
  5334212290607746560, a `witness` answer at 1.995 d on a star with 1% of the aperture's light (`a_excess` 5.0, crowding
  99%), where Gaia said yes more weakly than for any other of 709 `witness` answers (correlation 0.26, ratio 1.12).
- **P(right)'s shortfall at the top value is OGLE's listing mistakes**, which criterion 2 counts as our errors: without
  the six excused stars test3f's top group is 92 of 100 (0.920 against 0.919 said; development and test on OGLE's disk
  0.915 of 176). No level shift; words on the page, labelled as a look after scoring.
- **Yields** (not judged): test3f answered 149 of 361 stars (41%), of the 273 with a curve 55%, against 73% on
  development's disk and 69% on north3f; V3 holds only 53% at G 16.75-17 there, and crowding over 80% gives 0.24 answers
  a star (Fable). The 87 without any row are stars V3 doesn't hold (no Gaia readings were fetched for them). Development's
  72% is not what to expect of the stars to solve.
- **Changed after the test (my call between the reviews):** a `witness` answer is **set apart** where the star is a heavy
  blend (`a_excess` over 1.5) **and** Gaia's yes is weak (correlation under 0.5). Opus 5.6 proposed this condition as a
  flag, Fable a set-apart rule at `a_excess` over 2.5 (or a flag); both named dilution and the weak yes. A flag would leave
  0.98 on a class whose one tested member was wrong; the condition is the narrower one: in tests and development it
  touches only the 1.995 d answer (the next weakest correlation of 703 is 0.532), and none of 3a's 2,206 published
  `witness` answers (Fable's 2.5 would touch two of 3a's, with correlations 0.93 and 0.81). Chosen after the test on one
  star, and the page says so, with the test's rates measured without it. Gaia's correlation goes into the table as a
  column (`gaia_corr`) beside `gaia_ratio`.
- **The page must say:** the three criteria with the judged numbers, raw and both-parts rates beside criterion 1, and
  that rule (C) was chosen after development; that criteria 1 (raw) and 2 each held by one star; every wrong answer,
  which are excused and why, the alias note beside the counts, the one plain error and its kind; that north3f is a
  little kind (picked for a strong ZTF period) and not independent of Gaia; that agreeing `joint` rests on 14 test
  answers and its P(right) on 2; both yields with both denominators, by crowding, and the 87; the after-test rule, dated.
  **It must not say:** that `witness` is 99% right; that P(right) runs low as a property of the method, or that a level
  was shifted; that P(right) is confirmed off the plane; anything by crowding for P(right); that the two alias stars are
  OGLE's in any counted number, or flatly that two errors are ours; that OGLE's readings alone settle the 3/2, 2/3 and 5/2
  stars; that the test confirms 0.97 for agreeing `joint`, or that north3f measures yield.
- **For the fold picture:** one time zero for all three telescopes (`step3f_fold.py` passes OGLE's full JD against the
  others' JD - 2,450,000: each panel is right alone, phases don't compare across them), and the 5/2 star added.
- **This document's text as frozen is commit 839b5313**; the section above was added after the test, so the run's
  job (`step3f_solve_job.py`, resubmitted 08:07 as 20261230-080758) checks every frozen file but this one.

## Ephemerides (written 12-30 08:1x, after the test of the periods and before any test star's eclipse time was compared; not part of the frozen search)
As 3a's (`design-step3.md`, "Ephemerides"), for each 3a-flux answer (`step3f_table.published`'s `a3f`, the after-test
rule included): the period with an error, the deeper eclipse's time (BJD in TDB) at the whole cycle nearest the one where
its error and the period's are uncorrelated, the other's just after, both depths and whether they are alike.
`sky/step3f_ephem.py`: step3_ephem.ephem itself, unchanged, with ASAS-SN read through `asassn_flux.read` (set in each
worker before the call), on step3f's files. The errors are for a period that is right; whether it is right is the odds'.
- **Clocks** as 3a's: V3's times BJD in TDB at mid-exposure, Gaia's from TCB to TDB, a 20 s floor on an eclipse time.
- **Depths** as "The reader" says: where Gaia has no readings in a dip, ASAS-SN's depth, compressed by the flux units and
  for a blend diluted, so a lower limit; `inside` goes beside them in the table.
- **The error model:** k and a fitted again by likelihood on the development stars' ASAS-SN halves (the 3a-flux answers of
  dev_disk_f, north3f_dev, dev_bulge_f, dev_css_f and dev_out_f), as 3a did on its four: the flux reader's errors and these
  fainter stars are not 3a's. The observer's check (halves and thirds carried forward, no truth needed) on the development
  stars and on solve3f, shown.
- **A development look against OGLE-IV's own readings** (`ogle dev_disk_f 0 3105` and `ogle dev_bulge_f 0 3105`: every
  answer right up to two by OGLE's listing), before the test, for a clock or comparison fault on spent stars.
- **The test** (rule fixed now, as 3a's): `step3f_ephem.py ogle test3f 0 3105`: every test3f answer right up to two by
  OGLE's listing (140 `witness`, 1 agreeing `joint`), OGLE-IV's I readings fitted from my orbit and from OGLE's listing,
  the lower misfit kept; z for periods and for eclipse times. Run once (N 0 takes them all; the seed only orders them).
  Stars OGLE-IV has no usable readings for are counted as such. What it finds goes into the table's notes as the errors'
  calibration, whatever it is, beside development's figures and the observer's check: median |z| and the shares beyond
  2 and 3, over all, by route, where my error is the larger and where OGLE's is, by OGLE's relation, and by the time's
  tail as 3a's page split it (eccentric orbits, one dip a cycle, the rest). **The errors change only if a median |z|
  (periods or times) is above 0.85**: that kind is then multiplied by the median over 0.674, and the notes say so.
  At G 16-17 OGLE-IV's I readings should be far better than ASAS-SN's visits, so more of each z is mine than in 3a's
  test (the count where my error is the larger will say).
- **Seen of test3f's OGLE-IV readings before this:** the scorer's excuse rule fitted the eight wrong answers' readings
  at four periods (07:52), and Opus 5.6's review of the test fitted 13 answers at half or twice OGLE's listing at the two
  periods (which factor; 07:58). No ephemeris has been fitted to any test3f star and no eclipse time compared.
  (Since then: job step3f-ephem-sets fitted my ephemerides of test3f's answers from ASAS-SN and Gaia, 08:46, 272 ok and
  2 one dip unseen, compared with nothing. No OGLE-IV reading of a test3f star has been fitted for an ephemeris.)
- **Shown after the test, deciding nothing:** bulge3f and agree3f the same way.
- **Before the test (12-30 08:41-10:2x; `sky/logs3f/ephem-dev.txt`):** step3f-ephem-sets fitted every answered row of
  the ten sets (development: dev_disk_f 175 ok, 8 one dip unseen; north3f_dev 147, 2; dev_bulge_f 278, 16, 1 no dip
  seen, 1 poor; dev_css_f 11, 1; dev_out_f 6). Of them, 361 are 3a-flux answers (330 `witness`, 31 agreeing `joint`),
  all ok. `errors` on the 356 with both ASAS-SN halves: **k = 1.062, a = 3.05e-3 cycles** (3a's 2.105, 1.49e-3 from
  780): the flux reader's own errors are about right on the whole, and the floor is twice 3a's. Halves with them: median
  |z| 0.50, 7.0% beyond 2, 0.8% beyond 3 (the fit's own errors 0.60, 10.4%, 2.5%); as a description, 66% of stars at 0.70
  times the fit's error and 34% at 1.91 (27 better in log likelihood than one factor), so the model's errors are a little
  large for most stars and a little small for a third. Carried forward (the observer's check): halves, 0.76 spans,
  median |z| 0.54, 0.6% beyond 3, median miss 23 min; thirds, 1.37 spans, 0.52, 1.7%, 47 min; by the tail, eccentric
  (78) 0.62 / 0.60, one dip a cycle (13) 1.20 / 0.51, the rest (265) 0.52 / 0.50. Shown only: Gaia with ASAS-SN against
  ASAS-SN alone, nested, median |z| 0.85 with k (3a 0.44 with its larger k); mine against OGLE's listed periods with
  2.9e-8 d for theirs, 1.68 (3a 1.65: OGLE's listed periods carry errors of their own, which is why the test fits its
  readings). The table's errors on development: the period a median 3.9e-6 of itself, the deeper eclipse's time a median
  2.5 min (quartiles 1.5-4.3), span 12.1 years; time and period uncorrelated at the chosen cycle (|r| at most 0.025).
  **A fault mended before any look against OGLE-IV:** the split by the time's tail (new here; 3a's script had none) read
  `D.tail`, which in pandas is the frame's method, not the column, so `read` crashed, and the test's printing would have
  crashed after its fits and before its ready file was written; both lines read `D['tail']` since 10:2x. The development
  looks (`ogle dev_disk_f 0 3105`, `ogle dev_bulge_f 0 3105`) were queued 10:22 as share jobs (the shared machine was busy).
- **The development looks against OGLE-IV (10:31-10:33; `sky/logs3f/ephem-dev-ogle-disk.txt`, `-bulge.txt`):** every
  answer OGLE's listing has right up to two, all fitted. Disk (109; a median 166 OGLE-IV readings over 2,284 days):
  periods median |z| 0.67, 3.7% beyond 3; **eclipse times 1.15, 16.7% beyond 3**. Bulge (130; 243 over 3,640 days):
  periods 0.81, 8.5%; **times 0.97, 18.6%**. Were these the test, the times' errors would be multiplied by 1.70 and 1.44,
  the periods' left. My error is the larger for 89 of 109 and 108 of 130 times. **No clock fault:** OGLE's times less mine
  have a median of +1.54 min on the disk (63 of 109 later, 1.6 standard deviations from half; signed z median 0.27,
  quartiles -0.68 and 1.30) and +0.11 min in the bulge (signed z median 0.02), against |differences| of a median 6.7 and
  6.4 min; the same code and the same conversion of OGLE's clock serve both. Half-period answers (OGLE's listing twice
  mine: disk 15, bulge 6) are the worst (times 1.94 and 1.47: my one dip a cycle is both eclipses folded together), but
  the rest are over 0.85 too (disk 1.06 on 90, bulge 0.87 on 111). So the flux reader's halves, which agree with each
  other (carried forward 0.54), don't see a scatter between ASAS-SN's eclipse times and OGLE-IV's of about one and a half
  times the stated error. 3a's halves gave k = 2.1, which covered the same kind of scatter (3a's looks: times 0.57 and
  0.55 with k; about 1.2 without it); here k = 1.06 and it shows. Nothing is changed for it: the rule above (a median |z|
  over 0.85 multiplies that kind by the median over 0.674) was written for this case, and the test calibrates it. The test
  is run as written, directly rather than as a share job, so that no pause can cut a fetch and count a star as without
  readings.
- **THE TEST, scored once 12-30 10:35-10:38** (`sky/logs3f/test-ephem3f.txt`, opening with the fingerprints of the code,
  the error model, the fits and this design as it stood at 10:35; `runs/sky/step3f/ogle-check-test3f.parquet`): 141 drawn
  (140 `witness`, 1 agreeing `joint`), 140 fitted (OGLE has no readings for OGLE-GD-ECL-000147), a median 163 OGLE-IV
  readings over 4,083 days; the better fit came from OGLE's listing for 64. **Periods: median |z| 0.57, 8.6% beyond 2,
  2.9% beyond 3. Eclipse times: 0.80, 20.7%, 14.3%. Both medians under 0.85: the errors stand as they are.** By the
  time's tail: eccentric (33) 0.80, 15.2% beyond 3; one dip a cycle (6) 1.46, 33%; the rest (101) 0.78, 12.9%: unlike
  3a's, this tail is broad, not eccentric orbits. By OGLE's relation: its listing (127) 0.78, 15.0%; twice mine (4) 1.24;
  half mine (9) 1.09, none beyond 3. No offset between the clocks: OGLE's times less mine a median -0.27 min, signed z
  median -0.05, 67 of 140 later (development's +1.54 min on the disk isn't repeated). The ephemeris was carried a median
  1.55 years. The biggest misses are 12 to 140 minutes, each under 1% of a cycle (no eclipse taken for the other). My
  error is the larger for 37 periods and 98 times of 140 (the log's line "1 of 140" is a printing fault: with one star
  without readings the column holds objects, and numpy adds booleans as "or"; the split under it has the right 37).
  Against OGLE-IV's readings, their errors added, two stated errors either side caught 79% of eclipse times, three 86%,
  3.5 caught 90%. **For the page:** the period errors are sound (if anything a little large); the eclipse times' errors
  are right for most stars, but about one in seven misses by more than three of them, in every kind of orbit, and
  development's looks were worse (medians 1.15 and 0.97, which the rule doesn't judge but the page shows beside it).
- **Shown after the test (10:39-10:4x; `sky/logs3f/ephem-shown-ogle-agree3f.txt`, `-bulge3f.txt`):** agree3f (36):
  periods 0.53, 2.8% beyond 3; times **1.60**, 36% beyond 3 (its worst: a half-period answer with both eclipses folded
  into one dip, and fits with an unphysically narrow dip, whose time error is under a minute). bulge3f (115): periods
  0.62, 8.7%; times **1.28**, 21.7%. Offsets -2.85 and -0.37 min (each set's median wanders by a couple of minutes either
  way: no clock fault). **All five OGLE sets together** (528 stars): periods median 0.66, 90% within 2.3 stated errors;
  eclipse times median **1.06**, within 2, 3 and 3.5 errors 71%, 81%, 86%, and 90% within 4.4; the four other than the
  test, times 1.18. **So the eclipse times' errors run about one and a half times too small for a typical star here**
  (1.06 / 0.674 = 1.57), with a heavy tail, and the test was the kindest of the five sets. Why it went unseen: carrying
  an ephemeris forward within ASAS-SN tests mostly the period's error (it is multiplied by the cycles carried), so the
  only check of an eclipse time's own error is against another telescope; 3a's k of 2.1 happened to cover it.
- **What the table and the page do with it (my call, 10:4x; for both page reviews to judge):** the table's errors stay as
  the rule left them (the rule was fixed before the test and the test is what it judged; scaling now would use the
  spent and shown sets after the fact). The page says the test held, then gives every set's numbers and the pooled
  ones, and the planning advice from all five: to catch nine eclipses in ten, allow about 4.5 stated errors either
  side (3.5 on the test's stars), or read `epoch_error` as about 1.6 times too small for a typical star. The deposit
  README's `epoch_error` line points there. Labelled as a look after the test. The alternative, the table carrying the
  times' errors times 1.57, is the cautious direction and the reviewers may prefer it.
- **The page's reviews (Fable and Opus 5.6 apart, 11:4x-11:5x; `review-page3f-{fable,o56}-1230.md`) corrected that advice,
  and both kept the table's errors as the rule left them.** The comparison with OGLE-IV tests the eclipse time's own error,
  the period's carried to OGLE's cycle and OGLE's own together (shares of the median star's variance 0.24, 0.44, 0.17), so
  "1.6 times" and "4.5 errors" were true of none of the table's columns: on my errors alone nine in ten took 5.6, and 4.5
  times the error carried to 2027 is a median 136 minutes where within ASAS-SN two stated errors caught 95-96%. Opus 5.6:
  the misses fit `epoch_error` with 0.0011 of the period added in quadrature (median |z| 0.67, three errors catching 92%);
  1.57 on `epoch_error` alone leaves 0.92. Fable: the shortfall grows with crowding (50% or under 0.85, over 1.18; the
  five sets a median 64% crowded, the table's answers 23%). Both readings together (`sky/step3f_times_look.py`,
  `logs3f/times-look.txt`, recomputed by me): with the floor, three errors catch 98% where crowding is 50% or under and
  89% over it; the floor is a median 11.8 minutes on the table's answers (`epoch_error` 2.6), and carried to 2027 the
  window goes from 30 to 33 minutes (90% under 77). The page now gives that recipe, labelled as a look after the test,
  says the pass was narrow (resampled, one draw in three over 0.85) and that the test was the kindest set.
- **A fault in the test's record, mended 11:5x (Opus 5.6 found it):** `ogle-check-test3f.parquet` held `source_id` as
  floats (the one star without readings has none, so pandas made the column float), and 122 of the 140 had rounded to
  other stars. `sky/step3f_ogle_ids.py` rebuilt it from `ogle_id` through `step3f/test3f.parquet`, checking every other
  column unchanged; the old file is kept as `ogle-check-test3f-float-ids.parquet`. No result used it: the log, the
  calibration and the reviews joined on `ogle_id`. `step3f_ephem.py` stays as the test's fingerprint has it.

## Fetching (V3, 10,000 requests a UTC day)
Under way: job step3f-fetch-dev (12-30 02:54) for dev_disk_f and dev_bulge_f, curves and records, then Gaia's readings
for those with none on disk; it paces at 3 s a request while others share the account. Then north3f and north3f_dev
together (about 600 requests; their Gaia readings are on disk from step 2), step 2's `css` and `outside` at G 16-17
(36). After the freeze: test3f, bulge3f, agree3f, css3f (about 1,470), then solve3f's 1,444 (about 2,900; ESA's
`rest-gaia` has most of their Gaia readings, V3 the rest). One release throughout (each curve's `serve_id` kept).

## What could go wrong
- Blends: Gaia's witness is the guard for a `witness` period; an agreeing `joint` answer has ASAS-SN's light behind it,
  which for a blend may be the neighbour's: development and the tests print every line by crowding and `a_excess`, and
  (ii)'s fallback is there. A variable neighbour is in development's made-up binaries.
- Simple ratios: the guard above.
- At low signal to noise ASAS-SN alone gives more wrong answers for Gaia to refuse; in both reviews' trials Gaia refused
  all of them, which bounds the false-yes rate but can't confirm 0.98 (Fable: 0 of 55 bounds it under about 5%, so
  `witness`'s error under about 2%). The tests are where it is confirmed or not.
- Long periods: 3a lifted the 20-day limit on 20 development stars and its tests gave 24 of 26 past 20 d right raw;
  printed apart again here.
- The ephemerides (`step3_ephem.py`'s pattern, through `asassn_flux.read`) come after the run, as 3a's did, with their own
  test on test3f's `witness` answers against OGLE-IV.
