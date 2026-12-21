# Review of the TESS addition to the page (2026-12-21)

Reviewer: Claude Fable 5.2, asked by Rowen. Scripts: `sky/review-page-tess/recompute.py`, `extra.py` (own parser of the three .tsv files, own match to `table-public.parquet`; nothing of `tess_check.py` or `check.csv` used). Outputs: `runs/sky/review-page-tess/recompute.txt`, `extra.txt`. Each point is marked **computed** (by me, from the files), **read** (from the page, script or list headers) or **memory** (what I know of the papers and the physics, unchecked here).

Verdict: **publish after the changes in section 6.** Every number is right. Four things are missing that a user needs, and the reading of the halves says more than the evidence does.

## 1. The numbers

All **computed**, all agree with the text.

- 7,936 + 2,065 + 4,582 list entries with a period (2 of Prsa's have none); 5,074 within 2 arcsec of a table star. Outside OGLE's fields, Prsa and Kostov's new ones: 2,955 stars (1,552 from Prsa, 1,403 from Kostov; 5 duplicates dropped, no star whose entries disagree).
- All: said 83.6%, found 83.3%. Every row of the table to the digit: 1,177 / 97.1 / 97.0; 1,778 / 74.7 / 74.2; 440 / 74.0 / 74.8; 1,292 / 93.0 / 92.4; the seven bands 210, 165, 113, 94, 157, 414, 1,802 with their percentages.
- Clean list: 1,794, 6 beyond a factor of two (TESS has half in 113, twice in 3). 30 to 50%: 10.9 points low, 2.4 standard errors. Over 20 days: 107 stars, 8.4% against 20.9%. Kostov's known ones: 1,340, 91.0% and 91.2%.
- Halves: 2,588 stars with `p_right` over 0.99, 92 with half; OGLE lists 11, all `1/1`; 0 of 36 with a second eclipse; 57.2% where the periods agree (997 stars).
- Untested corners: the 440 are right. Agreement by accident 0.5% (my seed; yours 0.6%).

## 2. Sentences wider than what was measured

**a. "The odds say" is not the table's "up to 2".** (**computed**) "Said" is 1 - `p_other`, the odds given a binary. Everywhere else on the page "up to 2" is `p_good2`. With `p_good2` the line reads 82.5% against 83.3% (+2.0 standard errors). The choice is right, since these stars are binaries, but the page doesn't say it was made; the docstring does. The bands are bands of 1 - `p_other` too.

**b. "6 of 1,794" moves with the tolerance.** (**computed**) Beyond a factor of two in the clean list: 27 at 0.1%, 15 at 0.2%, 10 at 0.3%, 6 at 0.5%, 4 at 1%, 2 at 2%. The odds expect 5.9. So the count sits on the expectation at the tolerance chosen after a first count, and nowhere else below it. The stars in between are listed in `extra.txt`: mostly Kostov's at G 14 to 15 off by 0.1 to 0.4%, and Prsa's at 9 to 22 days whose own stated error is 0.2 to 5%. I can't tell from the files whose period is off. Overall: 80.5% at 0.05%, 82.0% at 0.1%, 82.8% at 0.2%, 83.0% at 0.3%, 83.3% at 0.5%, 83.6% at 1%, 83.9% at 2%; by the table's own rule 78.4%. The deviations have no gap: 2,379 within 0.05%, then 44, 24, 7, 8 (to 0.5%), 7, 10, 14 (to 5%), 453 beyond.

**c. "TESS's periods are good to 0.1 to 0.3%"** describes the worst hundredth. (**computed**) Where Gaia and TESS agree, half do so within 0.001%; 95% within 0.02% (Prsa) and 0.05% (Kostov); 99% within 0.09% and 0.22%. Prsa's own stated errors: median 0.001%, 90% under 0.03%. As a reason for 0.5% it reads as if 0.5% were forced. It was a choice with room on both sides.

**d. "the same of 440"** is fair as far as it goes (+0.8 points, 1.2 standard error). 336 of the 440 are Kostov's, median G 14.0.

## 3. Is the comparison fair, both ways

**a. These are bright stars.** (**computed**) Median G 12.4; 99.5% brighter than 16. Outside OGLE's fields the table's median is G 18.0, and 19% of its stars are brighter than 16. The text gives a row for "brighter than G 12" but never says the faint four fifths aren't there at all. This is the thing a user most needs and doesn't get.

**b. How Kostov's list was made splits the rows.** (**computed**, and **read** from the list's columns) None of Kostov's 1,403 new binaries is in DR3's list, as expected of a list of binaries nobody had: the DR3 row is Prsa's alone, and 79% of the new-in-DR4 row is Kostov's. That is no selection on DR4's outcome, so it doesn't bias said against found. It does mean the two rows come from different catalogues. By list: Kostov's new 73.2% said, 73.4% found; Prsa's 93.0% and 92.3% (-2.1 standard errors); Prsa's stars new in DR4, 375 of them, 80.0% and 77.3% (-2.4). Small, and one of several comparisons, so I wouldn't put it on the page.

**c. The selection you name for long periods works the other way for short ones.** (reasoning; the lists' share of long periods **computed**: over 13.7 days 3.2% of Kostov's, 6.8% of Prsa's; over 20 days 0.5% and 2.7%) A star enters these lists only if TESS found its period, so mostly a true period under two weeks. A star Gaia lists at 30 days gets in when Gaia is wrong: said. A star Gaia lists at 2 days whose true period is 40 doesn't get in, so "found" among short listed periods is flattered. I can't size it from these files; it can't be large if few true periods are long, but the text gives only the direction that excuses the miss.

**d. Leaving Kostov's known ones out is right**, and the reason given is accurate. (**computed**) Of the 1,252 for which that list gives a DR3 period, DR3's agrees with TESS up to two in 772 and DR4's in 1,148. So the list was chosen on an outcome close to the one judged, and it still holds (91.0%, 91.2%). The wording "has 1,340 known binaries" is loose: the list has 2,065, of which 1,340 are table stars outside OGLE's fields.

**e. Not independent of test 4 star by star.** (**computed**) 159 of the 2,955 lie in Kepler's field. The lists weren't used, as the text says; no change needed.

## 4. Period against half

The numbers are right; the conclusion is too strong.

- "None of 36 with a second eclipse, against 57%" compares with the wrong group. (reasoning) If Gaia had doubled the period of a star with one visible eclipse, TESS would also see no second eclipse at the shorter period. Both readings predict 0 of 36. The 57% is the rate among stars where the periods agree, which neither reading says these should resemble.
- The better comparison is in your log and not on the page: of the 186 where TESS has half and `p_right` is 0.99 or less, 20% show a second eclipse at TESS's period, which settles those against Gaia. 0 of 36 against 20% (chance about 0.03%) says the stars the odds are sure of lack the one clear sign of a doubled period. That is real support for `p_right`, and it is all the support there is.
- OGLE's 11 of 11 can't separate the readings either: the bullet's own first sentence says the choice is OGLE's convention, and `p_right` was learned from OGLE.
- What would be left for "Gaia doubled it": a pair whose second eclipse is too shallow for TESS. (**computed**: the 36 are 25 of 2G-A and 11 of 2GE-A, Gaia periods 2.4 to 5.4 days, primary depth a median of 7.5%, a quarter under 3.8%. **memory**: a deep eclipse with no secondary at all is rare on a circular orbit; a shallow one by a small cool companion is ordinary.) So for the shallow ones the other reading is live.
- Kostov's list doesn't halve wholesale (**computed**): where it agrees with Gaia at `p_right` over 0.99 and gives a second eclipse, 8% are near-equal dips half a cycle apart, kept at the full period.
- Stronger support for "TESS's lists take the shorter period more often" than anything in the sentence (**computed**, in your log): against OGLE's own period TESS has half in 61 of 499.
- Why it matters: the clean list's "about 1%" stands or falls with it. TESS lists the period as Gaia has it for 93.2% of the 1,794, where `p_right` averages 99.1%. If the halves are convention, the clean list is as stated; if TESS is right in them, it is 6.8% off as listed. The first paragraph gives "6 of 1,794" and leaves the 116 to a bullet forty lines down.

## 5. Elsewhere on the page

- No contradiction found (**read**, whole page). "No test reached south of -28" still holds, since this is called a look. The ZTF figure (half in 24 of 2,983, 0.8%, where the odds are sure) sits beside TESS's 92 of 2,588 (3.6%) without clashing, as the bullet says TESS halves more.
- Two bands now point the same way for periods over 20 days: the disk's (6 points low, 121 stars) and this one (12 low, 107). "At least partly" is honest. The last sentence of "Untested corners" could say so, but it isn't needed.
- The 70 to 90% band came out 5.9 points high, 2.0 standard errors; the text names only the low one. Fine as it is.
- The bundle's README should carry the TESS lists' acknowledgements, as the Sources line promises (**not checked**).
- `tess_check.py`'s `LISTS` asks for fewer columns than the saved .tsv files were fetched with (**read** from their headers); harmless, but `get` no longer reproduces them byte for byte.
- Nothing in the addition is dead weight. The table earns its place.

## 6. Wording

First paragraph, replacing its last two sentences:

> TESS watches from space for weeks on end, so a daily alias can't mislead it. These are bright stars, nearly all brighter than G 16, as a fifth of the table's stars out there are. Since all of them are binaries, what is compared is the period's odds for a binary, 1 - `p_other`. The listed period agrees with TESS's, up to a factor of two, in 83.3% of them; the odds say 83.6%.

Paragraph after the table:

> Of the 1,794 with `p_good` over 0.9, TESS disagrees by more than a factor of two in 6, where the odds expect 6; it has half of Gaia's period in another 113 and twice it in 3 (see "Right against half" below). The band from 30 to 50% came out 11 points low, 2.4 standard errors. And of the 107 stars whose listed period is over 20 days TESS bears out 8%, not 21%. That is at least partly how such lists come about: TESS seldom finds a period over two weeks, so a star Gaia lists at 30 days gets into them mostly when Gaia is wrong. The same cuts the other way, by an amount I can't measure: a star listed at a short period whose true one is long isn't in them either. ("Agrees" is to 0.5%. I set that after a first count by the table's stricter rule, which gave 78.4% and took TESS's rounding for disagreement. The line isn't sharp: at 0.2% the 83.3% becomes 82.8% and the 6 become 15; at 1%, 83.6% and 4. One of the lists also holds known binaries it took in because a catalogue had their period wrong, 1,340 of them here. They are left out above; there the odds say 91.0% and TESS 91.2%.)

The bullet:

> - **"Right" against "half" is partly OGLE's convention.** When both dips look the same, nothing in the light says whether one orbit holds one or two. In 233 of 265 such disagreements I looked at, OGLE's own readings couldn't tell. TESS's lists take the shorter period more often: they have half of OGLE's in 61 of 499 stars, and where `p_right` is over 0.99 half of Gaia's in 92 of 2,588. OGLE lists 11 of the 92, all with Gaia's period. For 36 of them the newer list would say if it saw a second eclipse at the shorter period, which would show Gaia's to be doubled; it does for none, against 20% of the 186 with half of Gaia's period where the odds are less sure. So TESS has nothing against Gaia's period in these and can't confirm it either: two like eclipses folded onto each other and one eclipse counted twice look the same. `p_right` and `p_good` follow OGLE's convention; `p_good2` doesn't depend on it.
