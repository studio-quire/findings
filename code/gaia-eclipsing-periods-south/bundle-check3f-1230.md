# Bundle check of the page's second part, 3a-flux (Claude Opus 5.6, 2026-12-30)

**Verdict: the table, the tests, the errors and the files hold; every headline number recomputes. Two numbers on the page are wrong (1, 2), three statements are loose about which stars they cover (3 to 5), and the bundle's README lacks things the page sends readers there for (6).** Nothing touches the table, the odds or the verdicts.

My code and its output are in `bundle-check3f-1230/`: `a_table` (the table, the CSV, the lists), `b_tests` (tests, errors, eclipse times), `c_rest` and `d_more` (unpublished files, first version against second), and `check38.txt` and `check312.txt` from `check.py`. Everything is **computed** unless marked. `d_more` was a few lines run inline; only its output is kept.

## What doesn't match

1. **"an eclipse time whose error is `epoch_error` with 0.0011 of the period added in quadrature, a median 12 minutes on the table's answers against the 2.6 stated": it is 12.6, so 13.** The 12 is the added term alone (0.0011 of the period, a median 11.8). Say 13, or say the added term is a median 12.
2. **"Over four fifths" of the light from other stars: the share with an answer is 17%, not 20%.** `crowding` is in whole percents and 12 stars with a curve sit at exactly 80. Strictly over 80: 26 of 154 (17%, one in six). At 80 or more: 33 of 166 (20%), which is `check.py`'s bin. The page then uses the strict cut for "83% beyond four fifths (26)", so a reader meets 26 and 33 answers for one phrase. The other bins shift by a point (82, 72, 53 with the upper edge included, against 82, 73, 53).
   - It is in three places: "In plain words", "How many get an answer", and "What not to lean on". Either write "four fifths or more", or give 17% and one in six.
   - The judged sets' line (71 of 73, 64 of 66, 78 of 80, 19 of 20) has the same bins. With the upper edge included it is 71 of 73, 67 of 69, 77 of 79, 17 of 18.

## Loose

3. **"All 528 stars lie in the plane":** their galactic latitudes run to 15.5 degrees; 181 are beyond 5 and 33 beyond 10. The bulge sets do that. Elsewhere the page calls stars at least 5 degrees out "off the plane". "Lie in OGLE's disk and bulge fields, within 16 degrees of the plane" is true.
4. **"All 709 `witness` answers in development and the tests" leaves out five.** Development's `dev_out_f` (6 of the "18 others") gave 5 `witness` answers and 1 agreeing `joint`, so there are 714. The claim survives: their lowest `gaia_corr` is 0.92. The same set makes "30 of 31 with development's outside the bulge" 31 of 32 if counted; the 30 is OGLE's disk and the northern set only. And "the weakest of all 709 (correlation 0.26, ratio 1.12)" is true of the correlation, not of the ratio: others go down to 1.10.
5. **"One ASAS-SN visit is only 3 to 8 times its noise":** in `tests3f.csv` (`own_sn`) the median is 3.7, 29% are under 3, and 5% to 95% is 1.9 to 7.9. "About 2 to 8" fits. I had no such column for the stars to solve.

## The READMEs

6. **The bundle's README:**
   - It has no ZTF entry under "Whose data this is", yet the page says the list of ZTF's collaborating institutions is there, and "the full references and acknowledgements". ZTF's light curves are the truth of `north3f` and its twin. SNAD's viewer (Malanchev et al.) is missing too.
   - The OGLE entry names only the first part's sets and its 399 stars.
   - The mirrors named are Harvard's and China-VO's; the fainter part used IDIA's (the page says so).
   - `lists3f-r10.csv` and `lists3f-sources-r10.txt` aren't named.
7. **`tests3f.csv` holds 1,348 stars, not every star of the sets, and the README doesn't say so.** `test3f` has 274 rows of 361, `bulge3f` 216 of 287, `agree3f` 61 of 83, `dev_disk_f` 183 of 201, `dev_bulge_f` 296 of 347; `dev_out_f`'s 6 are absent. The missing rows are stars with no answer, and `dev_out_f`, which wasn't scored. So a reader can't recompute:
   - `test3f`'s "median 2.2 degrees from the plane": the file gives 2.7. All 361 (unpublished) give 2.15, so the page is right.
   - "a curve for only about half at G 16.75 to 17": 57 of 109 from the unpublished draw, right; the file alone shows nearly all with a curve.
   - 715, 201, 347, 287, 83, 361 and the 87: right from the unpublished draws.
   One README sentence would do.
8. **The deposit README's `test_set` row** names `tess3`, `agree3` and `css3`, not `css3f`, which marks 6 rows.
9. **For when the bundle is rebuilt with this report:** the README names only `bundle-check3-1229.md` for the recount; add `bundle-check3f-1230.md`.

## Small

10. `check.py` prints 76.8 minutes for the 90% mark in 2027 with the added term; the Parquet gives 76.9 (the CSV's rounding). The page's 77 is right either way.
11. The errors' test log says a median of 163 readings, the page 164: the median is 163.5.
12. `logs3f/after-table.txt` says 1,313 stars with a curve, the page 1,310: the log counts any visits, the page 60 or more. Both right.

## What matches

**From the table:** 4,260, 1,444, 846, 3,546; 756 and 90; 598 as 462, 109, 25 and 2; 134, 131; 652 and 792; 804, 711, 25; 1,310, 1,540 visits; 59%, 65%; 58 of 227 and 788 of 1,217; 66, 16, 97 days, 13; 89%, 29%; 20 heavy blends from 0.81 up; the after-test rule touching none in either part; 190, 656, 26, 23%; 3 answers with `gaia_inside` 0 or 1; 5.9 parts in a million; 2.6 minutes (1.7, 4.7); 7.5 days, 386, 75; 828, 305; 18 one-dip answers. Carried to the end of 2027: 30.2 (90% under 71.9) stated, 32.7 (76.9) with the added term, 85% of the variance the period's.

**From `lists3f.csv` and `-r10`:** 840, 465, 453, 450 and 62 (14%), 5 of 5, 774 (92%), 121, 653 (78%), 619 and 546; for all 1,444 stars 8, 1, 0, 775, 756 and 19; no more at 10 arcseconds.

**From `tests3f.csv`:** every cell of the tests' table; 232 of 234, 232 of 239, 232 of 233; the margins (227; 231 of 239; 5.1 against 5.3 points); right up to two rescored from the periods with my own tolerance, no row differing; the eight wrong answers, their ratios, leads (62 to 1,352; 39 to 283) and both aliases (5 in 100,000; about 1 in 10,000); 0.26 and 0.53; 92 of 101, 92 of 100, 161 of 176; 62 of 71, 23 of 35, 35 of 41; 13 of 14, and that three misses were needed to fail; 149, 273, 55%, 73%, about one in four beyond four fifths; 11, 1, 5; 23%, 55 of 56.

**From `errors-test3f.csv`:** both rows of the table; 140 of 141; 4,083 days; -0.27 minutes; one resampling in three over 0.85 (33%); 37 and 98 (the README's correction); every rebuilt `source_id` agrees with `tests3f.csv`.

**The look at the eclipse times is fully recomputable from `times-look3f.csv` and the table.** Its columns add up (the error budget, the added term, the carried period), its crowding equals `tests3f.csv`'s and its 140 test rows equal the errors file's. 528 stars; 1.06; 1.15, 0.97, 1.60, 1.28; 0.48 to 0.87 by set; 90%, 95%, 87%, 83%; 88% from 8 to 20 days, 9 stars at 20 or more, 6 of 10 under a day; 3.9 days, 92, 64%, 54; periods 0.66 and 5.5%, 27 of those 29 crowded; the clocks within 2.9 minutes set by set.

**The first part on the second version's file, `part` 3a:** 2,816, 2,700, 2,206, 494, 116; 2,538, 332, 281; 2,481, 2,175 and 80; 2,008 of 2,081; 892; the period quantiles, 431, 145, 57 and 57; 271; 14.9%; 2,604, 1,200; 95; 5% and 222; 1,589; 16 and 46, 23 and 71 (under 72) minutes; the lists' 2,360, 1,506, 574, 854, 1,786, 272, 1,514 and all seven sources. I didn't recount the first part's tests: `tests.csv`, `errors-test.csv` and the lists are unchanged since it was published, and yesterday's check covers them. Whole-file counts in the column table: 177 and 35 are right.

**Only from logs, the design or reviews (read):**
- Error model (356 stars, 1.06, 3.0e-3, core and tail), the carrying forward (834, 804 and development's), 12.3 years: match the logs. 1.06 and 3.0e-3 are also in `ephem-errors3f.json`.
- 213, 210, 188 and 184, and the gain below 5.5: add up from the development reading.
- 13% raw, none of 143, 1.0 magnitude read as 0.65, 37%, 2.7 times the noise, "most were `witness` in step 2" (123 of 151): match the design.
- OGLE's readings level by a model-free test: Fable's review; not redone. I didn't redraw the folds.
- Freeze at 06:07 and tests 07:28 to 07:54: match the commits and the design.

## The files

- CSV and Parquet: same rows, columns and blanks; every value agrees to the stated rounding.
- Both fingerprints in `table.sha256` are right.
- `check.py` gives `expected-output.txt` exactly on Python 3.8.20 and in the project's environment (line endings aside).
- The first part's 2,816 rows equal the first version's in every column. I checked against the published file, downloaded from Zenodo (its fingerprint is the one in the first bundle), not only the local copy. `part`, `gaia_corr` and `gaia_inside` are the only columns added, so "unchanged but for two columns added" is right beside `part` itself.
- Of the 33 frozen files, 19 are in the bundle under their own names and match; the design has grown since, as the README says. `data/sim3f.json` matches its frozen fingerprint; `logs3f/sim.json` is the same text with other line endings.
- Every script in `code/` parses. The home-folder filter took two set-up lines from `step3f_dev_misses.py`; run from `code/` it should still work, since `step3_run` sets the folder (**read**, not run).
- The deposit README's numbers match the page.
