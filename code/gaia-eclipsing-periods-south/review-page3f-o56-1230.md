# Review of the page's second part (3a-flux), Claude Opus 5.6, 2026-12-30

Of the snapshot `sky/review-page3f-1230-input/page.md`. Code: `sky/review-page3f-1230/o56/` (run `b.py` before `c.py`; `a.py` the table, `b.py` and `c.py` the eclipse times, `d.py` the tests, `e.py` small checks). Marks: **computed**, **derived**, **read**, **memory**. `{{FOUND3F}}` was pending: only its method is reviewed.

## Verdict: go after changes

The tests, the after-test rule and the counts are told honestly, and nearly every number I redid is right. What isn't ready is the advice on eclipse times: "1.6 times too small" and "4.5 stated errors" are true of a different quantity from the one a reader will apply them to. A few first-part sentences also become false once the table has two parts, one published file has corrupted star identifiers, and two statements about visits are wrong. None of it touches a test's outcome or needs a new run.

## A. Before it goes out

**A1. The eclipse-time advice is attached to the wrong error.** Keep the table as the rule left it, but rewrite the advice.

What was measured is z = (OGLE's time - mine) / sqrt(my epoch error² + my period error carried² + OGLE's error²). The page applies the result to `epoch_error` alone (column table) and to the error carried forward ("If you observe one"; "To plan a window"). Neither follows.

- *`epoch_error` is short by more than 1.6.* **Computed**, 528 stars, all five sets: multiplying only my `epoch_error` by 1.57 leaves the median |z| at 0.92 (0.79 if OGLE's time errors, which use the same model, are multiplied too). To bring it to 0.674 takes about 2.6 on `epoch_error` alone, or about 2.0 if OGLE's share the fault. So the alternative you ask about, the table's times' errors times 1.57, wouldn't mend them either.
- *4.5 is not in the table's units.* **Computed**: 4.5 errors catch 90% only with OGLE's own error added in. In my stated errors alone (epoch and carried period), 4.5 catch 85%, and nine in ten takes 5.7; two catch 64% and three 76%, not 71% and 81%. Some of that extra miss is OGLE's error, so the truth lies between. The 90% point is itself loose: 3.7 to 5.3 (bootstrap, 95%). The page says "their own errors added" for the first part and leaves it out here.
- *For planning, the epoch error hardly matters.* **Computed**, on the 845 `ok` rows: carried to the end of 2027, the period's part is 99% of the variance for a typical star. Multiplying `epoch_error` by 4.5 moves the median from 30 to only 36 minutes. But 4.5 times the *carried* error, which is what the page tells an observer to use, is a median of about 136 minutes either side. The page's own carry-forward check has two stated errors catching 96% (halves) and 95% (thirds) (**read**, `ephem-solve3f.txt`), and it calls the period errors sound. "Read it as about half again as much" has the same fault: with the epoch's shortfall mended, the median goes from 30 to 31-33 minutes.
- *Caution the other way:* the excess doesn't clearly vanish with the carry. Where the period's part is over 97% of my variance, the median |z| is 0.69 but the 90% point is 7.7, on 24 stars; carried over 5 years, 0.29 and 4.4, on 18. So say the long carry is lightly tested against OGLE, not that it is safe.

*A likely cause (a look, not established).* The model gives the period a floor in phase (3.05e-3 of a cycle over the span) and the eclipse time only 20 seconds, though whatever causes one probably affects the other. **Computed**: adding a scatter of 0.0011 of the period to the epoch, in quadrature, brings the pooled median to 0.67 and the 90% point to 2.8, and it does better than one factor on `agree3f` (90% point 3.1, against 4.8 with 1.57). It is fitted to these same 528 stars, so it can guide a reader, not replace the table's column.

**Which is right, as the rule left them or times 1.57?** As the rule left them. The rule was fixed first, the test passed it, and 1.57 is the wrong repair. The account is honest about the test being the kindest set (**computed**: it differs from the other four, p = 0.002; and the test's median has a 95% range of 0.61 to 1.04, so passing 0.85 was partly luck: about one resample in three fails). Say that last part in a clause.

Suggested text for "To plan a window":
> "These comparisons are of times typically one to three years from the table's epoch, with OGLE's own errors included. There, `epoch_error` by itself is about 2 to 2.6 times too small for a typical star; adding 0.0011 of the period to it in quadrature brings the typical miss into line (fitted after the test, on the same 528 stars), and then three errors either side catch about nine in ten. Carried to 2027 the period's error is nearly all of the stated error, and that is sound for a typical star: within ASAS-SN's own readings two stated errors caught 95 to 96% of eclipses. Few stars test a carry of more than five years against another telescope."

The same change is needed in: the status line ("run small" can stay), "In plain words" ("about 1.6 times too small... plan on wider windows"), "If you observe one", "Carried to the end of 2027...", both "What not to lean on" entries, the `epoch_error` row and the deposit's README. Short form for the column: "in the fainter part too small by 2 to 2.6 times for a typical star: add 0.0011 of the period in quadrature."

**A2. "For the answers in `timed`" is now false.** **Computed**: the snippet run on version 2 also takes 845 fainter rows, and gives a median of 19.5 minutes for `witness` (90% under 55) and 26 for `joint` (under 75), not 16 (46) and 23 (72). Those are part `3a` alone. Put: "For the first part's answers in `timed` (`part` is `3a`)...; for the fainter part's, a median 30 minutes (90% under 72)." "These stars are bright" also needs "the first part's".

**A3. `errors-test3f.csv` has wrong star identifiers.** **Computed**: `source_id` is written as a float (`5.342908190629956e+18`), and only 18 of the 140 convert back to the right star. The star without readings has no `source_id`, which turned the column to floats, already so in `ogle-check-test3f.parquet`. Rebuild the column from `ogle_id` through `test3f.parquet`. The first part's file is fine. No result depends on it (I joined on `ogle_id`).

**A4. "Each star here has a thousand visits or more" is false.** **Computed**: of the 1,313 with any visits, 87 have under 1,000; so do 45 of the 846 answered, one of them with 143. Put: "Nearly every star here has a thousand visits or more (a median 1,540)".

**A5. "131 of those 134 have no ASAS-SN light curve with 60 visits to search": all 134 lack one.** **Computed**: 131 have no visits at all, and the other three have 28, 36 and 49. So "the 1,313 with a curve to search" should be 1,310 (and 64% becomes 65%: 846 of 1,310 is 64.6%), or say "with any ASAS-SN visits".

**A6. "In the tests `witness` held at every level of crowding" (the Blends bullet) is no longer true of the page.** The second part's one plain error is a `witness` answer at 99% crowding, the very case the bullet says Gaia refuses. Put: "In the first part's tests `witness` held at every level of crowding; in the fainter part's, the one plain error was a `witness` answer on a star with 1% of the aperture's light."

## B. Worth doing

**B1. Counts in shared sections are the first part's only.** The note atop "What it found" covers three sections, not "What not to lean on" or "Columns". **Computed**, first part, then the fainter: one dip a cycle 95, 18; no error on the other eclipse 142, 35; eccentric 1,200, 305; crowding over 50% 222, 190; `witness` over 20 days 271, 66, and over 40 days 68, 13. The column table describes the whole file, so its 142 should be 177. For "What not to lean on", one line on top would do: "Counts are the first part's unless a line says otherwise."

**B2. "Two verdicts held by one star" overstates the first.** As judged it was 232 of 234 with 227 needed, five to spare. Only its raw rate stands one star above 97%. Put: "One verdict held by one star, and the other's raw rate would have." The raw figure belongs there; the heading is what misleads.

**B3. "A development run of 350 stars"** leaves out most of it, and 350 can't hold the 356 stars of the error model or the 709 `witness` answers. **Computed**: 201 disk and 149 northern, plus 347 in the bulge, 12 of Catalina's and 6 others: 715. Likewise "in development outside the bulge: 213 answers" is the disk and northern sets only (with Catalina's it is 224, 221 right).

**B4. "The periods' errors are sound"**: for a typical star. **Computed**, all five sets: median 0.66, but 5.7% beyond 3 where a bell gives 0.3%, and over 8% in both bulge sets. Say "sound for a typical star, with a tail of about one in eighteen beyond three."

**B5. How the test stars differ from the table's.** The first part says its stars to solve are harder; this section doesn't. **Computed**: Gaia said yes for 89% of the table's answers, against 99% of `test3f`'s; 29% of the table's `witness` answers have `gaia_ratio` under 1.3, against 23% in the two judged sets (55 of 56 of those right, raw). `test3f` is more crowded (median 60%, the table 24%), `north3f` less (8%).

**B6. "Who had them before": the method is sound, with one thing to say.** Control rows in every request and a named mirror and version are good practice. But "none of five lists" will read as stronger than it is: for the 1,444 stars ATLAS's list returned 8 rows, ASAS-SN's catalogue 5 and ZTF's none (**computed** from the files so far). At this brightness only VSX and Gaia DR3 really speak. Say so beside the share that is new, and don't compare that share with the first part's 64% without it. Leave out `css3f`'s six, as you left out the first part's test stars.

## C. Small things

- Sources: "for the fainter part, while Harvard's was down, at IDIA's in South Africa". ZTF's list and part of DR3's came from China-VO again (**read**, `solve3f-sources.txt`).
- "The six excused stars" follows a paragraph that counts five. Add "(the five, and the alias excused by the second part)".
- "One in seven off by more than three errors in every kind of orbit": it is 15%, 13% and 2 of 6. "In every kind of orbit" is enough without the rate.
- "This comparison is the only test of an eclipse time's own error": **computed**, the period's part is about 77% of the variance in the development halves, so "mostly" is right. Gaia alone against ASAS-SN alone at one epoch would be a check needing no truth; worth a line in the notes for next time.
- The status line says "all three held". "Held, narrowly" is fairer, given the second verdict.
- `test-ephem3f.txt` prints "my error the larger: 1 of 140" (really 37 and 98). The design explains it; the bundle's README should too, since the log is published.

## Against the design's lists

Must say: all there. The 87 stars without a row appear only as 361 less 273; that is enough. Must not say: nothing on the list is said. The alias stars, the simple-ratio stars and agreeing `joint` are worded with the care the list asks for, and the folds do show what the page says of the four they cover.

## What I recomputed and found right

All **computed**. Answers and set-aside reasons; 652 and 792; 804 and 711 expected; yields on `test3f`, on development's disk and by latitude; 140 of 147, 92 of 92, 102 of 105, 34 of 34 and 6 of 6; 232 of 239; `witness` said and found on each set; the agreeing `joint` counts; the eight wrong answers, their leads and both alias relations; the weakest correlations (0.26, then 0.53); the after-test rule touching none of the 756 or the 2,206; all the errors' test's medians and shares, and the five sets pooled; 2.6 minutes and its quartiles; 5.9 parts in a million; 30 and 72 minutes to the end of 2027; the CSV's star list against the Parquet's.

Not checked: V3's coverage at G 16.75 to 17, the reading-in-flux comparison (188 and 184), and the simulated 13%, which I take from the logs and the design.
