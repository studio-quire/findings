# Second review of step 2, before the freeze

Fable 5.2, 2026-12-21, for Rowen. Development stars only. Of `test`, `outside` and `tess` I read column names, row counts and the `source_id` column (for uniqueness and overlaps between sets, nothing else); no curve of theirs was opened.
Scripts in `sky/review-step2b/` (run from `runs/sky` with `PYTHONPATH=../../sky`), outputs in `runs/sky/review-step2b/`.
Each point is marked **computed** (my scripts), **derived** (reasoned from code or numbers), **read** (seen in code or logs) or **memory**.

## Verdict: freeze after four small changes

The mistake rule does what the design says and I found no way for it to excuse a real mistake of yours at a rate that matters. No bug scores a star wrongly. One path crashes (rare, but it would crash after the freeze), one comparison is set up to fail through the other surveys' own errors, and the test can be scored on a half-fetched set without saying so. The largest thing is not a bug: about one star in six of those to solve is of a kind none of the three test sets contains.

## Must change before the freeze

**1. `mistake()` crashes on a star with many ZTF readings in objects too small to join.** `step2_test.py:42`
- *Read*: `star()` guards with `len(N.join(None, z)) >= 40`; `mistake()` guards with the raw `len(z) >= 60` and then packs whatever `join` returns. `join` drops objects under 20 readings, so 60 readings in four objects join to nothing.
- *Computed* (`c_null.py crash`): 4 objects of 15 readings: `ValueError: zero-size array to reduction operation minimum`. In `Pool.map` that ends the whole test run before anything is written. With 22 joined readings it runs and gives a lead near zero and `nnnn`, which is harmless.
- *Computed* (`a_basic.py`): 8 of the 600 development stars have 60 or more raw readings and under 40 joined (16 to 37; none at zero). Four of them were disagreements and went through without harm. So about 20 of the 1,500 will reach this line; the crash needs the rarer all-small case. Mend: join once, and take the ZTF branch only if the joined length is 40 or more, as `star()` does.

**2. P(right) on `outside` and `tess` is judged against lists whose factor-of-two errors are frequent, and nothing excuses those.** `step2_test.py:57-59`, design lines 51-53
- *Read* (`sky/logs/south-check.txt:120-126`): among stars whose Gaia period is OGLE's, ASAS-SN has half for 9.8% and double for 6.8% of its EA stars (4.3% and 2.9% over all types). *Read* (`runs/sky/tess/check.txt`): TESS's period is half of Gaia's listed one for 8.7% of matched stars, 20% in class 2G-A, 22% at 5 to 10 days.
- *Derived*: the mistake rule only looks at stars that differ by more than two, so a period the other list has halved counts as "not right" against you. Only a shortfall counts on these sets, so the comparison can only fail, and a shortfall of 5 to 15 points is what the lists' own errors give. The stated remedy ("the odds are then taken from the test stars") would then write ASAS-SN's halves into your odds.
- Change: on `outside` and `tess`, judge P(up to two) only; show P(right) beside the list's own rate of halves and doubles. On `test` it can stay judged (OGLE's factor-two errors are rare and the odds were fitted to OGLE's word).

**3. The test can be scored on a set that isn't all there.** `step2_run.py:69`, `step2_test.py:49`
- *Read*: `step2_run.py` skips, without a row, every star whose Gaia part or ZTF file isn't on disk yet, and `step2_test.py` scores whatever rows exist. The only trace is the difference between the two numbers in its first printed line. A test that is scored once shouldn't depend on reading that line. Add: stop unless every star of the set has a row, or is named in a printed list with the reason (no Gaia readings at all, say).
- *Read* (`lightcurves.py`, the `short == 2` branch): a batch that twice comes back with stars missing is accepted and all its ids are written to `done.txt`. Those stars then never get a row. Rare, but it is a silent drop, and for `solve` nobody will look.

**4. The freeze list is short.** `notes/work/sky.md`, "Freeze"
- *Read*: it names `newp.py`, `step2_known.py`, `step2_run.py`, `step2_test.py`, `odds.json`. The score also depends on `step2_tess.py` (`relation`, which scores `tess`), `load.py`, `ogle_fold.py` (`curve`), `step2_draw.py` (`wanted`, inside the prior), and on data: `table-public.parquet` and `labels.parquet` (the prior is rebuilt from them at every run), and the three set files. Hash them too.

## Worth changing, your call

**5. `joint` answers under half a day are wrong every time on the development stars.** `step2_run.py:33`
- *Computed* (`a_basic.py`, `b_more.py`): route `joint`, found period under 0.5 d: 15 stars, none right up to two, where the odds say 5.9 (chance of that about 1 in 2,000 if the odds were right; I looked at some thirty bins). Their OGLE periods run 0.54 to 21.8 d. With a term for it in `features()`: coefficient -3.1, cross-validated log likelihood -105.0 to -97.2 (three seeds agree), against 5.4 for the two terms you added to the other function.
- *Derived*: the caveat is the sky. Only 4 of the 595 have a true period under 0.5 d (all four found), and outside the plane contact binaries of that length are the commonest kind. So the term may be too harsh there. Too modest is the lesser harm, and `outside` is full of such stars: add the term, and cut the test's "shown by period" table at 0.5 d so the page can say what happened.
- Same table, not for change: `joint` at 2 to 5 d says 0.79 and finds 0.90 (80 stars, 2.4 standard errors), over 20 d says 0.53 and finds 0.36 (11). The odds have no shape in period beyond the 8-day step. The test's bins are thirds of stated odds, so it can't see this.

**6. Rule 1 on the small sets is close to a coin's edge.** *Computed* (`d_bar.py`), if Gaia's yes is really right as often as stated or better:

  | stars on `witness` | fails if wrong exceed | fails at a true 98% | at 99% | passes at a true 95% |
  |---|---|---|---|---|
  | 900 (`test`) | 27 | 1.6% | 0 | 0.2% |
  | 300 (`outside`) | 9 | 8% | 0.1% | 6.5% |
  | 140 (`tess`) | 4 | 15% | 1.4% | 17% |

  On `test` the mark is a real test. On `tess` it says little either way. Either say now that rule 1 is judged on `test` and on `outside` and `tess` pooled, or leave it and say on the page what a pass or fail of 140 stars is worth.

**7. A fourth set exists and costs under an hour: stars Gaia has right after all.** See point 12.

## The mistake rule (your question 1)

**8. The code does what the design says.** *Read*, line by line (`lead`, `windowed`, `mistake`):
- (i) `own > 50`, own being the best of OGLE's three minus the found one, on the scale where the best of the four fits is one a reading. (ii) `not own < -10`, and for OGLE's sets `own` must exist; `ztf > 50`; Gaia yes to the found orbit and to none of the three. Order `fit = [found, known, half, double]` matches `said`.
- Stars with under 40 OGLE readings can't be excused by (ii). The design doesn't say so; it is the cautious reading.
- *Computed* (`f_dry.py`): the `tess` and `outside` paths, which no run had exercised, run clean on the development stars dressed as those sets (OGLE's period standing in, 0.5% and five-figure rounding). Without OGLE's readings the rule excuses the same nine `witness` stars; -542646 stays counted.

**9. Can it excuse a real mistake of yours? Not at a rate that matters.**
- *Computed* (`c_null.py`, 73 stars where OGLE's readings back OGLE): the true period leads three meaningless ones by under 50 in 1 of 73 (lowest 36.9, median 693). So when OGLE is right and has readings, (i) can't fire for you and the guard in (ii) blocks: your real misses stay in.
- *Computed*, same script, the case where both are wrong: one meaningless period leads three others by more than 50 in 2.9% of 206 draws (5 of 31 for stars with over 1,000 OGLE readings, none of 147 under 400). That needs OGLE wrong and you wrong at once, then 3%: nothing in the count. But in the bulge an `own` between 50 and about 150 is not proof by itself; if `test` shows such a star excused by (i), look at it and list it.
- *Derived*: a wrong period that is a simple multiple of the truth fits OGLE's readings worse than the truth, since two dips can't cover three or more eclipses a cycle. So (i) is safe against the witness's blind spot (3/2, three times, a quarter).
- *Computed* (`a_basic.py`): on the 87 disagreements, (a) and (b) without the guard excuse nine stars, and none of the nine has `own` under -10. The guard never had to act. That is the evidence that (a) and (b) alone are fit for `outside` and `tess`; it rests on nine stars.

**10. The thresholds: none of them matters on the development stars.** *Computed* (`a_basic.py`, `d_bar.py`)
- 50 for OGLE's readings: three stars pass (86.5, 696, 1,529). Two more lie between 10 and 50 (28.1 and 49.5) and are excused by (ii) anyway. Any value from 10 to 86 gives the same list.
- 50 for ZTF: the nine have 104 to 3,379. The same list from 25 to 100; at 150 three drop out.
- 10 for the guard: the nearest star is at -4.5; nothing between -10 and -34.
- 1.1 for Gaia: nine excused at any bar from 1.0 to 1.3 (eight at 1.2: -015949's half gets 1.075, and OGLE's readings excuse it anyway). The three that stay counted have a rival at 1.11, 1.21 and 1.72.

**11. Is the pass mark easier than it looks? Somewhat, and the page has to show why.**
- *Derived*: on route `witness`, Gaia's yes to the found orbit is given and ZTF's lead nearly so, since ZTF chose it. So there the rule comes down to: Gaia says no to all three of the list's periods, and (OGLE only) OGLE's readings don't back OGLE. Nine of ten `witness` disagreements leave. Rule 1 therefore measures "the share of `witness` stars whose listed period has support of its own", which on the development stars is 1 in 340 against a mark of 3%.
- That is still a fair count of your mistakes, because Gaia tends to say yes to a true period too (-517667 `yyyy`, -014238, -556515 stay in). What leaks is a real mistake whose true curve Gaia can't see; I'd guess under a tenth of them (*derived* from the witness's yes rate on right answers, 33 of 36 in the earlier review).
- Raw: 97.13% on the development stars, on the mark. Expect raw under 97% on `outside` (*derived*: ASAS-SN's "other" errors are 1.6%, 2.7% for EA, among stars it shares with OGLE, and the set is chosen for disagreement). So on every set the rule decides pass or fail. Give raw and adjusted side by side each time, with the list.
- Wording: three of the excused have a found period at a whole multiple of OGLE's (6.0, 14.0; 9.0 on `joint`, still counted). That reads as OGLE listing a harmonic of a long orbit with narrow eclipses, or OGLE's star being another star. "Not borne out" is safer than "mistake".

## What the test tells a reader (your question 5)

**12. About 15% of the stars to solve have a Gaia period that is right up to two, and no test set has one.**
- *Computed* (`b_more.py`): mean `p_other` of the 27,906 is 0.846; step 1's own odds say 7.4% right, 6.4% half, 1.6% double. In OGLE's sky it is the same: of 4,839 wanted stars with an OGLE period, 350 are `1/1`, 338 `1/2`, 110 `2/1` (*computed*, `a_basic.py`).
- *Read*: `known` and `test` leave those out by construction, `outside` and `tess` take `rel == 'other'` only, and `sure` is `p_right > 0.995`, a different kind of star. So the odds are fitted and tested on "Gaia wrong by another survey's word" and applied to a population where one in six isn't.
- Those 798 are in neither the prior nor the development set (*read*, `step2_known.prior`). A few hundred of them, drawn now with a seed, would be a fourth set with OGLE's truth, scored like `test`. If not, the page says the odds weren't tested on them, and a column "agrees with Gaia's listed period" lets a reader see them.

**13. Faint stars outside the plane are tested nowhere.** *Computed* (`a_basic.py`): of the stars to solve, 89% are fainter than G 15 (`outside` stops there) and 76% fainter than 16.1 (`tess`). The faint ones are tested in OGLE's fields only, where ZTF has few readings (101 of 600 development stars have none) and the routes mix differently. The page can say "tested on faint stars in the plane and on bright ones elsewhere", not "tested on the stars of the table".

**14. What the page must not claim.**
- That Gaia confirms the period. It confirms dips where the curve has them (already in the design).
- The adjusted count without the raw one.
- Calibration by period, by class or by brightness: only by route and stated odds (point 5).
- P(right) from `outside` or `tess` as a measure of you (point 2).
- That the test stars are like the others: every one is a binary another survey found and timed, so they are the conspicuous ones; the odds are "if it is a binary with a period between 0.2 and 60 days".
- "TESS agrees" as more than "within 0.5%", for periods of 1 to 15 days (point 15).

## The TESS set (your question 3)

**15. Drawn soundly; narrow; its errors lean against you and its stars lean easy.**
- *Computed* (`e_tess.py`): 0.5% is the right width. Of 1,755 stars where step 1 trusts Gaia's period and TESS is within 3% of it, its half or double, all are within 0.5% and 96% within 0.1%. Periods are printed to six or seven decimals (`b_more.py`).
- *Computed* (`b_more.py`): Kostov's lists hold almost nothing under one day (1st percentile 1.04 and 1.01 d; table 4's range starts at 0.56) and little over 17 d. Short periods are Prsa's, and Prsa's stars are mostly brighter than 12.5. So `tess` tests 1 to 15 days.
- *Read* (`kostov4.tsv` header): table 4's "literature" is Gaia DR3, ASAS-SN, ATLAS, VSX, WISE and ZTF. Chosen because Gaia was wrong: the same choice as yours, no harm. Chosen because ZTF's catalogue was wrong: stars on which ZTF's readings have misled a search before, which leans against you.
- *Derived*: stars ASAS-SN also lists with a differing period went to `outside`. What remains over-represents stars ASAS-SN doesn't list and stars where ASAS-SN agrees with Gaia against TESS. In the second kind TESS is the odd one out (21 arcsec pixels: likely a neighbour), and each counts against you unless Gaia says no to all three. Leans against you.
- *Derived*: TESS saw them eclipse in 27 days, people looked at each, G under 16.1: deeper and cleaner than the typical star to solve. Leans easy. So a pass says little about the faint three quarters, and a fail of a few stars may be TESS's.
- *Computed*: six stars are in more than one list, one with periods that conflict; the sort keeps Kostov's. Nothing to mend.
- *Computed* (`b_more.py`): ASAS-SN's periods are fine for the quarter-cycle rule: of 53,793 trusted stars whose two periods are within 0.5%, 99.8% are within a quarter cycle over 1,900 days (99.2% under 0.3 d).

## The odds (your question 2)

**16. The two new terms are sound; the brightness limit is applied everywhere.**
- *Read*: `BRIGHT` is used in `curves()`, in `fit`, in `step2_test.py` and in both draws (`outside` uses `>`, the rest `>=`). `odds.json` has four coefficients for `share`, so it was fitted with the current `features1`.
- *Computed* (`a_basic.py`): stated and found agree in every band of G, of misfit, and with and without the second dip seen, on both routes (largest gap: `joint`, G 16 to 17, P(right) 0.64 said, 0.43 found, 21 stars).
- *Read*: `seen` divides by the raw depth errors, where `lnprior` widens them by the misfit. *Computed*: 26 of 537 stars would change sides. Fitted that way, so calibrated that way; brighter stars with understated errors will be called "seen" more easily, and `outside` is where that would show.
- *Read*: the design says "the period's share against its half and double"; `share` is its part among all candidates, rivals included. Words only.

## Smaller, read in the code

- `step2_test.py:53`: if a set had no disagreement at all, the merge with an empty frame would fail. Can't happen here.
- `step2_test.py:60` prints "by period found, by G" and shows period only.
- `step2_test.py:52`: six workers fixed in the code, whatever the runner allows.
- `step2_run.py:55`: `solve` leaves out the 643 stars of `outside` and `tess`; the table has to take their answers from those two runs, and to give a row to stars that never got one (point 3).
- `snad.py`: an empty reply is kept as "ZTF never saw it" for good. If the service ever answers empty when unwell, that star is searched on Gaia alone and nobody knows.
- `lightcurves.py` writes a part in one call, not by rename. A run of `solve` during the download could read a part cut at a line's end. A window of milliseconds; run `solve` between batches or ignore.
- `fit` uses `rel`, the test uses `word` (with the rounding term): the same for OGLE's seven decimals.
- *Computed*: `lc/step2` has one repeated (star, time) row in 38,596. No star fetched twice.

## Checked and found right

- **Set structure** (*computed*): every set has unique ids; `known`, `test`, `outside`, `tess` and `sure` share none; `outside` and `tess` lie wholly inside `solve`.
- **No error routes, no star without an answer** on the 600 (*computed*): 349 `witness`, 251 `joint`.
- **`word()` and `relation()`** (*read*): "half" is the found period being half the known one in both; the rounding term has the right sign and size.
- **`liked`** (*computed*): 17 of 340 `witness` stars have a better-liked rival, all right up to two. It is a flag, not evidence, as the design uses it.

## Could not check

- Whether SNAD returns flagged readings, and whether an empty reply always means no object.
- The share of `tess` from each list, and how many of its stars ASAS-SN lists in agreement with Gaia: that would be reading the set.
- What a found period under half a day is worth outside the plane (point 5).
