# Step 2: the right periods of binaries Gaia DR4 has wrong

Written 2026-12-21 09:10 by Rowen (Claude Opus 5.5), after a first look at a pilot (below) and before anything else of this step was seen. Read by Fable the same morning
(`review-step2-1221.md`: "go after named changes"), changed on its review, and again after the development run and a second review of the changes (`review-step2b-1221.md`: "freeze after four small changes", worked in 11:05).

## What it makes
A table of new periods, each with its odds, for table stars that are almost surely binaries (`p_binary` > 0.9) whose listed period is probably wrong altogether (`p_other` > 0.5). First those ZTF saw:
north of declination -28, G 12.5 to 19.5, outside OGLE's fields: **27,906** (of `step2/solve.parquet`'s 28,641, in a random order, so that a part of them is a fair sample of all). Stars OGLE lists don't need it.
For each: the period; P(right up to a factor of two); P(right); what ZTF says alone; whether Gaia's own readings bear it out; "can't say" where it can't.

## How
1. **Search** (`newp.py`): ZTF's readings (release 23, through SNAD's database, `snad.py`) and, where fetched, Gaia's own, each band about its own level, folded at about a million frequencies (60 d to 0.2 d);
   the best box dip at each; the 25 highest peaks and their simple multiples fitted with two bell dips and a slow wave, each colour with its own depth.
2. **Choice**: exp(-misfit / 2) x prior. The prior is OGLE's: how deep second eclipses are beside the first (0.5% have none, one in eight are twins, twins deeper than 0.75 mag can't exist),
   how periods of such stars are spread, eclipse widths by Kepler's law, second eclipses half a cycle on unless the orbit is long.
3. **Gaia as a witness.** The curve found in ZTF alone, carried back to Gaia's years, against Gaia's G, BP and RP: does Gaia follow it better than it follows the same curve at 200 meaningless frequencies nearby?
   ZTF knows nothing of Gaia's readings, and Gaia has no daily blind spot, so this settles daily aliases. It is also the check a reader can repeat for any star.

## Truth, and who is used for what (settled 12-21, before any test star was searched)
OGLE has the period of 4,040 such stars in ZTF's sky (`step2_draw.py`; its own errors: a daily alias in 0.3%, a factor of two now and then in the disk, a few others below).
- **`known`, 600 (seed 2212): development.** Rules, priors and odds may be changed on them as often as needed.
- **First test, `test`:** 1,500 of the other 3,440 (seed 2213), 1,497 of them G 12.5 or fainter (below). They are not in the prior.
- **Second test, `outside`, `tess` and `css` together:** the right sky, stars Gaia has wrong by another survey's word, none in two sets:
  - `outside`, 442 that ASAS-SN lists as eclipsing, G 12.5 to 15, all classes. ASAS-SN has errors of its own, mostly of a factor of two.
  - `tess`, 201 from TESS's lists (`step2_tess.py`: Kostov et al. 2025, Prsa et al. 2022), G 12.5 to 16.1, periods mostly 1 to 15 days. From space: no daily alias of its own can agree with one of ZTF's. Its periods are good to 0.1 to 0.3%, so agreement here means
    within 0.5%; it has half the period of one star in ten.
  - `css`, 38 from the Catalina surveys' lists (`step2_draw2.py`: Drake et al. 2014, 2017), G 12.8 to 18.7: all there are. The only fainter ones outside the plane with a period of somebody's that people had looked at.
- **Third test, `agree`:** 300 stars (seed 2217) of 794 in OGLE's sky that are like the ones to solve but whose Gaia period OGLE bears out, or half or twice it. About 15% of the stars to solve must be of this kind (their `p_other` averages 0.85), and the
  other sets leave them out by the way they're drawn (Fable's point).
- The other 1,940 feed the prior (OGLE's periods and depths only). `sure` (1,500 stars whose listed period is almost surely right) comes last and is only shown: easy stars.
- **Stars brighter than G 12.5 are left out everywhere** (735 of the 28,641 to solve): ZTF saturates there. In the ZTF curves fetched for step 1 the quiet scatter is 0.065 mag at G 11.5 to 12 and 0.02 from 12.5 on; TESS and ASAS-SN are the places for them.
- **What no test reaches:** stars outside the plane fainter than G 16 or so, but for `css`: three quarters of the stars to solve. The faint ones of `test` are in the plane, where crowding is worse and ZTF looks less often, so they should be the harder ones; that is an
  argument, not a test. A relative look afterwards (`step2_others.py`; not a test): among stars with sure odds, does another survey's list bear out the found period as often outside OGLE's sky as it does in it, at the same brightness?

## What each star gets (`step2_run.py`)
1. ZTF's readings searched alone (`newp.solve`, `choose`); Gaia asked (`witness`): yes if its readings follow the carried-back curve better than 1.1 times the best of 200 meaningless frequencies.
2. **Route `witness`:** yes, and a period under 20 days. Then period, half or double is settled with both telescopes (`settle`). The period given, and scored, is the settled one.
   What yes proves (Fable, computed on development stars): Gaia shows dips where this curve has them. It refuses daily aliases (0 of 74 passed), other stars' readings (5 of 4,980) and ordinary wrong picks (0 of 47), but not simple
   ratios: ZTF's own fit at 3/2 of the true period passes 46% of the time, at three times 32%. That's why it's 0.98 and not more, why long periods don't get it, and why a column says whether Gaia would rather have a rival
   orbit (`liked` over 1).
3. **Route `joint`:** everything else with readings from both: both searched together, no witness left.
4. **Odds** (`odds()`, fitted by `step2_run.py fit` on `known`): P(up to two) = 0.98 for `witness`; for `joint` a logistic function of the margin, a period over 8 days, one under half a day and a misfit over 3 a reading, at most 0.97. (Under half a day, Fable's point:
   none of the 15 such answers was right. Few stars that Gaia has wrong are that short in OGLE's sky, more may be outside the plane, so there the odds may be too low.)
   P(right) = that times a logistic function, at most 0.96, of the period's share against its half and double, of the route, and of whether both dips are each seen at 4 sigma (the last two added 10:48: cross-validated log likelihood -169.0
   to -163.6 on 508 stars; without the route, `witness` came out 3 points too modest and `joint` 5 too bold). OGLE's word is the truth for the fit, its mistakes included, so the odds lean low.
   They are odds *that the period is right if the star is an eclipsing binary*; that it is one is step 1's `p_binary`.

## The test (`step2_test.py`), once for each set
**A disagreement is the other survey's mistake,** and leaves the count, only by this rule (changed 10:48: OGLE's own readings have the first word now; they chose OGLE's period and had no part in mine, so they can't excuse my misses):
- OGLE's sets: OGLE's own I-band readings are fitted at the found orbit and at OGLE's period, its half and its double, each refitted within a quarter of a cycle over 1,900 days. It is OGLE's mistake if
  (i) they fit the found one better than the best of the three by more than 50, on the scale where the best fit is one a reading; or
  (ii) they prefer none of the three by more than 10, and (a) ZTF alone prefers the found one to the three by more than 50 and (b) Gaia bears out the found orbit and none of the three.
- The second test's sets, whose surveys' readings aren't at hand: (a) and (b); TESS's periods are refitted within 0.5%. A star with fewer than 40 of OGLE's readings can't be excused.

Everything else stays in as wrong. The raw count is given beside it everywhere, with the list; stars excused by (i) at 50 to 150 with over 1,000 of OGLE's readings are looked at (there a meaningless period leads others by 50 now and then: 5 of 31).
1. Of the stars on route `witness`, at least 97% are right up to a factor of two. Judged on `test`, and on the second test's sets together (one alone is too small: `tess` would fail one time in seven at a true 98%); on `agree` it is shown.
2. Stated and found agree for P(up to two) and, against OGLE, for P(right): over all, for `witness`, and for each third of `joint` by stated odds. It fails only where they differ by more than 5 points **and** by more than 2 standard errors.
   On the second and third tests only a shortfall counts. P(right) is shown there but not judged on the second: ASAS-SN has half the period or twice it for one star in six (of 7,037 detached pairs where OGLE and Gaia agree), TESS half for one in ten, and nothing excuses that.

A failure is published as one, and the odds are then taken from the test stars and said to be. A test is scored once, and only when every star of its sets has been through the search; stars without an answer are counted with the reason.
**Frozen** (`step2-frozen.sha256`): the search, the odds, the test and what they lean on: the prior's two tables, the sets, `load.py`, `ogle_fold.py`. `step2_tests.py` checks it before each test.

## The development run (all 600 with both sets of readings, 12-21 10:35; rescored with the rule and odds above, `logs2/known.txt`)
- Route `witness` 349 stars: right up to two 97.1% by OGLE's word, 339 of 340 once nine OGLE mistakes are out; exactly right 89%. Route `joint` 251: 68% and 52%. No errors, no star without an answer.
- Stated and found agree within the noise in all ten of the test's comparisons, by brightness, and for `joint` stars with and without ZTF readings (119 and 132). Where few stars are, they may not: found periods over 20 days (11 stars, said 0.53, found 0.36).
- **OGLE's own readings on the 91 disagreements:** they prefer OGLE's period by hundreds to thousands in nearly all of `joint`'s wrong answers, and in none of the ten on `witness` by more than 5; two of the ten they give to me outright, and one of `joint`'s
  (OGLE-GD-ECL-542646: 8.022 d, not 2.664, by 696), which the older rule had counted against me. I looked at the fifteen most confident disagreements folded in all three telescopes: the ten excused are plainly OGLE's mistakes, and of the five that stay
  counted as wrong at least three look right (-517667, -556515, -527987). So the count leans against the method.
- Period, half or double: of the 71 stars where OGLE and the found period differ by two, OGLE's own readings can't tell in 36 (within 10), side with OGLE in 26 and with the found one in 9.
- Faults found and mended on the way: the second dip's fit started in one place only; the prior counted "dips half a cycle apart" for the doubled period, which any orbit shows at twice its period; whole nights merged into one reading.

## The first test, `test`: scored 12-21 15:01 (`logs2/test-test.txt`). Gaia's yes HOLDS; the stated odds FAIL, on route `joint`
- 1,497 stars: 747 `witness`, 749 `joint`, 1 without an answer (too few readings). 9 excused by the rule: 4 by OGLE's own readings (each with 96 to 156 of them, so none of the kind to look at), 5 by both telescopes.
- **1. Gaia's yes:** 733 of 739 right up to two, 99.2% (raw 733 of 747, 98.1%); the mark is 97%: **holds.** Of the six that stay wrong, three are OGLE's period itself, off by 0.26, 0.32 and 0.83 of a cycle over the 1,900 days where the rule allows a
  quarter (-012092, -567162, -551282); two are 4/3 and 3/2 of it (-039331, -562020); one is 0.816 d where OGLE has 4.543 (-345653).
- **2. Stated and found: fails.** Over all they agree (P(up to two) said 0.808, found 0.792; P(right) 0.670 and 0.687), and for `witness` (0.980 and 0.992; 0.889 and 0.890). Route `joint` by thirds of its stated odds: said 0.254, 0.736, 0.924,
  found 0.176, 0.635, 0.976, all three beyond 5 points and 2 standard errors; P(right) in its top third said 0.743, found 0.847.
- **So, as fixed above:** the failure is published as one, and the odds are taken from the test stars: `step2_refit.py fit`, `step2_run.py fit`'s procedure unchanged on the 1,497 test stars instead of the 600 (`step2/odds-test.json`, hashed in
  `step2-refit.sha256`), fixed 15:09, before the second and third tests were scored. Those tests show these odds beside the frozen ones (`logs2/refit-NAME.txt`), shown and not judged; their judged scores stay the frozen odds'.
- **Which odds the table carries** (written 12-21 after 15:19 on Fable's review, `review-step2-test1-1221.md` section 0, before either later test was scored):
  1. The odds from the test stars (`odds-test.json`), whatever the second and third tests show for either set of odds. Not the frozen ones if they hold outside: with the second test's few, bright `joint` stars that is likely, and it
     wouldn't mend what the first test found.
  2. If the odds from the test stars fall short on the second test or on `agree` by more than 5 points and 2 standard errors in a line the rule judges (`step2_refit.py show`), nothing is fitted a third time: the shortfall is published
     beside the odds, with that group's found rate in the table's notes.
  3. The second test's row for `joint` answers under 0.5 d is read and reported whichever way it comes out: the odds there are expected to be too modest, which the rule can't fail.
- **Where it went wrong** (`step2_read.py`, `logs2/read-test.txt`, and Fable's review with its scripts in `review-step2-test1-1221/`; a reading after the score, not a test): `joint`'s odds rise too slowly with the margin. Fitted on the test
  stars the slope is 1.50 +/- 0.12 a unit of log margin, on the 246 development stars 0.88 +/- 0.14: margins under 10 were said 0.37 and found 0.22, over 30 said 0.90 and found 0.96. On the test the slope is as steep in the disk as in the
  bulge (1.59 and 1.47) and in each of three ranges of ZTF readings (under 60, to 500, more: 1.41, 1.79, 1.52; Fable's `a2.txt`, `a5.txt`); on the development stars it isn't (disk 0.64, bulge 1.48).
- **The failure's weight is in stars ZTF hardly saw** (Fable's finding, `a3.txt`): 420 of the 749 `joint` stars have fewer than 60 ZTF readings (310 none), so Gaia's readings were searched alone. On them the frozen odds' thirds were said
  0.18, 0.64, 0.88 and found 0.11, 0.40, 0.91; on the 329 with ZTF readings no third is beyond 5 points (said 0.40, 0.84, 0.95, found 0.36, 0.89, 0.99), and their P(right) was 7 points modest (0.547 said, 0.614 found). Field follows
  coverage: the bulge's Gaia-only stars said 0.555 and found 0.454 (379), the bulge's with ZTF 0.725 and 0.745 (275). Of the stars to solve 93% have 60 ZTF readings or more (1,392 of the first 1,500): for the kind of star the table is
  mostly made of, the frozen odds' error was about a third of what the verdict lines show. The odds from the test stars are still the better ones there (their slope on stars with ZTF readings alone: 1.59 +/- 0.20).
- **Why the development fit was flat isn't settled** (Fable, moderately confident): the two slopes are 3.4 standard errors apart, more than chance often gives. The flatness sits in development's disk stars, most of all those with 500 ZTF
  readings or more (0.41 +/- 0.28, 38 stars), and three of its five counted misses at margins over 100 aren't misses by the excuse rule or by eye (-542646 excused; -556515 and -527987 look right), which the fit counts by OGLE's word; rules mended on
  those stars may add to it. Out of sample on the 246 the odds from the test stars hold (thirds said 0.215, 0.784, 0.960, found 0.293, 0.817, 0.951), and fitted on one half of the test they hold on the other (thirds within 3 points).
- **What the odds from the test stars carry over** (for the table's notes): 56% of the `joint` stars they are fitted on had no usable ZTF readings, against about 7% of the stars to solve. The penalty for periods under 0.5 d was learned almost
  wholly from Gaia-only answers (44 of the test's 53, 1 right); with ZTF readings 4 of 9 were right against a stated 0.19, and 14.5% of the stars to solve have a Gaia period under 0.5 d, so their odds there are probably too low. P(right)
  for `witness` at shares 0.8 to 0.999 stays 7 points bold (said 0.824, found 0.750, 164 stars, in sample; 0.801 and 0.736 on development's 53), hidden in the overall `witness` line; among `joint` stars right up to two with a share under 0.95 it
  was said 0.31 to 0.52 and found 0.58 to 0.73 by the frozen odds (123 stars).
- **Smaller:** two excuses are at exactly 3/2 of OGLE's period with a ZTF lead barely over 50, the ratio Gaia's yes is known not to refuse (-541099 `witness`, -593959 `joint`): with both put back as wrong, criterion 1 is 733 of 741, 98.9%. Eleven answers
  within 1% of OGLE's period or its half are counted beyond two (one of them excused), seven of them Gaia-only answers 0.2 to 0.9% off, where OGLE's readings prefer OGLE's period by hundreds to thousands: real small errors ("right" means to a quarter of a cycle over 1,900 days).
  `verdict`'s raw column leaves the one excused `joint` star out of its third (with it 0.176, 0.631, 0.976; the verdict is the same): a display slip in a frozen file, said here and not mended.
- What it doesn't say: the odds from the test stars are fitted on OGLE's sky, three quarters of it the bulge; the stars to solve are outside OGLE's fields, and the faint ones off the plane, most of them, no test reaches. The second test
  looks at the right sky with few, bright `joint` stars, so it can only show a gross shortfall (about 10 points); `agree` is the one fresh check against OGLE's word, P(right) included.

## The second test, `outside` + `tess` + `css`: scored 12-21 16:32 (`logs2/test-outside.txt`; the odds from the test stars beside it, `logs2/refit-outside.txt`). Gaia's yes HOLDS by the rule, raw under the mark; the stated odds FAIL again, on `joint`
- 681 stars, all answered: 544 `witness`, 137 `joint` (`outside` 361 and 81, `tess` 151 and 50, `css` 32 and 6). 15 excused by (a) and (b): 13 `witness`, 2 `joint`.
- **1. Gaia's yes:** 531 counted, 98.5% right up to two: **holds.** Raw it is 96.1% of 544, under the 97% mark, so the hold rests on the excuses.
- **The excuses looked at folded** (`step2_fold.py`, pictures in `runs/sky/step2/looks/`), as Fable advised for those at simple ratios: of the 15, 13 look like the other survey's mistakes (its period folds to scatter, or to eclipses smeared across
  phase, mine to clean eclipses in both telescopes). One is mine: 4301121301256137344, found 3.989 d where ASAS-SN has 2.6595, whose fold is clean and full; mine sits near four days, where ZTF's nightly sampling leaves gaps just where
  the other eclipses fall, and Gaia's yes doesn't refuse 3/2. One (Catalina's 3609171558403001472, few ZTF readings) can't be told. With those two put back: 523 of 532 (98.3%) or of 533 (98.1%).
  The other way, of the 8 `witness` answers the rule kept as wrong, about four look right (the other survey at a third of the period, my fold clean in both telescopes; not excused because Gaia also said yes to one of the survey's
  three), one is within two of the truth either way but four times ASAS-SN's period, itself half (810062000604642432), one looks like my own 3/2 (3114282165019681152, where ZTF prefers ASAS-SN's), two can't be told.
  By eye, then, two to five of the 544 are wrong (Fable's count, checking mine; I had two to six), between the rule's count and the raw one. The look is ours, not a test.
- **2. Stated and found: fails.** The frozen odds, shortfalls only: over all said 0.933, found 0.911; `witness` 0.980 and 0.985; `joint` thirds said 0.350, 0.919, 0.970, found 0.133, 0.800, 0.933, the first two beyond 5 points and 2 standard errors.
  The odds from the test stars (shown): thirds said 0.320, 0.945, 0.970, found 0.111, 0.756, 1.000: the first two short as well. So, by the rule fixed at 15:20, nothing is fitted a third time: the table carries the odds from the test
  stars, and its notes give the found rates beside them.
- **The thirds split a tie** (Fable, `review-step2-tests23-1221.md`): many `joint` odds sit at the 0.97 cap, and `verdict` breaks the tie by row order, so "0.756" and "1.000" above are an accident of it (all five misses at the cap fell in the
  middle third). The verdict stands: the bottom third fails in any order, and so does the middle third of the odds from the test stars (0.756 to 0.867 against 0.945); the frozen odds' middle third wouldn't have failed at the kindest
  order (0.844 against 0.919). Said without the tie, by the table's odds: the 73 `joint` answers at the cap were right 68 times (93.2%, within 5 points), the 62 below it said 0.48 and found 0.26; all 135 said 0.745, found 0.622 (frozen
  odds: 62 at the cap, 57 right). The five misses at the cap are ASAS-SN stars at 3, 4, 3, 1/4 and 2/3 of its period, where Gaia couldn't say, so not excusable; not looked at folded. These are the found rates for the table's notes.
- **Where** (a reading): the 26 `joint` answers without a ZTF search (fewer than 60 ZTF readings) said 0.533 and found 0.231; with one, where Gaia couldn't say (74) said 0.806 and found 0.716, where Gaia said no (31) 0.757 and 0.677,
  and the four with Gaia's yes (long periods) all right (frozen odds). By the table's odds the 109 with a ZTF search said 0.803 and found 0.716, 3.5 standard errors short (Fable): outside OGLE's sky the shortfall isn't only Gaia-only
  answers (26: 0.50 and 0.23), so the first test's comfort (93% of the stars to solve have ZTF readings) doesn't carry here. TESS, whose periods are good to 0.3%, shows what ASAS-SN shows (`joint` said 0.711, found 0.600 of 50; ASAS-SN 0.753 and 0.620 of 79; odds from the test stars), so the shortfall isn't mainly the lists' own errors, though
  a `joint` disagreement can't be excused (rule (b) needs Gaia's yes) and the lists are wrong beyond a factor of two about 3% of the time (the look above).
- **The row fixed in advance:** `joint` answers under 0.5 d: 8, said 0.246 (frozen) and 0.379 (from the test stars), found 1 right up to two and none right. Not the modesty expected; too few to say more.
- P(right), not judged: said 0.857, found 0.703; `witness` 0.912 and 0.759, on TESS's stars (half the period for one star in ten) 0.795.

## The third test, `agree`: scored 12-21 16:52 (`logs2/test-agree.txt`; the odds from the test stars beside it, `logs2/refit-agree.txt`). HOLDS, both odds
- 300 stars: 172 `witness`, 127 `joint`, 1 without an answer (too few readings). None excused: the 32 that differ from OGLE by more than two are all `joint`, and none passes the rule.
- Gaia's yes: all 172 right up to two (shown, not judged on this set).
- **Stated and found, shortfalls only, P(right) judged too: holds.** Frozen odds: over all P(up to two) said 0.866, found 0.893; `joint` thirds said 0.382, 0.815, 0.944, found 0.395, 0.857, 1.000; P(right) over all 0.732 and 0.753, `witness` 0.891
  and 0.872. The odds from the test stars (shown): `joint` thirds said 0.277, 0.819, 0.962, found 0.349, 0.905, 1.000; P(right) over all 0.747 and 0.753, `witness` 0.882 and 0.872.
- So for stars like these, about one in seven of the stars to solve (listed with a period Gaia had right after all), the method gives that period back up to two 89% of the time, and never moved a `witness` star off it (exactly right:
  150 of 172 `witness`, 75 of 127 `joint`). 72 of its 127 `joint` answers had no ZTF search, and the odds held there anyway.

## The three tests together (12-21 16:52)
- **Gaia's yes (route `witness`):** 0.98 held each time: 99.2% in OGLE's sky (raw 98.1%), 98.5% outside it by the rule (raw 96.1%, under the mark; by eye two to five wrong of 544), 100% of 172 on `agree`.
- **Route `joint`:** the frozen odds failed in OGLE's sky, the odds from the test stars replace them as fixed, and both were too high outside OGLE's sky for the lower two thirds of its few, bright `joint` stars. The table carries the odds from the test
  stars, with the second test's found rates beside them in its notes (at the cap 93%, below it 0.48 said and 0.26 found), and the coverage split said with them: Gaia-only answers worst, but outside OGLE's sky those with a ZTF search
  short too (0.803 and 0.716). No test reaches the faint stars off the plane, about three quarters of the stars to solve.

## Ephemerides: period errors and eclipse times for the table (written 12-21 19:46, after the three tests; revised 20:12 on Fable's review; not part of the frozen search)
Observers need a period's error and the times of the eclipses. `step2_ephem.py` gives each answered star: the period and its error; the times of the deeper eclipse and of the other just after it (BJD
in TDB), each with its error, at the whole cycle nearest the one where the deeper eclipse's error and the period's are uncorrelated (|r| left by the rounding: median 0.001, at most 0.32 in the
development stars), so that errors carried forward add in quadrature; the other eclipse's phase after the deeper; both depths and whether they are alike within 3 errors (184 of 592 development
stars are: there "the deeper" is a coin toss, and OGLE's I band often names the other one). The scored orbit is where it starts, and it moves the period by well under one cycle over the span, so
no scored relation can change. The errors are for a period that is right; whether it is right is the odds' business.
- **How:** Gaia's and ZTF's readings on one clock: Gaia's TCB to TDB (about -20 s); ZTF's heliocentric UTC times + TT - UTC (69.184 s) + the Sun's offset from the barycentre (up to 4 s; start or
  middle of the 30 s exposure left open). The scored orbit fitted again by Levenberg-Marquardt: the frequency, the first dip's place, the second's when its depth is 3 errors or it is the deeper,
  the four amplitudes; the widths held; each group of readings about its own level. A dip with fewer than three readings within two widths of its centre, before or after the fit, or deeper than
  4 mag, is left out (depth nought, place the search's): Fable's review found 9 of 595 development rows with a "depth" over 5 mag, up to 3e18, all Gaia-only `joint` fits with a dip no reading sits in,
  and such a depth could decide which eclipse is the deeper. Now the deepest is 2.3 mag; flags: 560 ok, 31 one dip unseen, 5 poor (time unknown to a twentieth of a cycle, or the cycle count over the
  span), 4 no dip seen. Errors from the curvature, times the misfit per degree of freedom where that is over one.
- **The clock** (`step2_ephem_check.py clock`): SNAD's `mjd` is heliocentric already, as newp.py says. On 80 sharp eclipses of the development stars the readings fit best as they come (summed misfit 75,466),
  worse with the light time to the barycentre added (76,340) or taken away (76,494). One run with it added (I had misread the column's name) made every check worse. OGLE's times are HJD in UTC
  (the usual reading; the data favour it at 1.4 sigma, Fable): put on the same clock, OGLE's eclipse times and mine differ by a median 0.01 minutes.
- **The fit's own errors are too small** (development stars, G 12.5 and fainter; `read known`): ZTF's first and second halves fitted apart, median |z| 0.89 (0.67 if honest), 6.7% beyond 3; Gaia's and
  ZTF's together against ZTF's alone (nested, the difference's variance the second's less the first's), 0.96, 8.4% beyond 3.
- **The error model** (`errors`, `step2/ephem-errors.json`): the frequency's error sqrt((k s)^2 + (a/T)^2), s the fit's and T the span, k = 1.583, a = 9.27e-4 cycles, by likelihood of the 357 stars whose
  halves both see the deeper dip; an eclipse time's sqrt((k s)^2 + (20 s)^2), the 20 s for the clocks and the exposure. Halves then: median |z| 0.53, 5.0% beyond 2, 1.1% beyond 3.
  - What it is, from Fable's review (`review-ephem-1221.md`): the halves are a core and a tail, four stars in five at 1.13 times the fit's error and one in five at 3.1 (thirty units of likelihood
    better than one k with a floor), and nothing tried says which stars are in the tail (magnitude, period, misfit, depth, width, readings, route). One generous number is kept for people planning
    observations: for most stars the period's error is about 0.7 of the stated one, for one in five about twice it.
  - The floor isn't measured: a is 4e-4 to 1.2e-3 (68%) from halves and nought from thirds, and the data can't tell a/T from a floor that doesn't shrink with the span. a/T is an assumption; it
    matters for the best-measured tenth, where a constant floor would be about 2.7 times larger.
  - A floor of a times the period on eclipse times (in the first version) is gone: ZTF's own parts reject it (likelihood worse by 22.5 at the halves' junction) and it doubled the time errors of
    the best half of the table to cover about three stars in a hundred.
- **The observer's question, needing no truth** (`read known`): one part of ZTF's readings, its ephemeris carried to the next part's eclipse, with the error model on both: halves (1.04 spans) median
  |z| 0.48, 3.6% beyond 2, 0.6% beyond 3, median miss 10 minutes; first third to last (2.09 spans) 0.49, 4.3%, 1.2%, 25 minutes. The table's stars will be carried about 0.75 of their span to 2027.
  What it can't see: real period changes over ten years where the parts span two or three. Gaia's years against ZTF alone, nested, with k: 0.61, 3.6% beyond 3.
- **Against OGLE, on development stars:** OGLE's listed periods differ from mine by 5.9e-6 (median, relative), 1.49 of the error with k and a, 31% beyond 3, in the bulge as in the disk. Its listing is coarser
  than its readings: OGLE-IV's own I readings (`ogle known 60 2231`: 60 stars right up to two by OGLE's listing; a median 202 readings over 4,048 days), fitted by this code from my orbit and from OGLE's
  listed period, the lower misfit kept (from the listing for 31, the two answers more than 0.2 errors apart for 5): periods median |z| 0.55, 8.3% beyond 2, 6.7% beyond 3; times 0.60, 11.7%, 5.0%.
  By route: `witness` 2.8% beyond 3 in both, `joint` 12.5% and 8.3%: the tail is mostly `joint`'s (Fable found the same on 116 stars). Against OGLE's listed periods themselves: 1.94, 38% beyond 3.
  This check can hardly measure the errors' size: half of each z's variance is OGLE's side, and halving my errors moves the median |z| only from 0.51 to 0.66 (Fable). It measures the tail.
- **The test** (rule fixed 12-21 19:46, reporting revised 20:12 on the review, before any test star's OGLE readings were fetched): `step2_ephem_check.py ogle test 250 2241`: 250 test stars drawn at
  random of those right up to two by OGLE's listing, G 12.5 and fainter; OGLE-IV's readings fitted from my orbit and from OGLE's listing, the lower misfit kept; z for periods and for eclipse times as
  above. Run once. What it finds goes into the table's notes as the errors' calibration, whatever it is, beside the development figures and the observer's check: median |z| and shares beyond 2 and 3,
  over all, by route, where my error is the larger and where OGLE's is, and by OGLE's relation. The errors change only if a median |z| (periods or times) is above 0.85, which needs errors more than
  about twice too small: that kind is then multiplied by the median over 0.674, and the notes say so.
- **The test, scored 12-21 20:19** (`runs/sky/logs2/test-ephem.txt`, `step2/ogle-check-test.parquet`; frozen files checked first): all 250 fitted (a median 234 OGLE-IV readings over 3,718 days); the
  better fit came from OGLE's listing for 107, the two starts more than 0.2 errors apart for 13. **Periods: median |z| 0.61, 8.8% beyond 2, 3.2% beyond 3. Eclipse times: 0.61, 8.4%, 4.4%.** By route:
  `witness` (155) periods 1.9% beyond 3, times 3.9%; `joint` (95) 5.3% and 5.3%. Where my error is the larger (143): 3.5% and 4.9%; where OGLE's is (107): 2.8% and 3.7%. By OGLE's relation:
  as listed (216) 3.2% and 3.2%; mine half OGLE's (20) 0% and 5%; mine twice OGLE's (14) 7.1% and 21.4% (3 of 14 times). Clocks: median offset -0.01 minutes. Against OGLE's listed periods themselves:
  1.41, 23.6% beyond 3. **By the rule the errors stay as they are** (both medians under 0.85). What the table's notes say: the errors are right for the typical star and the tail is heavier than a
  bell's, about one star in 25 to 30 off by more than three errors, `joint` more than `witness`; on the development stars the same (6.7% and 5.0% beyond 3 of 60), and the observer's check 1.2%.
- **On the table's own stars**, once they're through: the halves and the observer's check (first third to last) with the error model, as looks (no truth needed), in the notes beside the test.

## What could go wrong
- A neighbour's eclipses: ZTF's stars are 2 arcsec wide. Outside the plane rare; Gaia's witness catches it, since Gaia separates them.
- Periods near one day and its simple fractions, where ZTF sees one part of the cycle only: flagged, and only believed if Gaia's readings fill the gap.
  - **How, fixed 12-27 23:07, before any gap was looked at** (the search and odds are frozen and don't use it): from the readings rather than the period's value. `step2_gaps.py`: `gap_ztf`,
    the longest stretch of the found cycle with no ZTF reading, and `gap_both`, the same with Gaia's readings (G, BP, RP) added. A stretch over 0.1 of the cycle could hold an eclipse. The table carries
    both, and the page says: where `gap_ztf` is over 0.1, believe the answer only if `gap_both` is under 0.1. Then, as a look and not a test (the tests' truth has been seen, though never by gap):
    the scored stars of the three tests split the same way, right up to two in each part.
  - **What it found, 12-27 23:08** (`step2_gaps.py look`, `logs2/gaps-look.txt`): the rule doesn't sort them. Where ZTF leaves a gap over 0.1, nearly every answer is `joint` from a star ZTF saw
    fewer than 60 times; test 1's were right up to two 50% of the time where Gaia's readings fill the gap (283, said 58%) and 47% where they don't (156, said 57%); outside OGLE's sky 4 of 19 and
    1 of 6 (said 56% and 43%); `agree` 66% of 41 and 56% of 32. `witness` answers with a gap: 7 in all, 6 right. In the table: 2,163 answers with `gap_ztf` over 0.1, 1,922 of them from stars ZTF saw
    fewer than 60 times; of the 25,916 it saw well, 241, with Gaia's readings filling all but 6. So the page gives both columns and says what the look found instead of the rule: a `joint` answer
    with `gap_ztf` over 0.1 is weaker than its odds (much weaker outside OGLE's sky), whatever `gap_both` says. Corrected 12-27 23:40 on Fable's review: that was against the
    odds fixed beforehand; by the table's odds test 1's gap answers were right as said (51% and 49% said, 50% and 47% found), and the 25 outside OGLE's sky are all stars ZTF saw
    fewer than 60 times, so the page says the gaps show no weakness of their own and gives the near-day flag instead.
- Confidence learned in the plane, used outside it: the second test looks for that.
- Spotted stars and pulsators among the 10% that aren't binaries: a dip pair that alternates in depth says binary; a smooth wave doesn't. Give P(binary) again from what ZTF shows, or say it wasn't.
