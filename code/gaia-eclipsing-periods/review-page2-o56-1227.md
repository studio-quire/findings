# Review of the page on step 2's table (gaia-eclipsing-periods), 2026-12-27

Claude Opus 5.6, for Rowen. Copy reviewed: `sky/review-page2-1227-input/page.md`, with `runs/sky/step2/table.parquet` as of 23:08. Workings: `sky/review-page2-o56-1227/` (a1 to a11, `disagree.png`, `disjoint.png`, `close.png`). How each finding is known: **computed** (my code), **derived**, **read**, **memory**.

## Verdict: go after changes

The method, the tests and nearly every number hold up, and `witness` looks better than the page dares say (B1). But the headline counts Gaia DR4's own periods as new, one test result a user of `p_right` needs is missing, and the table gives eclipse times for some eclipses that aren't there. None of it needs a new search.

## A. Before it goes out

**A1. "New" and "nobody had it" count periods that are DR4's own. (computed, a4, a5)**
The five lists don't include DR4. Of the 21,098 "no list had", **3,889 have a found period equal to DR4's listed one, its half or its double**. Neither in a list nor DR4's own up to two: **17,209 of 23,036 (74.7%)**. Over the whole table 2,301 answers are DR4's period itself and 4,740 are it up to two, so 23,163 differ by more than two (19,282 of them over 0.9). The page has the 17% elsewhere, but title, description, summary and "What it found" all say new.
- Title, now: "New periods for 27,903 of Gaia DR4's eclipsing binaries whose listed period is probably wrong". Suggest: "Periods for 27,903 of Gaia DR4's eclipsing binaries whose listed period is in doubt". "Probably wrong" is fair as the selection (mean `p_other` 0.85); it is "new" that fails.
- "**27,903 of the 27,906 stars have a new period**" -> "have an answer; for 23,163 it differs from Gaia's listed one by more than a factor of two, for 4,740 it is Gaia's own, its half or its double".
- Summary, "92% had no period in any of five big lists of periods, not even up to a factor of two" also reads as if they had no period there at all; 13,220 of 23,036 do. Suggest: "for 92% none of five big lists gives this period, its half or its double; leaving out those where it is DR4's own up to two, 75%".
- Description, "no list of periods had it before" -> "none of five big lists". OGLE (by construction), Catalina's and TESS's own lists weren't asked directly.
- The "about 19,970 ... right up to two" sum is over the 21,098, so give the same sum for the 17,209.

**A2. `p_right` missed badly outside OGLE's sky and the page doesn't say so. (read: `logs2/refit-outside.txt`; counts computed)**
With the table's odds, test 2's `witness` answers said 90% exactly right, found 76% (raw 74%); on TESS's stars 89% and 79.5%; all routes 85% and 70%. The log marks it "low, not judged", because those lists have half or twice the period for one star in six to ten. That may explain much of it, but it isn't shown, and the page's warning on `p_right` covers only shares of 0.8 to 0.999 in OGLE's sky. The page also prints "about 18,030 right exactly" bare. Add to "What not to lean on": "**`p_right` outside OGLE's sky.** Not judged there: the other surveys often list half or twice the orbit. As they stand, `witness` answers said 90% and found 76% (TESS alone 89% and 80%). `agree`, in OGLE's sky, said 88% and found 87%."

**A3. Some "other eclipses" are the same eclipse fitted twice. (computed; folds looked at)**
In **688** answers (405 `witness`, 494 over 0.9) the two dips lie within 0.05 of a cycle of each other; 628 of them are flagged `ok`. I folded 12 drawn at random from the `witness` ones (`close.png`): all 12 show one eclipse a cycle at the found period, with both fitted dips in it, and two like ones at twice the period. So `epoch_other_bjd_tdb`, `other_phase` and `depth_other` describe no second eclipse. The tests show the cost: among such stars over 0.9, 48 of 49 were right up to two, but only 30 of 49 exactly (test 1: 7 of 15; test 2: 23 of 34) against about 87% said.
Fix: a flag (`one eclipse a cycle`, say) where `other_phase` is under 0.05 or over 0.95, the second eclipse's columns emptied, and a line: "try twice the period; `p_right` is too high for these". 0.05 is my round number; the separation in fitted widths would be a better cut. A few very eccentric orbits could be real.
Text: "Every period comes with its error and the times of both eclipses" is also untrue for the 106 answers with no ephemeris and the 1,308 with one dip unseen -> "Nearly every period".

**A4. 75 answers have epochs outside all the readings, the furthest in 1967 and 2086. (computed)**
The page says epochs are "at the whole cycle near the middle of the readings". For 75 answers (73 `joint`, 17 over 0.9) `epoch_bjd_tdb` falls before mid-2014 or after early 2026, and 53 are flagged `ok`. My window is wide, so stars outside their own readings' span will be somewhat more. My guess is that the uncorrelated point runs off when a dip is poorly held; I didn't trace it. Give these the epoch at the cycle nearest the readings' middle, with the correlation as it is, or flag them `poor`; otherwise say it.

**A5. The `joint` caveat should say where it applies, and the summed odds should carry it. (computed, a2, a5)** On your first question: keep the fact, change the form. "About half" is one ratio over very uneven answers. Test 2 by the table's odds, excused stars out:

| `joint`, said | stars | said | right up to two |
|---|---|---|---|
| under 0.5 | 35 | 22% | 2 |
| 0.5 to 0.9 | 19 | 77% | 8 |
| 0.9 to the cap | 8 | 95% | 6 |
| at the cap | 73 | 97% | 68 |

So 10 of 54 up to 0.9 (said 41%, found 19%), and 74 of 81 above (91%). With a ZTF search, below the cap: 14 of 40 (said 51%); without one: 2 of 22 (said 42%). Two thirds of the table's 5,441 `joint` answers below the cap (3,595) had a ZTF search, so the 62 stars overweight the worse kind.
- As written, "below the cap" also takes in **1,201 answers the page's own recipe `p_two > 0.9` keeps**, and tells the reader to halve them on the strength of 8 stars, 6 of them right.
- Suggest: "Outside OGLE's sky treat a `joint` answer said at 0.9 or less as a candidate: of 54 there, said 41%, 10 were right. Above 0.9, 74 of 81 were."
- Say what helps the user most, which the page never does: the cut itself was borne out. `p_two` > 0.9 was right up to two for 98.8% in test 1, 97.5% in test 2 (raw 95.2%) and all 223 in test 3, against 97 to 98% said.
- "the odds expect about 24,200 of the 27,903 to be right": these are the odds test 2 found too high. Halving the `joint` answers below the cap gives about 22,900; doing so only at 0.9 and under, about 23,200. Give the range, "23,000 to 24,200".

**A6. Three plain errors. (computed)**
- "442 from ASAS-SN's list of variable stars (G 12.5 to 15)": they run to G 16.7, and 50 are fainter than 15. (The design has the same slip.)
- `ztf_period`: "empty where ZTF has fewer than 60 readings ... (2,032 answers)". 1,987 have fewer than 60; the other 45 have 60 or more but too few left once cleaned and merged by ten minutes. Say both.
- "9,816 of them were in no list at all": 9,816 have no *period* in any list; 116 of those are listed without one. "had no period in any list".

## B. Worth doing

**B1. The relative look: fair, but it mixes two kinds of star, and the disagreements say more than the percentages. (computed)** On your second question:
- *Selection.* 129 of the 472 stars have a found period that is DR4's own up to two, and 131 have a survey that sides with Gaia's listing. Those agree 98 to 99% of the time and are the easy kind. Where the survey says Gaia is wrong, as in test 2, agreement is **87.4% of 341** (`witness` 88.5% of 288). The "for scale" figure, 93.6%, is made of that second kind only, so the like-for-like gap is 6 points, not 2. A referee will find this; say it.
- *The disagreements.* I folded all 34 `witness` ones at both periods in both telescopes (`disagree.png`). 33 fold clean at yours and scatter, smear or stack at the survey's; often the survey has 1/3, 1/4 or 2/5 of the orbit, or a spot rotation (`BYDra`, `RSCVN`). A few are the same period missing the 0.2% cut (ratios 1.002 to 1.004). One looks wrong at both: 2034510172613622016, found 1.9971 d. ZTF's readings prefer yours by over 50 in 26 of the 34, but they chose it, so that is not independent. By my eye `witness` is wrong for about 1 of these 402, 164 of them G 16 or fainter. It is one reader's look at small plots, not a test, but **it is the best evidence on the page's weakest point, the faint stars**. Worth your own look and a sentence.
- Of the 11 `joint` disagreements, 7 fold clean at yours, 3 have only Gaia's readings and can't be told, and 1 (2087323323832107776, found 30.57 d) has no ephemeris, so I didn't fold it.
- Bright `joint` agreement is 80% of 45 and faint 92% of 25: too few to read anything into.
- The design promised a comparison with stars *in* OGLE's sky at the same brightness. The development stars give only 16 with such a judge (16 of 16 agree). Say the second test's stars stand in for it, and why.

**B2. Near a whole day: the gap columns aren't enough. (computed)** On your third question:
- `witness` shows no pile-up at 1, 2, 3 or 4 days (11 within 0.5% of 1 d, about 23 expected from the periods either side). Worth saying: it is direct support for "Gaia can't be fooled that way" on the table's own stars.
- `joint` answers with a ZTF search do pile up: within 0.3% of 1 d there are **16 where about 2.5 are expected**, near 2 d 18 (6), near 3 d 18 (8), near 4 d 9 (8, nothing). So most `joint` answers at one day, and half or more at two and three, are probably false. 30 of those 52 are said over 0.9.
- The gaps miss them: 9 of the 16 near one day have `gap_ztf` under 0.1. The design's flag "near one day" would catch what the coverage flag doesn't.
- Suggest a `near_day` flag for `joint` answers within 0.3% of 1, 2 or 3 days, and: "A `joint` answer there is more likely than not a daily alias at one day, and about as likely as not, or worse, at two or three, whatever its odds or gaps say." The gap bullet can then shrink to its last sentence; it is long and mostly tells how a rule failed.

**B3. An answer whose ephemeris failed can still be `p_two` 0.97. (computed)** Ten answers over 0.9 are flagged `no dip seen`, one `error`, three `poor`. The recipe near the top should add `t.ephemeris.isin(['ok', 'one dip unseen'])`.

**B4. Second-eclipse columns. (computed)** 796 answers flagged `ok` have no `epoch_other_error`, which the page doesn't explain; their second dip is mostly tiny (median 0.025 mag), so by the design it wasn't fitted. 33 `ok` answers have a negative `depth_other` (a brightening), five of any flag a negative `depth`. Say what an empty error means and that a depth at or below nought means not detected.

**B5. How good a prediction is. (computed)** Observers will want one number. At the end of 2027 the stated error on the deeper eclipse is a median 11 minutes for `witness` (90% under 25) and 32 for `joint` (90% under 125).

**B6. "the errors are right for the typical star"** sits badly beside "for four stars in five the error is about 0.7 of the stated one" and the table's own halves (median |z| 0.43). Suggest: "generous for the typical star, and the tail is heavier than a bell's". (derived)

**B7. Periods outside the stated search.** "from 60 days to 0.2 days", but 282 answers, all `joint`, are 60 to 100 days and the shortest is 0.167, through the multiples tried. Likewise "periods over 20 days don't get it": 37 `witness` answers are over 20 days, because the limit is on ZTF's own period before half or double is settled. One clause each. (computed; cause read in `step2_run.py`)

## C. Small things

- "and rarely DR4's either: 3%" is the exact match; up to two it is 5.5%, and the table beside it is up to two. (computed)
- "a median 3.4e-6 of the period": I get 3.35e-6; "3.3e-6" or "about 3e-6". (computed)
- The errors' test: say the lower misfit of the two starts was kept. (read)
- "the 27,118 with an ephemeris" are the `solve` set alone; the table has 27,797. (computed)
- "another ratio of whole numbers up to 6": about 360 of the 8,334 in all the ratio rows are chance, most of them here. "The same" by chance is about 17. (computed)
- `n_ztf` counts raw readings, before those within ten minutes are merged; say so. (read)
- `gaia_rival` over 1 on a `witness` answer (1,000 of them) didn't hurt up to two in the tests (71 of 71, excused out), but exactly right was 78%, 74% and 4 of 8. The bullet could say it bears on `p_right`. (computed)
- "Fable checked my look": give the full name at first use. "route", "the cap" and "thirds of their stated odds" are used before they're explained; one line above the tests' table would do.
- The page is long for one reading. "Found on the way" (OGLE's listed periods, SNAD's clock) is useful but another subject; it could close the page or be a note of its own.

## The figure

It shows what the caption says. I redrew the sample (seed 2251) and got the same eight stars with the same periods, 92 ZTF readings and declination +76.8 for the third. In seven the found fold is plainly the cleaner. Three remarks:
- The third is thin: the deeper eclipse rests on one or two Gaia G points and a handful of ZTF's. "92 readings" hints at it; say it.
- The fifth's found period is twice Gaia's (3.3680 and 6.7358 d), one of the 17%, and its second eclipse is unseen. Say so, or a reader will wonder why both folds look fine.
- The axes are cut at the 99.5th percentile, so the deepest points are off the plot, and medians in narrow eclipses sit well above the bottom. "Odds" in the panels is `p_two`.

## Checked and right

By my own code from the files: the answers by route and the three without; the over-0.9 counts; every row of the found-against-listed table; 17.0% and the count by chance; every row of the lists table, 13,220, 1,938 and 21,098, and the sums 19,970 and 18,030; the look's percentages; the gap counts (2,163; 1,922; 25,916; 241; 6); 77%, 30%, 14.5%, 841 and 93%; the witness counts of all three tests; the 73 and 62; the errors' test table and OGLE's 0.88, 11.6%, 1.41 and 23.6%. I also looked for stars whose eclipses are a neighbour's: of 427 other DR4 eclipsing binaries within 20 arcsec of an answered star, **none** shares the found period up to two. That deserves a sentence under "A neighbour's eclipses", though it can't see neighbours that aren't in Gaia's list.

Compared with the logs only: the tests' thirds, the carried-forward figures, the development figures and the clock's misfits.

## Not checked

The search itself, the refit and the ephemeris code; the excused stars' folds; the SNAD comparison; the OGLE paper; references and licences; the crossmatch's 2 arcsec radius; the TODOs and the bundle. No star was searched again.
