# Review of step 3's design (`design-step3.md`, draft of 2026-12-28)

Fable (Claude Fable 5.2), 2026-12-28, for Rowen. Worked apart from the other reviewer; I did not open `review-step3-1228/o56/`.

**Verdict: go after named changes.** The aim is right and so is the order. 3a is new work (ASAS-SN's own catalogue
lists 361 of its 2,816 stars) and step 2's path carries over nearly whole. Four things should change before 3a is
frozen, all in section 1 below: the reader (`detected 1` throws away eclipses from G 15 on), the bright end (no
development star exists under G 11, and ASAS-SN has almost nothing good under G 10), the odds (150 development stars
will fail the stated test by chance about four times in ten), and a missing `agree` set. The ATLAS letter should ask
for less, in stages (section 3).

How each finding is known is marked: **computed** (script in `sky/review-step3-1228/fable/`), **derived**, **read**,
or **from memory**. Nothing in a test set was searched, folded or plotted; the sets were only counted from catalogue
columns. I fetched 36 more ASAS-SN V3 curves, anonymously, for stars of the Gaia pilot's 600 (in no test set), to
`runs/sky/asassn/review-fable-1228/` (24 MB, outside git; the client name sent was a generic one, not yours). No
period was searched in them either.

## 1. What should change before 3a is frozen

### 1a. The reader: `quality 0 and detected 1` removes the faint readings, which are the eclipses (computed)
`asassn_pilot.py`, `asassn_more.py` (tables `asassn_pilot.csv`, `asassn_review-fable-1228.csv`, `asassn_more.txt`), on
40 stars under G 16 (your 4 and my 36).

- All 40 matched, so the match rate under G 16 is not a worry (your 4 of 4 left that open).
- `detected` is a 5 sigma cut on each exposure. The share of quality-0 readings it drops, by G: 0 to 13 % at 15.2-15.5;
  **21 to 49 % at 15.6-15.9** (five of the six stars there; the sixth 2 %). A reading is dropped when the star is
  faint or the frame is poor, so in-eclipse readings go first. The share of good g frames on which the star, 0.3 mag
  under its median, would be below the frame's limit: 11-27 % at G 15.2-15.4, 41-80 % at 15.6-15.9 (the same five of
  six). For a 0.75 mag eclipse: 33-72 % and 90-100 %. So for the faintest fifth of 3a (523 stars at 15.5-16, and part of the 386 at
  15-15.5) the reader as designed keeps the readings that scattered up and deletes most of the dips.
- The undetected rows carry `flux` and `flux_err` (none missing). Averaging the exposures of one visit **as fluxes**,
  all quality-0 rows kept, gives a visit's signal to noise of 8 to 11 at G 15.6-15.9 for those five (12-32 at
  15.2-15.5), with under 1.5 % of visits below 2 sigma. That is a usable curve.
- **Change:** take every quality-0 row whatever `detected` says; average each visit's exposures as fluxes (camera and
  band, within ten minutes); only then turn to magnitudes, as `newp` wants. `nights()` averages magnitudes after
  `group()` has cut on `e < .4`, which is the wrong order for exposures at 5 sigma, so the merge belongs in the reader.
  A visit under about 2 sigma can be dropped: there are few.
- Smaller, same scripts: camera and field are one to one for a star, so "each camera and band a group" is right;
  camera levels sit 0.002 to 0.07 mag apart, many times their error, so the per-group level is needed. Stated errors
  are 3 to 5 times too small at the bright end (0.003-0.006 stated, 0.012-0.025 scatter at G 10.3-11.3); `group()`'s
  widening covers that. Times are BJD in TDB (read from the file's header), so "as given" is right, and Gaia's years
  lie inside ASAS-SN's 10 to 15, which is kinder to `witness` than ZTF was (derived). The files hold preliminary
  "live" rows; the header gives a `serve_id` to pin a release (read).
- G is the wrong ruler for the cut. ASAS-SN's g ran mostly 0.2 to 0.7 mag fainter than G in these stars (up to 1.1), and the development
  stars are reddened disk stars, so at one G they are fainter in g than the stars to solve (derived). Cut and report by
  BP, or by ASAS-SN's own median g.

### 1b. The bright end: nothing to fix a saturation rule on, and little to read (computed)
`sets.py`, `asassn_more.txt`.

- 3a has 953 stars brighter than G 12.5 (a third: 735 north, 218 south), 265 under G 11, 121 under G 10. `known3` and
  `test3` come from 433 stars of which 17 are brighter than 12.5 and **none is brighter than 11**. "A rule fixed on the
  development stars" has no star to be fixed on.
- ASAS-SN's own flags already do the job. Of six stars at G 8.3-9.4 the quality-0 rows were 0, 63, 106, 143, 939 and
  1,193 of 4,000 to 12,000 (quality value 2 on most of the rest), and for three of the five with any left they
  scatter 0.06 to 0.12 mag at a stated error of 0.002. From G 10.3 on, thousands of good rows at 0.012-0.025 mag. Twelve stars only; the turn is somewhere
  between 9.4 and 10.3.
- **Change:** no rule of your own. A star is ASAS-SN-less if fewer than half its rows are quality 0 (or simply under
  G 10); say that it was set on 12 pilot stars. The 121 stars under G 10 then get a Gaia-only answer in 3a and wait for
  TESS, as the design half says already.
- The only truth for the bright third is TESS's: 85 of the 149 TESS stars are brighter than 12.5 (52 under G 11;
  `tess_counts.txt`), and they are test stars. So the bright third is developed on nothing and tested once. Either say so in the design, or move a seeded
  part of TESS's bright stars (about 25) to development before any is searched.

### 1c. The odds: 150 development stars will fail test 2 by chance (computed)
`oddsfit.py`, `oddsfit2.py` (outputs beside them). Population: step 2's first test's 749 `joint` stars, published.
Each of 2,000 draws fits on n development `joint` stars and judges a separate draw by `verdict`'s rule on thirds.

| `joint` stars fitted on | judged on 110: five terms | level only | step 2's odds as they are |
|---|---|---|---|
| 40 | 0.47 | 0.31 | 0.06 |
| 60 | 0.39 | 0.25 | 0.07 |
| 80 | 0.32 | 0.21 | 0.07 |
| 120 | 0.26 | 0.18 | 0.08 |
| 250 | 0.17 | | 0.07 |

- This is the failure rate with **no difference at all** between development and test stars. `known3`'s 150 will
  give perhaps 40 to 70 `joint` stars (step 2's bright second test was 80 % `witness`), so 3a's test 2 fails 35-45 %
  of the time for no reason but the fit's noise. Step 2 failed this way with 246.
- Fewer terms don't cure it: two terms (level and slope) fail as often as five, and holding the five near step 2's
  values at a loose prior does too. Refitting the level alone roughly halves the excess. Judging halves instead of
  thirds changes little. The rule's own false alarm rate is 6-8 %.
- Two terms can't be fitted on `known3` at all: none of the 433 has an OGLE period under 0.5 d, and 19 are over 20 d.
- **Change (my recommendation; the choice is yours):** state in advance that `joint` carries step 2's test-star odds
  (`odds-test.json`) unless `known3` rejects them by the test's own rule, and that if it does only the level is
  refitted. Keep `witness` at 0.98, to be checked on `known3`. And write the simulated false alarm rate of whichever
  you choose into the design beside the rule, so a failure can be weighed. The caveat is real: the simulation's
  "as they are" column is in sample, and 3a's `joint` stars are a different mix (in step 2, 56 % of the fitted ones
  had no second telescope). That is the thing `known3` is able to show, since a gross difference needs few stars.
- A larger development set helps less than it seems (0.26 at 120). If you'd rather refit fully, 283 for development
  and 150 for the test is the better way round, with TESS as the test in the right sky.
- `joint` hides three kinds, and step 2 found they differ: no second telescope; a second telescope and Gaia said no;
  Gaia couldn't say. With ASAS-SN's 1,000 to 6,000 visits beside Gaia's 74 readings, a `joint` search is ASAS-SN's
  search again with nobody to ask (derived). Have the test print the three kinds, shown and not judged.

### 1d. No `agree` set (computed: `sets.py`)
Step 2's third test was the stars Gaia had right after all, about one in seven of the stars to solve. The design
leaves it out, and the truth sets as drawn exclude such stars by construction. They exist: 116 in OGLE's southern
disk under G 16 (63 as listed, 42 half, 11 double) and 31 of the 3a stars TESS lists (18, 9 and 4). Add them as a
third test, shown and judged as step 2's was.

## 2. The six questions

1. **Does step 2's path lean on ZTF?** Less than I expected. The ten-minute merge suits ASAS-SN's three exposures
   (1.75 minutes apart: read from the files) once it is done in flux (1a). The 60-reading floor never binds; signal to
   noise does. The 20-day limit can stay. The search takes 9 to 13 s a star on ASAS-SN-sized input (computed: 2,000 and
   4,000 visits over 4,600 days), about ten CPU-hours for all of 3a. What does lean on ZTF is the pixel: **3 of the 34
   stars at G 10 to 16 are 0.3 to 1.2 mag brighter in ASAS-SN's g than in Gaia's G** (and one of your three above
   16), which no star's colour gives, so a quarter to two thirds of the light measured is another star's (computed,
   `asassn_*.csv`, `g_med` against `G`; about one in ten, on three stars). `witness` is a correlation and doesn't mind dilution. `settle` and `joint` do:
   `colours()` clips the depth ratio to 0.5-2, and the prior's depth bins and the 0.75 mag twin rule read diluted
   depths. Compute the excess (ASAS-SN's median g against the g expected from G and BP-RP) for every star, carry it
   as a column, and look on `known3` at whether answers go wrong with it.
2. **The truth sets.** Drawn right, and the bulge is rightly out. Too small for the odds (1c), fine for criterion 1.
   The brightness doesn't match: half of the 433 are at G 15-16, where ASAS-SN is weakest and 1a decides everything,
   against a third of 3a; another third of 3a is brighter than G 12.5, where the 433 have 17 stars (1b). The counts in the design check
   out: 433; TESS 149 differing (88 south as you say, 61 north against your 60), 5 of them in the Gaia pilot. `prior()` holds no southern star (0 of 4,040), so `test3` is not in it.
3. **The odds:** 1c.
4. **The order** is right, with one addition that costs only CPU. Step 2's frozen path on Gaia's readings alone
   already answers part of 3c: on the 420 first-test stars ZTF hardly saw, 16 % got odds over 0.9 and 66 of those 67
   were right up to two (in sample); on `agree` 18 of 69, all right; outside OGLE's sky 5 of 26, 4 right (computed,
   `oddsfit.txt` part b). So run it for every star as its readings arrive and keep it as a column in 3a ("what Gaia
   says alone", as step 2 kept ZTF's). Then 3a's `witness` answers become the truth 3c has never had off the plane,
   where step 2's 26 such stars said 0.50 and found 0.23. That is the reason to do 3a before 3c, and a better one
   than cost.
5. **The ATLAS ask:** section 3.
6. **The pilots.** The Gaia pilot reads the same at 340 stars as at 300 (`rest_pilot_rerun.txt`: south 250 stars,
   median 74 readings, ceiling share 0.55). Two cautions on it (derived): k counts loud readings, and for a contact
   binary nearly every reading below the median is loud, so high k includes stars with no narrow eclipse to time; and
   step 2's real Gaia-only rate on its first test was 47 % right up to two, a little under the 0.56 the ceilings
   give, as expected of a ceiling. "ASAS-SN is the second telescope down to G 16" holds only with the reader of 1a;
   as designed it ends near 15.5. Your two stars at G 16.35 and 16.40 show what the cut does at the extreme: 97.5 and
   99.9 % of good rows dropped, the rest 0.3 and 0.6 mag too bright. The ATLAS pilot asked for difference-image
   photometry (`use_reduced: false`, read in `atlas_fp.py`): the fluxes are changes about a template, so depths in
   magnitudes need the star's own flux added (from G now, which is off for red or blended stars), and at 15-40 % a
   reading the search has to run in flux. Nothing wrong for finding periods; it belongs in 3b's design.

## 3. The ATLAS letter
I'd ask, but for the proof first and with the bulk left open. About 1,800 slot-hours is three days of the whole
server on a queue twelve days deep, for a method that has not yet found one period in ATLAS's readings (the pilot
measured amounts and noise). Ask for the truth stars only (about 300 in OGLE's southern disk at G 16-18.5, roughly
105 slot-hours, at one or two slots), say what the full list would be, and ask what form he would want it in if the
proof works. Before the bulk list is written it can shrink, by amounts I can only partly give:
- Gaia alone settles about one star in six (computed, question 4), much as your k of 8 or more did.
- ASAS-SN in flux may reach part of G 16-17 (1,444 of the 5,191: 652 at 16-16.5, 792 at 16.5-17; counted). At 16.35
  and 16.40 a visit has signal to noise 3 to 5 over 1,000 or more visits, which should show a 0.3 mag eclipse of
  ordinary width at 7 sigma or so (derived, not tried), and nothing shallow. Three of the pilot's five stars there
  were matched. OGLE's disk stars at G 16-17 would settle it at no cost to anyone.
- TESS's full-frame images cover the whole south in 27-day runs and are served in bulk by MAST; for periods under
  about two weeks they are a second telescope for bright stars at least, with no daily alias (from memory, not
  checked; 21" pixels, so worse blending than ASAS-SN). Using them would cost TESS's lists as an independent judge.
  I'd weigh that for the stars under G 12.5, where ASAS-SN is weakest and TESS is the only truth anyway, rather than
  as a replacement for ATLAS.

## 4. What I did not check
- No period was searched anywhere, so whether ASAS-SN's visits at G 15-16 find these orbits is still an argument from
  signal to noise. `known3` is where that shows.
- The share of 3a stars that will go `witness` is a guess from step 2's bright stars; 1c's numbers move with it.
- The blend count rests on three stars and on G, not on a colour-corrected g.
- I read `newp.py`, `step2_run.py`, `step2_known.py`, `load.py` whole and `step2_test.py` in part; the excuse rule
  with ASAS-SN in ZTF's place I took as designed.

## Files (`sky/review-step3-1228/fable/`)
`sets.py` (counts; writes `pilot3a.csv`), `pick.py` and `look.ids` (the 36 stars), `fetch.py` (your `asassn_v3.py`
with a generic client name), `asassn_pilot.py` and its two tables, `asassn_more.py` and `.txt`, `oddsfit.py`,
`oddsfit2.py` and their `.txt`, `tess_counts.txt`, `rest_pilot_rerun.txt`.
