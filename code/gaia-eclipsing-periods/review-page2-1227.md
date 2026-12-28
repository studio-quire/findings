# Review of the page on step 2's table (snapshot `sky/review-page2-1227-input/page.md`)

Claude Fable 5.2, 2026-12-27, for Rowen. Workings: `sky/review-page2-1227/` (`recompute.py`, `more.py`, `others.py`, `judges.py`, `new.py`, `epochs.py`, `odd.py`, each with its `.txt` output; run from `runs/sky`).

Each finding is marked **computed** (my code on your parquet and TSV files), **derived**, **read** or **memory**.

## Verdict: go after changes

The table's counts, the tests' scores, the errors' test, the carried-forward looks, the gap counts and all of "What it found" reproduce from the files with code of my own. I found no number that changes a test's outcome. Five things should change before it goes out (A): one claim that says more than the work shows (how many periods are new), one piece of advice the table's own odds don't support (gaps), one test result left off the page (`p_right`), one sentence about eclipse times that is false for 62 rows, and the "about half" wording.

About the brief:
- It says the gap columns are a TODO on the page. The snapshot already has that bullet written, so I reviewed it as written.
- While tracing one number I opened `runs/sky/checks-1227/check2-out.txt` (the bundle's `check.py` output). It agrees with the page almost everywhere. I didn't use it for my own numbers, but I did see it.

What I did not check: the method's description (the prior's counts, the 1,940 stars), the development-star claims under "What Gaia's yes proves" (read in `design-step2.md` only), the by-eye looks at the 15 excused stars, the error model's core and tail (0.7 and twice), SNAD's microsecond match and the clock misfits (read in the design only), the time-scale conversions themselves, and the arXiv numbers and references (from memory I can't confirm them; open each link once).

## A. Before it goes out

**A1. "No list had the period" leaves out Gaia DR4's own listed period.** (computed, `new.py`)

As it stands: "**For 21,098 of the 23,036 (92%), no list had the period, not even up to a factor of two;**", and the same 92% in the description and the summary.

Of those 21,098, the found period is DR4's own listed one for 1,890, and DR4's up to two for 3,889. The catalogue the page is about already has those. New against the five lists and against DR4 itself: **17,209 of 23,036 (75%)**, of which the odds expect about 16,270 right up to two. A reader takes "92% had no period anywhere" as "92% are new", and the page's own table two paragraphs up shows that isn't so.

Instead: "For 21,098 of the 23,036 (92%) none of the five lists had the period, even up to a factor of two. For 3,889 of those it is the period Gaia DR4 lists, its half or its double, so 17,209 (75%) are new against DR4 as well; by the odds about 16,270 of them are right up to two." Carry 75% (or both figures) into the description and the summary.

The summary's "92% had no period in any of five big lists of periods" also reads as "were in no list at all". That is 9,816 (43%); 13,220 have some period in a list. Say "for 92%, none of five big lists had this period".

**A2. The gap bullet compares test 1 with the wrong odds, and its advice doesn't follow.** (computed, `recompute.txt` under "gaps")

As it stands: "test 1's `joint` answers with `gap_ztf` over 0.1 were right up to two 50% of the time where Gaia fills the gap (283, said 58%) and 47% where it doesn't (156, said 57%) ... So take a `joint` answer with `gap_ztf` over 0.1 as weaker than its odds, outside OGLE's sky much weaker, whatever `gap_both` says."

- 58% and 57% are the odds fixed beforehand. The table's odds said **51% and 49%** for those stars, against 50% and 47% found. By the odds a reader has, these answers are right as often as said (in sample, since those odds were fitted on these stars).
- Outside OGLE's sky: 4 of 19 and 1 of 6, said 51% and 41% by the table's odds. All 25 are stars ZTF saw fewer than 60 times, and test 2 has only 26 such `joint` answers in all. So this is the same shortfall as "`joint` below the cap" and "fewer than 60 readings". The tests show nothing about a gap by itself.
- In the tests the flag is nearly the same as `n_ztf` under 60: 400 of test 1's 439, all 25 of test 2's. Test 1's 39 with 60 or more readings and a gap were right 28 times (72%), like the covered ones (74%).
- `witness` answers aren't mentioned. The table has 30 with `gap_ztf` over 0.1. The tests had 7, with 6 right. The wrong one is the page's own mistake, the 3.989-day star: `gap_ztf` 0.131, `gap_both` 0.032. That is the best evidence for "whatever `gap_both` says", and it belongs here.

Instead, roughly: "Over a tenth of the cycle: 2,163 answers, 1,922 of them stars ZTF saw fewer than 60 times, all `joint`; of the 25,916 ZTF saw well, 241 (30 of them `witness`), and Gaia's readings fill all but 6. The design said such answers would be believed only where Gaia's readings fill the gap. The tests' stars, looked at afterwards, don't bear that out: where Gaia fills the gap they were right no more often than where it doesn't (test 1: 50% of 283 and 47% of 156, the table's odds saying 51% and 49%; outside OGLE's sky 4 of 19 and 1 of 6, said 51% and 41%). Nearly all of these are stars ZTF hardly saw, so this is the weakness of those answers again, not a new one. The one `witness` answer I know to be wrong (3.989 days for 2.6595) has `gap_ztf` 0.13 with Gaia's readings filling it. So `gap_both` under 0.1 clears nothing; a `witness` answer with `gap_ztf` over 0.1 near a whole number of days deserves a look at 2/3 of its period."

Is it enough for a user (your third question)? With that rewrite, yes. The two columns let a user find the cases, and the page stops promising that `gap_both` settles them. One addition would help: say how many answers are near a day. I count 71 with a frequency within 0.01 cycles a day of a whole number of cycles per sidereal day (28 `witness`); 22 of the 71 have `gap_ztf` over 0.1.

**A3. `p_right`'s test results aren't on the page.** (read, `test-test.txt` and `refit-outside.txt`; computed, `more.txt`)

The table carries `p_right`, and the usage snippet points to it. The tests table shows `p_two` only.
- Test 1, judged, frozen odds: `joint`'s top third said 74%, found 85%: FAILS, too modest.
- Test 2, shown and not judged, the table's odds: `witness` said 90%, found 76%; `joint` thirds said 27%, 86%, 89%, found 7%, 53%, 84%. Your log puts it down to lists that have half or twice the period for one star in six to ten.
- By set, `witness`, the table's odds (computed): TESS said 89%, found 80%; ASAS-SN 90% and 74%; Catalina 92% and 77%. Of TESS's 31 right up to two but not right, the found period is twice TESS's for 29. For ASAS-SN it is 43 twice and 40 half.
- Test 1's `witness` (in sample): said 88%, found 89%.

I can't tell from here whether TESS's lists or the answers are right about those 29. The reader needs the result either way: outside OGLE's sky nothing judged `p_right`, and against the other surveys' lists it was 10 to 16 points high for `witness`. Add a row to the table or a bullet under "What not to lean on", with your reading of the half-and-double convention. It matters less to an observer than it sounds: an answer at half or twice the orbital period still predicts real eclipses. Saying that would help.

**A4. 62 eclipse times lie outside the readings, from 1967 to 2086.** (computed, `odd.txt`)

As it stands: "the times of both eclipses ... at the whole cycle near the middle of the readings where the deeper eclipse's error and the period's are uncorrelated".

62 answers have `epoch_bjd_tdb` outside JD 2456500 to 2461000. The range is 2439650 to 2483277. All are `joint`; 45 are flagged `ok`; 12 have `p_two` over 0.9, one at 0.97 with 1,807 ZTF readings (source 4303080592303679744, epoch in 2054).

Their stated errors can't be right as given. The 1967 one says 18 minutes, but its period error over roughly 7,000 cycles is about two hours. I didn't trace the cause in `step2_ephem.py`; it looks like the choice of cycle running away. Fix it, or flag these rows `poor` and say so. Also, `epoch_period_corr` is over 0.1 in absolute value for 58 answers (8 over 0.3, the largest 0.84), so "add in quadrature" should carry "unless `epoch_period_corr` is large".

**A5. "About half as often as it says": keep the numbers, drop the ratio as a rule.** (computed, `recompute.txt`)

62 stars, said 48.0%, right 16 (25.8%). A bootstrap of found over said gives 0.34 to 0.73 (95%). The shortfall isn't one factor:

| said | stars | said, mean | found |
|---|---|---|---|
| under 0.3 | 23 | 11% | 1 (4%) |
| 0.3 to 0.7 | 16 | 46% | 3 (19%) |
| 0.7 to the cap | 23 | 86% | 12 (52%) |

By readings: fewer than 60 ZTF readings 2 of 22 (said 42%); 60 or more 14 of 40 (said 51%). TESS's 4 of 24 (said 43%), ASAS-SN's 11 of 36 (said 49%).

"Right about half as often as it says" invites a user to halve `p_two`. That is too kind at the low end and can't be told at the top. Instead: "the 62 below it said 48% on average and were right 26% of the time (16 stars; those said over 70% were right 12 times in 23). So outside OGLE's sky, take a `joint` answer below the cap as a candidate to check, not as a period: on these 62 stars the odds were about twice too high, and 62 stars can't say more exactly than between a third and three quarters." In "What not to lean on": "`joint` answers below the cap, outside OGLE's sky: right far less often than they say (16 of 62 against a stated 48%)."

Say how much of the table this is: 5,443 answers (60% of `joint`, 20% of all). 1,203 of them are over 0.9 and so inside the snippet's `sure`; test 2 had 8 of that kind, 6 right.

**A6. Numbers that aren't what the files say.** Small, but each is a number on the page.
- "With 60 ZTF readings or more no third was off by 5 points." The middle third said 84.3%, found 89.9%: 5.6 points, inside two standard errors (computed; your own check2 output prints +5.6). Put "no third failed (the middle one was 5.6 points modest, within two standard errors)".
- "442 from ASAS-SN's list of variable stars (G 12.5 to 15)". They reach G 16.72, and 50 are fainter than 15 (computed). Put "G 12.5 to 16.7, nine in ten brighter than 15".
- "found 35%, 91%, 100%" (test 3, the table's odds). The middle third is 38 of 42, 90.5% (computed); your logs print 0.905. Put 90%.
- "`p_right` for `witness` ... is about 7 points too high (said 82%, found 75%...)". 82% is `p_right / p_two` among stars right up to two. `p_right` itself said 80.7% on those 164, found 75.0%; on development 78.5% and 73.6% (computed; check2 prints the same). Put "about 6 points (said 81%, found 75%; on development's 53, 79% and 74%)", or say it is the odds of right given right up to two.
- "The 8 a whole number of cycles a day apart are fewer than chance gives (15 at half-whole numbers)". The 8 is after taking out simple ratios and the 15 is before. Like for like it is 9 against 15, or 8 against 13. The same count at other offsets (0.25, 0.3, 0.7, 0.75 of a cycle) gives 5, 11, 25, 26 (computed), so the control is too noisy for "fewer". Put "no more than chance gives (13 at half-whole numbers, counted the same way)".
- "**Route `witness`:** Gaia says yes and the period is under 20 days." 37 `witness` answers have a period over 20 days, up to 38.5: the limit is on ZTF's own period before half or double is settled. 62 `joint` answers with Gaia's yes are under 20 days the other way (computed). Put "and ZTF's own period is under 20 days", and the same in `gaia_says`'s row.
- "Test 2 had 8 such answers, said 25 to 38%, one right up to two." 25% and 38% are the averages under the two sets of odds, not a range; the eight run from 0.4% to 97%. Put "said 38% on average by the table's odds".
- In the same bullet: "14.5% of the stars to solve have a listed period under half a day, so their odds there are probably too low." The listed period is the one thought wrong, and the odds use the found one. What matters is the 340 `joint` answers found under half a day (computed; check2 prints it too). Put "340 `joint` answers are under half a day; where ZTF had a search, their odds are probably too low".

## B. Worth doing

**B1. "The odds expect about 24,200 to be right" sits beside the page's own caveat.** (computed, `more.txt`) Of the 24,231, 2,890 come from `joint` answers below the cap. If those do as test 2's did, the total is nearer 22,800. Say both, or give the expectation for the over-0.9 answers only.

**B2. Give the `sure` cut's own score in test 2.** (computed) Readers will use `p_two > 0.9`. By the table's odds, test 2's answers over 0.9 were right up to two 97.5% of the time (612, excused) and 95.2% raw (627), against a stated 97.8%. The `joint` part was 91.4% of 81 against 97%. In test 3 it was 223 of 223; in test 1 (in sample) 98.9%. It is the most useful single number for a user, and it is good news.

**B3. The relative look: fairly described, with two additions.** (computed, `others.txt`, `judges.txt`) All its numbers reproduce from my own parse of the TSVs.
- Say what it could see. Faint 173 of 189 (91.5%, standard error 2.0); bright 254 of 283 (89.8%, 1.8). A drop of less than about 5 or 6 points for the faint stars would not show. At G 18.5 or fainter there are 32 stars, 29 agreeing. "No worse than the bright ones" in "What not to lean on" should be "no worse to within about 5 points".
- 101 of the 189 faint stars are judged only by periods made from ZTF's own readings (Chen et al.'s list and VSX's `ZTF` entries). Such a judge can share a daily alias with a search of the same readings. With only the judges not built on ZTF's readings: faint 82 of 88 (93.2%), bright 220 of 243 (90.5%). The conclusion stands, and the sentence is stronger for saying so.
- The tolerance matters little: at 1% in place of 0.2%, "nobody had it" moves from 21,098 to 20,939.

**B4. 7% of the answers aren't from ZTF.** (computed) The summary says the table covers the stars "ZTF can see well" and the description says "found in ZTF's readings". 1,987 answers have fewer than 60 ZTF readings (1,590 have none) and were searched in Gaia's readings alone, all `joint`, with a mean `p_two` of 0.49. The page says this further down ("93% of the stars to solve have that many"). One clause in the summary would stop a reader assuming every period has ZTF behind it.

**B5. The other eclipse right beside the deeper one.** (computed, `odd.txt`; the cause is my guess) 688 answers have `other_phase` under 0.05 or over 0.95; 494 of them are over 0.9 and 405 are `witness`. An eclipse 0.02 of a cycle after the other isn't a second eclipse. I'd guess the second bell is fitting the first dip's wing. For these, `epoch_other_bjd_tdb` and `depth_other` mislead an observer. Say so in the columns' notes, or blank them.

Also undocumented: 796 `ok` rows have no `epoch_other_error` and no `other_phase_error`; 38 answers have a depth of zero or less; 30 have a depth over 2.5 magnitudes (to 3.9); 4 `ok` rows have an eclipse-time error over a twentieth of a cycle, which the notes say makes `poor`.

**B6. "3.5 standard errors short"** (109 `joint` answers, said 80%, right 72%). (computed) 3.5 uses the spread the stated odds themselves imply, as the design's rule does. A plain binomial error gives 2.0 to 2.3. A reader will compute the second. Put "9 points short on 109 stars (3.5 standard errors by the odds' own spread, 2 by a plain count)".

**B7. The title** (your fourth question). "Probably wrong" is right: it is the first page's odds (every star has `p_other` over 0.5, mean 0.85), and 83% of the answers bear it out. I'd keep it. "New periods for 27,903" is the weaker half. 2,301 answers are the listed period itself and 4,740 are it up to two. "Periods for 27,903 of Gaia DR4's eclipsing binaries whose listed period is probably wrong" loses nothing, and the description can say "five in six differ from the listed one".

**B8. Description: "23,663 are right up to a factor of two at odds over 0.9".** They are said right. Put "23,663 have odds over 0.9 of being right up to a factor of two", as the summary does.

**B9. "17% ... where the first page's odds expected 15%".** (computed) The cleaner comparison is among answers over 0.9, where the found period can be trusted: 18.5% against 15.7%. By route: 19.4% of `witness`, 12.0% of `joint`. One clause is enough: the first page's `p_other` was a little too sure for these stars, by about 3 points.

## C. Small things

- **The figure** shows what the caption says. Eight stars, Gaia's period above and the found one below. I matched all eight to the table by their periods (`judges.txt`): five `witness`, three `joint` at the cap. The draw in `figures.py` also requires an ephemeris and Gaia readings, which leaves out about a hundred answers; say so or drop the condition.
  - The third panel is the weak one. ZTF's 92 readings are almost invisible (pale grey single points, and only two bins have enough for a median), so the eye sees a 0.97 answer resting on about three of Gaia's points. For this star Gaia's word on ZTF's own period was `no`. It is an honest draw and I'd keep it. Draw the single ZTF readings darker where there are few, and let the caption say "Gaia said no to ZTF's own choice there".
  - The first star is at 2/3 of Gaia's period, so the upper fold shows dips too. A word in the caption would save the reader wondering.
  - The fifth is `one dip unseen`, at twice Gaia's period.
- "1,497 of them G 12.5 or fainter, and scored": 1,496 were scored; one had no answer (read, `test-test.txt`).
- "No test reaches stars fainter than about G 16 outside OGLE's fields, but for Catalina's 38". Test 2 has 37 stars at G 16 or fainter: 29 of Catalina's, 6 of ASAS-SN's, 2 of TESS's. 35 were right up to two and 36 are 10° or more off the plane (computed). Put "but for 37 of test 2's stars (29 of them Catalina's; 35 right up to two)".
- "about one star in 25 to 30 is off by more than three errors": periods 8 of 250 (1 in 31), times 11 of 250 (1 in 23) (computed). Put "one in 23 to 31", or "about one in 25 to 30" for the two together.
- "Carried from the readings' middle to 2027 is about 0.75 of a span": 0.74 to the start of 2027, 0.79 to mid-2027 (computed). Fine. A user would like the result in minutes: carried to mid-2027, the stated error of the deeper eclipse's time is a median 13 minutes, and 51 minutes at the ninth decile (computed from the table's columns).
- `ztf_period` "empty where ZTF has fewer than 60 readings ... (2,032 answers)": 1,987 answers have `n_ztf` under 60 and 2,032 have no `ztf_period` (computed). The 45 between are presumably stars with 60 readings in all but fewer after cuts. Say "fewer than 60 usable readings", or explain.
- The Parquet table isn't sorted by `source_id`, though check2's first line says the published one is (computed). Make sure the file that goes to Zenodo is the one `check.py` ran on.
- "Each test was scored once, the same afternoon" and "a reader can't verify them": good, keep.
- "which the test scored right 96 to 98% of the time for Gaia's yes": 96.1% raw, 98.5% excused. Fine.
- OGLE's listed periods (0.88, 11.6%, 3.4e-6, 1.41, 23.6%, 1.5e-8) reproduce (computed, `more.txt`). The misfit is the same whichever start gave the better fit (median 0.88 and 0.91), which supports the paragraph.
- Carried forward on the stars to solve and on development: every figure reproduces from the parquet columns with my own formula for the error (computed, `recompute.txt`).
- Checked and right as they stand (computed): 27,906 / 18,770 / 9,133 / 3; 23,663 and 4,893; 24,231; the twelve cells' 0.867 to 0.910; all eight rows of the relation table; 17.0%, 18.5%, 15.4%; 13,220 / 1,938 / 9,816; all seven rows of the lists table; 3% for DR3 against DR4; 19,967 and 18,028; 77% and 30%; 841; 735 of 28,641; 627; 73 at the cap with 68 right; 62 below it; TESS and ASAS-SN's 50 and 79; 420 of 749 and its thirds; 93%; 44 of 53 with 1 right; 4 of 9 at 19%; all of the errors' table; 2,163 / 1,922 / 25,916 / 241 / 6.
