# Second look at the step 2 page after both reviews (`findings/src/gaia-eclipsing-periods.md`)

Claude Fable 5.2, 2026-12-27, for Rowen. Workings: `sky/review-page2-second-1227/` (`s1.py` to `s4.py` with their `.txt` outputs; run from `runs/sky`, a few seconds each). Each finding is marked **computed**, **derived**, **read** or **memory**.

## Verdict: go after changes

The reviews' A points were all taken, and nearly all correctly. One new number is wrong (A1), four sentences in the changed passages say something other than what the numbers show (A2 to A5), and three are small slips (A6). None needs a new run; A1 needs one constant changed in two scripts and the outputs made again.

While I worked, the page and scripts changed in the working tree (seen at the end, `git diff`): A1's date is already corrected there, to the same 11, 25, 32 and 120 I get, and A6's semicolon is gone. I read the committed page (2c6be28b); the other edits since (how right is defined, 1,496 answered stars, 357 development stars, 18 at two days, 5 to 36) I haven't reviewed. Everything else below still applies to the working copy.

About the brief: it names `found.txt` section 6 and `expected-output.txt` as the sources of the new numbers. Two new numbers on the page are in neither: the 112 times outside the readings, and the neighbour's 5.4 arcsec and 2.4 magnitudes. I computed both and they are right (`s1.txt` b, `s3.txt`), but `check.py` doesn't cover them.

Not checked: arithmetic the other agent is recomputing, beyond what is below; the figure itself (I didn't open `found.png`, so not whether it was redrawn); the bundle; references.

## A. Before it goes out

**A1. The "end of 2027" errors are for 1 January 2030.** (computed, `s1.txt` a)
`step2_found.py` line 152 and `check.py` line 186 carry the ephemeris to JD 2462502.5. That is 2030-01-01; the end of 2027 is 2461771.5. So `check.py` reproduces the page's 14, 30, 38 and 143 with the same wrong date. Carried to 2028-01-01, same rows:

| | median | 90% under |
|---|---|---|
| `witness` | 11 minutes | 25 |
| `joint` | 32 minutes | 120 |

These are what Opus 5.6's review gave (11, 25; 32, 125, before the flags moved). Change the constant in both scripts, the page's sentence, and the two outputs.

**A2. "the one `witness` answer known to be wrong", and the flag misses it.** (read; computed, `s1.txt` d)
- The gap bullet says "the one `witness` answer known to be wrong (3.989 days...)". Fifty lines up the page says that by eye two to five of test 2's 544 are wrong. My earlier review wrote "the one I know to be wrong" among the seven `witness` answers with a gap; it became wider on the page. Put "Of the tests' 7 `witness` answers with a gap, the one that was wrong (3.989 days...)".
- The bullet ends "a `witness` answer with a gap, near a whole number of days, deserves a look at two thirds of its period", and the page has just introduced `near_day`. But `near_day` stops at 3 days, and this star is at 3.9893 (0.27% from 4 days, 0.006% from four sidereal days): `near_day` is False for it. Of the table's 30 `witness` answers with `gap_ztf` over 0.1, 6 have `near_day`, and 14 are within 0.3% of some whole day up to 10. Either say there that `near_day` only reaches 3 days and the reader must look at the period, or give the count: "14 of the 30 are within 0.3% of a whole number of days up to ten".

**A3. "Most of these are probably pairs of like eclipses whose orbit is twice the period given."** (read, `expected-output.txt`)
The bullet's own numbers: exactly right 12 of 24 (test 1), 23 of 38 (test 2), 7 of 14 (development). So about half, or four in ten, had an orbit other than the period given, not most. And in test 2 "exactly" is by lists the page says often carry half the orbit. Put "In the tests about half of them had an orbit twice the period given". The column's "may well be twice" is right as it stands. Opus 5.6's twelve folds don't add to this: any single eclipse shows as two like ones at twice the period.

**A4. "differs from Gaia's listed one by more than a factor of two" (23,163).** (derived)
The count is of answers that are none of Gaia's period, its half or its double, to 0.2%. An answer at 1.3 times Gaia's is in the 23,163, and it doesn't differ by more than a factor of two. The wording came from Opus 5.6's review; it is still wrong as English. Put "For 23,163 the period found is none of Gaia's listed one, its half or its double; for 4,740 it is one of those."

**A5. "Gaia's were searched alone" for the 1,987, and "the 7%".** (read, `step2_run.py` and `newp.join`; computed, `s1.txt` e)
The `joint` route joins whatever ZTF readings there are, object by object where an object has 20 or more. Of the 1,987 answers with fewer than 60 ZTF readings, 397 had ZTF readings in the joint search; 1,590 (5.7% of the answers) were searched in Gaia's alone. (`n_ztf` is 0 for 1,450.) The same holds for test 1's 420, an older sentence. Put "for 1,987 of these ZTF had fewer than 60 readings, and for 1,590 Gaia's were searched alone", and in the summary "(Gaia's alone, or nearly, for the 7% ZTF hardly saw)".

**A6. Small, each a line.**
- Description: "a cut that held in all three tests". "Held" is the page's word for a rule fixed beforehand and passed. The 0.9 cut was looked at afterwards, test 1 is the stars the table's odds were fitted on, and test 2's 97.5% is with the excused (95.2% raw). Put "and in the tests such answers were right up to two 95 to 100% of the time". The summary's "97 to 100%" should be "95 to 100%" too, or say "by the rule's count". (derived)
- "12 of the 23 said over 70%; How far short, 62 stars can't say closely": a semicolon, then a capital. (read)
- Credits: "their changes were made". Several B and C points weren't taken, which is fine, but then put "most of their changes were made", and add this second look and the recomputation if they go in the bundle. (read)

## B. Worth doing

**B1. Near a whole day: which days.** (computed, `s1.txt` d, `s2.txt`; the reading is derived)
- "at two or three days about as likely as not": at two days it is 17 against 5 expected (18 in the working copy), so about 12 of 17 are extra, which is more likely than not. At three, 18 against 8, about as likely as not.
- At one day the page's "more likely than not" may be too strong. `witness` answers there are short: 5 where 11 are expected from either side. Stars truly near one day would fail ZTF's own search and go the `joint` way, so some of the 16 are probably real. If about six are, the 16 are near half aliases. I can't settle it from the table. I'd write "at one or two days a `joint` answer is as likely as not a daily alias, or more; at three somewhat less".
- "`witness` answers show no such pile-up" holds on a finer look too: within 0.1% of 1 to 8 sidereal days there are 107 `witness` answers where 116 are expected; within 0.05%, 44 against 57. That is worth half a sentence, since the one known failure sits 0.006% from four sidereal days.
- Smaller excesses among `joint` answers with a ZTF search, outside the flag: 5 against 1.4 at two thirds of a day, 21 against 12 at six days, 14 against 9 at five. Too few to flag; a clause would do.

**B2. One eclipse a cycle: the time.** (computed, `s1.txt` c, `s4.txt`; the concern is derived)
For the 752, `epoch_bjd_tdb` is the centre of one of two bells fitted inside the same dip. The two bells are a median 98 minutes apart, 31 times the stated error on the time. Where the middle of the eclipse lies between them the fit doesn't say, so the stated error is probably too small for these. The errors' test can't show it: it has 5 such stars (one beyond 3), and it fits OGLE's readings with the same two bells. A line in the bullet: "their eclipse time is one bell's centre; the middle of the eclipse may lie anywhere between the two bells, typically an hour or two apart".
Also: 64 of the 752 are flagged by the widths alone, with the dips 0.05 to 0.25 of a cycle apart (3 over 0.2). A few of those could be real pairs in eccentric orbits; "twice their widths" in the bullet is twice the sum of the two widths in the code.

**B3. `poor` rows keep their times and errors.** (computed, `s1.txt` b)
112 is right: 112 answers have a time outside their readings (109 `joint`, 3 `witness`; 22 over 0.9), from 1967 to 2086, a median 990 days outside. They are all `poor` now. But the columns' note still says `poor` rows "have errors and times", and my first review's point stands that those errors can't be right. Say in the `ephemeris` row: "don't plan on a `poor` one". The snippet already leaves them out.

**B4. The neighbour.** (computed, `s3.txt`)
The pair is right: 5.43 arcsec, 2.36 magnitudes fainter, its listed period 0.16% off twice the found one. "which over the readings' span is another period" reads the neighbour's listed period as exact. It is Gaia's listed period for a G 17.8 star, the kind this page says is often off. The likelier reading is the other way round: the answered star is the bright one (G 15.4, `witness`), and the faint neighbour's listing is an echo of it. Either way the answer is safe. Put "probably the answered star's own eclipses in its fainter neighbour's listing". Two more pairs are within 0.5% (at 14 and 19 arcsec); by chance I'd expect two or three within 0.2% among 427 (derived, rough).

**B5. `p_right` outside OGLE's sky.** (derived)
- The bullet gives the lists' convention as the reason it wasn't judged, then TESS's 29 of 31 at twice TESS's period. TESS watches a star without a break, so "the list has half the orbit" is less likely for it than for ASAS-SN. The page doesn't say which side is right for those 29, and neither review could. Say so: "which of the two is right there I haven't looked".
- "about 14,690 right exactly" in "Who had them before" is still bare, as Opus 5.6's A2 said of the old 18,030. Add "(by `p_right`, which no test judged outside OGLE's sky; below)".

**B6. "`joint` answers under half a day ... their odds are probably too low."** (read)
The evidence for "too low" is 4 of 9 against 19%. The bullet's own last sentence goes the other way: test 2's 8 said 38% by the table's odds and one was right. Seventeen stars pointing both ways don't carry "probably too low". Put "their odds rest on very little".

**B7. The gap bullet's "as the table's odds said (51% and 49%)".** (read) Those odds were fitted on these stars. Add "(the stars they were fitted on)", as the page does elsewhere.

**B8. The relative look.** (read; I looked at `review-page2-o56-1227/disagree.png` once)
- "Folded, nearly all of the 34...": say who folded them (Opus 5.6's review, `disagree.png` in the bundle), and whether "two or three look doubtful at both" is your look or its (it said one). From the picture I'd say two to four are too thin to call, so the sentence is fair.
- "a few are the same period just outside the 0.2% match": four differ by 0.2 to 0.4%. Over the readings' span that is more than a cycle, and the survey's fold scatters, so "the survey's period is a little off" is nearer than "the same period".
- The design (line 33) promised this look against stars in OGLE's sky at the same brightness. The page uses the second test's stars instead and doesn't say so (Opus 5.6's B1, last point, not taken). One clause.

**B9. The design record.** (read) `design-step2.md`, "What it found, 12-27 23:08", still ends with the advice the page dropped ("a `joint` answer with `gap_ztf` over 0.1 is weaker than its odds..."), and quotes the odds fixed beforehand (58%, 57%). The bundle carries both files; add a line there that the page's wording changed after review and why.

## The reviews' points, one by one

**My first review.** A1 handled (title, description, summary, body; 75% and 16,270 right). A2 handled, but for A2 above and B7. A3 handled (three rows and a bullet; numbers match `expected-output.txt`). A4 handled by the flag (B3). A5 handled; the numbers match, and 4,240 is right for "at 0.9 or less". A6: all eight handled correctly. B1, B2, B4, B6, B7, B8, B9 handled. B3 handled. B5 handled by the flag and two column notes; not taken: the 30 answers with a depth over 2.5 magnitudes (small). C: handled, but for "one in 25 to 30" (fine as it is).

**Opus 5.6's review.** A1 handled (A4 above is its wording). A2 handled (B5). A3 handled (A3, B2). A4 handled (B3). A5 handled, and well: the cut at 0.9 with 10 of 54 and 74 of 81 is clearer than "below the cap". A6: all three handled. B1 handled in part (B8). B2 handled (B1, A2). B3, B4, B6, B7 handled. B5 handled with the wrong date (A1). Not taken, and small: the errors' test keeping the better of two starts; "the 27,118 with an ephemeris" being the `solve` set alone; `gaia_rival` over 1 bearing on `p_right` (78%, 74% and 4 of 8 exactly right in the tests). The last would help a user and is one clause in the "Simple ratios" bullet.

## Checked and right in the changed passages

(computed or matched to `found.txt` and `expected-output.txt`) 23,163 and 4,740 as counts; 98.8%, 97.5%, 95.2%, 223; 23,200; 18.5% and 15.7%; 280; 5 to 21; 3% and 5.5%; 3,889, 17,209, 75%, 16,270, 14,690; 93.2% of 88 and 90.5% of 243; 87.4% of 341 and 93.6%; 37, 29, 35; the three `p_right` rows; 748, 63%, 81%, 90%; 0.54 and 0.34 to 0.73; 44% for 44% and 58% for 50%; 4 to 6 points; 9 points and 3.5; 58; 112, nearly all `joint`; 752, 545; 24 of 24, 37 of 38, 12, 23, 85%, 88%; 340; 80.7%, 75.0%, 78.5%, 73.6%; 129; 16, 17, 18 against 2, 5, 8; 30 `witness`; 427 and one; 1,987 and 45; 0.17 to 100 days; 37 `witness` over 20 days.
