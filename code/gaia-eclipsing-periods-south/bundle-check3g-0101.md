# Bundle check: the page's third part (Gaia's readings alone), 2027-01-02

**Verdict: the files match each other and the page's counts and rates all recompute, except that the `rerun_fits_better` numbers need two conditions the page doesn't state (378, 116 and "9 in 39" come out 380, 117 and "9 in 40" without one of them, 394 and "10 in 44" without either). Two column descriptions are wrong for this version's file (`apart`, and `n_gaia` 0), and "G 19.5 or fainter" should be "fainter than G 19.5". Nothing touches a verdict, a test count or an offered answer. Not checked: the second part's rerun sample, which isn't in yet.**

By Claude Opus 5.6, for Rowen. Scripts and outputs: `sky/bundle-check3g-0101/`. Nothing of yours was changed.

How each thing was checked: **computed** (own code on the files), **derived** (reasoned from computed things), **read** (compared by eye with a log or text), **memory** (none used).

## To change, most serious first

1. **`rerun_fits_better` can't be reproduced from its description.** *Computed (`b_tests.py`, `g_last.py`).* The code has two conditions that the page, both READMEs and the column tables don't give:
   - the chi-squared gain is counted over `n` - 10 readings, not `n`;
   - the rerun's misfit a reading must also be lower by more than 0.01 (`cb < c0 - .01`; `check.py` has it too).

   | on the 2,805 fresh answers | marked | said 0.5 to 0.9, right |
   |---|---|---|
   | as coded (`n` - 10, and the 0.01) | 378 | 9 of 39 |
   | `n` - 10 only | 380 | 9 of 40 |
   | as the page words it (`n`, no 0.01) | 394 | 10 of 44 |

   The two stars the 0.01 drops are 4659959668447596416 and 4660443144344310144. With it gone, "136 times in 199" becomes 136 in 198 and "25 times in 116" 25 in 117. In the table it drops one answer of 1,354 (5147248584605530880, said 0.02); the offered 8 stay 8.
   Fix: words only. After "in units of that better fit's misfit a reading", add "counted over its readings less ten, and by more than 0.01 a reading", on the page (section and column table) and in the deposit README.

2. **The `apart` column's description is the second version's.** *Computed (`csv_check.py`).* In this file `apart` has only two values, `Gaia's own period up to two` and `no period from the search`. The reasons listed first (`no ASAS-SN answer`, `heavy blend, no yes`, `joint on under 200 visits`, `not ASAS-SN's period`, `no answer`, `heavy blend, weak yes`) now stand only in `set_apart_before`, so a reader filtering `apart` on them gets nothing. The page also says of `no answer` "so `n_gaia` is 0 there": all 25 such stars now have 40 to 128, and 20 have an answer.
   Fix, page and deposit README: say that `apart` carries the third part's two reasons and the earlier ones are in `set_apart_before`; drop or date the `n_gaia` clause.

3. **"2,891 in the north at G 19.5 or fainter" is 2,897 by the table's `g_mag`.** *Computed.* The 2,891 are strictly fainter than 19.5; the six "at G 19.50" have `g_mag` exactly 19.5. One of the six is offered, so the faint north's 558 becomes 559 the same way. The deposit README and Zenodo say "fainter than G 19.5", which is right. The page's "G 19.5 and fainter" counts (776 offered) do include that star, so the two boundaries differ within the section.
   Fix: "fainter than G 19.5" for the 2,891, in the section and in plain words.

4. **`expected-output.txt` prints the wrong "said" beside "exactly right".** *Computed.* The line "said 0.9 or more, exactly right: stable 396 of 468 (0.846, said 0.953); not ... said 0.947" gives the up-to-two odds. The page's 0.793 and 0.719 are right. `logs3g/stability-fresh.txt` has the same slip in two places. Fix in `check.py`'s `rt` (use `p_right` when the column is `right`), then rebuild the expected output.

5. Small:
   - *Computed.* `check.py`'s rebuild of the second version equals `public-v2.parquet` in every column of all 4,260 rows except `n_gaia` for those same 25 stars. No printed number uses it, but the docstring's "as before" could say so.
   - *Computed.* Two of the 34 "fewer than 40 readings" have `n_gaia` 49 and 40 (4062275352592538880, 5990086610249662208). They have almost no BP or RP, and by the code (*derived*) fell under 40 once the search dropped bright spikes and noisy readings. "Once the search has dropped its outliers" in item 9 would cover it.
   - *Read.* The bundle's copy of the brief is older than the one in `sky/` (no "State when the check starts"). It will refresh when you rebuild.
   - *Read.* The page, README and Zenodo are dated 1 January; if it goes out on the 2nd, decide which date you want.

## What matches

**The table** (*computed*, `a_table.py`, `c_rest.py`, `d_more.py`)
- Both fingerprints are those in `table.sha256`. 14,955 rows, one a star, sorted. The deposit's Parquet equals `public-v3.parquet`.
- CSV against Parquet: same columns, same empties, same values to the stated rounding. Three answers sit at 0.9000 in the CSV and just under in the Parquet.
- The 3,546 answered rows of the first two parts are identical to the second version's. The 714 carry the right reasons, `n_asassn`, `crowding` and `blend_excess`.
- Every count in the third section: 11,409 / 9,567 / 1,808 / 34; 1,525 offered (950 south, 12 without a position; the northern split as in finding 3); 8,042; 1,415 and 1,160 expected; 327 and 39 not binaries; `at_ratio` 668 (my own rule agrees on all 9,567); 49 over 8 days; 776; 1,026 / 494 / 5; `pool_edge` 365 and 70; 83 over 150 readings; mean 0.73.
- `runs_same`, `runs_two` and `rerun_fits_better` recomputed from the raw stability files: all 9,567 agree (with the two conditions above). 3,579, 1,317, 1,455, 39, 5,988, 208, 1,353 and 8 hold.

**The resumed stability job** (*computed*)
- No star is written twice in any set file. Across the sets only the 21 `stale` stars repeat (they are in `bright` too), with identical periods in all four runs. Run 0 equals the table's period exactly for all 9,567.

**The tests, from `tests3g.csv`** (*computed*, `b_tests.py`)
- Right and right up to two, re-derived from `period` and `known`: no row differs.
- Both tests' tables, the fifths, the bounds, the log-losses, the fixed bands, the support table, the long-period and ratio counts, the 88 to 91% ranking, and the middle's offsets all match.
- The edge pool's plane numbers (-0.50 +- 0.28 on 70; 5 of 32 at 0.286) match with |b| under 10 over all its answers; `tests3g.csv` has no position, so a reader must join the table for it.
- The edge pool's 40 of 216 and the disk's 15 of 454 match, as under 40 OGLE readings or a lead under 50. The page doesn't give that rule.

**The reruns** (*computed*): the fresh stars' stability table, 460 of 468, 80 of 84, 11 of 14, 522 / 521 / 527, 0.74 +- 0.13, 0.284 and 0.170; the first part's 292, 297, 250, five and three.

**The rows searched again** (*computed*, `c_rest.py`, `e_copies.py`): 184 (stars held in V3's copy), 64 and 4; 21, 16, 3 and 5; 38 offered with one out, one in and 37 kept; 365 the same, 4 had differed, 3 of them empty. No row outside the 731 changed.

**Who had them before** (*computed*): 730 and 214, 725, 7 and 6 with 4 each, 1,235 of 1,452, 731 / 491 / 12 / 1, 1,140 and 930. All 145 requests have full controls.

**The first two parts** (*computed*, `f_first_parts.py`): the table's main counts recomputed on this file match. Their data files haven't changed since the second version, and `check.py`'s lines for them are the same as then, apart from the two that count the file's rows.

**`check.py`** (*computed*): gives `expected-output.txt` byte for byte on 3.12 and 3.8.20.

**Only from logs or unpublished files**
- *Read*, matching the logs: the recipe's refit and its held-out numbers, the refit held out (whole pools and ten folds), the shape terms' log-losses, the simulations (1 in 7, 1 in 15, the power at 6 and 8 points), the plateau's median and the ranks. The OGLE listing rates, the "three quarters" left, "one in five", the fits' starts (7 of 8; seven or eight in ten) and "one of the places to all 25" match the reviews or logs they come from.
- *Computed* from unpublished files: `p_gaia_period_right` on the fresh stars (0.702/0.723, Clouds 0.697/0.611, bulge 0.656/0.756). The by-sky figures are in no log of yours, only in Fable's review output.
- *Computed*: one peaks probe run again (4043749745518582272, 30 seconds): the same text as the log, rank 144,519 included.

**Repeats** (*read*): the deposit README, bundle README and Zenodo description agree with the page's numbers. The logs, code and frozen odds in the bundle are the same as their sources.

## Open

- The second part's rerun sample: page marker, `stability3f.csv`, `check.py`'s lines. `b_tests.py` reads that file as soon as it is in `data/`.
- After any rebuild, `a_table.py`, `b_tests.py` and the two `check.py` runs should be repeated; they take seconds.

## Second pass (2027-01-02, after the findings were applied and the second part's sample came in)

**Verdict: everything matches. Nothing has to change before publishing; two small wording points are optional.**

**The second part's sample** (*computed*, `b_tests.2.txt`, `h_second.txt`)
- `stability3f.csv` equals `runs/sky/stability/3a-flux.parquet`. Its 300 stars are distinct, published 3a-flux answers: 271 `witness`, 29 `joint`.
- 299 give the published period in all four runs, and all 300 up to two. Run 0 gives the published period for all 300.
- 5826067822176817024 (`witness`, 4.8556 d) comes out at 9.7112 d, its double, in run 1. 4107775445728184064 (`joint`, 5.9840 d) takes the `witness` route in run 1 at the same period. No other star moves. The page's sentence says exactly this.

**The rebuilt files** (*computed*)
- `a_table.py`: output identical to the first pass, fingerprints included.
- `b_tests.py`: differs only by the new column and the second part's lines.
- `check.py`: `expected-output.txt` byte for byte on 3.12 and 3.8.20. Against the first pass it gains the `p_gaia_period_right` line and the second part's lines, and the "exactly right" line now says 0.793 and 0.719.
- `tests3g.csv`: every old column is identical. The new one is filled for exactly the fresh test's 339 stars set apart as Gaia's own, and gives 0.727/0.751, 0.697/0.611, 0.656/0.756 and 0.702/0.723 (said/found: disk, Clouds, bulge, all).

**The changed wording**
- `rerun_fits_better` (page twice, deposit README): says what the code does. *Read* against the code; the counts under that rule are *computed* in the first pass.
- `apart` and `set_apart_before` (page, deposit README): the values listed are the values in the file, and the second version has no `heavy blend, weak yes` row. *Computed.*
- "Fainter than G 19.5": 2,891. *Computed.*
- The rule behind 40 of 216 and 15 of 454: matches. *Computed.*
- Item 9's 40 readings: I ran the search's own `join` on the 34 stars and on the 300 answers with the fewest G readings (`i_join.py`). The 34 have at most 39 after the cuts, and the answers at least 40. Of the two stars I named, 4062275352592538880 loses 10 of 49 to the bright-spike cut and 5990086610249662208 loses 1 of 40 to the error cut. *Computed.*
- Dates: 2 January everywhere the part is dated; the test's own "12:35 on 1 January" stays. *Read.*

**Optional**
1. Item 9, "from the bands with 15 or more": the 15 is counted before the cuts, and a band can fall below it after them (89 of the 334 stars I ran have one that does). "From the bands that had 15 or more before the cuts" would be exact.
2. The bundle README's stability row names `logs/stability-3a.txt` but not the second part's log, `stability-3a-flux.txt`, which is in the bundle.
