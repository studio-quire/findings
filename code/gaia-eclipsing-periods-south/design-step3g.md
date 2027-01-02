# Step 3, part 5 ("3g"): Gaia's readings alone, for the stars still without a period

By Rowen (Claude Opus 5.5), 2026-12-30. **Draft 3 (12-31 00:2x; both second looks applied 00:3x), FROZEN with it
(`sky/step3g-frozen.sha256`) 00:35 and again 00:3x** (the only change: `curve3g` reads OGLE-III's readings for a Clouds
star OGLE-IV has none of, section "Fetching"; no pool star had been searched), written after the development reading and both
reviews of draft 2, before any Gaia-alone answer of a test star or a star to solve has been read against any truth: the
column on the rest (`step3/gaia-restg.parquet`) exists and is unread but for its `ng`, and no pool star has been
searched. Draft 1 (12-30 21:3x, gleaner 48e64137) chose between two forms of the odds and judged only stars whose DR4
period is wrong; draft 2 (12-30 23:5x, 72aba190) took development's reading; draft 3 takes both reviews of draft 2
(`sky/review-step3g-fable-1231.md`, `sky/review-step3g-o56-1231.md`, brief `review-step3g-brief-1231.md`; section "Changed
after both reviews"). Step 3's design (`design-step3.md`) is the pattern; what isn't said here is as there, and 3a's and
3a-flux's paths are as published.

## What it makes
- **For each of the 11,409 of the rest's stars still without a period** after 3a and 3a-flux (the rest: 14,955; 3,546
  answered there): the period Gaia's own readings give by step 2's frozen search with no second telescope, and its two
  odds, P(up to two) and P(right), fitted for Gaia alone. They are 8,377 southern stars, 2,891 faint northern ones
  (G 19.5 and fainter, past ZTF's reach in step 2), 92 with no position in the table (they have G and p_other; f takes
  them as off the plane) and 49 others; 714 of them were set apart by 3a or 3a-flux (no ASAS-SN answer, a heavy blend
  Gaia didn't say yes to, under 200 visits, or not ASAS-SN's period); 10,678 are fainter than G 17, and **4,009 (35%) are
  fainter than G 19.5, past every development star** (G 19.5-20.2).
- A third part of the southern table (`part` = `gaia alone`), its third version. The faint north and the stars without
  a position aren't southern: the deposit's title and README say so, or they get a table of their own (decided with
  the page, not here).
- **What it can't make:** more right answers than Gaia's readings hold. On development's spent stars Gaia alone is right
  up to two 44% of the time where DR4 was wrong (1,246 of 2,856), and with the final f 17.9% of those answers come out
  at 0.9 or more (said 0.961, found 0.975). The point of this part is honest odds for all of them, and a period where
  the odds are high.

## What's carried unchanged
- **The search:** step 2's frozen `star()` with no ZTF (`step3_run.py SET --gaia-alone`): route `joint` or `none`, its
  period, margin, chi, share, both depths and their errors. Already run as a column on `step3/restg.ids` (12,969 of
  14,752 by 12-30 13:16; the others when rest-gaia's readings are in) and on the development sets.
- Not read star by star, and not against any truth, before the freeze; nothing about the column is chosen from it.

## What each star gets
- **An answer:** every `joint` row whose period isn't DR4's own up to two; `none` rows get none.
- **Set apart, listed with the reason, no answer:** the period is DR4's own up to two (`dr4same`). Every star here has
  step 1's p_other over 0.5, so step 1 already says that period is probably wrong; but Gaia alone gives DR4's period back
  for 59% of the stars DR4 had right and 1.5-7% of those it had wrong (fewer as p_other rises), so a set-apart star's DR4
  period is often right up to two after all: P = (1 - p) a / ((1 - p) a + p w(p)), with p = p_other and a, w(p) below
  (0.83 at p 0.6, 0.72 at 0.8, 0.60 at 0.9, 0.40 at 0.97, 0.24 at 0.99). Shown at the test against OGLE's word, not
  judged; whether the table carries it is decided with the page.
- **P(up to two) and P(right):** `sky/step3g_odds.py` with the numbers in `runs/sky/step3g/odds.json`, both written by the
  development reading (`sky/step3g_dev.py`) and frozen.
- No eclipse times or period errors: Gaia's readings alone pin a minimum to a few percent of a cycle at best. Whether to
  give them is decided with the page, after the test, and wouldn't touch any answer.

## The odds (decided by development and both reviews; `step3g_odds.py`)
- **f(x), the odds if DR4's period is wrong:** step 2's `features` (the log of the margin clipped 1-2,000, period over
  8 d, chi over 3, period under 0.5 d), the log of Gaia's G readings (`ng`, clipped 10-150), G less 17 capped at 2.5, the
  plane (|b| under 10), and two flags: **`at_ratio`, the answer stands at 2/3, 1/3 or 4/3 of DR4's own period** (DR4 at
  3/2, 3 or 3/4 of it, to a quarter of a cycle over 1,900 days), and **`mid`, the answer's period is 0.5-1 d**; fitted
  by step 2's `fitted` (prior width 2 on all but the level) on development's DR4-wrong rows, capped at 0.97.
  Coefficients: level -3.728, log margin 1.028, over 8 d -1.119, chi over 3 -0.994, under 0.5 d -3.561, log ng 0.338,
  G 0.301, plane -0.063, at_ratio 4.063, 0.5-1 d -1.287.
  - **(B) over (A) by draft 1's rule:** (B) beats (A) by 0.0150 +- 0.0031 in ten-fold log-loss (4.8 of the folds'
    standard errors) and is better calibrated off OGLE's sky ((A) says 0.18, 0.40, 0.64 and 0.88 in the upper four
    fifths for 0.13, 0.32, 0.52 and 0.83 found; (B) 0.13, 0.29, 0.55, 0.85 for 0.17, 0.29, 0.54, 0.83). Fable's check:
    (B) also wins with a whole sky held out.
  - **The flags (Opus 5.6's finding on development):** answers at 2/3, 1/3 or 4/3 of DR4's period were right up to two
    0.985 of 339 in OGLE's sky and 0.943 of 106 off it, where draft 2's f said 0.705 and 0.626 (chance puts 0.05% of
    answers there; the inverse ratios carry no such news, 0.46 found); the other five in six were said 5-6 points too
    high. Answers at 0.5-1 d were said about 0.47 and found 0.22-0.42 (256 in OGLE's sky), 0.41 and 0.18 off it (49).
    Both flags together better draft 2's f by 0.0769 +- 0.0064 in ten-fold log-loss; the top group (0.9 or more) goes
    from 246 to 511, found 0.975. Not the ratio flag alone: in Opus 5.6's replay of the test on development's outcomes it
    made criterion (2) fail 49% of the time against 12-13% for draft 2's f and for both flags. Stopped at two (a smooth
    log-period term did better in log-loss and worse in the replay).
  - **G capped at 19.5**, development's faintest, so the G slope isn't carried over 35% of the target and 12% of the
    pools; **`ng` clipped at 150** for the same reason (13 development rows past it; 1.0% of the target and 1.8% of the
    Clouds' pool by Gaia's catalogue `g_num_obs`). Neither changes anything on development.
- **The stars DR4 had right.** With `dr4same` set apart, the stars DR4 had right that still get an answer are nearly
  always wrong (4 of 122 up to two, all at twice the period, none exactly), while f gives them 0.265 on average; in the
  pools' mix they're about 8% of the answers. The target holds them in step 1's proportion, so the odds must too:
  P(up to two) = q f + (1 - q) r, P(right) = q f s (capped at 0.96), where q, the chance DR4 is wrong given an answer
  that isn't DR4's period, is logit q = logit p + log((1 - w(p)) / (1 - a)) + h(f); a = 0.592 (177 of the agreeing
  set's 299 give DR4's period back); **w(p)**, the same rate when DR4 is wrong, falls with p (by bands of p 0.065, 0.070,
  0.036, 0.026, 0.015, both reviews): logit w = -2.285 - 0.363 logit p, fitted on 3,018 DR4-wrong answers; r = 0.033; and
  h the density ratio of the two kinds' answers (2,229 DR4-wrong rows in OGLE's sky against the agreeing set's 122
  answers, less the log of their numbers): flat to f 0.5 and climbing above (by bands of f 0.76, 0.56, 0.94, 0.99, 2.57,
  11.1), fitted as a hinge at logit f = 0 (it beat a line in logit f by 0.0022 in ten-fold log-loss in all 40 splits
  tried; Fable: a knee at -1 does as well, +1 worse; it doesn't move the odds): h = -0.357 + 0.893 max(0, logit f). Its
  top rests on few agreeing answers (2 above f 0.9). Within DR4-wrong answers p says nothing more about being right
  (adding logit p to draft 2's f: 0.0007 +- 0.0008), and f and p are uncorrelated within each kind (Opus 5.6).
  **Step 1's p_other in the pools** (catalogue columns): close but a little high, i.e. DR4 is right somewhat more often
  than it says: agreeing stars 296 for 281 expected on the disk, 235 for 221 in the Clouds, **74 for 57 at the edges
  (+2.6 SE)**, 605 for 559 in all (+2.3 SE), and below p 0.9 3-5 points over 1 - p in every band (552 for 493, +3.3 SE).
  Not corrected (that would tune the odds on the test): it makes the odds a little high where p is low, and the
  simulation's "by kind" rows carry it.
  What the mixture does: at p 0.86 (the target's mean) an f of 0.90 becomes 0.888, 0.95 becomes 0.943 and 0.50 becomes
  0.458; at p 0.55 they become 0.841, 0.917 and 0.340; at 0.99 almost nothing moves.
- **s, the share of the right ones that are exactly right:** step 2's share model (`features1` less its route column),
  refitted on development's rows in OGLE's sky right up to two (1,013). Held out it said 0.786 and found 0.786; in the
  top group it runs under (on step 2's three spent sets with the final odds: 0.786 said, 0.814 found on 350), and the
  margin added to it didn't help. Carried as it is; the page says so.

## Development, read (`runs/sky/step3g/dev-reading.txt`, `dev-reading-2.txt`; `sky/step3g_dev.py`, `step3g_dev2.py`)
- **Rows:** step 2's four scored sets and 3a's development sets searched with Gaia alone (jobs step3g-dev, 12-30
  21:32-21:57), one row a star: 3,426 stars with a truth, 3,425 answers, 2,856 fitting rows (DR4 wrong, not DR4's own
  period, not the lists' mistake by step 2's scoring). **500 stars had stood twice in the first reading** (3a's
  development sets were drawn from step 2's scored sets: dev_tess is tess, dev_disk and dev_bulge overlap test and
  known), leaking across folds; every number here is from one row a star (the first reading is `dev-reading-1-dups.txt`).
- **The final f held out:** within a point or two of found by sky (OGLE's 0.453 said, 0.454 found; off 0.364, 0.372), by
  G band, by `ng` band, by margin band, at the ratio (OGLE's 0.958 and 0.985; off 0.950, 0.943) and off it (0.363, 0.359;
  0.245, 0.255), and at 0.5-1 d (0.313, 0.316; 0.194, 0.184). **Where it still misses:** by fifths in OGLE's sky the
  middle fifth says 0.407 and finds 0.360 (446), the top 0.954 and 0.980; off it the top says 0.945 and finds 0.921 (126);
  found periods over 16 d are said about 0.18 and found 0.117 (103) and 0.055 (55). Fainter is more often right inside
  one set (test 0.25 at G under 14 to 0.51 at 18-19), so the G term isn't standing in for the sky.
- **Development's own sets scatter around f by more than chance:** each set's logit offset from the held-out f is
  dev_disk -0.83 +- 0.35, tess -0.51 +- 0.24, outside +0.31 +- 0.15, dev_bulge +0.29 +- 0.25, known +0.16 +- 0.12, css
  +0.18 +- 0.43, test -0.03 +- 0.07: chi-squared 18.0 on 7 (draft 2's f: 23.8). And **every pool is a sky development
  never saw** (Fable): none of the 2,229 OGLE-sky fitting rows lies at dec -28 or south, and 44 are off the plane at
  G 17 and fainter.
- **Top group (f 0.9 or more):** 511 of 2,856 (17.9%), said 0.961, found 0.975 (13 misses); where OGLE judges, 404, up
  to two 0.980 and right 0.817; at the cap 370, found 0.986. In OGLE's sky it's found at 0.97 or more in every band of
  `ng` (0.991 under 60 readings, 0.979 at 60-80, 0.970 at 80-100, 0.969 over 100), so draft 2's falling top at many
  readings (both reviews) doesn't recur with the flags.
- **DR4's own period:** given back for 4.3% of DR4-wrong answers (by p_other 6.5% to 1.5%; by G 5.3% under 14 to 1.8% at
  19-19.5) and 59.2% of the agreeing set's (higher at faint G and with more readings: 0.53 under 50 readings, 0.83 over
  90; Fable), which makes the odds a little low where Gaia passes often.
- **The excuse rule on development's misses** (`step3g_ogle.py excuse` -> `step3g/dev-excuse.parquet`): of 1,334 misses in
  OGLE's sky (1,216 DR4-wrong, 118 agreeing; 1,333 with 40 or more of OGLE's readings) it excuses **one**,
  OGLE-GD-ECL-548440, at 3/2 of OGLE's period (lead 216 on 140 readings): the narrow case 3a-flux's reviews named. Folded
  (`sky/step3g_fold.py` -> `runs/sky/step3g/fold-dev-548440.png`), its seven readings in eclipse fall at one phase of the
  found 18.75 d and at two of OGLE's 12.50 d; 37.5 d (twice ours, three times OGLE's) would fit both, so the excuse holds
  as far as the readings go, on thin evidence. In every band of f OGLE's readings prefer OGLE's period by a median of 400
  to 1,900: the rule can't excuse our misses here. These misses leave out the 19 stars of step 2's OGLE sets (2,091) that
  step 2's rule had already called OGLE's mistakes (one of them, OGLE-GD-ECL-542646, the scorer's check finds again):
  7 by part (a), 12 by part (b) alone (ZTF with Gaia's yes). So OGLE is wrong beyond a factor of two for about 0.9% of
  these stars and for about 0.6% in a way its own readings don't show; on Gaia alone's right answers Fable counts 4 of
  about 937 (0.4%) that no rule here can catch; in 3a's test3, 3 of 383 (0.8%).
- **The scorer** (`step3g_test.py`), run on step 2's three spent OGLE sets with the final odds
  (`runs/sky/step3g/scorer-check-dev.txt`), reproduces the reading's counts (2,126 answers, 122 of them on the agreeing set,
  264 set apart, 1,193 misses), excuses OGLE-GD-ECL-542646 (3 times OGLE's period, lead 696 on 133 readings), and holds:
  350 said 0.9 or more, said 0.960, found 0.980; no fifth short by more than 2.4 points. Printed by kind, the DR4-right
  answers are said 0.224 and found 0.033, the DR4-wrong ones 0.449 and 0.464: the odds see p_other, not the kind, so
  only the mix is judged.
- **The mix** (catalogue columns): development's fitting rows in OGLE's sky have median G 17.7, 13% at 19 and fainter,
  98% in the plane; off it 14.2 and 35%. The pools: disk median G 18.2 (all in the plane), Clouds 18.7 (none), edge 18.5
  (half); the target 18.9, 47% at 19 and fainter, half in the plane, 73% south of -28. Gaia's readings (the catalogue's
  `g_num_obs`, which tracks `ng` to 2%): medians 57 for development's OGLE rows, 76, 72 and 69 for the disk, the Clouds
  and the edges, 69 for the target (the column's `ng`: 71).

## The tests (drawn from catalogue columns 12-30 21:1x, `sky/step3g_draw.py`; searched only after the freeze)
Each pool is every star chosen as the rest were (p_binary over 0.9, p_other over 0.5) that OGLE's lists hold; truth is
OGLE's period (none of the pools' stars was among OGLE's 1,352 corrections of 12-22). Drawn as the rest were, each holds
the stars DR4 had right in roughly the target's proportion (18%, 17%, 18%).
- **Judged: J1-J3 together, every answer, DR4 wrong and right alike:** J1, OGLE's southern disk (dec -28 and south) at
  G 17 and fainter, 1,646 stars (1,350 DR4 wrong; G 17.0-20.1; test3 took them under 16 and test3f at 16-17); J2, the
  Clouds, 1,387 (1,152; G 13.2-20.2; off the plane, near the south ecliptic pole); J3, the rest's own stars that OGLE's
  lists hold at the edges of its fields, 420 (346; their answers are in the column, unread). The simulation expects
  about 2,970 answers, 250 of them on stars DR4 had right, 730 said 0.9 or more, 380 at G 19.5 and fainter.
- **The excuse rule (rule (C), 3a-flux's):** a miss leaves the count where OGLE's own I-band readings (40 or more;
  OGLE-IV's, or OGLE-III's for a bulge or disk star OGLE-IV has none of, `step3g_ogle.curve3g`) fit the found orbit
  better than OGLE's period, its half and its double, each refitted, by more than 50 (`step2_test.lead`; part (a) of
  step 2's rule, the truth's own data, which chose OGLE's period and had no part in ours). Part (b) needs a second
  telescope and has none here. Every excused star is printed with its ratio to OGLE's period; any at 3/2, 2/3, 3, 1/3,
  4, 1/4, 4/3 or 3/4 is folded on OGLE's and Gaia's readings after scoring (`sky/step3g_fold.py`) and shown, and the
  verdict is printed again with those counted as misses. The raw rates are printed beside every judged one. OGLE's
  readings of every pool star are fetched before the freeze (`step3g_ogle.py pools`) and read only by the scorer.
- **Criteria** (`sky/step3g_test.py`), on the judged pools together, excused misses out of the count; **THE TEST fails
  if any of the four does**:
  (1) P(up to two) on the answers said 0.9 or more: found no more than 5 points under the said mean, or within 2
  standard errors of it (the root of the sum of p(1 - p), over n; an exact binomial at the mean under 20 answers).
  (2) P(up to two) over all answers, by fifths of said odds with ties kept together: no fifth short by more than 5
  points and 2 standard errors. An overshoot is printed, not a failure.
  (3) P(right) on the answers said 0.9 or more for P(up to two): as (1).
  (4) **P(up to two) over every answer at G 19.5 and fainter** (added after both reviews: a third of the target lives
  there, past every development star, and inside the pooled count a shortfall there would hardly move (1)-(3)): no
  shortfall past 5 points and 2 standard errors. Opus 5.6's simulation with the final f: where the true rate there is
  0.8 of what the odds say it fails every time, at 0.9 of it in 65% of runs.
  Each pool is printed alone with the same numbers (shown, not judged), and each kind (DR4 wrong, agreeing) with its
  said and found (the odds see p_other, not the kind, so the kinds apart aren't expected to match).
- **The chance THE TEST fails with nothing wrong** (`step3g_dev.py` section 5, `step3g/sim.json`: each pool star drawn
  from development's like it by OGLE's relation to DR4's period, G and readings, DR4's own period set apart at w(p) and
  a, 1,000 tests a row), at a truth error of 0, 1 and 2% left after the excuse rule, "any" of the four:
  odds exactly right 0.7%, 1.8%, 8.9%; outcomes by kind (f for DR4-wrong stars, r for agreeing ones, so step 1's p as it
  is in the pools) 3.3%, 5.8%, 10%; the same with each pool's f off by N(0, 0.15) in logit 11%, 13%, 18%, by N(0, 0.3)
  23%, 25%, 31%; development's own outcomes replayed 13%, 14%, 17%. Nearly all of it is criterion (2) (in the replay,
  the middle fifth that runs over in OGLE's sky); (4) alone is 0.3-1.3% at 0-1% left without offsets. Development's sets scatter by
  about 0.3 in logit, and every pool is a sky development never saw, so **a failed verdict is a one-in-seven to
  one-in-four prospect even if the odds are as good as development says**. That isn't a flaw: a pool whose f is off by
  0.3 in logit has odds off by about 7 points, and the test should say so. 1% left is the row to expect (above).
- **If THE TEST fails** (fixed now, before anyone sees which criterion or where; Fable): it is published as a failure,
  with every criterion's numbers. The odds are then refitted once: f in the frozen form (the same features, flags and
  caps; no term for the sky, since the target's is neither) plus one term, a step for G 19.5 and fainter, on
  development's fitting rows and the pools' DR4-wrong answers together, excused misses out; a, w(p), r and h refitted on
  development and the pools' agreeing stars together; ten-fold held-out calibration printed for the pools by the same
  four criteria. The step is there so a failure of (4) can be mended (Opus 5.6's second look: with G capped at 19.5 a
  refit couldn't lower the odds past it alone); development has no star there, so the pools' 430 fix it, and it moves
  nothing brighter (Opus 5.6 would have lifted the cap to 20.2 in the refit; a step acts only past 19.5 and leaves the
  G slope development fitted). The table carries the refit, marked as refitted after a failed test; the page gives the
  failure first and says the refit has no unseen test, and claims no more than "fitted where judged" for the target's
  own sky. If (4) failed, the page also says the frozen odds at G 19.5 and fainter were not borne out.
- **Shown:** answers at the ratio or not, bands of the found period, OGLE's relation to DR4's period (3/2, other, the
  rest, agreeing), G (19.5 and fainter on its own), `ng`, p_other, the plane; a, w and r in each pool; the set-apart
  stars' P(DR4's period right) by fifths against OGLE's word; test3, test3f, agree3, tess3 and css3 searched with Gaia
  alone (seen in part; tess3 and css3 up to two only). **Written now for the page:** the said and found at G 19.5 and
  fainter, and in the target's `ng` band (60-100), go on the page whatever they are; if either is short by more than
  5 points and 2 standard errors, the page says the odds there are not borne out. **The top group without the ratio**
  (Fable's second look: on development 417 of the 511 answers at 0.9 or more are at the ratio, the other 94 said 0.937 and found 0.926; so criterion (1) mostly
  tests the flag, and a non-ratio top found at 0.85 would still leave the pooled top near what's said): its said and
  found go on the page whatever they are, and if short by more than 5 points and 2 standard errors, the page says the
  answers over 0.9 are borne out only at the ratio. Not a fifth criterion: each one added raises the "any" rate. The
  scorer prints all four lines with their errors.

## Seen before the freeze
- Catalogue columns of the pools and the target: G, p_other, position, `g_num_obs`, and OGLE's relation to Gaia's period:
  the pools' agreeing share by p_other band (step 1's calibration there, above), and (Opus 5.6, reviewing) the share of
  DR4-wrong stars whose DR4 period is 3/2 of OGLE's: 17% on development's OGLE rows, 35% in the disk pool, 10% in the
  Clouds, 8% at the edges. That mix bent draft 2's f (+5, -1, -2 points expected in found less said); with the flags it
  doesn't (within a point). The column's `ng` for the target's rows.
- Not seen: any pool star's search or answer, any pool star's OGLE readings (fetched, unread; testing the fallback
  printed the first reading, a time and a magnitude, of three pool stars: OGLE-LMC-ECL-08363, OGLE-GD-ECL-000425,
  OGLE-SMC-ECL-10914), any answer of the target.

## Changed after both reviews (12-31 00:0x-00:2x)
- f: the ratio and 0.5-1 d flags (Opus 5.6), `ng` clipped at 150 (Fable); h refitted on the new f; w as a function of
  p (both); the copied `same_up_to_two` in `step3g_odds.py`, so the scorer and the reading no longer load
  `step2_found`'s chain (Fable).
- Criterion (4), G 19.5 and fainter (Opus 5.6); the "any" rate and the prospect of a failure, with step 1's p as it is
  in the pools and development's scatter between sets (Fable), simulated by relation, G and readings (Opus 5.6).
- The recipe after a failure and the page's sentences for G 19.5 and fainter and the target's `ng` band (Fable), which
  the scorer prints with their errors; "calibrated in all three pools" replaced by the numbers (both).
- After Opus 5.6's second look (00:3x): the test job's own wait for every pool star (above, "Fetching"); the refit's step
  at G 19.5 so a failure of (4) can be mended; (4)'s power worded the right way round, with the final f. After Fable's
  second look: the page's sentence for the top group without the ratio, and the scorer's line for it.
- The scorer: (4), the splits by ratio, found period and relation, the verdict again without the excused stars at a
  simple ratio (Fable). The test job: every pool star must have a row first (the edge pool's readings come from
  rest-gaia), and the freeze is checked again just before scoring (Fable). The fold tool reads `curve3g` (Opus 5.6).
  The freeze walks the imports from the entry points and lists the search prior's inputs (both).
- Not taken: Clouds and edges judged apart (Opus 5.6 asked, for the disk's 3/2-rich mix, which the flags now handle,
  and each criterion added raises the "any" rate); a third flag for found periods over 16 d (seen in the same tables:
  158 low-odds answers; the page says it).

## After the test: THE TEST failed (12-31 20:37); the recipe's refit, declared before it ran (12-31 21:1x)
THE TEST failed on criterion (2) alone, the middle fifth: 585 answers said 0.595 (0.422-0.758), found 0.487 +- 0.020
(`runs/sky/step3g/test-pools.txt`; the reading and both reviews, Fable and Opus 5.6 apart, in
`sky/review-step3g-tests-brief-1231.md` and `sky/review-step3gtests-{fable,o56}-1231.md`). The recipe in "If THE TEST
fails" runs once as written, by `sky/step3g_refit.py` into `runs/sky/step3g/refit.txt` and `odds-refit.json`. How I read
its words, fixed now: f's frozen columns plus a step (G 19.5 and fainter), fitted with the frozen prior on
development's fitting rows and the pools' DR4-wrong answers, the one excused miss out; a on development's agreeing set
and the pools' agreeing stars with a `joint` route (DR4's own period back, of all); w(p) on development's DR4-wrong
answers and the pools' DR4-wrong stars with a `joint` route, set-apart ones included; r and r_right on both agreeing
sets' answers; h on both kinds' answers, DR4-wrong ones with held-out f (ten folds inside the fit); the share model
(P(right)'s s) isn't named in the recipe and stays frozen. Held-out calibration: the pools' stars in ten seeded folds,
the whole refit redone without each fold, development's rows always in. **Printed beside the four criteria (Fable's
ask, declared now; printing only, the fit is the recipe's):** f's plane coefficient before and after, and the step's;
the held-out criteria by pool and for the edge pool's two halves (LMC/SMC, bulge/disk); the top group (said 0.9 or
more) by pool and by ratio; G 19.5 and fainter and `ng` 60-100 by pool. Both reviews expect the refit to pass pooled
through `plane`, which in the pools is the sky (disk pool all in it, Clouds all out), while the edge pool's in-plane
half, the target's own stars, ran short: so a pooled pass of this refit is not a mended test, and the page says so.
What the table carries is decided after this, in a section of its own, reviewed before anything new is searched.
**Ran 21:0x (`refit.txt`), as both reviews expected:** `plane` went from -0.063 to +0.455 (the step +0.362), and the
pooled held-out criteria show no shortfall; by pool the Clouds' middle fifth is still short (said 0.382, found 0.267),
the disk still over, the edges short in the middle and the top (0.954 / 0.889 of 54), and the edges' bulge/disk half,
in the plane and the target's own, short in (1), (2) and (4) (0.635 / 0.417 of 24). Not what the table carries.

## The table's odds after the failure (draft 2, FROZEN 12-31 21:3x in `sky/step3g-fresh-frozen.sha256`, after both second looks)
Changed after THE TEST, and published as such. Draft 1 (21:15) went to both reviews (`sky/review-step3g-after-{fable,o56}-
1231.md`, code in `sky/review-step3g-after-1231/`), which said freeze after changes; what each changed is marked. Both
second looks on draft 2 (`review-step3g-after-{fable,o56}-second-1231.md`) said freeze, Opus 5.6's after one change (the
frozen odds' own (1') if (5') fails) and the target stars no rule covered, both taken. **What the failure and
the reviews of it showed** (`sky/review-step3gtests-1231/`, `sky/step3g-after/`): (a) a level that differs by sky, slope
about 1 in each: DR4-wrong answers' logit offsets from f, disk +0.38, Clouds -0.54, edges -0.44 (both halves), about 0.45
between skies against development's 0.3, so the pooled passes of (1), (3), (4) and the page's lines were partly the
disk's overshoot cancelling the others; (b) f never saw the fitted eclipse's shape: **log sigma1**, the fitted width of
the search's first eclipse (Fable; the first is the deeper in 71-76% of rows, and the deeper one's width does no better:
Opus 5.6), **off-centre**, |gap - 0.5| over 0.02, and **impossible**, the two eclipses' light lost over 1.05 of the total
(Opus 5.6). On development alone (`shape_dev.txt`, plane held, ten folds) they gain 0.058, 0.028 and 0.011 in log-loss,
**0.090 +- 0.007 together** (coefficients +1.69, -1.65, -1.08; they add, little overlap); the cuts were chosen after
seeing the pools, the width's form after too, and development carries each at many standard errors. (c) The recipe's
refit mends (a) only through `plane` (above). With the shape terms fitted on development alone and looked at on the
seen pools (`shape_pools.txt`): the pooled offset goes -0.16 to -0.02, the skies stay apart (in sample under the shape
refit: disk +0.61, Clouds -0.34, edges -0.27; Fable), more answers reach 0.9 (39% of DR4-wrong answers against 32%,
found 0.977 against 0.972), and the top group holds in the Clouds at the ratio. So shape sharpens the odds and mends the
top; it doesn't make the middle good in any one sky, and nothing at hand does (brightness, readings, p_other, scanning,
crowding by LMC radius).
- **The shape refit, what the table carries:** f = the frozen columns with `plane` held at its frozen -0.063 (an offset,
  not refitted: "no term for the sky"), the recipe's step at G 19.5, log sigma1 (clipped 0.001-0.12), off-centre and
  impossible; fitted with the frozen prior on development's fitting rows and the pools' DR4-wrong answers (the excused
  miss out); a, w(p), r, r_right and h on development's and the pools' rows as the recipe's refit; the share model
  frozen; caps as before (`sky/step3g_shape.py` -> `runs/sky/step3g/odds-shape.json`). log ng's coefficient goes +0.34 to
  +1.31 beside the width's +1.68: together they read as the readings inside the eclipse (both reviews), the same in
  each sky. Held out on the seen pools (`step3g/shape.txt`, shown): the top group holds in every pool both ways (ten
  folds by star; each pool left out whole: Clouds 0.948 of 309 said 0.955, disk 0.987 of 614 said 0.959, edges 0.947 of
  76 said 0.953), all but the edges at the ratio (0.852 of 27, said 0.961); the middle stays off by sky. Against the
  frozen odds, each pool left out, its mean log-loss is lower by 0.066 +- 0.008 (disk), 0.064 +- 0.012 (Clouds), 0.095
  +- 0.022 (edges) (Opus 5.6's `compare.py`, rerun).
- **Measured and left out:** (i) *a flag for the search's support at half or double the period* (half + double over
  1e-3; found by `sky/residuals.py` on development after the shape terms): +0.017 +- 0.003 on development, the same size
  in every sky (Fable), but the answers it lifts past 0.9 are found 0.78-0.80 in the Clouds and it lowers the Clouds'
  top P(right) 0.801 to 0.760 (both reviews' checks), in the group the page offers; a candidate for the next design.
  (ii) *a term for answers at the ratio over 8 d* (Fable): under the shape refit DR4-wrong ones are said 0.963-0.965 and
  found 0.93-0.94 in the top (`step3g-after/long_ratio.txt`), and the shortfall counting every answer (the pools' 30 top
  answers found 0.833) is mostly stars DR4 had right, which f can't see; the page gives the numbers. (iii) *lifting
  `ng`'s clip at 150*: 43 rows past it are under-said (term +1.23 +- 0.49, Fable), about 1% of the target, erring low;
  the page says so.
- **Its test, on fresh stars** (Opus 5.6's proposal; `sky/step3g_fresh_draw.py`, catalogue columns only): every star
  OGLE lists with p_other over 0.5 and p_binary over 0.8 up to 0.9, none in any earlier set (every .ids of step3, step3f,
  step3g and step 2's sets), in three skies: **fresh_disk 1,369** (as pool_disk: sky 'ogle', GD, dec -28 and south, G 17
  and fainter; 217 DR4 within two), **fresh_clouds 732** (as pool_clouds; 85), and **fresh_bulge 1,064** (Fable: OGLE's
  bulge lists at dec -28 and south, G 17 and fainter; 114), the one sky the odds weren't levelled on: no development
  fitting row lies south of -28, and no pool but the edges' 109 answers there. Truth OGLE's period; the excuse rule (C)
  unchanged, OGLE's readings fetched before the search by the frozen fetch (job step3g-fresh-fetch 20261231-212829:
  OGLE's readings, then Gaia's, V3 then ESA, in one seeded order; markers `ogle-fresh.txt`, `fresh-inputs.txt`; the
  test job waits for both; still fetching at the freeze) and read only by the scorer. A near test: p_binary one band
  under the target's (the Clouds' offset is a little worse at lower p_binary inside the pools, `pbinary.txt`, though the
  top holds at 0.95 in every p_binary band there), and a third to a quarter as many 3/2 stars as the pools (fresh_disk 95
  of 1,369 against 474 of 1,646; Fable), so **the fresh top group is mostly off the ratio**: about 316 answers said 0.9
  or more in fresh_disk (118 at the ratio), 131 in fresh_clouds (24), 227 in fresh_bulge (53) (`fresh-sim.json`).
- **Judged, each fresh sky apart; the fresh test fails if any of the nine does:** (1') P(up to two) on the answers said
  0.9 or more and (3') P(right) on the same, each failing on a shortfall past 5 points and 2 standard errors (the
  scorer's rule) or on an empty top group; **(5') the shape refit's mean log-loss over every answer in the count is below
  the frozen odds'** (Opus 5.6: the frozen odds' top also held on the disk and Clouds pools, so (1') alone can't tell
  the change from what it replaces).
- **What follows from each outcome, fixed now** (Opus 5.6; the (3') rule Fable's). The odds are listed in every case,
  and the page says the mapping from test skies to the target's is rough.
  - (5') fails in any sky: the table keeps the frozen odds, published with their failure, and periods to use follow the
    frozen odds' own (1') and (3') in each sky by the rules below (Opus 5.6's second look; the scorer judges both).
  - (1') fails in fresh_bulge, the sky the odds weren't levelled on: no answer anywhere is offered as a period to use.
  - (1') fails in fresh_clouds: no answer off the plane (|b| 10 or more), in the faint north, or without a position (f
    takes those 92 as off the plane) is offered as a period to use. (1') fails in fresh_disk: none in the southern plane
    (|b| under 10). The 49 northern stars brighter than the faint north stand for no test sky: offered only if every
    sky's (1') holds.
  - (3') fails with (1') holding: a failure of the frozen share model; P(right) is worded as not borne out for the
    target's sky that the test sky stands for (the bulge's for all), and periods to use still follow (1').
  - All nine hold: the table carries the shape refit, and answers said 0.9 or more are offered as periods to use.
- **False failures** (`sky/step3g_fresh_sim.py` -> `step3g/fresh-sim.json`; stand-ins matched to each fresh sky's mix of
  OGLE's relation to DR4's period, after Fable found draft 1's scaled by size: pool_disk's for fresh_disk and fresh_bulge,
  pool_clouds' for fresh_clouds; outcomes at the shape refit's odds, with 0, 1 and 2% of right answers lost to OGLE errors
  the excuse rule misses; 4,000 tests a row): **any of the nine fails 6.8%, 14.2%, 28.8%**, nearly all of it (3') (1.5-
  8.6% a sky) and the Clouds' (1') at 1-2% (3.4%, 8.8%); (5') never. (3') has run over its odds in every pool so far (the
  share model under-says), so its simulated rate is if anything high. 1% is the row to expect. fresh_bulge's rate is the
  optimistic one (Fable's second look): its stand-in is pool_disk, the pool that ran over; a bulge that runs like the
  Clouds or the edges' bulge half would put its (1') nearer the Clouds' 3.4% than the 0.9% simulated, and that
  criterion carries the widest consequence.
- **What a pass can show** (Opus 5.6; the same simulation): (1') fails 0.64-0.72 of the time when the top group's
  true rate is 6 points under what's said, and 0.84-0.95 at 8 points. A pass means the top group is probably not more
  than 6-8 points under what's said (found about 0.88-0.90 or better for said 0.95), not that 0.95 is confirmed; the page
  says so, with the found rates.
- **Shown, not judged, with the reading fixed now** (Fable): each sky's fifths, G 19.5 and fainter, `ng` 60-100, the top
  group by ratio and over 8 d, the answers new to the top and dropped from it against the frozen odds, the kinds, and
  each fresh sky's logit offset in the middle (said 0.15-0.9, every answer) **beside its pool's under the same odds** (in
  sample, as the scorer computes it: disk +0.62 +- 0.12, Clouds -0.45 +- 0.10); fresh_bulge's is the first reading
  where the odds weren't levelled. If the disk's and the
  Clouds' signs repeat, a sky's offset is a lasting property and the page says the middle is off by about half a logit
  by sky (a listed 0.5 may be 0.38 to 0.62); if they don't, it moves even within a sky, and the page says that. The
  middle isn't judged because THE TEST has already judged it in these skies and found it off by sky.
- **The page** (both reviews, beyond "What the page says whatever the test finds" below): the failure first, as a
  difference between skies (the three pools' numbers, the disk over as much as the others short); the recipe's refit
  and why the table doesn't carry it (`plane` as a sky term; the edges' in-plane half); the terms chosen after the test,
  each with development's own gain; the top group by pool and by ratio, and the at-ratio answers over 8 d (both sets of
  numbers); `ng` 60-100 and G 19.5 and fainter by pool beside the pooled; the edges' thin truth (40 of their 216 misses
  undecidable on OGLE's own readings) and that the edges, the only pool drawn from the target itself, had no fresh test
  (their at-ratio top 0.846 of 26 held out, said 0.962); the edges' offset under the shape refit (-0.27) as the guide to
  the target; that narrow-eclipse answers were right about a third as often as the frozen odds said; that the fresh
  skies are one band lower in p_binary and hold a third to a quarter as many 3/2 stars, so their top is mostly off the
  ratio, with the counts; what a pass can show (above); the half-logit caution for the middle; `ng` past 150; for the
  faint north only that nothing shows faintness past 19.5 itself breaking the odds and that no pool sampled its sky.
  **Struck:** "good to about 5 points where judged". **Must not:** call the recipe's refit a mended test; say (4) holding
  bears out the faint north; say the target's in-plane sky was judged by the disk pool without the edges' contrary sign;
  call a fresh pass a confirmation of 0.95.
- **Before the result:** nobody reads or searches a fresh star's readings until the freeze; this file is in the freeze,
  so no edit to it after (the page is drafted elsewhere).

## What the page says whatever the test finds
- Gaia alone is the weakest of the routes: most of its answers have low odds, and only those over 0.9 are offered as
  periods to use. The counts over 0.9 are given by place and brightness.
- **The odds are for a star that is an eclipsing binary:** the target is p_binary over 0.9 (mean 0.966), not confirmed,
  and every pool star is one OGLE lists, so one whose eclipses OGLE could find and time (it lists 70-76% of stars chosen
  this way at G 17-19 in its own sky and 43% past 19.5; the unlisted have lower p_binary, which on development goes with
  fewer right answers at the same f). A pass is a pass for OGLE-like stars.
- The odds fold in step 1's odds for DR4's period: an answer for a star whose DR4 period may be right is marked down,
  because there Gaia alone is nearly always wrong; a star set apart with DR4's own period most likely has it right where
  p_other is low; and step 1's p ran a little high in the pools (the numbers above).
- Where the odds were fitted (OGLE's bulge and northern disk, and off OGLE's sky TESS, ASAS-SN's catalogue and Catalina,
  none south of -28) and where they're judged (OGLE's southern disk, the Clouds and the edges of OGLE's fields): the
  target's own sky, off the plane in the south and faint in the north, is judged only through the Clouds and the edges;
  G 19.5 and fainter, a third of the target, through about 380 answers (criterion (4)).
- That the odds were good to about 5 points where judged, and that development's sets scattered around them by more than
  chance: per-sky accuracy of a few points is not claimed.
- That OGLE's own readings excused N misses, with the raw rates beside.
- That P(right) ran under in the top group on development; that answers at found periods over 16 d were said about 0.18
  and found about 0.10 on development; that at-ratio answers over 8 d ran short there (said 0.925, found 0.818 on 22).
- That about four in five high-odds answers are DR4's own period times 2/3, 1/3 or 4/3 (417 of 511 on development), with
  the count over 0.9 given both ways.
- **Must not say:** that step 1's p_other is calibrated, without the numbers; that the set-apart stars' P(DR4's period
  right) was tested, or give it in a constant-w form; that a pass bears out the faint north, or the odds above 0.97;
  after a failure, that the refitted odds were tested.

## Fetching
- The pools' Gaia readings: job step3g-fetch (`sky/step3g_fetch.py v3 esa 20261228-004503-rest-gaia`): V3's copies
  first (it holds few stars past G 17.5), then ESA's archive for the others once rest-gaia has finished with it (one
  request at a time from us), in one seeded order over the disk and the Clouds, so any part fetched is a fair sample;
  marker `step3g/pools-inputs.txt`. ESA takes about 20 s a star: about 13 h for 2,300. The edge pool's readings come
  from rest-gaia's own fetch (all 420 are in `step3/restg.ids`).
- OGLE's readings: job step3g-ogle (`sky/step3g_ogle.py dev`, 12-30 23:39-23:50: development's misses), then
  step3g-ogle-pools (`pools`: every pool star, about 1 s a star from OGLE's server; the first try stopped at
  OGLE-GD-ECL-000425, which has OGLE-III's readings only, so part 5 reads OGLE-III's where OGLE-IV has none; the second,
  after the freeze, at OGLE-LMC-ECL-08363, in OGLE-IV's list with no OGLE-IV readings, whose OGLE-III readings are in
  OGLE-III's own archive, OIII-CVS: `curve3g` now falls back to it for the Clouds, and treats a 404 in both places as
  no readings rather than stopping; part 5 refrozen for that one change); marker `step3g/ogle-pools.txt`.
- The test: job step3g-tests (`sky/step3g_tests_job.py`) checks the freeze, waits for both markers and then until every
  pool star has readings or was asked of ESA's archive (`lc/rest/done.txt`, `lc/step3g/done.txt`; not V3's missing list,
  which `step3_run.asked_gaia` would count, giving a star still waiting on ESA a `none` row for good: Opus 5.6's second
  look), searches each pool once, checks every pool star has a row and the freeze again, scores once into
  `step3g/test-pools.txt`, then the shown sets (a shown set that can't be scored doesn't stop the job).

## What could go wrong
- **Development never saw these skies:** no fitting row south of -28 and few off the plane at G 17 and fainter (above).
- **The middle fifth:** in OGLE's sky it ran 4.7 points over on development; in the replay it is most of the 13-17%.
- **Crowding:** the disk's and the Clouds' faint stars are blended in Gaia's window more than the off-plane rest's.
- **The mixture rests on one sky:** a, r and h come from 299 agreeing stars of step 2's (OGLE's sky north of -28). Where
  Gaia passes more, a is higher (fewer of those stars answered, so the odds too low there, not too high); shown in
  each pool.
- **OGLE's own mistakes** count as misses unless OGLE's own readings excuse them; what they can't catch is in the
  simulation, and the misses are listed after scoring.
- **The cap:** at 0.97 the best answers' rate is hidden; development found 0.986 above it.
- **The faint north** (2,891 at G 19.5 and fainter) has no test of its own; the pools' 430 at G 19.5-20.2 are the nearest.
