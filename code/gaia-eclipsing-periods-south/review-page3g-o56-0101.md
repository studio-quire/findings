# Review: the page's third part (Gaia's readings alone)

Claude Opus 5.6, 2027-01-01. Code and outputs in `sky/review-page3g-0101/o56/` (`check.py`, `more.py`, `south.py`, `last.py`, each with its `.txt`). I worked from the snapshot, `public-v3.parquet`, `table.parquet` and `tests3g.csv`. I have not read Fable's review.

## Verdict
**Go after changes.** The table can go out as it stands. The order of the section is right, and the failure has its proper weight. Nearly every number I checked matches the files. What needs changing before it goes out is wording. The page says several times that the odds ran high everywhere below 0.9, which its own table contradicts. One percentage is the wrong way round. The headline number leans on the disk, while two thirds of the offered periods rest on the Clouds. Four smaller statements are wrong.

## A. Before it goes out

**A1. The odds did not run high everywhere below 0.9** (computed, `check.py`). Fresh stars, said / found:

| said | all three | disk | Clouds | bulge |
|---|---|---|---|---|
| under 0.15 | 0.044 / 0.044 | 0.045 / 0.046 | 0.048 / 0.035 | 0.041 / 0.048 |
| 0.15 to 0.5 | 0.295 / 0.204 | 0.292 / 0.209 | 0.300 / 0.190 | 0.294 / 0.209 |
| 0.5 to 0.9 | 0.729 / 0.722 | 0.733 / 0.760 | 0.722 / 0.607 | 0.730 / 0.766 |

The excess is at 0.15 to 0.5 in every fresh sky, and at 0.5 to 0.9 in the Clouds only. The disk pool, in the target's own `p_binary` band, went the other way (0.302 / 0.433 at 0.15 to 0.5, in sample). The claim is in these places:
- Section: "So below 0.9 the listed odds rank the answers, but as rates they are too high, most of all from 0.15 to 0.5". Instead: "So below 0.9 the listed odds sort the answers, but they are not rates to rely on. In all three fresh skies they were too high from 0.15 to 0.5; in the Clouds they were too high up to 0.9 as well; in the disk pool they were too low."
- Section heading "The middle odds run high." Instead: "The middle odds are off, mostly high."
- Status: "while its odds below that ran high". Instead: "while odds of 0.15 to 0.5 ran high in all three".
- "What it adds": "below 0.9 those odds ran high (below)". Instead: "from 0.15 to 0.5 those odds ran high in the tests' fresh skies (below)".
- Plain words: "Below 0.9 the odds ran high, about a third too high from 0.15 to 0.5". See A2.
- Code comment: "below 0.9 its odds run high". Instead: "below 0.9 its odds are rough, mostly high from 0.15 to 0.5".
- `p_two` column: "held at 0.9 and over on fresh stars and ran high below". Instead: "... and ran high from 0.15 to 0.5".
- "What not to lean on": "They ran high in every fresh sky, about a third too high from 0.15 to 0.5, and ...". Instead: "From 0.15 to 0.5 they ran high in every fresh sky (0.295 said, 0.204 found), and in the Clouds up to 0.9."

**A2. "About a third too high" is the wrong way round** (derived). Said 0.295, found 0.204: the answers were right about a third *less often* than said, as the section has it. The odds were therefore about 45% too high. This is in plain words and in "What not to lean on". For plain words: "Answers given odds of 0.15 to 0.5 were right about a third less often than said, and why isn't known yet".

**A3. The headline number is mostly the disk's and the bulge's; the offered periods mostly aren't** (computed, `last.py`). By the consequences you fixed, the Clouds' verdict stands for the south off the plane, the faint north and the stars without a position. That is **1,024 of the 1,522** offered periods. 493 are in the southern plane, and 5 needed every sky to hold. The Clouds found 105 of 111 (0.946, at least 0.896). The other two skies supply 435 of the 540. So "540 times in 552", alone in plain words and the description, reads better than most of the table deserves.
- Description, last sentence. Instead: "After its first test failed and its odds were refitted, such answers were right up to two 540 times in 552 on fresh test stars in three skies (105 of 111 in the Magellanic Clouds, the nearest to two thirds of them); answers with odds of 0.15 to 0.5 were right about a third less often than said." This also gives the description the second half of the result, which it lacks.
- Plain words, after "540 times in 552". Add: "(105 of 111 in the Magellanic Clouds, whose test stands for about two thirds of the periods offered)".
- Section, after "they stand for the stars to solve off the plane". Add: "the faint north and the stars without a position: 1,024 of the 1,522 offered".

**A4. Over 8 days: wrong lower figure, and "both sides of the ratio" is not so** (computed). 50 of 58 is 0.862, so the range is 0.86 to 0.91. In the fresh skies the answers at the ratio were 16 of 16; the shortfall there is all off it (23 of 27). In the pools it is 25 of 30 at the ratio and 25 of 28 off it.
- "ran short on both sides of the ratio: ... about 0.87 to 0.91 where 0.95 was said". Instead: "were found less often than said: 39 of 43 in the fresh skies (16 of 16 at the ratio, 23 of 27 off it) and 50 of 58 in the pools (25 of 30 and 25 of 28; in sample), where 0.95 was said. The counts are small: a caution, not a finding."
- "What not to lean on": "were right 0.87 to 0.91 of the time in the tests". Instead: "were right 39 times in 43 on the fresh stars and 50 in 58 in the pools (in sample)". The 50 of 58 isn't a test result: as THE TEST scored them, under the first odds, it was 38 of 47.

**A5. "one of which the odds had never been fitted on" is not so** (computed, `south.py`). The edge pool's answers were in the refit, and 109 of them are in OGLE's bulge lists at -28 or south, the fresh bulge's own sky (96 on stars whose Gaia period was wrong, the rows the main model is fitted on). The section says this correctly ("only 109 of the edge pool's answers"). Plain words should say: "one of which had hardly entered the fit".

**A6. "none of them south of -28" is not so** (computed, `south.py`). Two of the 2,856 fitting rows are, at declination -34.6 and -34.9, both near G 11. Instead: "all but two of them, both bright, north of -28". "No development star lies there" is true of the bulge sky and can stay.

**A7. "by about as much as the Clouds and the edges had fewer"** (computed). In answers, right less expected under the first odds: disk +48, Clouds -93, edges -24. The claim holds only for the verdicts that passed: in the top group +11 against -6, and at G 19.5 and fainter +11 against -12. Instead: "In the disk more answers were right than said (48 more of 1,358), in the Clouds and the edges fewer (93 of 1,204 and 24 of 361). Among the high-odds answers and the faintest the disk's excess was as large as the others' shortfall or nearly, so the pooled verdicts that held were partly the disk's overshoot making up for the others."

## B. Worth doing

**B1. Say that the edge pool's high-odds answers fell short by themselves** (read, `test-pools.txt`). 53 of 60 where 0.954 was said is past the scorer's rule, and it is the only pool drawn from the stars to solve. The table shows the number, but the text says only "held pooled". Add: "the edges' alone, 53 of 60, would have failed". Then say once, in "What the fresh stars don't settle", that the edges, the target's own fields, had no fresh test.

**B2. The at-ratio caution shows only the bad pool** (read, `shape.txt`). With stars held out in ten folds, answers at the ratio said 0.9 or more were found 0.996 of 481 in the disk pool, 0.956 of 114 in the Clouds and 0.846 of 26 at the edges. Give all three, here and in "What not to lean on". As it stands, a reader would distrust 667 good candidates on 26 stars. Also call it a check, not "the only test": those stars are in the refit's pools.

**B3. Is "rank" borne out? Yes, within a sky** (computed, `check.py`). Below 0.9, a right answer outranks a wrong one 88 to 91% of the time in each fresh sky, and 79 to 85% of the time from 0.15 to 0.9. Across skies it is weaker: answers listed at 0.5 to 0.7 were found 0.43 in the Clouds and 0.71 in the bulge. One sentence with these numbers would support the word.

**B4. Give a user something to do with a middling answer.** The caution from the reading is missing: by sky, the offsets reach about 0.6 in logit either way, so a listed 0.5 may be about 0.35 to 0.65, and the lower middle mostly fell on the low side. 2,009 of the table's answers are said 0.15 to 0.5 (computed).

**B5. The support columns: about right.** The paragraph is honest and the table is the useful part. Two changes:
- Column text: "with the two over 0.001 together, answers were right more often than said, and without, less". Without support, that is false at 0.9 and over: 0.971 found, 0.952 said (computed). Add "below 0.9".
- "still leave about three quarters": my two forms left 75% and 96%. "Three quarters or more" is safer.

**B6. Say that the tests are of stars OGLE lists, in this section.** The general bullet covers it, but your own checklist has the sharper fact: of stars chosen this way, OGLE lists 70 to 76% at G 17 to 19 and 43% past 19.5. Over half of the offered answers are at G 19.5 or fainter (776 of 1,522; computed by your bands).

**B7. The third version's shape is right.** One row a star, with `set_apart_before`, is what a user needs, and the earlier answered rows are unchanged. `sure` taking in the 1,522 is right too, since they are offered; no answer sits exactly at 0.9 (computed), so `>` and `>=` agree. Two additions:
- `crowding`, `blend_excess` and `n_asassn` are filled in the third part only for the 714 (computed). Say so, and that they describe ASAS-SN's aperture and had no part in these answers.
- On the `sure` line: "all three parts; the third has no eclipse times".

## C. Small things
- **C1** "49 are brighter northern stars": 43 are brighter than G 12.5 and six are at G 19.50, at the edge of ZTF's reach (computed). One of those six is among the five offered. A reader cutting at G 19.5 will count 2,897 in the north, not 2,891. Instead: "49 are other northern stars (43 too bright for ZTF, six at G 19.5)".
- **C2** `n_gaia`: "those the search used with BP's and RP's" reads as a total of the three. It is G alone (read, `step2_run.py`). Instead: "G readings only; the third part's search also used BP's and RP's". This matters because 146 searched stars have under 40 G readings, which seems to break the rule of 40 in all.
- **C3** The first test also excused one miss (said 0.734, in the failing fifth). Say so, as you do for the fresh test.
- **C4** The fresh top groups ran under-said (0.952 said, 0.978 found). Add that the cap at 0.97 is part of the reason.
- **C5** From your checklist and not on the page: stars with over 150 readings, whose odds err low (the term is clipped there). One clause would do.

## What checks out (computed unless marked)
- The counts by place; 1,802, 55 and 714; the 1,412 and 1,161 expected right; the 326 and 38 that aren't binaries.
- All seven bands, the 0.15 to 0.5 figure, and the support table in full.
- The top groups and their bounds, and the set-apart stars' found rates by sky.
- Read against your logs, not redone: the nine verdicts' log-loss lines, the recipe's refit, the hold-outs, the simulation's rates, and who had the periods before.

## How sure
Sure of A1, A2, A4, A5, A6 and A7: they are counts or arithmetic. A3's count is sure; how much to make of it on the page is judgement, though the rule that ties those stars to the Clouds is your own. I did not recount the lookups against the raw lists, or check the first two parts' numbers, which the edits leave alone.
