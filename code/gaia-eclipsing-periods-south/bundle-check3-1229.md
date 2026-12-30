# Bundle check of the step 3a page (Claude Opus 5.6, 2026-12-30)

**Verdict: the table, the tests and the files hold. Every headline number recomputes, but one table cell and five statements about the test and development stars are wrong or loose (1 to 6), and one published script can't run as it is (7).** None of them touches the table, the odds or the verdicts.

My code and its output are in `bundle-check3-1229/`: `a_table`, `b_tests`, `c_rest` (unpublished files) and `d_bright`, plus `check38.txt` and `check312.txt` from `check.py`. Everything is **computed** unless marked.

## What doesn't match

1. **The tests' table, `joint` exactly right, `test3`, first third: the page says 43%; it is 42%** (0.4248 from `tests.csv`). `expected-output.txt` has 42%; the log has 0.425, so 43% looks like that rounded again.
2. **"Development on 855 stars step 2 had already used."**
   - `tests.csv` has 854: `dev_bulge` is 278, not 279. The missing star, 4117279177500891136, had no Gaia readings and no answer, so it was never scored. Page and README should say so, or 854 scored.
   - The 100 bright stars weren't used by step 2. None is in its sets, and the design says they were drawn from outside them.
3. **"100 bright TESS stars (G 8.5 to 12.5)": they run from G 5.7 to 12.5**, 16 of them under 8.5. 8.5 is the design's phrase for the range of interest.
4. **"The development stars are northern": 30 of the 100 bright ones are south of -28.** The other three sets are all north of it.
5. **"Under G 9 ... a `joint` answer there failed where it was tried."** By the frozen rules `tess3` had three `joint` answers under G 9: two wrong, one right (3253902412120215936, G 8.49, 97 visits, exactly right). Development had five, two right. So 3 of 8 were right, all on fewer than 200 visits, which the table now sets apart. The table keeps two `joint` answers under G 9, on 366 and 498 visits.
6. **"The bright stars have no other test" and "have one test, `tess3`'s 80".** Other sets hold `witness` answers brighter than G 12.5, all right up to two: `test3` 16 of 16 (judged), `agree3` 19 of 19, `css3` 3 of 3. With `tess3` that is 97 of 98 raw. "No other test off the plane or in the north" may be what is meant; I didn't check that wording.
7. **`code/asassn_v3.py` is broken as published.** The bundle's filter removes lines that name a home folder, and here it removed `CRED = ...`. `login()` still opens `CRED`, so a signed-in run stops with a NameError (**read**, not run); `--anon` doesn't use it. The docstring lost a line mid-sentence too. Reading the path from an environment variable would survive the filter. This file isn't among the frozen ones.

## Loose, or not recomputable by a reader

8. **"31% of the table's `witness` answers have `gaia_ratio` under 1.3"**: 30.1% of all of them; 30.6% of those that aren't test stars, which is what `check.py` prints. Say "that weren't test stars", or 30%.
9. **"Against 18% in the tests" and "115 times in 117" can't be recomputed from the bundle**: `tests.csv` has no `gaia_ratio`. From the unpublished run files both are right (117 of 649, 18.0%; 115 right). Adding the column would fix it.
10. **The development rows were routed under step 2's 20-day limit**, before it was lifted. All 30 with an ASAS-SN period of 20 days or more are `joint` in `tests.csv`, so the "19 and 15 of 20" can't be found there, and 223 of 229 and the rest are rates under the old limit. One sentence in the README would do.
11. **`data/ready-ephem-test3.txt` and the last lines of `logs/test-ephem3.txt`** give the eclipse times' median as NaN and n as 399, because one star has no `z_T`. The factor of 1.0 therefore came from a comparison with NaN. The real median, on 398, is 0.60, under the 0.85 mark, so the outcome stands. Worth a note, since this is the rule fixed beforehand.
12. **The 10-arcsecond lookup** (10 more stars, 63.9%) is only in `logs/found.txt`; its rows aren't published. `data/lists-sources-r10.txt` isn't named in the README.
13. **"`check.py` recomputes this page's numbers"** is a little strong. It doesn't print, though the files give them: the 96.9 to 99.3% interval, 23 to 72% for 8/17, 89.6% and 91.2% on `test3`, 48.6 against 47, 3 of 9 under 200 visits, 5 of 24 heavy blends, the 26 Catalina stars, the south/north split of VSX. All of these match.
14. **Rebuilding:** some `code/` scripts import modules that aren't in `code/`. `flag_data`, `truth26`, `footprint`, `ztf` and `train` are in the first page's bundle, where the README sends readers. `css2017_check`, which `step3_draw.py` needs, is only in step 2's bundle, and the README says step 2's code is all here. Copy it in or say so.
15. **The carry to 2027** (16 and 46 minutes, 27 and 122) is over all answers with an `ok` or `one dip unseen` ephemeris. A reader using the page's own `timed` selection gets 16 and 46 for `witness` but 23 and 71 for `joint`.
16. `lists.csv` has three exact duplicate rows (ATLAS); no count changes. `found.txt` says 2177 and 1272 where `check.py` says 2176 and 1271: rounding of the CSV, and the page's "about" covers it.
17. The README names `bundle-check3-1229.md`, which appears only when the bundle is rebuilt with this report.

## What matches

**From the table (Parquet):** 2,816, 2,700, 2,206, 494, 116 and its 55/47/14, 41 and 48 under G 9; 2,081/2,008 and 735/692; 892; 2,538 (94%), 332, 281, 213, 165, 308; about 2,480, 2,180 and 80; the twelve cells, 0.90 to 0.98, and where the lowest is; the whole table of ratios in both columns, 14.9% and 18.6%, 15 to 28 by chance; the period quantiles, 431, 57, 145, 271, 68, 77, 103, 57 over 60 days (23 `witness`), 0.17 to 99.6 days; 16% under a day; 95 and 79 one-dip answers and their halved `p_right`; the 8/17 rule, exact; 2,604, 1,200, 142; correlation 0.001 and 0.12; 3.8 parts in a million; 3.5 minutes (2.0, 6.1); crowding 5% and 222; 1,589 visits; 81%. `asassn_agrees` and the count of `near_day` recompute from their definitions.

**From `lists.csv`:** 2,360, 1,506, 574, 854, 1,786 (76%), 272, 1,514 (64%), about 1,430 and 1,270; all seven rows of the lists' table; 198 (93%), 168 (92%), 59 and 139 (93% each), 375 (90%), 43 (56%); all 26 Catalina stars with Catalina's period.

**From `tests.csv`:** the sets' sizes (433, 142 with 80 bright, 146 as 116 and 30, 26, 299); every other cell of the tests' table; 491 of 499 and its interval; 639 of 649 on 647 stars, and the two shared stars; 114 of 114; 143 of 146; 22 of 23; 3 over 40 days; 7 under a day; 70 answered, 59 of 60; 38.1/34 (3%) and 33.7/27 (0.8%); 56, 30 and 26 of 31, 17 and 8 of 25, 0.74, 0.87, 48.6/47; 34 of 34, 13 of 22, 8 of 8, 9 of 17; 9 with 3 right; one dip 12 of 31, 19 of 20, 37 of 71; 92%; 14 doubles in `tess3`; 89.6%, 89.6%, 91.2%; development 223/229, 160/160, 80/80, 195/201; 5 of 24.

**From `errors-test.csv`:** all four rows; 27 = 13 + 5 + 9, of 147, 22 and 229; 12 to 170 minutes; nine of the 13 at 6 to 56 days; 1.8 and 4.3 years; 175 readings, 4,099 days; -0.17 minutes. The z values recompute from the published periods, times and errors.

**Only from logs or unpublished files:**
- Error model and carrying forward (780 stars, 2.105, 1.5e-3, core and tail, every forward number, 0.5% of 1,036 against 0.9%, 98 and 99%, 12.4 years): match the logs (**read**).
- 19 and 15 of 20, 46%, 16 to 17 points, Gaia alone 12 of 24: as in the design (**read**).
- 6 or 7 of 13 turning, at least 4 of 14 doubles being the list's: reviewers' work. I found the 7 and the 4 in their reports (**read**) and didn't refit.
- 2,392,500 and about 60,600 (60,636): computed from the first page's table.
- Freeze at 10:55, tests 12:29 to 12:48: match the design and the repository's commits (**read**).
- The figure's caption agrees with the figure's labels (**read**); I didn't redraw it.

## The files

- The CSV and Parquet have the same rows, columns and blanks; every value agrees to the CSV's rounding.
- Both fingerprints in `table.sha256` are right.
- `check.py` gives `expected-output.txt` exactly under Python 3.8 and in the project's environment (line endings aside).
- The 12 frozen scripts and both odds files in the bundle match `step3-frozen.sha256`. The other frozen inputs (tables and test sets) aren't in the bundle; the originals here still match.
- The deposit README's numbers match the page. The bundle README's do too; it doesn't mention the unscored star (2).
