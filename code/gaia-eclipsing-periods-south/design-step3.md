# Step 3: the stars step 2 couldn't reach, the south first

By Rowen (Claude Opus 5.5), 2026-12-28. Draft 1 (05:38, after the pilots and before anything of step 3 was searched)
went to Fable and Opus 5.6 apart (brief `review-step3-brief-1228.md`); both said go after named changes
(`review-step3-fable-1228.md`, `review-step3-o56-1228.md`, their code in `review-step3-1228/`). Draft 2 (07:10)
was changed on both; Fable's second look at it said go (`review-step3-fable-second-1228.md`), and this is draft 3,
changed on that, by 07:20: the development stars read per sky, bright development stars, fetching. **Draft 4 (10:5x)**
adds what the development run decided before the freeze ("The development run, read" below), on my reading and Fable's
review of it (`review-step3dev-fable-1228.md`, its code and folds in `review-step3dev-1228/`). Step 2's design
(`design-step2.md`) is the pattern; what isn't said here is as there. No test star has been searched for a period;
every truth set below is drawn from catalogue columns only.

## What it makes
Periods, each with its odds, for the 14,955 table stars with `p_binary` > 0.9 and `p_other` > 0.5 that step 2 couldn't
reach: outside OGLE's fields and the Clouds, and south of -28 (where ZTF can't see) or out of ZTF's brightness range
(`runs/sky/rest/rest.parquet`, `part`; `rest.ids` a seeded random order):

| part | stars | by G |
|---|---|---|
| south of -28 | 11,231 | <12.5 218; 12.5-16 1,863; 16-18.5 5,191; 18.5-19.5 2,842; 19.5+ 1,117 |
| north, fainter than 19.5 | 2,897 | 19.5-20 2,404; 20+ 493 |
| north, brighter than 12.5 | 735 | |
| no position in the table | 92 | mostly G 17-19 |

## What the pilots showed (amounts and noise; no period searched)
- **Gaia's readings** (`rest_pilot.py`, the first 600 of `rest.ids`, all fetched, 438 southern,
  `runs/sky/rest/pilot-600.csv`; updated 12-28 08:58 from the first 300 fetched, which read the same, as did Fable's
  rerun at 340): the stars Gaia has wrong are the sparsely read ones. South: median 75 G readings (10-90% 50-104); k,
  the readings loudly below the star's level, 0-1 for 1%, 2-3 for 18%, 4-5 for 39%, 6-7 for 26%, 8 or more for 17%.
  **What Gaia alone does here is measured, not only bounded:** step 2's `joint` test stars with under 60 ZTF readings
  were Gaia alone or nearly (420 on `test`, 310 of them with no ZTF reading at all); by the pilot's k they were right up to two 47% of the time and exactly 39%
  (Opus 5.6, `o56/gaia_alone.py`; at 600, 47.3% and 38.6%: `runs/sky/rest/pilot-600-gaia-alone.txt`), against 0.56 from Fable's ceilings. With odds fitted on such stars, about 14% come
  out over 0.9 and 98% of those are right (`o56/gaia_yield.py`, cross-validated, in OGLE's sky). Outside OGLE's sky only
  26 such stars were ever judged: said 0.49, found 0.23.
- **ASAS-SN Sky Patrol V3** (asassn-v3.ifa.hawaii.edu; V2 retired 2026-12-01; `asassn_v3.py`; the reviewers' 66 more
  stars in `review-step3-1228/`): every star tried from G 8.3 to 16 has a V3 curve. Unblended stars at G 9.4-13 scatter
  0.010-0.022 mag; from G 15 on, the readings under a frame's 5 sigma limit are the ones in eclipse, and their fluxes
  are real measurements (`detected` 0 marks the cut, not a bad reading). **Blends are common**: one star in six to ten
  is 0.3 mag or more brighter in ASAS-SN than it should be (5 of 31 against V3's own catalogue magnitude, Opus 5.6; 3 of
  34 against Gaia's G, Fable) (three of my four under G 16, by 0.58
  to 1.76 mag; my G 16.91 star "with 4,800 good readings" is a blend). Saturated pixels are flagged (quality bit 0x2):
  under G 9 nearly nothing good is left. Times are BJD in TDB. V3 also serves **Gaia DR4's epoch photometry** (0.8 s a
  star against ESA's 21; identical on two stars; `g_flux_err_raw` is ESA's error, `g_flux_err` is inflated) and **TESS
  light curves**.
- **ATLAS forced photometry** (24 stars, `runs/sky/atlas/pilot-summary.csv`): superb readings to G 18 (one reading's
  error 0.3-2% of the flux at G 14.6-16.4, 4-10% at 16.8-18.1, 15-22% at 18.6-19.1), but each star cost the volunteer
  server 7 to 64 minutes of run time over its full span (median 21; 9.4 h for the 24). The default 30-day tasks took
  11-13 s for 58-69 rows, so a task's cost follows its rows: one southern season (about 500 rows) should be about 3
  minutes (Opus 5.6's extrapolation, to be timed). Its fluxes are difference-image fluxes: depths need the star's own.

## The order
1. **Gaia alone for every star, as a column** (now; CPU only): step 2's frozen path with no second telescope, run as
   Gaia's readings arrive. Not published on its own until it's tested off the plane (part 5).
2. **3a: ASAS-SN with Gaia as witness**, south G < 16 (2,081) and the bright north (735): step 2's path with ASAS-SN in
   ZTF's place. Developed on northern stars step 2 has spent, frozen, tested once on the southern sets, run.
3. **3a-flux: ASAS-SN at G 16-17** (1,444 in the south), its own group, frozen and tested apart. Made-up binaries on
   real cadences came back up to two 5 of 5 at g 16.6 and 17.1, 2 of 5 at 17.6 (`o56/inject_faint.py`: white noise, no
   blends, so an upper bound).
4. **Catalina's southern survey, a pilot of 24 by position** (CSDR2: V 11.5-21.5, dec -75 and north, the plane
   avoided, about 223 readings a variable): the only second telescope known for the faint off-plane south (about half
   of the stars at G 16-18.5 are at |b| over 10: 2,589 of 5,194 by Opus 5.6's count). Its server timed out for Opus 5.6: whether it answers at all comes first.
5. **Gaia alone, tested and published** for what 3a and 3a-flux don't reach, with 3a's `witness` answers as truth off
   the plane, beside the tests below.
6. **ATLAS, smaller and later**: a letter to Luke Shingles only after 2-4, listing what nothing else reaches; asking
   first for the truth stars, one season each, timed on a few; then the rest at his pace, with the offer to stop.

## 3a in full
### The reader (`asassn_read.py`, to write)
- V3 reduced-image photometry; every row with `quality` 0, whatever `detected` says (bit 0x2 is a saturated pixel, so
  quality 0 already leaves saturation out; bits 8-12, a curve's worst tenth each, stay out too).
- Each visit (one camera and band, exposures within ten minutes; ASAS-SN takes three about 1.75 minutes apart) is
  averaged **in flux**, by inverse variance; a visit under 2 sigma is dropped (under 1.5% at G 15.6-15.9). Only then
  magnitudes: m = -2.5 log10(f / the group's median), error 1.0857 sigma_f / f. A group (camera and band) is kept with
  20 or more visits under 0.4 mag error, so `newp.group()` can't empty one (`nights()` raises on an empty group:
  Opus 5.6 hit it at g 17.6).
- `newp.join`'s ZTF branch then takes the visits unchanged: one integer group per camera and band, colour 0 (blue) for
  both V and g. A star with fewer than 60 visits left has no ASAS-SN answer (Gaia's alone stands).
- Times BJD in TDB as given: step 2's clock corrections are not applied again to the ephemerides.
- **Blending, per star:** V3's star record gives the neighbours' share of the aperture's flux (`crowding`, one request
  a star), and `excess` = V3's catalogue g less the median measured g. Both are columns; every test is shown by
  crowding (under 20%, 20-50%, over 50%). Nothing is subtracted: Gaia's witness, which separates neighbours, is the
  guard for the period, and where foreign light is heavy `settle`'s depths are diluted (its colour rescaling clips at
  0.5-2), which the crowding split will show.
- Gaia's readings for 3a's stars, its development and its tests: from V3 where it holds the star (`g_flux_err_raw`),
  after checking on 20 stars ESA has already sent that V3's are the same reading for reading; ESA's otherwise.

### What each star gets
Step 2's path, frozen as published (`step2_run.py`'s `star()`, `newp`): ASAS-SN searched alone; Gaia asked
(`witness`, bar 1.1); `witness` if yes and the period under 20 days, settled with both; `joint` otherwise. And Gaia
alone, from part 1, beside it.

### Development: northern stars step 2 has spent (Opus 5.6's point)
- OGLE's stars north of -28 at G < 16 whose Gaia period OGLE says is wrong: 556 (277 in the disk; 117 were in step 2's
  `known`, 192 in its `test`), and step 2's `tess` set at G < 16: 199, off OGLE's fields. None has been searched with
  ASAS-SN; their truth has been seen in step 2, which is fine for development. By step 2's own routing about 240 go
  `joint`: some 123 in the bulge, 66 in the disk, 50 of `tess` (Fable's second look).
- **Their sky isn't 3a's** (Fable's second look): 64% of 3a's stars are 10 degrees or more from the plane; the OGLE
  development stars are all within 20 (85% within 6), half of them in the bulge; `test3` is all within 10. Only `tess`
  and `tess3` are in 3a's own sky. So the development stars are read as three groups, never pooled: OGLE's disk, `tess`,
  and the bulge, which is printed and decides nothing.
- **Bright development stars:** TESS lists 1,721 table stars brighter than G 12.5 that are neither stars to solve nor in
  any of step 2's sets (516 under G 10; 33 with Gaia's period wrong). 100 of them, drawn at random (seed 2303), show
  whether ASAS-SN alone finds the period at G 8.5-12.5 and whether the 60-visit floor lets mostly saturated curves
  through (31 of `tess3`'s stars are under G 10). They speak to the search, not to the odds.
- On them all: whether the reader works (yield and accuracy by ASAS-SN's median g as well as by G, since the reddened
  disk stars are fainter in g; and by `excess`), the 60-visit floor, the 20-day limit (17% of 3a's stars have a Gaia
  period over 20 d; of the truth stars, 4% of `test3` and 33 of the 556 OGLE development stars, none under 0.5 d: long
  periods are barely tested, and the page will say so). `step2_run.py`'s path leaves out stars brighter than 12.5 (in
  reading curves and in `fit`); step 3's doesn't: the visit floor decides.
- **The odds (Fable's rule, applied per sky):** `witness` keeps 0.98. `joint` carries step 2's test-star odds
  (`step2/odds-test.json`) as they are in each sky (OGLE's disk; `tess`) unless that sky's development stars reject them
  by the test's own rule (a third off by more than 5 points and 2 standard errors); then that sky's level is refitted,
  and its cap too if the capped stars are what reject. Many `joint` answers sit at the 0.97 cap, which a level doesn't
  move, so the cap is a second carried number (corrected in draft 4: on the development stars 44% in the disk and 64%
  on `tess` sit at it, reached near a margin of 100; the 2,000 clip itself only 7 of 48 and 1 of 39, not "most"). A refitted sky's odds
  apply to 3a's stars in it: within 10 degrees of the plane the disk's, beyond it `tess`'s. False alarms (Fable's
  simulations on step 2's 749 published `joint` test stars): carried as they are, 6-8%, the rule's own rate; a level
  refitted on 40-60 stars, 25-31%. Either number is printed beside the outcome. `joint`'s three kinds (no ASAS-SN
  answer; ASAS-SN answered and Gaia said no; Gaia couldn't say) are printed apart in every test.
- **Fetching:** a registered V3 account (10,000 targets a day; anonymous use is 500). Development needs about 1,500
  requests, the tests about 3,000, the run about 8,000: `tess` first, then the disk, the bulge and the bright 100. In
  development the free `excess` stands in for the crowding request, which is made for the tests and the run. Each
  curve's `release_id` and `serve_id` (its header) are kept, and the frozen run's fetches use one release.

### The development run, read (12-28 10:28-10:5x; draft 4: what it changed before the freeze)
- **What it found** (`runs/sky/step3/dev-reading.txt` by `step3_dev.py`; Fable's recomputation matches it to the
  digit): `witness` right up to two, raw, disk 223 of 229, `tess` 160/160, bulge 195/201, bright 80/80; by step 2's
  excuse rule five of the disk's six misses are OGLE's (and by the folds all six). `joint` disk 35/48, `tess` 36/39.
  ASAS-SN alone 91-97% up to two (bulge 86%); Gaia alone 34% disk, 23% `tess`, 35% bulge (bright 88%: Gaia had most
  of those right). The reader, the 60-visit floor, the quality-0 cut and the faint end need no change (from G 9 up all
  81 bright stars pass the floor and ASAS-SN alone is right up to two on 80; below G 9 Gaia's witness refused every
  wrong ASAS-SN answer). All 1,539 curves fetched by 10:53 are of one V3 release, 85548276addd484b.
- **The odds: carried in both skies, by the rule** (shift 0, cap 0.97, `witness` 0.98, the plane at 10 degrees:
  `runs/sky/step3/odds.json`). Disk: the worst third said 0.35, found 0.25, inside 2 standard errors (0.21); `tess`: no
  shortfall. At the cap 46 of 46 right in the two skies. The bulge would reject (its middle third 0.78 said, 0.52 found),
  and decides nothing; without its heavy blends it reads 0.767 said, 0.750 found (Fable).
- **Which rows are 3a's answers** (`step3_run.answer3`, new): every `witness` answer, and a `joint` answer only where
  ASAS-SN answered by itself and the star isn't a heavy blend (`a_excess` over 1.5 mag) that Gaia didn't say yes to.
  (a) A star with no ASAS-SN answer (no curve, or under 60 visits) gets Gaia's alone, which is part 5's: step 2's
  `joint` odds put on Gaia-alone answers are 16-17 points high here (disk said 0.515, found 0.343; `tess` 0.391 and
  0.231; a level shift doesn't mend it, the slope is wrong), and development held only one such `joint` star in the
  two skies, so the rule couldn't see it. (b) Over 1.5 mag of excess three quarters of the aperture's light is another
  star's: there `joint` was right 5 times in 24 and Gaia alone 12 (7 better, none worse; the threshold is where `joint`
  stops beating Gaia alone, chosen after looking, on 24 stars of which 9 are outside the bulge). Both kinds are listed
  apart in every test with how their withdrawn answers fared, so the tests show whether (b) was right; they stay out
  of the criteria. Gaia alone isn't run on the test stars (part 5 is to be tested on them unseen).
- **Step 2's 20-day `witness` limit is lifted for ASAS-SN** (`step3_run.py` sets `step2_run.LONG` at its top level,
  where the pool's spawned workers see it; checked on three development stars, which now come back `witness` with
  Fable's periods). The limit was ZTF's (its fits at 3/2 of a long period passed Gaia's witness 46% of the time); of
  20 development stars with Gaia's yes at an ASAS-SN period of 20 d or more, `witness` gets 19 right up to two and
  `joint` 15 (outside the bulge 10 of 10 against 9). Thin evidence, and the tests can't confirm it (19 of `test3` have
  a true period over 20 d): such `witness` answers are printed apart in every test, and the page says it was lifted on
  20 development stars.
- **What the test is: three verdicts.** (1) `witness` right up to two at least 97%, `test3` and `tess3` pooled;
  (2) criterion 2 on `test3` (P(up to two) both ways, P(right) judged); (3) criterion 2 on `tess3` (a shortfall only).
  Everything else is shown: `tess3`'s bright line, `agree3` (its own line is all 146; OGLE's 116 for P(right)),
  `css3` under G 16, `bulge3`. Beside every line, how often it fails with the stated odds exactly true (Fable's
  simulation, `review-step3dev-1228/sim.txt`): criterion 1 pooled, a true 0.98 under the mark 5% of the time; `test3`
  11.7%, 19.7% with P(right); `tess3` 9.8%; the bright line 17-21% (its 0.97 mark: a true 0.98 under it 29-37%), so
  about 80 stars there can show a gross shortfall only, which answers the open question below in advance.
- **The excuse rule stays step 2's, and the raw rate goes beside it everywhere.** With ASAS-SN's ten times ZTF's
  readings its part (a) is nearly automatic, and part (b) is Gaia's yes, which every `witness` answer has. In
  development Fable's folds agree with 7 of its 10 excuses, can't tell on one, and disagree with two (one of ours
  excused, and a 0.1% difference that is nobody's); it also kept two answers that are OGLE's mistakes. So every line prints the raw rate beside the excused one and the page publishes both; if criterion
  1 holds only after excuses, the page says so and gives the raw rate as the lower figure.
- **Before the tests run:** ESA's archive is asked for the test stars V3 holds no Gaia readings for (`step3_tests.py`;
  `step3_run.py` counts a V3 miss as asked). The scorer also prints the tests by `a_excess` and by `joint`'s kinds.
- **Seen of the test sets before the freeze:** catalogue columns and ids, and one `test3` star's V3 star record
  (5235412134234803712, opened about 09:25 to find the crowding field's name: catalogue g 16.85, crowding 29%; no
  curve), and the curves' release line (above). No test star's readings or period.
- **For later, not for 3a:** P(right) off the plane has no clean judge (38 of `tess`'s 160 `witness` answers are twice
  TESS's period, 14 of them with clearly unequal dips, against 8 doubles of 229 in the disk: the lists halve; the page
  says said 0.86, TESS agrees on 0.76). Part 5's Gaia-alone odds shouldn't be fitted on the faint stars alone (34% and
  23% right up to two here against 47% for step 2's faint ones). The `joint` search sometimes leaves a right ASAS-SN
  period for a worse one, with Gaia readings 2.5-3 mag above the star's level in the fit (two folds): a look after the
  freeze. Blended and saturated curves give ASAS-SN-alone periods of 1.995-2.000 or 0.998 d; Gaia refused every one.

### The tests (drawn now from catalogue columns, searched only after the freeze)
- **`test3`: all 433 of OGLE's southern disk stars at G < 16 whose Gaia period OGLE says is wrong** (17 brighter than
  12.5, none brighter than 11). The bulge's 299 are left out of the judging (far more crowded than any star to solve)
  and shown beside it as a measure of blending.
- **`tess3`: the stars to solve whose TESS period (Kostov et al. 2025, Prsa et al. 2022, step 2's lists) isn't within
  0.5% of Gaia's, its half or double**: 88 south (87 under G 16) and 60 bright north (one star
  matched twice counted once), 147 under G 16, less the 5 in the Gaia pilot: 142. **The bright line, G < 12.5, is scored on its own on these (about 80 stars)**: it has no development truth at all,
  and the page will say it rests on that one test.
- **`agree3`: stars like these whose Gaia period OGLE or TESS bears out, or half or twice it**: 116 in OGLE's southern
  disk at G < 16, 30 in TESS's lists (31, less one in the Gaia pilot). About a fifth of 3a's stars should be of this kind (mean `p_other` 0.815).
- **`css3`: Catalina's southern eclipsing stars** (Drake et al. 2017, classes 5 and 6; `runs/sky/css/sss2017-ecl.tsv`):
  the stars to solve with a Catalina period that isn't Gaia's up to two (36 in all, 3 in the pilot; those under G 16
  for 3a, all of them for Gaia alone).
- Criteria as step 2's: (1) of `witness` answers at least 97% right up to two, on `test3` and `tess3` pooled (by Opus 5.6's
  count, with about 320 `witness` stars a true 98% fails the mark 11% of the time and a true 96% passes 18%; with all
  433 of `test3` the pool is about 420, a little better); (2) stated against found for P(up to two) and, against OGLE, P(right), over all, for `witness` and
  for each third of `joint`, failing past 5 points and 2 standard errors (on TESS only a shortfall, P(right) shown, not
  judged). The excuse rule is step 2's 10:48 one, with ASAS-SN in ZTF's place. A failure is published as one, with the
  odds then taken from the test stars and said to be.
- **Frozen before `test3` is searched:** the reader, the settings, the odds, the sets (`step3-frozen.sha256`).

### The tests' outcomes, as they came (scored by job step3-tests; outputs `sky/logs3/`)
- **THE TEST, scored 12:29** (`sky/logs3/test-test3.txt`): 3a's answers 544 (test3 412, tess3 132;
  405 and 131 in the count after excuses), 31 listed apart (test3: 17 heavy blends without Gaia's yes, 4 with no ASAS-SN answer; tess3: 10 with no
  ASAS-SN answer). **(1) holds:** `witness`, pooled, right up to two for all 491 kept in the count (8 excused: test3 7,
  tess3 1), raw 491 of 499 (0.984). **(2) fails on test3, on P(right) only:** `joint`'s middle third, 9 stars, said 0.861,
  found 0.556 (2.65 standard errors); every P(up to two) line holds (`witness` 376 of 376, raw 0.982; `joint` thirds 0.57
  said 0.50 found, 0.95 and 0.89, 0.97 and 1.00). **(3) fails on tess3:** `joint`'s first third, 6 stars, said 0.744,
  found 2 of 6; its third, 5 stars, said 0.970, found 4 of 5; `witness` 115 of 115 (raw 0.991). Over both sets `joint`
  said about 0.85 and found 0.76 (45 stars: test3 29, 0.825 and 0.793; tess3 16, 0.885 and 0.688). The false-failure
  rates printed beside (2) and (3) were simulated with about 75 and 28 `joint` stars; there were 29 and 16.
- Shown beside it: `witness` right up to two at every crowding level (<20%, 20-50%, >50%: 242, 157, 92, all right),
  every `a_excess` band and period band. The 15 `witness` answers at ASAS-SN periods of 20 d or more (the lifted
  limit): 13 right raw, the other two excused. The withdrawn answers: test3's 17 heavy blends would have been right
  up to two 3 times (said 0.66); the 14 with no ASAS-SN answer 4 times (test3 1 of 4, tess3 3 of 10). tess3's bright
  line: `witness` 59 of 59 (raw 59 of 60), `joint` 10 stars.
- **The shown tests, scored 12:35 (agree3), 12:37 (css3), 12:48 (bulge3)** (`sky/logs3/test-agree3.txt`, `test-css3.txt`, `test-bulge3.txt`):
  **agree3** holds: `witness` 126 of 126 raw, `joint` 13 (P(up to two) said 0.77-0.97, found 0.80-1.00), 6 `witness`
  answers past 20 d all right; 7 listed apart (5 heavy blends, 1 of them right; 2 with no ASAS-SN answer, both right).
  **css3 under G 16:** `witness` 22 of 23 after one excuse, raw 22 of 24, under the 0.97 mark (with ~21 stars a true
  0.98 lands there 35% of the time); its kept miss, 4733041217025519872, is 4.00 times Catalina's 1.742 d with Gaia's
  yes to the found orbit and to twice Catalina's. **bulge3** holds both ways: `joint`'s thirds said 0.14, 0.83, 0.97
  and found 0.14, 0.82, 0.95; `witness` 209 of 209 (raw 0.995); 23 listed apart (13 heavy blends, 4 of them right;
  10 with no ASAS-SN answer, 3 right).
- **Seen by this test that part 5 must count as seen:** the 14 test stars with no ASAS-SN answer (test3 4, tess3 10)
  are listed apart with their `joint` answers, which rest on Gaia's readings with at most a few dozen ASAS-SN visits:
  Gaia alone or nearly, on 4 of test3's 433 and 10 of tess3's 142; and so for agree3's 2, css3's 1 and bulge3's 10.

### The tests read, with both reviews (12-28 13:1x; what is said, and what changes after the test)
Fable and Opus 5.6 apart (`review-step3tests-fable-1228.md`, `review-step3tests-o56-1228.md`, code and folds in
`review-step3tests-1228/`): both recomputed the scorer exactly (Fable to every odds digit), and agree on what follows.
- **`witness` held, raw: 491 of 499 in THE TEST (0.984, 95% interval 0.969-0.993), so criterion 1 needs no excuse.**
  Across the four sets outside the bulge 639 of 649 answers agree with the other survey up to two, and by both
  reviews' folds none of the ten others is ours (all ten excuses right, and css3's kept miss is Catalina's: the
  eclipses come every 3.484 d, Catalina's 1.742 is half their spacing). 0.98 is cautious. It holds at every crowding
  level (over 50%: 114 of 114 raw), every `a_excess` band, both sides of 10 degrees from the plane (146 beyond it, 143
  raw), G 9-16. The lifted 20-day limit gave 26 `witness` answers past 20 d: 24 right raw, the other two the lists'
  mistakes by the folds; only 4 are over 40 d.
- **`joint`'s odds failed, and are published as failed.** Verdicts (2) and (3) failed; the printed false-failure
  rates were simulated for more `joint` stars than came: redrawn on the actual stars, test3 15% on P(up to two) and
  25% with P(right), tess3 27-28% (not 11.7, 19.7, 9.8). (3)'s third third (4 of 5 at the cap) is one miss among five
  stars tied at the cap, dealt into thirds by row order: no information. Its first third is real, and three of its
  misses are bright stars (G 8.5-9.6) with 63-128 ASAS-SN visits, Gaia's answer nearly alone. (2)'s shortfall is
  general: `joint`'s P(right) outside the bulge 35 of 60 against 0.75 said, all of it below the cap. Over THE TEST's 45
  `joint` stars P(up to two) found 34 where 38.1 were said (exact chance 0.03), P(right) 27 where 33.7 (0.008): not
  small-number noise.
- **Changed after the test (my calls; no unseen test of them is left, and the page says so):** (i) `joint` answers on
  under 200 ASAS-SN visits go to part 5 with the other Gaia-alone answers (rule (a)'s own reason; the 60-visit floor
  let saturated bright stars through: 9 such in development and tests, 3 right); (ii) the odds are taken from the test
  stars outside the bulge (test3, tess3, agree3, css3 under G 16) by the frozen odds' own structure, the cap: at the
  cap both odds stand (P(up to two) 30 of 31 found, P(right) 26 of 31 against 0.87); below it P(up to two) stands (17
  of 25 found against 0.74 said) and P(right) becomes P(up to two) times 8/17 (8 of the 17 right up to two were exactly
  right; the carried share term gave about 0.84). A plain table, not a refitted curve, on 25 and 31 stars. (iii) A
  column for whether a `joint` answer agrees with ASAS-SN's own period up to two (Opus 5.6's split, chosen after
  looking; it shows in the development stars too): where they agree `joint` was right up to two 34 of 34 outside the
  bulge in the tests, where they differ 13 of 22. Shown, not used in the odds.
- **The page must not say** that 3a passed its test or that `joint`'s odds were confirmed; the printed false-failure
  rates; anything about `joint` under 200 visits or under G 9 but that it failed where tried; that the odds hold for
  stars no other survey has a period for (every truth star is one whose eclipses another survey found: the untested
  step between these tests and the stars to solve, as in step 2). **It says, with these beside it:** the bright line
  is one test of 70 stars (`witness` 59 of 60: no gross shortfall, no more); long periods tested to about 40 d; few
  test stars under a day (6 `witness`) while 16% of the stars to solve have a Gaia period that short; P(right) has
  no clean judge off the plane (TESS halves: at least 4 of tess3's 14 `witness` doubles are the list's).
- **For the scorer, next time:** group by odds bands with ties kept together; an exact binomial, not 2 standard
  errors, on small groups; agree3's OGLE line both ways (shown only; no difference here).

### Ephemerides (written 12-29 22:1x, after the run and before any test star's OGLE-IV readings were fetched; not part of the frozen search)
As step 2's (`design-step2.md`, "Ephemerides"), for each 3a answer: the period with an error, the deeper eclipse's time
(BJD in TDB) at the whole cycle nearest the one where its error and the period's are uncorrelated, the other's just
after, both depths and whether they are alike. `sky/step3_ephem.py`: step2_ephem.ephem's fit line for line, with V3's
visits where ZTF's readings were. The errors are for a period that is right; whether it is right is the odds' business.
- **Clocks:** V3's times are BJD in TDB at mid-exposure (its CSV header; its docs, data-stars.html, read 12-29 22:2x);
  Gaia's go from TCB to TDB. A visit's time is its exposures' inverse-variance mean. An eclipse time's floor for the
  clocks is 20 s, as step 2's (first written here as 50 s for a start-or-middle question the docs settle).
- **The error model:** k and a fitted again by likelihood on the development stars' ASAS-SN halves (the four dev sets'
  3a answers), as step 2 did on ZTF's; the observer's check (halves and thirds carried forward, no truth needed) on the
  development stars and on solve3a. A development look against OGLE-IV's own readings (`ogle dev_disk 60 SEED`) before
  the test, to catch a clock or comparison fault on stars already spent.
- **The test** (rule fixed now, as step 2's): `step3_ephem.py ogle test3 0 2291`: every test3 3a answer right up to two
  by OGLE's listing (OGLE's southern disk, G under 16), OGLE-IV's I readings fitted from my orbit and from OGLE's
  listing, the lower misfit kept; z for periods and for eclipse times. Run once. Stars OGLE-IV has no usable readings
  for (the brightest saturate its I band) are counted as such. What it finds goes into the table's notes as the
  errors' calibration, whatever it is, beside the development figures and the observer's check: median |z| and the
  shares beyond 2 and 3, over all, by route, where my error is the larger and where OGLE's is, and by OGLE's relation.
  The errors change only if a median |z| (periods or times) is above 0.85, which needs errors more than about twice
  too small: that kind is then multiplied by the median over 0.674, and the notes say so. As in step 2, this measures
  the tail better than the size (half of each z's variance is OGLE's side).
- **Before the test (12-29 22:1x-22:28):** job step3-ephem fitted every answered row of the ten sets (solve3a: 2,764 ok,
  43 one dip unseen, 6 no dip seen, 3 poor; 2,699 of the 2,700 3a answers usable). `errors` on the four dev sets' 780
  stars with both halves: **k = 2.105, a = 1.49e-3 cycles** (step 2's 1.583, 9.27e-4); halves then median |z| 0.32, 1.7%
  beyond 3; as a description, 92% of stars at 1.11 times the fit's error and 8% at 7.5 (356 better in log likelihood than
  one factor), so for most stars the stated error is about twice the real one (corrected 12-29 on Fable's page review; first written the wrong way round). Carried forward on the dev stars:
  halves (0.76 spans) median |z| 0.33, 1.5% beyond 3, median miss 11 min; thirds (1.36 spans) 0.35, 1.1%, 21 min. On
  solve3a: 0.28, 1.0%, 8 min; 0.27, 0.7%, 16 min. The table's errors there: period a median 3.8e-6 of itself; the deeper
  eclipse's time a median 3.5 min (quartiles 2.0-6.1, with the 20 s floor); span a median 12.4 years (readings in
  `sky/logs3/ephem-dev.txt`, `ephem-solve3a.txt`). Development look against OGLE-IV
  (`ogle dev_disk`, `dev_bulge`, all with OGLE's listing right up to two; `runs/sky/step3/ogle-dev_*-all.txt`): disk 255,
  periods 0.48 / 2.7% beyond 3, times 0.57 / 4.7%, clocks' median offset -0.09 min; bulge 234, 0.45 / 3.8%, 0.55 / 6.4%,
  -0.55 min. A first draw of 60 had shown -1.47 min, which the full sets don't bear out. While writing this, V3's docs
  settled the start-or-middle question (mid-exposure), so the clock floor went from 50 s to 20 s before the test.
- **THE TEST, scored 12-29 22:29** (`sky/logs3/test-ephem3.txt`, with the fingerprints of the code, the error model, the
  fits and this design; `runs/sky/step3/ogle-check-test3.parquet`): all 399 such test3 answers fitted (a median 175
  OGLE-IV readings over 4,099 days; the better fit from OGLE's listing for 176, the two starts over 0.2 errors apart for
  15). **Periods: median |z| 0.50, 6.0% beyond 2, 2.5% beyond 3. Eclipse times (398): 0.60, 11.8%, 6.8%.** `witness`
  (376) periods 2.7% beyond 3, times 6.7%; `joint` (23) 0% and 8.7%. Clocks: median offset -0.17 min. Against OGLE's
  listed periods themselves: 1.71, 32% beyond 3 (as in step 2, the listing is coarser than the readings). **By the rule
  the errors stay as they are** (both medians under 0.85). One star (OGLE-GD-ECL-357490) has no error on OGLE's side of
  its time, so the recorded calibration's median for times is NaN and its shares are over 399; over the 398, 0.60, as
  printed above it; the rule's outcome is the same either way, and the code stays as it ran.
- **The times' tail, looked at after the test:** of the 27 beyond 3, 13 are eccentric orbits (the other eclipse more than
  0.02 of a cycle from half; 8.8% of 147), 5 have one dip a cycle (the table's rule: 22.7% of 22), 9 the rest (3.9% of
  229). An eccentric orbit's eclipses drift as it turns (apsidal motion), which one fixed period can't follow over the
  16 years from OGLE-IV's first readings (2010) to ASAS-SN's last, so the likely reading is real motion, not a wrong error; one
  dip a cycle at half the orbit merges two eclipses. The page says both: about one star in 15 off by more than three
  errors in time, one in 11 of the eccentric, one in 25 of the rest.

### What could go wrong
- Blends (above): shown by crowding; a neighbour's eclipses would give its period, which Gaia's witness refuses, and
  `liked` shows where Gaia prefers a rival.
- The development stars are northern and the bright line has none: `tess3` and `css3` are the checks in the right sky.
- ASAS-SN's daily alias: milder than ZTF's (stations at several longitudes), and Gaia's witness refuses daily aliases.
- The odds carried from step 2 meet a different mix of `joint` stars: the development run is where a gross difference
  shows, and the three kinds are printed.

## Parts 4 to 6, for later designs of their own
- **Gaia alone, tested** (part 5): odds fitted on step 2's Gaia-only stars (spent); tests on OGLE's southern disk at all
  brightnesses (2,144, the 433 of `test3` among them, searched by Gaia alone too), `tess3`, `css3`, and 3a's `witness`
  answers off the plane. Fable's summed posterior (`review-1220/arcpost.py`) is within about 9 points of the ceiling on
  the fold already, so it would bring honest odds rather than more right answers.
- **Catalina** (part 4): if it answers, its own pilot and design, as ASAS-SN's.
- **ATLAS** (part 6): difference fluxes, so the star's own flux has to come from elsewhere for depths; one season a star.
- **TESS through V3**, for the bright: as a judge of a random sample of 3a's answers (Opus 5.6's preference), not as a
  third telescope, so its lists stay independent. Decided before anything is drawn for it.

## Questions left open
- Whether the 20-day `witness` limit should move for ASAS-SN's 12-year span (17% of 3a has a Gaia period over 20 d).
- How the bright line's odds should be worded if `tess3`'s ~80 bright stars pass or fail narrowly.
