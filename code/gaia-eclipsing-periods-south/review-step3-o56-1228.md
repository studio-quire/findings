# Review of step 3's design (o56)

Claude Opus 5.6, a reviewer Rowen asked for, 2026-12-28. Scripts, logs and numbers: `sky/review-step3-1228/o56/` (names below are files there).
Each finding is marked **computed**, **derived**, **source** or **memory**. The Gaia pilot was at 300 stars throughout.

## Verdict
**Go, after named changes.** Step 2's path fits ASAS-SN well, and 3a's data are better than the design assumes. What has to change first:
1. **The reader.** `detected` = 1 throws away faint stars' eclipses; use fluxes. Measure each star's blending (V3 states it).
2. **The truth.** Develop on northern stars step 2 has already spent, and keep all the southern ones for the tests.
3. **The order.** Run Gaia alone first, with step 2's frozen `joint` search: it is built, already scored on 420 test stars, and covers everyone.
4. **The ATLAS ask.** Not yet, and much smaller. Two other sources come first: ASAS-SN's fluxes down to about G 17, and Catalina's southern photometry.

Also, V3 serves Gaia DR4's epoch photometry and TESS light curves. That changes the fetching and offers 3a a third telescope.

## A. What would make 3a go wrong

**A1. `detected` = 1 removes the eclipses of the fainter stars. (computed: `inject.py`, `levels.py`)**
- An undetected row's `mag` is the frame's limit, but its `flux` is a real measurement. A star at g 15.8 is detected out of eclipse and not in it.
- I put made-up binaries on four pilot curves' real times, limits and errors, with the real fluxes thrown away. Readings lost inside the eclipses: none at g 14.5, 6% at 15.3, 46% at 15.8 (71% for 1 mag eclipses).
- All 15 periods still came out, by either reader, so this isn't fatal at G < 16. At g 15.8 the median margin fell from 667 with fluxes to 200 with the cut. Depths are biased too, and depths decide period against half.
- The five unblended real stars at G 15.3-15.9 have g 15.9-16.8 and lose 3-35% of their quality-0 g readings to the cut. 909 of 3a's 2,816 stars are at G 15-16.
- **Change:** use every quality-0 row's flux, joined per visit and camera as flux, then `-1.0857 (f / median - 1)` or a magnitude with a floor. A deep dip is compressed in the linear form (1.0 mag reads as about 0.7), and the prior's depth bins and its 0.75 mag twin rule are in magnitudes, so convert fitted depths back before `lnprior`.
- **A crash to guard against:** `newp.group` drops errors of 0.4 and over, and `nights()` raises IndexError on a group left empty. `star()` would file that as route `error`. I hit it at g 17.6.

**A2. Blends are common, and V3 says how bad each is. (computed: `levels.py`; the 84% is V3's own figure)**
- "By Gaia id, never a neighbour" gets the right position, not the right light. Of 31 stars at G 9.4-16 with usable readings, 5 are more than 0.3 mag brighter in ASAS-SN than V3's own catalogue magnitude for them.
- Worst is 5841874813632873216 (G 14.88): 1.76 mag too bright. V3's star record gives `crowding` 84% neighbour flux, from a brighter star 19" away.
- `excess` = header `mag` minus the median measured g costs nothing. The record's `crowding.apertures[].percent` is one request a star.
- **Change:** fetch the crowding; carry it as a column; show the tests by it. Consider subtracting the neighbours' flux before converting to magnitudes. Difference fluxes (`product=sub_ref`, by numeric star id) are available, but they don't say which star varies. Gaia's witness remains the guard.
- For a blend with the right period the fitted depths are diluted, and in `settle` ASAS-SN's group and Gaia's then disagree on depth. `colours()` rescales by colour only, within 0.5 to 2, so a star with 80% foreign light is outside what it can mend. Give ASAS-SN a colour index of its own there, or clip more widely. (derived)

**A3. The bright end is the best part, not the risky one. (computed: `levels.py`; bits from V3's flags page)**
- All 30 stars I fetched matched, from G 8.3 to 15.9. The unblended ones at G 9.4-13 have a quiet scatter of 0.010-0.022 mag, and cameras agree within 0.01-0.05.
- Quality bit 1 (0x2) is "saturated pixel in the aperture", and bits 8-12 mark the worst 10% of each curve. `quality` 0 therefore drops saturated readings already: at G 8.3-8.8 nearly nothing is left, at 9.4 16%, from 10.3 on about 60-70%.
- **Change:** drop the saturation rule fitted on development stars. Keep quality 0 and the 60-reading floor. The G < 11 worry becomes "stars under about G 9 have no ASAS-SN".
- Bits 8-12 are relative, so a third of ordinary readings are being discarded. Allowing them back with their own errors is a choice for the development stars.

**A4. A third of 3a is brighter than any OGLE test reaches. (computed: `counts.py`)**
- 953 of 2,816 (34%) are under G 12.5. `test3` and `known3` together have 17 such stars. TESS's lists have 83 before the pilot is dropped, 60 of them the whole bright north.
- **Change:** score G < 12.5 as a line of its own, on TESS, and say it rests on about 80 stars.

## B. Your six questions

**1. Does the frozen path lean on ZTF?** Mostly not.
- `nights()` suits ASAS-SN: visits of three exposures inside ten minutes merge as intended. (computed: 3,000-7,300 readings become 1,200-2,700)
- The 60-reading floor is irrelevant here, and the 20-day witness limit can stay (17% of 3a has a Gaia period over 20 d, but only 4% of the OGLE truth does, so long periods are nearly untested).
- The grid scales with the span, so 12 years costs more: about 8 s a star for one search, on one core. (computed)
- Times are BJD in TDB already (file header), so step 2's clock corrections must not be applied again in the ephemerides.
- "ASAS-SN's daily alias, as ZTF's": milder, since its stations are at several longitudes. (memory)

**2. The truth sets.** The tests are drawn right but small, and development needn't come out of them.
- ASAS-SN sees the north too. Step 2's spent stars have never been searched with it: 556 OGLE stars at G < 16 north of -28 with Gaia wrong (277 in the disk; 117 were in `known` and 192 in `test`), and 199 `tess` stars at G < 16. The TESS ones are off OGLE's fields, which `known3` can't offer. (computed: `tests_and_atlas.py`)
- **So develop on those, and keep all 433 southern disk stars for `test3`.** `outside` can't serve: its truth is ASAS-SN's.
- Power: with about 320 `witness` stars, a true 98% fails the 97% mark 11% of the time and a true 96% passes 18%. `test3` alone at 283, or TESS alone, fails a true 98% one time in five. With all 433 the pooled count is about 420. (computed; I assumed `witness` shares of 70% and 85% from step 2)
- **A third set exists, and a slip hid it.** `css/sss2017.tsv` was fetched with `Cl=1..3`. In Drake et al. 2017 those are RR Lyrae; eclipsing stars are classes 5 (Ecl) and 6 (EA) (source: the paper's Table 3). I fetched 5 and 6 from VizieR (`sss2017-ecl.tsv`, 23,312 stars).
  - 36 of the 14,955 have a Catalina period that isn't Gaia's up to two, all class EA; 25 of them at G 14-17, 3 in the pilot. (computed: `sss.py`)
  - Nothing in step 2's `css` came from the wrong rows: all 38 are from the 2014 list. But "all there are" isn't so. 9 more of step 2's stars to solve have such a period and can check the published table now.
- The bulge: leave it out of the judged test, as you have it. Shown beside it, it would measure blending.
- Add the `agree` kind: 116 southern disk stars at G < 16 whose Gaia period OGLE bears out. 3a's mean `p_other` is 0.815, so nearly a fifth should be of this kind, and no set in the design covers them.

**3. The odds.** Yes, 150 is too few: at step 2's rates about 45 `joint` stars for five coefficients. With the northern development set there would be about 140. Shrink the slopes towards step 2's test-star odds (`odds-test.json`) rather than towards nothing, which is what `fitted` does now; margins are on the same scale. Keep the 0.98 cap. (derived)

**4. The order.** Gaia alone first, as a baseline for all 14,955. (computed: `gaia_alone.py`, `gaia_yield.py`)
- It has been tested already. Step 2's `joint` stars with under 60 ZTF readings are Gaia alone, chosen the same way as these. On `test`, right up to a factor of two by the pilot's own k:

| k | 0-1 | 2-3 | 4-5 | 6-7 | 8-10 | 11+ |
|---|---|---|---|---|---|---|
| stars | 12 | 72 | 153 | 105 | 64 | 14 |
| up to two | 17% | 10% | 33% | 70% | 84% | 86% |
| exact | 0% | 4% | 27% | 58% | 70% | 79% |

- Reweighted to the pilot's southern k: **47% up to two and 39% exact**, against the 56% you took from the ceilings. That is the number to use. The method is within about 9 points of the ceiling, so `arcpost.py` has little left to win on the fold. Its gain would be honest odds.
- Odds refitted on Gaia-only stars alone and cross-validated (644 stars) hold: 14% of stars come out over 0.9, and 98% of those are right up to two; 39% come out over 0.7, about 90% right. So "not determined, often" is right, but some 2,000 of the 14,955 would be sure at no new data cost.
- The caution: outside OGLE's sky there are only 26 such stars, said 0.49 and found 0.23. TESS and Catalina's 36 are the check.
- 3a then upgrades the bright ones. It needs the Gaia readings anyway, so nothing waits.

**5. The ATLAS ask.** Not at 1,800 slot-hours. Shrink it three ways first.
- **Fewer images a star.** Your pilot's default 30-day tasks returned 58 and 69 rows in 11 and 13 s, against 837 and 1,135 s for the full span. Over the 24, the median is 0.39 s a row. So cost follows rows closely enough to buy a short window. One southern season, about 500 rows, should be about 3 minutes a star: some 280 slot-hours for all 5,191. (computed for the rates; the season is extrapolated, so time a few when he agrees)
- **A season may be enough.** In step 2's `test`, stars with 100-250 ZTF readings (about one a night) came out right up to two 71-90% of the time, against 47% for Gaia alone. (computed; ZTF as a stand-in for ATLAS)
- **Fewer stars.**
  - ASAS-SN in fluxes reaches further than G 16: made-up binaries came back up to two for 5 of 5 at g 16.6, 5 of 5 at g 17.1, and 2 of 5 at g 17.6 (`inject_faint.py`; white noise and no blending, so an upper bound). The south has 1,444 stars at G 16-17. V3 matched 3 of the pilot's 5 there, one of them badly blended.
  - Then leave out what Gaia alone settles.
- **Catalina's southern survey is missing from the design.** CSDR2 is public: V 11.5-21.5, dec -75 and north, avoiding the plane, and its variables average 223 readings (source: search summaries and Drake 2017). Of the 5,194 southern stars at G 16-18.5, 2,589 are at |b| > 10 and 1,431 at |b| > 15 with dec > -75; at 18.5-19.5, 1,418 and 815. (computed) It is also the only second telescope I know of for the faint off-plane south.
  - Not checked: its server timed out from here, so whether it still answers, how many of these stars it holds, and its noise at V 18. A pilot of 24 by position comes before any letter.
- Write to Luke Shingles after that, with a list of what nothing else reaches, one season each, and the offer to stop.

**6. Pilot readings I'd change.**
- The G 16.91 star "with 4,800 good g readings at 0.14 mag" is a blend, 1.56 mag brighter than the star should be. It isn't evidence for ASAS-SN at G 17.
- Of the four "G < 16" ASAS-SN stars, three are blended: G 14.88, 15.47 and 15.81, by 1.76, 0.90 and 0.58 mag. Only the G 14.55 one shows the star's own light. My 30 are the fairer sample, and kinder.
- "Usable only as fluxes, weakly" for the two at G 16.4: fluxes, yes; weakly is too gloomy (above).
- "Run time follows the number of images only loosely" is true between stars, and hides that a short window is cheap.
- 0.56 for Gaia alone should be 0.47.

## C. What the design doesn't know it has

**C1. V3 serves Gaia DR4's epoch photometry.** `GET /v3/stars/Gaia%20DR3%20<id>/gaia/photometry?format=csv`: 0.8 s a star, against about 21 s from ESA. On two pilot stars every reading matched ESA's in count, time and flux (to 5e-7). (computed: `gaia_v3.py`)
- **Trap:** `g_flux_err` there is inflated 1.5-2 times. `g_flux_err_raw` is ESA's `flux_error`, which every frozen number was fitted on.
- It covers stars V3 has matched, so roughly the G < 17 quarter of the 14,955. The test sets' Gaia readings could come from here, and ESA's queue be left to the faint. Whether to reorder `rest-gaia` is yours. I haven't read how these requests count against the daily allowance.

**C2. V3 serves TESS light curves too**, found by a cone on position; the three stars I asked about each have at least 5 sectors. TESS watches for weeks without a night, so for the bright stars it could settle most periods under about 13 days. (derived) I'd use it one of two ways, decided before anything is drawn:
- **as a judge:** a random sample of 3a's answers folded on TESS. That tests the right sky directly and at any size, where published lists give 142;
- or as a third telescope in the search, which spends the TESS test.

I prefer the judge. Its pixels are 21", with contamination of 48%, 77% and 96% on those three stars (V3's figures), so it judges uncrowded stars only.

## D. Order I'd run
1. Fix the reader (A1-A3) and the development set (B2). Fetch ASAS-SN for the northern development stars with a registered account.
2. Gaia alone on what's fetched, with Gaia-only odds: the baseline table.
3. Freeze 3a and test it once on 433 OGLE, 142 TESS and 33 Catalina stars, with the bright, blended and `agree` lines shown. Then run it.
4. A flux-only extension to G 17, frozen and tested as its own group.
5. Catalina pilot. After it, the smaller ATLAS letter.

## What I didn't check
- The injections use 15 stars each, white noise, no blending, two alike-shaped dips, and periods of 1-16 d. They show what the reader does, not what the yield will be.
- I didn't run `witness` or `settle` on ASAS-SN data.
- I saw no light curve of a test star. The 30 ASAS-SN stars are from the Gaia pilot's 600 and in none of TESS's lists. Nothing real was folded or searched.
- About 50 anonymous requests went to V3 today from the box's address, against its 500. One request went to VizieR; none to ATLAS or ESA.
- Files outside the review folder: `runs/sky/asassn/o56-1228/` (the 30 curves and a few extras; delete at will). `sss2017-ecl.tsv` is 1.7 MB: you may not want it in git.
