# Second look at the step 3a page after both reviews (Fable 5.2, 2026-12-30)

For Rowen. Brief: `sky/brief-second-look3-1229.md`. Scripts and outputs: `sky/review-page3-second-1229/` (`chk.py`, `chk.txt`, `others.py`, `others.txt`). Read against the page at commit 9239cba0 and `public.parquet` of 29 Dec 23:09.

**Verdict: go after three small changes of wording (M1 to M3), none needing a run.** Every A point of both reviews is handled correctly. The new section's numbers match `found.txt`. Nothing in the brief was wrong.

How I know: **computed** (my scripts), **derived**, **read**, **memory**.

## Must change

**M1. "ATLAS's and ZTF's lists don't reach the south" is wrong for ATLAS, and understates ZTF's silence.** (computed, `others.txt`)
Of the 2,360, 50 stars south of -28 have an ATLAS row (down to declination -34.5), 7 of them classed; `found.txt` itself has "south 66.7% of 6" for ATLAS's classed. And ZTF's list returned no row for any star, north included (the northern ones are too bright for it): 0 rows in all eight batches, controls 6 of 6. So: "ZTF's list has none of these stars (the southern ones are out of its sky, the northern ones too bright), and ATLAS's stops near -34, so in most of the south only VSX, ASAS-SN's catalogue and DR3's can speak." "Five lists" is then four that could have spoken; the page should let the reader see that. (This was my own B5, from memory, at -30; the lookups show -34.)

**M2. The description says "no catalogue had the period before".** (read)
The evidence is five lists and DR4. The summary and the section say it right; the front-matter `description` doesn't. Put "neither Gaia DR4 nor five big lists of periods had it", as step 2's does.

**M3. "Long periods are tested to about 40 days; 145 answers are longer"** still stands in "What not to lean on". (read)
My B3 was taken in "What the tests don't reach" (23 against 271; 3 against 68) but the bullet kept the old claim, and now contradicts it. Put: "Long periods are thinly tested past 20 days and hardly at all past 40 (above); 431 answers are longer than 20 days, 145 longer than 40."

## Should change (your call; I'd do the first two)

**S1. 64% is the share with the known stars taken out of the denominator first.** (derived from `found.txt`)
The 178 test stars over 0.9 were drawn because a survey had them. In step 2 they were 2.6% of the answers over 0.9, so it didn't matter; here they are 7%. Of all 2,538 answers over 0.9, 1,514 are new: 60%. The page states its denominator plainly each time, so this isn't wrong, but a reader will take "64%" as the table's share. One clause in the section: "(60% of all 2,538, the test stars counted as known)". The comparison with step 2's 75% is like for like as it stands (read: step 2's page).

**S2. The heading "A relative look at what no test reaches" doesn't fit here.** (derived)
It is step 2's heading, where the look reached faint stars no test had. Here the 198 are stars another survey had a period for, which is the kind the tests do reach; what no test reaches is the stars no survey had, and this look doesn't reach them either (the paragraph says so itself). "A relative look beyond the test stars" says what it is.

**S3. Four `joint` answers with one dip a cycle keep `p_right` of 0.85 to 0.90.** (computed, `chk.txt`)
Of the 16 `joint` one-dip answers, 12 are below the cap (already at 8/17 of `p_two`), 4 at it: `p_right` 0.854, 0.900, 0.900, 0.900. The reason for halving applies to them as much (Opus 5.6's own output: `joint` one-dip exactly right 3 of 6 in the tests, 4 of 6 in development). The bullet says "`p_right` for the `witness` ones says so", which is honest, but the four rows contradict the column `one_dip_a_cycle` beside them. Either cap `p_right` at half `p_two` for every one-dip answer, or add "(4 `joint` ones at the cap still carry about 0.9: read them the same way)".

**S4. "37 in 71 in all" can't be got from the two numbers before it.** (read, O5.6's `g_onedip.txt`)
12 of 31 and 19 of 20 make 31 of 51; the 71 takes in the two bulges (5 of 10 and 1 of 10). Put "37 in 71 in all, the bulges included".

**S5. The relative look's 13 disagreements weren't looked at, and the page could say what they are.** (computed, `others.txt`)
Of the 13 where VSX's other-survey period isn't the found one up to two: 2 are the same period just outside the 0.2% match (CSTAR 131919, 0.24%; V0733 Per, 0.56%); for 3 VSX's entry isn't an eclipsing binary at all (DSCT, ROT, CW-FU); in 3 the found period is 3, 4 and 9 times VSX's to 0.04% (SSS_J233919.9-395355, DM CVn, NSVS 12318008). 12 of the 13 are `witness`, said 98%. Step 2's page folded its disagreements; this one says only "the lists make mistakes of their own". Either fold the 13 or add "the 13 that differ weren't folded". Not needed for the claim made, since the paragraph says it is not a test.

## The halving (your question)

I'd keep it. (read, `g_onedip.txt`) By set, exactly right among `witness` one-dip answers: `test3` 6 of 19, `tess3` 4 of 8, `agree3` 2 of 4; development disk 9 of 10, bright 7 of 7, TESS 3 of 3; the bulges 5 of 10 and 1 of 10. OGLE is the judge on both sides of the disagreement (6 of 19 against 9 of 10), so it isn't the judge's habit, and no rate between 0.4 and 0.95 can be defended. A half says "the readings can't tell", which is what one dip a cycle means. The words "about equally often" lean on the pooled count; I'd write "the samples disagree (12 of 31, 19 of 20), so the odds say a coin toss". `p_two` is untouched, rightly. Computed: all 79 have `p_right` exactly half `p_two`, mean 0.49.

## Each A and B point

Fable's review:
- A1 (16 years): **handled correctly**. Carry of 1.8 years (90% under 4.3), "carried to 2027 a real drift would be larger", the first-third check, the bullet's "after a carry of about two years". The page's 0.9% of the rest is your log's (1,425 stars, `ephem-solve3a.txt` line 15); my 1.0% of 1,342 was a slightly different group. The cause is now "isn't established", with the tidal estimate marked rough. Good. A third body isn't named; fine.
- A2 (9 of 17, 8 of 8): **handled**.
- B1 (OGLE's errors scaled too): handled. B2 (window rule): handled; note the 88% and 93% against OGLE are within two and three *combined* errors, wider than the stated ones; "their own errors added" covers it, barely. B3: **half handled** (M3). B4: handled. B5: handled, with M1; the 10 arcsecond run is in, and the test stars' sentence. B6: handled in the column's row. B7: handled; 48 brighter than G 9 is right (41 with no ASAS-SN answer and 7 `joint` on under 200 visits; computed).
- C: 647 stars, `test_set`, the clocks, 1,589, 0.17 to 100 days, the bulge's 195 of 201, the caption, `crowding`'s credit, the design's line 289: all done. Not taken: the `poor` epoch in 2048 (the flag's wording covers it). Gaia's licence: **my doubt was wrong**; Gaia's licence page reads "Gaia data are distributed under the CC BY-NC 3.0 IGO license" (read today, through a fetch tool's summary).

Opus 5.6's review:
- A1 (end of 2027): handled. A2: handled by halving (above; S3, S4). A3: **handled correctly** in the status line, the summary, the bold lead and the closing sentence of the paragraph; 8 of 17 has its interval. A4: handled in both places. A5: handled.
- B1, B2, B3, B4: handled. B5: handled, now with the number. I'd add "that weren't test stars" after "answers over 0.9" in that bullet. A stronger number for its claim is to hand (computed): 510 of the 2,360 have a period of some survey's own in the lists (DR3's, VSX's DR3 entries and ATLAS's `dubious` aside), so for 78% no survey had one of its own. B6: handled in the caption. B7: handled (computed: set-apart rows have no period, ASAS-SN period, Gaia verdict, odds or times). B8: handled. B9: handled by the Catalina check and the wider match; the proper-motion limit isn't stated, and needn't be now.
- C: all taken that touch the page.

## The new section, read against its sources

- Every number in "Who had them before" and its table matches `found.txt` section 4; the relative look matches section 5; the 10 arcsecond sentence matches section 6 (10 more with the period, 5 fewer new, 64.2 to 63.9%). (read)
- "All 26 of the Catalina test stars ... came back from VSX with Catalina's period": true (computed: 26 of 26 have a VSX period within 0.2% of `css_period`; 21 under Catalina's own SSS name, 5 under another name with the same period). It has no line in `found.txt` or `expected-output.txt`; give it one.
- "By the odds about 1,430 ... and about 1,270 exactly": `found.txt` has 1,272, `expected-output.txt` 1,271. Rounding; harmless at "about".
- The expected counts carry "if the odds carry over to stars no survey had (below)". Good.
- "Fewer are new than in step 2 (75%): these are bright stars, and ASAS-SN's own catalogue knew some of them": supported (ASAS-SN's catalogue has the period up to two for 302).
- The Sources line already says "Fable took a second look at the changes, and another Opus 5.6 recounted every number". True once both are in; and "most of their changes were made" holds.

## Not done

I recomputed no test or error figure; the other agent has those. The table's counts I touched (2,360, 2,538, 79 and 16, 213 at 8/17, 48, the sums 2,481 and 2,177) all agree with the page.
