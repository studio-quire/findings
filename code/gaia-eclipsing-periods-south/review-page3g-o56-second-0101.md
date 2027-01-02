# Second look: the third part, and whether to publish it as tested

Claude Opus 5.6, 2027-01-01, evening. Scripts and outputs are in `sky/review-page3g-second-0101/o56/` (`look.py`, `more.py`, `ties.py`, `last.py`, `counts.py`, `star3a.py`, each with its `.txt`). I worked from the snapshot, the stability files as they stood in the early evening, `table.parquet` before and after the rerun, and the public files. I haven't read Fable's files. `ties.py` ran the scan alone (no fits) 28 times on 14 stars, 79 s.

**Three corrections to the brief**
- `stability-faint.parquet` doesn't hold the 1,000 stars the brief says. It held 200 when I first read it and 400 at my last reading, and is still being written. Estimates of the markers from it are rough.
- The brief says nothing is known of the truth for the rows changed after the tests. That isn't so for the edge pool's stars, whose periods OGLE has: 4 of them changed period. The change was made by rule and only brought them to the test's own run, so it does no harm.
- The brief says the offered answers the reruns moved were right less often than said. They were right 80 times in 84 (0.952), where 0.947 was said. Only the 14 that no rerun kept fell short. The page has this right.

## The decision: publish as tested

**The verdicts cover what you are offering** (derived). A single run of this search is a draw, and the tests scored single draws. The table is one more draw by the same rule, so the calibration carries over, with the page's own caveats about sky and sample. The stars to solve show no sign of being a less stable kind at the top (computed): of the offered answers rerun so far, all three reruns kept 85 of 101 (0.84), against 0.848 on the fresh stars.

**The middle course costs more than it saves** (computed, fresh stars):

| rule | right answers dropped | wrong answers dropped |
|---|---|---|
| offer only what all three reruns kept | 80 | 4 |
| drop only what no rerun kept | 11 | 3 |

Either rule would also be chosen on the test's own stars. The columns let a reader make the cut.

**Holding would buy a better search, not a truer claim.** A fixed scan would find more periods. It wouldn't correct anything the page says about these ones.

**One condition, to set before the job ends.** If all three reruns keep far fewer of the 1,525 than of the fresh top group (I'd say under 0.75, against 0.848), the "same kind of draw" argument weakens. Then stop and look before publishing.

**The rerun after the tests is sound** (computed). 85 rows changed period, all brighter than G 17. The offered set lost one star and gained four, three of them from the 21 stale rows. The rule looked only at brightness and empty rows.

**What is undertold** is how much is a draw (A3, B2), and that for some stars you already hold a better-fitting period (B1).

## The page: go after changes

The new paragraphs are honest, and their numbers match the files except where listed here. One sentence about the cause is too wide, one count is wrong, and two statements are false.

## A. Before it goes out

**A1. The cause is told too widely** (computed, `ties.py`; your `probe-plateau-breadth.txt` shows it too). Your reading holds in kind: ties in the scan decide which peaks are kept. But "the best score is the same at thousands of trial periods" describes the extreme stars.
- In your 40 stars, the share of frequencies at the best score is typically about 1 to 600 in a million. The plateau at thousands is at the 99th percentile, a lower level.
- What matters is the level of the last peak kept. In the 14 stars I scanned, it was shared by 3 to 619 frequencies in 13 and by 8,228 in one. Between 1 and 25 of the 25 places were ties at that level.
- With noise, 5 to 21 of the 25 peaks stayed in the 7 stars whose answers moved (mean 15), and 15 to 25 in the 7 kept (mean 21).

So three stars support the mechanism, not its size. Sentence: "So the best score is the same at thousands of trial periods, and the 25 that go on to be fitted, with their simple multiples, are picked out among those ties by rounding." Instead: "So many trial periods tie. The 25 best go on to be fitted, with their simple multiples, and rounding decides which of the tied ones take the last places: on 14 stars checked, from one of the 25 places to all of them." Just before it, "about one in a hundred of the trial periods, on the stars checked" should be "up to about one in forty of the trial periods, on the 40 stars checked", and "with the same score each time" can stay.

**A2. "293 kept their period in all four runs" should be 292** (computed, `last.py`, `star3a.py`). 293 is the number whose three noisy runs agree with run 0. One of those, 5383380973099760000, was published at 4.925 d, and all four runs give 9.850 d. Against the published periods it is 292, and 297 up to two; `check.py` counts it that way too, so page and check would disagree. Instead: "292 gave the published period in all four runs and 297 gave it up to two: five `witness` answers came out at half or twice the published period in one run or more, and three `joint` answers, all said under 0.3, elsewhere". Three of the 300 don't come back even on the readings as they are today (that star and two of the `joint` ones). Say so.

**A3. "For many of these stars" undertells it** (computed). On the fresh stars all three reruns kept 41% of answers. On the stars to solve so far it was 23% of 630 brighter than G 17 and 37% of the first 345 fainter ones. If the full run agrees, plain words and the status should say that the search changes its answer "for most of these stars, though for only about one in six of the periods offered". Fill that last figure from the job.

**A4. "Below 0.9 the split is wider, in every band" is false** (computed, from the page's own table). In points, kept against none is 0.197 at 0.9 and over, and wider only from 0.5 to 0.7 (0.304). Instead: "Below 0.9 the answers all three kept were right more often than the others in every band."

**A5. "a stretch of the bulge that no earlier test had stars from" is false** (read; computed this morning). 109 of the edge pool's answers, in the failed test, are in that sky, and the section says so. So are the first part's `bulge3` stars. Instead: "one of them a stretch of the bulge that had hardly entered the fit".

## B. Worth doing

**B1. Say where a rerun found a better fit. I'd do this before publishing: it needs no new computing** (computed, `more.py`). The stability files hold each run's misfit. In 378 of the 2,805 fresh answers, a rerun found a period, not up to two of the table's, that fits better by over 3 in chi-squared (scaled so the best fit has one a reading). Those answers did far worse than said:

| said | a rerun fits better: right | said | moved, none fits better: right | said |
|---|---|---|---|---|
| 0.15 to 0.5 | 5 of 72 (0.069) | 0.283 | 63 of 327 (0.193) | 0.290 |
| 0.5 to 0.9 | 9 of 39 (0.231) | 0.670 | 136 of 199 (0.683) | 0.719 |
| 0.9 and over | 3 of 5 | 0.948 | 77 of 79 (0.975) | 0.946 |

From 0.5 to 0.9 this separates the moved answers much better than `runs_same` does. It also accounts for about 15 of the 52 answers missing from 0.15 to 0.5, so it isn't the whole cause there. The better-fitting period isn't a replacement: over 0.15 it was right 25 times in 116, where the table's was right 17. I chose the threshold of 3 once and didn't tune it. Three of the 41 offered answers brighter than G 17 are such stars: 5887583573627145216, 6105329241432923392 and 4063384480489783424.

Add a column, say `rerun_fits_better` (true or false), described as: "one of the three reruns found a period, not this one up to two, that fits the readings better by over 3 in chi-squared; on the fresh stars such answers said 0.5 to 0.9 were right 9 times in 39. A look after the tests, not in the odds."

**B2. The odds are part of the draw too** (computed; approximate, as I took the eclipses' shape from run 0). The odds rest on the margin over the best rival among the peaks drawn. Of the 468 fresh top answers whose period all three reruns kept, 28 fell under 0.9 in at least one rerun. With those that moved, 112 of 552 would not have been offered, at that period, by every run. Add after "the verdicts above stand": "The odds are drawn with the answer: on the fresh stars about one offered answer in five would have had another period, or odds under 0.9, in at least one of three reruns."

**B3. "The answer is the best fit among them"** leaves out the prior. Instead: "The answer is the best of them by fit and by what such orbits look like".

## C. Small things
- **C1** "the edge pool's 365 stars have the same answers in the table as in the failed test's run (5 had differed)": four differed in period, three of those being empty rows. The fifth (5934821307577986944) kept its period and differed only in margin. "(4 had differed in period)" is exact.
- **C2** `⟦CHECK both⟧`: for my part, yes, I took this second look.
- **C3** "Of 300 of the first part's answers": say they were drawn at random.

## What checks out (computed unless marked)
- In the new paragraphs: the whole `runs_same` table; 460 of 468, 0.846 against 0.793, 11 of 14; seven in ten; 0.284 of 169 and 0.170 of 399. The 0.74 +- 0.13 and the 144,519th rank match your logs (read).
- The table: 9,567, 1,525, 1,808 and 34; 950, 558, 12 and 5; 1,026, 494 and 5; 668 at the ratio, 49 over 8 days, 776 at G 19.5 and fainter; 365 and 70 of the edge pool; 2,015 said 0.15 to 0.5; 83 past 150 readings; 1,415 and 1,160 expected right; 327 and 39 not binaries; the three at 0.9000.
- The rerun: 21 stale rows (40 to 128 readings), 16 answers, 3 over 0.9, 5 Gaia's own; 64 others changed, 4 up to two.
- The lookup, from `lists3g.csv`: 1,235 of 1,452, split 731, 491, 12 and 1; 730 and 214 for DR3; about 1,140 and 930 expected.
- The edge pool's in-plane stars: 5 of 32, said 0.286.
- My morning's A items are in, apart from A5 above.

## How sure
Sure of A2, A4 and A5 (counts, or the page against itself). Sure of A1's direction; its numbers rest on 14 stars. A3 waits for the full run. B1's effect is large and steady across the bands, but it was found on the fresh stars after the test, so publish it as a mark and not as odds. I didn't check the second part's stability, the markers, or the older sections.
