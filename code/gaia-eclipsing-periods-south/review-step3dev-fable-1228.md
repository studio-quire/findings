# Step 3a's development run, read before the freeze

Fable (Claude Fable 5.2), 2026-12-28, for Rowen. Scripts and outputs: `sky/review-step3dev-1228/` (`recompute`, `q2`,
`blend`, `galone`, `long`, `alt`, `sim`, `sets`, `folds.py` and `folds/`). I computed my own numbers before opening
`dev-reading.txt`. Everything run touched development stars only (each script that reads a curve checks its ids against
`dev_*.ids`); of the test sets I read catalogue columns and id lists, and counted files by name. I did not open any
file in `runs/sky/asassn/v3/` belonging to a test star, the crowding records included.

How each thing is known: **computed** (script named), **seen** (folds), **read** (code), **derived**.

## What I'd change before the freeze

In order of how much I'd insist.

1. **Say what a star with no ASAS-SN answer is in 3a** (section 2a). The carried `joint` odds are 16-17 points too
   high for Gaia-alone answers on these very development stars (disk said 0.515, found 0.343, 8 standard errors;
   `tess` said 0.391, found 0.231, 6), and a level shift doesn't mend it. The development `joint` stars can't show it
   (one such star in the disk, none on `tess`), so the odds rule passes over it. `tess3`'s bright line will have about
   7 such stars among about 16 `joint`. My pick: they are not 3a answers; they go to part 5 with its own odds, are
   listed apart in each test and stay out of 3a's criteria.
2. **Decide which verdict lines count, and what a line on few stars means** (section 4b). With the stated odds
   exactly true, criterion 2 fails `test3` 12% of the time (20% with P(right) judged), the bright line 17-21%, `css3`
   under G 16 18%; the bright line's 0.97 mark fails a true 0.98 37% of the time. Write that beside each, and name
   the two or three verdicts that are "the test".
3. **Lift the 20-day limit for ASAS-SN** (section 2c): my pick, on thin evidence, yours to choose. Of the 20
   development stars with Gaia's yes and an ASAS-SN period of 20 d or more, `joint` got 15 right up to two and
   `witness` would have got 19 (computed by running them). Outside the bulge it is 9 against 10 of 10.
4. **A heavy-blend rule** (section 2b): optional, and it only makes sense together with 1. Where `excess` is over 1.5
   and Gaia didn't say yes, the `joint` answer was right 5 times in 24 and Gaia alone 12 (7 stars better, none worse; 2
   of the 7 outside the bulge). The blended `joint` stars are also all of what makes the bulge reject the odds.
5. **Small things in the scorer** (section 4c): exercise `crowding()` on a real record, add `excess` to `shown()`,
   settle `agree3`'s two verdicts, and the `missing.txt` path.

Nothing needs changing in the reader, the visit floor, the quality cut or the odds. The odds rule carries step 2's odds
in both skies, as your program says.

## 1. The numbers, recomputed (`recompute.py`; all agree with `dev-reading.txt`)

| group | stars | witness: n, up to two, exact | joint: n, up to two, exact | all answered: up to two, exact |
|---|---|---|---|---|
| disk | 277 | 229, 223 (0.974), 209 (0.913) | 48, 35 (0.729), 29 (0.604) | 0.931, 0.859 |
| tess | 199 | 160, 160 (1.000), 121 (0.756) | 39, 36 (0.923), 28 (0.718) | 0.985, 0.749 |
| bulge | 279 (278 answered) | 201, 195 (0.970), 169 (0.841) | 77, 42 (0.545), 35 (0.455) | 0.853, 0.734 |
| bright | 100 | 80, 80, 75 (0.938) | 20, 16 (0.800), 14 (0.700) | 0.960, 0.890 |

ASAS-SN searched alone, up to two: disk 252 of 276, tess 192 of 199, bulge 235 of 274, bright 83 of 89. Gaia alone:
0.343, 0.231, 0.349, 0.880.

The carried odds, `joint`, P(up to two), said and found (thirds cut within each group as `step2_test.verdict` cuts):

| group | third 1 | third 2 | third 3 | at the 0.97 cap | below it |
|---|---|---|---|---|---|
| disk | 0.352, 4/16 | 0.903, 15/16 | 0.970, 16/16 | 21/21 | 0.564, 14/27 |
| tess | 0.761, 10/13 | 0.969, 13/13 | 0.970, 13/13 | 25/25 | 0.776, 11/14 |
| bulge | 0.133, 3/26 | 0.779, 13/25 (rejects) | 0.970, 26/26 | 25/25 | 0.460, 17/52 (rejects) |
| bright | 0.392, 3/7 | 0.969, 6/6 | 0.970, 7/7 | 11/11 | 0.520, 5/9 |

- **The rule, applied by me:** disk: the worst third is the first, 10.2 points low at 2 standard errors of 20.6: carried.
  `tess`: nothing off by 5 points downward: carried. Bulge: rejects (third 2, 26 points at 3.4 standard errors), and
  decides nothing. So `step3/odds.json` is the carried values, shift 0 and cap 0.97 in both skies.
- **At the cap** every group is right every time, 82 of 82 over the four. The cap is modest; the rule gives no ground
  to raise it (3 points), and I wouldn't.
- **`witness`** raw is 0.974 and 1.000 in the two deciding skies; by the folds (section 3) all six disk failures are
  OGLE's, so 0.98 is modest too. Keep it.
- **P(right)** is calibrated against OGLE in the disk (`witness` said 0.905, found 0.913; all 0.861 and 0.859) and 10
  points low against TESS (`witness` said 0.861, found 0.756, 4 standard errors; not judged by the rule). 38 of the 160
  `tess` `witness` answers are twice TESS's period. All 38 show both dips over 4 sigma; in 14 the two depths differ by
  more than 5 sigma, so there TESS's list has half the period as far as these numbers show; the other 24 are equal
  pairs, where the lists take the half by habit (`blend.py`). Over all routes 45 of the 199 are doubles now; step 2 with ZTF had 33 on the same stars, 28 in common. In the disk only 8 of 229 are doubles. So I read it as the lists', not ours, but the page can only say that
  off the plane P(right) has no clean judge: said 0.86, TESS agrees on 0.76.
- **Where `step3_dev.py` differs from the design:** nowhere that matters. Three choices it makes that the design leaves
  open, none triggered: it judges `tess` on a shortfall only; a rejected cap would be set to the found rate at the
  cap (which here would be 1.0); only P(up to two) can reject, though the test also judges P(right) on OGLE's stars.
  One figure in the design is off: "most `joint` margins will reach the 2,000 clip" (7 of 48 in the disk, 1 of 39 on
  `tess`). The cap is reached anyway, near a margin of 100: 44% and 64% of `joint` sit at it.

## 2. The reader and the settings

### 2a. Stars with no ASAS-SN answer, and the bright end (`q2.py`, `galone.py`)
- **The floor works because Gaia's witness is behind it.** Under G 9, 19 stars: 11 have under 60 visits (quality-0 share 0 to 3%), 8 pass with 65 to 814 visits. ASAS-SN alone is right up to two on 3 of those 8; the other five gave
  1.995, 1.996, 1.998, 0.515 and 2.734 d, and Gaia said no to all five. Gaia said yes to three, all real. No bright
  `witness` answer is wrong (80 of 80). From G 9 up, 81 of 81 pass the floor and ASAS-SN alone is right up to two on 80.
  A quality-0 share cut at 0.1 or a floor of 200 would change no outcome here, so I'd leave both. (My first review's
  "fewer than half quality 0" would have thrown out the good G 9-10 stars, whose share is mostly 0.17-0.54. Your floor was
  the better rule.)
- **Under about G 7.5 nobody reads the star:** the three wrong bright answers at G 6.8-7.1 have Gaia alone wrong too,
  with a fit of 14 to 115 times the noise and odds of 0.001-0.05. Honest odds; the page can say it. (The fourth wrong one, at G 10.6 and odds 0.68, is a `joint` answer where Gaia alone was right.)
- **The odds for the stars the floor stops are the problem.** Such a star is routed `joint` with Gaia's readings only
  and gets step 2's `joint` odds. Applying that function to the Gaia-alone answers of all development stars
  (`galone.py`): disk said 0.515, found 0.343 (top third said 0.927, found 0.630; at the cap 27 of 32); `tess` said
  0.391, found 0.231 (top third 0.787 and 0.530). A refitted level leaves the disk's top third at 0.78 said and 0.63
  found: the slope is wrong, not only the level. The 16 real cases in development are no guide: 11 are bright stars
  whose Gaia period was right to begin with (11 of 11, said 0.89), the disk has one (wrong, said 0.75), the bulge four
  (2 right, said 0.27).
- **Whom it touches:** `tess3` has 12 stars under G 9 (about 7 without an ASAS-SN answer, at development's rate),
  all in the bright line; the stars to solve have 53 under G 9; 2 of `test3` have no V3 curve. Few stars, but in the
  bright line they are about half the `joint` thirds, and those thirds are judged on a shortfall.
- **Change (my pick):** a star with no ASAS-SN answer has no 3a answer. Its Gaia-alone answer is part 5's, with part
  5's odds; each test lists these stars apart and leaves them out of criteria 1 and 2. That is what the design's "Gaia's
  alone stands" half says already. The other honest course is to leave it and write, before the freeze, that this
  kind's odds are known to be about 16 points high and are expected to fall short.
- **The faint end is fine.** By ASAS-SN's own median g, over 16.5: disk 31 stars, 30 right up to two; `tess` 20 of 20.
  **The quality-0 cut:** the share is 0.62-0.71 for nearly every star fainter than G 10 and tells nothing more.
  **The 60-visit floor** is never met away from the bright end (the fewest visits on `tess` is 392).

### 2b. Blending (`blend.py`, `alt.py`)
- `witness` doesn't care: with `excess` over 0.75, disk 21 of 22, bulge 34 of 35, `tess` 1 of 1.
- `joint` does, and the odds only half know it. `joint` with `excess` over 0.75: disk said 0.561, found 8 of 19; bulge
  said 0.460, found 7 of 29; `tess` 0 of 2 (one at 0.90). Without them the bulge's `joint` is said 0.767, found 0.750
  (44 stars): **the bulge's rejection is the blended stars and nothing else.** The disk's unblended `joint` is said
  0.860, found 27 of 29.
- Over 1.5 mag (three quarters of the aperture's light is someone else's) ASAS-SN alone is nearly always wrong, and 9 of its 24 answers are 1.995-2.000 or 0.998 d. Adding those readings to Gaia's does harm: `joint` right 5 of 24,
  Gaia alone 12 of 24; seven stars right by Gaia alone and wrong by `joint`, none the other way (disk 1, `tess` 1,
  bulge 5). Between 0.75 and 1.5 `joint` still beats Gaia alone (10 of 25 against 4), so 1.5 is about where it turns.
- **Possible rule:** search as now; if Gaia says yes, `witness` as now; otherwise a star with `excess` over 1.5 has no
  ASAS-SN answer (then 2a applies to it). In sample (`alt.py`) the disk's `joint` goes from said 0.742, found 0.729 to
  0.737 and 0.750, and the bulge stops rejecting (third 2: said 0.810, found 17 of 25).
- **How it would be judged honestly:** the threshold was picked after looking, on 24 stars of which 9 are outside the
  bulge. Keep the unruled `joint` answer as columns, and write now that on `test3`, `bulge3` and `tess3` the stars the
  rule moved are printed with both answers. `bulge3` should give about 17, `test3` about 11, `tess3` one or none.
- **If left:** about 4% of 3a's stars in the plane and under 1% off it (10 of 277; 1 of 199) get a `joint` answer that
  is right one time in five at stated odds near 0.5, a few of them at 0.8-0.97. `test3`'s lower `joint` thirds carry
  that shortfall (it didn't reject in the northern disk). The page would show the split by crowding and say it.
- `excess` under -0.1 (14 disk stars, 12 right up to two) is reddening and saturation, not a problem of its own.

### 2c. The 20-day limit (`q2.py`, `long.py`)
- 20 development stars had Gaia's yes and an ASAS-SN period of 20 d or more (disk 6, `tess` 3, bulge 10, bright 1).
  ASAS-SN alone was right up to two on 19. The `joint` search that the limit sends them to got 15: it left a right
  ASAS-SN period for 29.4, 47.0, 56.4 and 31.4 d (odds 0.09, 0.62, 0.84, 0.02).
- I ran the 20 through `star()` with the limit lifted in that process only: all 20 go `witness`, 19 right up to two.
  The one wrong (bulge, 28.08 d against OGLE's 18.72) is wrong either way and is the 3/2 case step 2's limit was
  meant for.
- The same weakness shows without Gaia's yes: of the 11 disk stars with a true period over 20 d, ASAS-SN alone has
  10 and the answer 8.
- Step 2's reason for the limit was ZTF's: its own fit at 3/2 of a long period passed Gaia's witness 46% of the time.
  ASAS-SN's 1,100 to 3,700 visits over twelve years don't make that mistake often (1 in 20 here).
- **My pick: lift it**, and say on the page that it was lifted on 20 development stars. About 2% of 3a would change
  route (10 of 576 outside the bulge). The tests can't confirm it (19 of `test3` have a true period over 20 d), so
  write now that `witness` answers with an ASAS-SN period of 20 d or more are printed apart in every test.
- **A trap in doing it:** `step2_run.LONG` has to be set at the top level of `step3_run.py`, not inside `main()`. The
  pool's workers are spawned on Windows and import the modules afresh, so a value set in `main()` never reaches
  `star()`.
- **If left:** nothing breaks. Those stars get `joint` at mostly 0.97, and about one in five of them a wrong period
  with (mostly) low odds.

## 3. The wrong answers with high odds or by `witness`, folded (`folds/wrong-0..6.png`)
Each row: ASAS-SN, Gaia and OGLE's I readings, at the found period and at the listed one, on one zero of phase.

**Disk, six by `witness`: all six are OGLE's, as far as the readings show.**
- `3398112703654120576` (3.335 against 5.002): ASAS-SN at the found period has two unequal dips half a cycle apart;
  at OGLE's, smeared traces. OGLE's 118 readings fold either way. OGLE's.
- `3398193453337125888` (17.123 against 3.807): one clean ASAS-SN dip at the found period, nothing at all at OGLE's.
- `4266836467099839744` (9.332 against 10.498): two clean dips in ASAS-SN and in Gaia at the same phases, one clean
  dip in OGLE's own readings at the found period; at OGLE's period its own readings show two ragged ones.
- `4268533494617744000` (8.022 against 2.664): shallow in ASAS-SN (`excess` 1.1) but two dips; Gaia and OGLE's own
  readings both fold cleanly at the found period, and OGLE's at its own period show four.
- `4269330296982679680` (18.746 against 12.498): one dip in all three at the found period.
- `4506216572452012032` (6.317 against 9.477): two sharp ASAS-SN dips 0.48 of a cycle apart at the found period; at
  OGLE's, low points at six phases, which is what a 6.317 d orbit folded at 3/2 gives. Gaia agrees with the found one
  (and can't refuse the others); OGLE's 98 readings say nothing. **The excuse rule doesn't excuse this one, and it is
  OGLE's.** The other five it excuses, rightly.

**`tess`, one `joint` at 0.90:** `1432214401709497472` (1.995 against 1.561), `excess` 2.72. ASAS-SN shows nothing at
either period (a hundredth of a magnitude of structure near two days); Gaia's readings fold at TESS's period with
two dips, and Gaia alone had it right. **Ours:** a blend's ASAS-SN readings outvoted Gaia in the joint search. This is
the star section 2b's rule is about.

**Bulge (decides nothing):**
- By `witness`, six. OGLE's: `4094994993089115776` (two clean unequal ASAS-SN dips at 5.9955, nothing at OGLE's
  5.9763), `4123070197870984448` (two sharp dips 0.35 of a cycle apart at 10.086; at OGLE's 6.724 they smear into
  two broad ones, as an eccentric 10.09 d orbit would), `4152941115623874304` (clean two-dip fold at 6.683; OGLE's
  20.05 is three times it; **not excused by the rule**). Ours: `4090062966253930880` (`excess` 1.79; ASAS-SN flat,
  OGLE's own readings clean at its 9.903; ASAS-SN alone doubled, `settle` doubled again). Neither's:
  `4085767135594611200`, 7.5644 against 7.5725, 0.1% apart: ASAS-SN's fold is sharp at its own and smeared at OGLE's,
  and OGLE's readings the other way round. The rule calls it OGLE's by "own readings" at 148, which I don't
  believe: the two refitting windows overlap at that distance. Can't tell: `4067369454204582016` (19.55 against 1.40;
  a weak ASAS-SN dip, and Gaia's dip not at the same phase).
- By `joint`, six, **all ours** but one I doubt: `4069583771858535808` and `4095512420712644096` are heavy blends
  (2.46, 3.07) with OGLE's period clean in OGLE's readings; `4050934779036382848` is the 20-day limit's loss (ASAS-SN
  alone had 20.461); `4090199782472560512` had ASAS-SN alone right at 1.803 and the joint search left it for 9.95;
  `4120294618209977728` shows clean dips in ASAS-SN at both 3.694 and 11.619 d, so two eclipsing pairs share the
  light and OGLE's is the target's. `4152914173267644928` (28.08 against 18.72): three ASAS-SN dips a third of a cycle
  apart at the found period, which no single binary gives, and a clean two-dip fold at OGLE's in OGLE's readings.
  **The rule excuses it as OGLE's ("both telescopes", ASAS-SN's lead 60, OGLE's own 39); I read it as ours.**

So by my eye the rule is wrong four times in nineteen: twice it keeps a star that is OGLE's mistake, once it excuses one of ours, and once it excuses a 0.1% disagreement that is nobody's.

## 4. The scorer (`step3_test.py`)

### 4a. Faithful (read, and checked against my numbers)
It implements the design's criteria and step 2's rule as written: `mistake` is imported unchanged; the truth words are
`word` at 1e-7 for OGLE and 1e-6 for Catalina and `relation` for TESS; `odds3` with shift 0 and cap 0.97 gives exactly
`step2_run.odds` (its development lines match mine to the digit); excused stars leave the count and sit in no third, as
in `step2_test.verdict`; criterion 1 pools `test3` and `tess3`; `test3` is judged both ways with P(right), `tess3` on
a shortfall only; a set with a star missing from its run file stops the program. The sets have no duplicate ids, every
star has a position, and `tess3` and `css3` (2 stars in common) are never scored together (`sets.py`).

### 4b. What could make a test unfair
- **Lines on few stars** (`sim.py`: stars resampled from development rows, outcomes drawn from the stated odds, so
  every failure is a false one). Criterion 2 fails: `test3` 11.7% on P(up to two), 19.7% with P(right) judged;
  `tess3` 9.8%; the bright line 17-21%; `css3` under G 16 (26 stars, about 5 `joint`) 17.5%; `agree3`'s OGLE stars
  18.4%. A third of five stars at 0.97 fails on one wrong answer. The 0.97 mark: pooled (about 470 `witness`) a true
  0.98 fails 5% of the time; the bright line alone (about 64) 37%, and a true 0.99 13%. The design gave 6-8% for the
  rule's own rate; that was for step 2's 749 `joint` stars. Over all the lines the scorer prints, some false FAILS is
  more likely than not. So before the freeze: name the verdicts that count (I'd say criterion 1 pooled, criterion 2
  on `test3` and on `tess3`), print the rest as shown, and give each its false failure rate. For the bright line this
  answers the design's open question in advance: about 80 stars can show a gross shortfall only.
- **The excuse rule is easier to meet with ASAS-SN than it was with ZTF.** Part (a) asks that the second telescope
  alone prefer the found orbit by 50 on a scale of one a reading; with ten times ZTF's readings that is nearly always
  so for a period ASAS-SN chose (the leads here are mostly in the hundreds and thousands). Part (b) is Gaia's yes, which every `witness` answer
  has by construction. So a wrong `witness` answer stays in the count only if Gaia also accepts the listed period or
  OGLE's own readings object, and for TESS's and Catalina's stars there are no own readings: on `tess3` and the bright
  line criterion 1 can hardly fail after excuses. The development run shows the rule mostly right (section 3: of its 10 excuses I agree with 7, can't tell on one and disagree on two) and once wrong in our favour. It is step 2's rule and I wouldn't rewrite it now. I would
  write, before the freeze, that the raw rate is published beside the excused one for every line, and what is said if
  the mark holds only after excuses.
- **`missing.txt`:** one star so far, a bulge development star; none of the test sets yet, but `tess3`, `agree3` and
  `css3` hadn't been fetched when I looked. `asked_gaia()` counts a V3 miss as asked, so the star gets route `none`
  and is printed as "no Gaia readings". Scoreable, but wrong if ESA has the star: before the tests run, ask ESA for
  whatever is in `missing.txt`, or count a V3 miss as asked only when an ESA `done.txt` has the star too.
- **No ASAS-SN answer** (section 2a): 2 `test3` stars have no V3 curve and about 7 of `tess3` will fall under the
  floor. As the scorer stands they are judged inside the `joint` thirds with odds known to be too high.

### 4c. Smaller
- `crowding()` has never read a record (development fetched none; the check printed an empty table). 431 of `test3`'s
  records are on disk; I didn't open them. Its key names (`crowding.apertures[].radius_pix`, `default_aperture`,
  `percent`) should be checked against one record before the freeze, since a wrong name gives an empty table and no
  error.
- `shown()` splits by crowding only. Add the same table by `excess` (and by `joint`'s three kinds, which the design
  promises "in every test" and the scorer doesn't print): development was read by `excess`, so the tests should be too.
- `agree3` prints two verdicts (all 146 with P(right) shown; OGLE's 116 with P(right) judged, thirds of about 7). Say
  which one is `agree3`'s.
- If a sky's odds were ever shifted, `step3_run.py odds` (which the run of the stars to solve would use) doesn't know
  `step3/odds.json`; only the scorer's `odds3` does. With the odds carried the two agree.
- `curve()` fetches OGLE's readings from OGLE's server while scoring. Fetch them for the test stars' wrong answers
  with patience; a failed fetch there would stop a test half way.

## 5. Anything else
- **The joint search loses right ASAS-SN answers to Gaia's readings** more generally than at long periods: ASAS-SN
  alone right up to two and the `joint` answer not, disk 4 and bulge 7 (none on `tess`); the other way 10, 4 and 10.
  A net gain, so I wouldn't touch it, but two of the folds show Gaia readings 2.5 to 3 mag brighter than the star's
  level sitting in the fit (`4090199782472560512`, `4152941115623874304`). Worth a look after the freeze, for part 5.
- **Gaia alone as a column (part 1):** the numbers in 2a are a spent, in-sky measure of step 2's `joint` odds on
  Gaia-only answers under G 16: right up to two 34% in the disk and 23% off the plane, against 47% for step 2's faint
  test stars. Part 5's odds shouldn't be fitted on the faint stars alone.
- **Daily aliases:** the design says ASAS-SN's are mild. For unblended stars, yes. For blended and saturated ones
  ASAS-SN alone returns 1.995-2.000 or 0.998 d again and again (9 of 24 heavy blends, 3 of 5 saturated junk curves). Gaia's
  witness refused every one of them here.
- **Not checked:** the crowding records; whether `excess` and V3's crowding percent agree (the rule in 2b would be on
  `excess`, the tests are shown by crowding); the release ids of the curves; anything about the test stars' curves.
