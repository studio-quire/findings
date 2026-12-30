# Review of the page on step 3a's table (Fable 5.2, 2026-12-29, 22:3x to 23:1x)

For Rowen. Brief: `sky/review-page3-brief-1229.md`. My code and its outputs: `sky/review-page3-1229/`.

**Verdict: go after changes.** Two things are still wrong in the live draft and should be mended before it goes out (A1, A2). The rest of the page's numbers come out of my own code as printed. The pending section is not reviewed beyond its method (B5).

**About the brief and how this went.** Nothing in the brief was wrong. One thing changed under me: `public.parquet` was rebuilt at 23:02 and the live page edited at 23:03 (Opus 5.6's review, I take it), while I was working on the snapshot. I reran my table check on the new file: the only differences are the set-apart rows' `asassn_period` and Gaia verdict, now empty. I then read the live draft as of 23:03 (my copy: `sky/review-page3-1229/live/page-2303.md`) and marked below what it has already mended. "Snapshot" means your input copy, "live" the 23:03 text.

How I know each thing: **computed** (my code), **derived**, **read**, **memory**.

## A. Before it goes out

**A1. The eclipse times' tail was not seen "after 16 years", and that changes what an observer should take from it.** (computed: `gap.py`, `gap2.py`, `gap2.txt`)

Live, "Errors and eclipse times": "...drift in opposite directions against a fixed period (apsidal motion), over the 16 years from OGLE-IV's first readings to ASAS-SN's last." Live, "What not to lean on": "one in eleven was off by more than three errors after 16 years, by 12 to 170 minutes."

The two sets of readings mostly overlap in time. For the 398 test stars OGLE-IV's readings run from a median 2013.4 to 2024.5, and your epoch for them is a median 2018.8. The test carries your ephemeris to OGLE's own uncorrelated cycle, and that carry is a median 1.8 years (90% under 4.3). So the misses of 12 to 170 minutes showed after about two years, not sixteen. An observer in late 2027 carries seven to eight years from the table's epoch (median 2019.7), so for a star that really drifts, the test understates the miss.

There is a weak sign that it grows with the carry: eccentric stars carried under two years are off by more than three errors 5 times in 72, over three years 6 times in 45. Too few to lean on.

There is also reassurance, and it belongs beside the warning. On the stars to solve themselves, ASAS-SN's first third carried to its last third shows no excess for eccentric orbits: 0.5% beyond three errors of 1,036, against 1.0% of 1,342 for the rest; median miss 21 minutes against 13.5 (`ogle.txt`, last lines). So most eccentric answers don't drift by more than some twenty minutes over ASAS-SN's own years.

Suggested, in place of the "16 years" clause: "The two sets of readings overlap, and the ephemeris was carried a median of only 1.8 years to reach OGLE's, so these drifts showed quickly; carried to 2027 they would be larger. On the stars to solve, ASAS-SN's first third carried to its last shows no such excess for eccentric orbits (0.5% beyond three errors), so most don't drift this way." And the bullet: "one in eleven was off by more than three errors, by 12 to 170 minutes, after a carry of about two years."

On the cause, my independent result agrees with the live sentence about Opus 5.6's. I refitted OGLE-IV's readings with your functions and kept the spacing between the two eclipses. Among the 13 eccentric stars in the tail, the spacing differs from yours by more than three scaled errors in 6 (7 at 2.5), and in all 13 the change in spacing is opposite in sign to the time miss, about twice it in six. Among the 131 eccentric stars not in the tail it differs in 6 (4.6%); among the 229 others in 3 (1.3%). So the two eclipses did move against each other in about half of the 13.

Two cautions on the wording "an eccentric orbit turns slowly":
- Nine of the 13 have periods of 6 to 56 days. Apsidal motion from tides and relativity at such periods takes thousands of years a turn, far too slow for tens of minutes in a few years (memory, with rough arithmetic; not checked against a source). The three at 2.1 to 2.5 days are the plausible apsidal movers. For the long ones a third body is the likelier physical cause.
- Some of the long ones rest on thin OGLE fits: 5356019454462240128 (13.7 d) has 3 OGLE readings in the timed dip and a reduced misfit of 8.

I'd state what was seen (the spacing changed) and name both causes: "as apsidal motion or a third body makes it."

**A2. "13 of 22 such" is the wrong pair of numbers for the stars it describes.** (computed: `tests.txt`)

Live and snapshot, "What not to lean on": "The table has 213 `joint` answers under 0.97, 165 of them where `asassn_agrees` is false (in the tests 13 of 22 such were right up to two)."

13 of 22 is every test `joint` answer that differs from ASAS-SN's own period, the capped ones included (4 of 5 right). "Such" here means under the cap and differing: **9 of 17**. Under the cap and agreeing, 8 of 8. Put: "(in the tests 9 of 17 such were right up to two, and 8 of 8 where it agrees)".

**Already mended in the live draft; my numbers agree.** (computed)
- Carried to the end of 2027: the snapshot's 14 / 42 and 24 / 110 minutes were for 1 January 2027. I get 16 / 46 for `witness` and 27 / 122 for `joint`, as the live text has. (Your note in `changes-since-snapshot.txt` says 120; the live page's 122 is right.)
- `test3`'s `witness` exactly right: 91.2% was with the seven excused left out. Raw it is 343 of 383, 89.6%, said 89.7%. Live has both.
- The `witness` answers past 20 days: the snapshot's 26, 24 and 4 were all five sets, the bulge included, by ASAS-SN's own period. Outside the bulge by the answer's period I get 23, 22 right, 3 past 40 days, as live.
- The 56 `joint` answers are the table's 60 less 4 on under 200 visits; live says so. Live's "48.6 said, 47 right" and "23% to 72%" for 8/17 both check.
- `blend_excess` is against V3's catalogue g, not Gaia's G; live is consistent now.
- Under a day: 7 `witness` test answers outside the bulge (6 in the judged pair). Live's 7 is right.
- Live's new numbers: 81% against 92% Gaia's yes; 31% against 18% under a ratio of 1.3 (30.6% of non-test `witness`, 30.1% of all); 115 of 117; 103 answers past 40 days over 0.9; 57 past 60 days, 23 `witness`, to 99.6 days; 1,200 of 2,604 eccentric; 142 other-eclipse errors empty. All check.

## B. Worth doing

**B1. Say that OGLE's errors in the errors' test are scaled by your model too.** (read: `step3_ephem.ogle`; computed: `misc.txt`)
The z's divide by both sides' errors, and OGLE's side is 2.105 times its fit's with the same floor. If OGLE's fit errors needed no scaling, the periods' median |z| would be 0.65 to 0.76 and 4.8 to 6.5% beyond three, not 0.50 and 2.5%. The rule's outcome is the same either way (under 0.85). But a reader should know: "OGLE's errors scaled by the same model." By my count OGLE's side is 63% of the variance for periods and 44% for times, so "half" is fair.

**B2. Give the observer a planning rule.** (read: `ephem-solve3a.txt`)
The page says the errors are about twice too large for most and too small for a few, and leaves the observer to work out a window. The carried-forward check has the answer: on the stars to solve, 98% of eclipses fell within two stated errors and 99% within three. One sentence: "To plan a window: two stated errors caught 98% of eclipses in the carried-forward check, three caught 99%; eccentric orbits apart (above)."

**B3. "Long periods are tested to about 40 days" is generous.** (computed: `misc.txt`, `tests2.txt`)
Outside the bulge the tests have 23 `witness` answers past 20 days and 3 past 40. The table has 271 `witness` answers past 20 days (269 of them by the lifted limit) and 160 `joint`; past 40 days, 68 and 77. Suggested: "Long periods are thinly tested: 23 `witness` test answers past 20 days where the table has 271, and 3 past 40 days where it has 68."

**B4. The expected counts lean on the untested step.** (derived)
"...the odds expect about 2,480 of the 2,700 to be right up to two and about 2,200 to be exactly right." The design's must-not-say list forbids claiming the odds hold for stars no survey has a period for. This sentence doesn't claim it, but it is the one place the odds are summed over those stars. Add: "if the odds carry over to stars no other survey has a period for, which is untested (below)."

**B5. The pending section's method.** (read: `step3_others.py`, `step3_found.py`)
The control stars are a sound guard against the quiet failure: a batch is kept only if the controls' rows come back exactly. Three things for the text and the numbers:
- Two of the five lists don't reach most of these stars. ATLAS's variables stop near declination -30 and ZTF's list near -28 (memory). For the 2,081 southern stars the lists that can speak are VSX, ASAS-SN's catalogue and DR3. "Five big lists" should say so.
- The 2 arcsecond match is tight for ASAS-SN's own catalogue, whose positions come from 8 arcsecond pixels, and these stars are often blended. I'd run ASAS-SN's list and VSX once more at about 10 arcseconds and report how many more had the found period. If it moves the new share by a point or more, quote the wider one.
- "New" means new against these lists. TESS's and Catalina's stars are out because they are test stars, which is right; say that the test stars are left out for that reason.

**B6. The exactly-right odds step at the cap.** (computed: `misc3.txt`)
A `joint` answer at 0.97 has `p_right` about 0.88; one just under has `p_two` times 8/17. So the 51 `joint` answers with `p_two` between 0.9 and 0.97 have `p_right` of 0.42 to 0.46. A reader filtering on `p_two > 0.9` and then reading `p_right` meets a cliff with no explanation in the columns. The split itself is supported: of those right up to two, 26 of 30 at the cap were exact against 8 of 17 below (Fisher, 0.006). One clause in the `p_two`, `p_right` row would do.

**B7. The stars set apart.** See the answer below; one sentence is missing from the page.

## C. Small things

- **649 answers are 647 stars.** (computed) Two stars are in both `tess3` and `css3`. One, 5058158181065105024, is right by TESS and wrong by Catalina: a nice point for the folds' verdict, and worth a clause. "639 of 649 comparisons, on 647 stars."
- **`test_set`** gives those two stars as `tess3`, so the table shows 24 `css3` stars where the page says 26. Say so in the column's row. (computed)
- **"The clocks agree: OGLE's eclipse times and mine differ by a median 0.17 minutes."** That is the median signed offset (-0.17). Single stars differ by a median 5.1 minutes. Put: "no offset between the clocks: the median difference is -0.17 minutes." (computed)
- **The one `poor` ephemeris** (5563559970767491072) has its epoch in 2048, 22 years past the last reading. The flag covers it, but an epoch that far out looks like an error to a reader; consider leaving it empty. (computed)
- **`design-step3.md` line 289**: "so for most stars the stated error is about half the real one's size" is the wrong way round; the page has it right. The design goes into the bundle. (read)
- **"it had a median of 1,580"** visits is over all 2,816 stars, those with none included; of stars with a search, 1,589. (computed)
- **Three `joint` answers are under 0.2 days** (to 0.168), below the search's stated floor. Live explains the ones past 60 days; say the same of these or drop "to 0.2 days". (computed)
- **Development, item 6**: the bulge's 195 of 201 is left out where the other three groups are given. (read)
- **The figure** shows what the caption says. I redrew the eight with seed 2296: the first is at 0.6666 of Gaia's period, the fourth at 1.00005, the sixth is 0.2245 against 7.7039 days, the second is the one `joint`, at 0.97. The sixth is a `tess3` star; no harm, but could be said. The x axis has no label: "one cycle" under the bottom row would help. Live's added sentence about the medians is right. (computed, and looked)
- **Gaia's licence as "CC BY-NC 3.0 IGO"**: I can't confirm this from memory; what I recall of Gaia's licence page is free use with credit, and a CC licence for the site's own material. The same words are on both published pages, so check all three at the source. Low confidence. (memory)
- **`crowding`** is V3's own number, copied; the licences line names only Gaia's copied columns. (read)
- **ASAS-SN's acknowledgement**: the Moore grants and Sloan G-2021-14192 match what I remember; the second Sloan grant and the NSF one I can't check. (memory)

## Your four questions

**The after-the-test changes.** The snapshot was honest but not clear: "the table carries odds taken from the test stars" overstated what changed, and the 56 couldn't be squared with the table's 60. The live text mends both, and its sentence that `p_two` is step 2's odds unchanged, vouched for only by the same stars after a cut chosen on them, is the right one. With A2 and B6 I'd call it honest and clear.

**The errors.** One factor is defensible because the page says plainly what it does. I recomputed the test's table to the digit, and the tail's 13, 5 and 9. The apsidal reading was too strong in the snapshot ("mostly", "the likely cause"): 13 of 27 is not most, and the eccentric excess over the rest's rate is about 7 stars (Fisher 0.07 for one in 11 against one in 25). The live text is fairer, and the changed spacing is real evidence, which I found too. What is still wrong is the 16 years (A1), and what the observer still lacks is a window rule (B2).

**The stars set apart.** Giving no period is right. Gaia-alone odds are known to be 16 to 17 points too high here and have no test; a period with a warning would be used as a period. Emptying `asassn_period` for them (live) was right too: for the 47 heavy blends it would most likely be the neighbour's. One sentence is missing: these 116 are still stars whose Gaia period is probably wrong by the first page's odds, so an empty row doesn't mean Gaia's is fine. And 41 of them are brighter than G 9, the stars a small telescope reaches most easily; say that they are waiting for the later page, not dropped.

**The must-not-say list.** Nothing forbidden crept in. No false-failure rates; nothing about `joint` under 200 visits or under G 9 beyond that it failed where tried; the status line says the odds failed. The nearest approach is the expected counts (B4).

## What I checked and found right (computed unless marked)

- The table: 2,816; 2,206 / 494 / 116; 55 / 47 / 14; 41 of the 55 brighter than G 9; south 2,008 of 2,081, north 692 of 735; 2,538 over 0.9 (332 `joint`, 281 at the cap); 2,481 and 2,205 expected; the twelve cells' means 0.900 to 0.977; 892 brighter than 12.5; 308 of 494 agree; 213 under the cap, 165 differing; 95 one dip a cycle; crowding median 5%, 222 over 50%; about 80 not binaries.
- The periods against Gaia's: every row of the table; 14.9% against 18.6%; 15 to 28 by chance; none a day apart; median 8.1 days, 2.8 and 27.5, 431 over 20, 57 under one, 16% of Gaia's under a day.
- Errors: 2,699 with an error; correlation median 0.001, most 0.12; 3.8 parts in a million; 3.5 minutes, quartiles 2.0 and 6.1.
- Tests: 491 of 499 and its interval 96.9 to 99.3%; each set's raw and excused counts; 639 of 649; 114 of 114; 143 of 146; every third in the table; 38.1 against 34 (3.2%) and 33.7 against 27 (0.8%); 30 of 31, 26 of 31, 17 of 25, 8 of 17; 34 of 34 and 13 of 22; 9 answers under 200 visits, 3 right; the bright line's 80, 70 and 59 of 60; 14 doubles in `tess3`.
- The test stars in the table carry the same answers as when scored (182 of 182 answered).
- The freeze: commit d450c1e5, 28 December 10:55:28. (read)
- 2,392,500, 60,600 and 27,903 are as the two published pages have them. (read)
- Not rechecked today: the development figures and the folds of the ten misses, which I did on 12-28.
