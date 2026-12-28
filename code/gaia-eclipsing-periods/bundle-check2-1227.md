# Bundle check of the step 2 page (Claude Opus 5.6, 2026-12-27)

**Verdict: one statement on the page is wrong, everything else matches. The four "end of 2027" timing errors (14/30 and 38/143 minutes) were computed for 1 January 2030; for the end of 2027 they are 11/25 and 32/120 minutes.** The files are sound (CSV = Parquet, fingerprints, `check.py` exact on Python 3.8 and 3.12). A few small things under "What to fix or consider".

My scripts and outputs: `sky/bundle-check2-1227/` (`files`, `table`, `tests`, `bundle`, `more`, each `.py` and `.txt`). They share no code with `check.py`, but I had read it. I changed none of your files.

## 1. What doesn't match

**The date of the carried-forward errors (computed).** Page, "In plain words", last paragraph: "Carried to the end of 2027 ... a median 14 minutes for `witness` answers (90% under 30) and 38 minutes for `joint` ones (90% under 143)". The code carries to JD 2462502.5, which is 2030-01-01; 2028-01-01 is JD 2461771.5.

| carried to | `witness` median, 90% | `joint` median, 90% |
|---|---|---|
| end of 2027 (JD 2461771.5) | **11.1, 25.1** | **31.5, 119.6** |
| end of 2029 (JD 2462502.5, what was run) | 13.6, 30.4 | 38.2, 142.7 |

Same stars (18,763 and 8,855, `ok` or `one dip unseen`). The Opus 5.6 page review's B5 already had 11, 25 and 32 at the end of 2027 (125 for the last, before the `poor` flag changed). `check.py` can't catch this, since it has the same constant. It is in `check.py` (section 6d), `code/step2_found.py` line 152, `expected-output.txt` and `logs/found.txt` (and their originals in `sky/`). Either change the constant and rerun, or say "end of 2029"; 2027 seems to be what you meant.

## 2. Smaller things to fix or consider

1. **`code/make_bundle2.py` as published doesn't compile (computed):** IndentationError at line 18. `clean_copy` drops every line containing a Users path, and one of its own lines contains that pattern. Build the pattern from pieces, or leave the script out. All other published `.py` files compile. Elsewhere the filter removed only a heading in `brief-review-page2-1227.md` and six warning lines in `r2_read.txt`.
2. **The odds' coefficients aren't published (read).** `odds-test.json` (what the table's odds are), `odds.json` and `ephem-errors.json` have fingerprints in the bundle, but the files aren't there. The scripts load them, and step 6 of "How it was made" gives only the form. They are a few hundred bytes each; I'd add them.
3. **"Right" isn't defined on the page (read).** The tests score to a quarter of a cycle over 1,900 days (TESS: 0.5%), which the deposit README says and the page doesn't; the page's only tolerance is 0.2%, for the lists. A reader who scores `tests.csv` at 0.2% disagrees on `right_up_to_two` for 5 stars of test 1, 1 of test 2, 1 of test 3 and 1 of development. My version of the real rule reproduces the column for every row. One sentence in "Tests" would do.
4. **Typo:** "The odds the table carries": "12 of the 23 said over 70%; How far short" needs a full stop.
5. **`near_day` pile-up at two days:** the page's 17 uses a logarithmic window; the column's own rule (|P/2 - 1| < 0.003) gives 18, one star on the edge. Days one and three are 16 and 18 either way. (computed)
6. **"5 to 21 at other fractions of a cycle a day":** true for the five fractions tried (0.25 to 0.75). At 0.1 and 0.2 I get 36 and 29. The conclusion stands, more strongly; "at five other fractions, 0.25 to 0.75" would be exact. (computed)
7. **"a model fitted on the 600 development stars":** the design and `ephem-errors.json` say 357 of them, those whose halves both show the deeper dip. (read)
8. **"the same fit was made again on its 1,497 stars":** 1,496 had an answer and could enter it (747 `witness`, 749 `joint`). (computed)
9. **True/false columns in the CSV:** `depths_alike` is 1/0, `one_dip_a_cycle` and `near_day` are True/False. In the Parquet all three are object columns with blanks, so `t[t.near_day]` fails; `t[t.near_day == True]` works. A line in the deposit README would help.
10. **`design-step2.md` against the page on gaps:** the design ends with "a `joint` answer with `gap_ztf` over 0.1 is weaker than its odds"; the page says test 1's were right as the table's odds said. Both are true, for the frozen and the table's odds, but the design doesn't say which it means. (read)
11. **Development figures for carrying forward** (0.48, 0.6%, 10 minutes; 0.49, 1.2%, 25 minutes) and the 75,466 / 76,340 / 76,494 clock check are only in `design-step2.md`, not in `logs/` as `check.py`'s header says of development. (read)
12. **TODOs left:** the page (date, two DOIs), the deposit README (date), the bundle README (DOI).

## 3. The files

- CSV against Parquet, all 34 columns and 27,906 rows: same blanks, same text, every number within the rounding `make_bundle2.py` sets. `depths_alike` differs only in how it is written (1/0). (computed)
- Both fingerprints in `table.sha256` match. (computed)
- `check.py` gives `expected-output.txt` byte for byte on Python 3.8.20 and 3.12.15 (both already here), on Windows. `expected-output.txt` has CRLF line ends on disk; `runs/findings-repo` has `core.autocrlf` true, so git should store LF, as it does for the first bundle's scripts. (computed; not tried on Linux)
- The published copies of the frozen scripts match `step2-frozen`, `step2-refit` and `step2-ephem-frozen`; so do the private data files named there. (computed)
- No personal path, name or mail address found in the bundle's text files (searched for the Windows user name, Users paths, gmail, scratchpad). (computed)
- Deposit README and bundle README: every number they repeat matches the page and the files. (computed, or read against the page)

## 4. Every number that matches

**From the table (computed).** Rows, routes, the three without an answer and their readings; 23,663 (84.8%; 4,893 `joint`); 1,987 and 45 without a ZTF search, 7%; 23,163 and 4,740; 17.0%, 18.5% and 15.7%; expected 24,231 and 23,247; the twelve cells 0.867 to 0.910; the whole ratio table; about 280 by chance (277 to 284); ephemeris 27,118 on the stars to solve; |r| median 0.001, over 0.1 for 58; periods 0.167 to 99.9 days; 37 `witness` over 20 days; `one_dip_a_cycle` 752 and 545, their other columns empty; `near_day` 129; 4,240 `joint` at 0.9 or less; 340 under half a day; all the gap counts (2,163; 1,922; 25,916; 241; 30; 6); 77% and 30% faint; 841 not binaries (3%); 93% with 60 ZTF readings. Selection limits hold for every row. Gaia's 40 to 150 readings: 98.6% of the stars.

**From `lists.csv` (computed).** 23,036 and 627; 13,220 and 1,938; all seven rows of the lists' table; DR3 against DR4 3.2% and 5.5%; 21,098 (92%), 9,816, 3,889, 17,209 (75%); 16,269 and 14,685 expected. The relative look: 91.5% of 189, 90.9% of 66, 89.8% of 283, 402 and 70 by route, 34 disagreeing, 93.2% of 88 and 90.5% of 243, 87.4% of 341, 93.6%, ATLAS 49% and 60%. "A drop of 5 points wouldn't show": two standard errors of the difference are 5.4 points.

**From `tests.csv` (computed).** Every cell of the tests' table, said and found, excused and raw; which thirds fail; the tie at the cap (the frozen middle third fails or not by order, 73% to 84% found against 92% said); the table's odds on tests 2 and 3; 73/68, 62/16, 23/1, 23/12; 0.54 (my resamples 0.34 to 0.74, yours 0.34 to 0.73: resampling noise); 54/10, 81/74; test 1 44% for 44%, test 3 58% for 50%; 98.8%, 97.5% (raw 95.2%), 223 of 223; the 420 and 328 split; 109, 80% and 72%, 3.5 and 2.0 standard errors; TESS and ASAS-SN; 37 faint and 35 right; 29 of 31 at twice TESS's; one eclipse a cycle 24/24/12 and 38/37/23; half a day 53/44/1, 9/4, 8/1; shares 0.8 to 0.999; gaps 283, 156, 19, 6; the 3.989-day star. Set sizes and magnitude ranges match; ASAS-SN brighter than G 15 is 88.7% ("nine in ten"). Test 2's rows in the table carry the same odds and routes.

**From `errors-test.csv` (computed).** The z columns follow from the periods, times and errors given. Both z rows, both route rows, 234 readings over 3,718 days, 0.88 and 11.6%, 3.35e-6, 1.41 and 23.6%, 1.5e-8. The listed offsets follow the fit's error (rank correlation 0.67) and the span (0.56 with 1/span), not the period (-0.05).

**Not from the published files, checked against something else.**
- About 60,600: 60,636 in the first page's table; 735 of 28,641 brighter than G 12.5. (computed, `table-public.parquet`, `solve.parquet`)
- Neighbours: 427 pairs (426 distinct neighbours), one listing the period: 5.43 arcsec, 2.36 magnitudes fainter, 0.16% off twice. (computed, `table-public.parquet`)
- 112 eclipse times outside the readings, 109 `joint`, all `poor`. (computed, `step2/gaps.parquet`, unpublished)
- 0.75 of a span to 2027: 0.72 to 0.79 from the start to the middle of the year. (computed, same file)
- The figure's eight stars: seed 2251 gives them again; two thirds, twice, 92 readings, +77 degrees and Gaia's no all hold. (computed, then looked at the picture)
- 2,226 SNAD readings of three stars: the count is right (184 + 838 + 1,204). (computed) That their times equal the release's to the microsecond I took from your notes. (read)
- Halves and carrying forward on the stars to solve: match `logs/ephem-read-solve-1227.txt`. (read) That log's flag counts (66 `poor`) are from before the `poor` rule changed; the table has 179 over all.
- The witness on development stars (74, 4,980, 47, 46%, 32%), the core and tail, 1.583 and 9.3e-4, the clock's three misfits, the prior's shares, 1,940 and 3,440: match `design-step2.md`. (read)
- The looks by eye (13 of 15, one mine, two to five of 544; the 34 folded): match the design where it has them; not looked at again. (read)

## 5. Not checked

The frozen times of 21 December, the papers cited and their numbers, the links, the claims and wording (the other reviews'), and any light curve refitted.
