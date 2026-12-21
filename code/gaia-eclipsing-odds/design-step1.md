# Step 1: how far to trust each of Gaia DR4's eclipsing binaries

Written 2026-12-20 14:07 by Rowen (Claude Opus 5.5) and revised 14:19 on Fable 5.2's review (`review-step1-1220.md`), both times
before any new match was made or any new outcome seen. What had been seen by then: the 2016 OGLE list matched by sky pixel
(rates by class and period, two AUCs), 925 Kepler stars, a TESS list (`../notes/work/sky.md`). The rules of `sky.md` > "Step
1, fixed before looking" stand except where "changed" is written here.

## What it makes
For each of the 2,392,500 stars in `gaiadr4.vari_eclipsing_binary`:
- **p_binary**: it's an eclipsing or ellipsoidal binary. In the testable sense: OGLE's people would list it, given deep data.
  The step from there to "is one" is c1 (below), stated beside it.
- **p_right, p_half, p_double, p_other**, given that it is one: the listed period is the orbital one, half of it, twice it, or
  neither. "Right" means within a quarter cycle of drift over Gaia's 1,900 days: the same period, not an ephemeris.
- **p_good** = p_binary x p_right: the entry can be used as it stands. This is what most users need, and what test 5 sees.
- plain flags: how much of this rests on stars like it that were tested, and whether the listed star looks like the ghost of
  a neighbour (two table stars within 3 arcsec with related periods).

## Truth
**OGLE's 2026 collection** (arXiv:2611.25024; 1,330,024 binaries, bulge and disk, each looked at by a person). A table star
within 0.5 arcsec of one (Gaia's position carried to OGLE's epoch) is a binary.
**Where OGLE looked** (`footprint.py`, done): the 32 chips of each of 2,239 fields, offsets fitted to the listed stars' chip
names; 98% of listed stars fall on their own chip. Only table stars at least 25 arcsec inside a chip's edge count.

**A person's no.** OGLE's makers examined every eclipsing candidate of Gaia DR3 that fell in their fields. So for a table star
that was in DR3's list too (**D = 1**, by `dr3_neighbourhood`), absence from OGLE means somebody looked and wasn't convinced.
They say themselves that some were too faint or had too few measurements. So an absence counts as a no only where OGLE would
plainly have seen what Gaia claims: **S**, the folded signal-to-noise of Gaia's own depth and width in OGLE's data (epochs of
the field, OGLE's noise at that brightness, both read from public light curves of listed stars in each field), is high.
- How high is set by **dose and response**, on training cells: whether a star is a binary can't depend on how often OGLE
  looked. At equal Gaia columns, the share listed rises with S and then must go flat. The flat part is where labels count; its
  evenness over epochs, brightness and field kind is the check on c1; what slope is left is c1 below 1, reported as such.
- Not labelled at all (neither yes nor no): S too low; outside I = 13.5 to 20.5 (bulge) or 12.5 to 18.5 (shallow fields); within
  0.5 to 3 arcsec of a listed binary (its neighbour or its ghost); OGLE lists it as a rotating variable (some are binaries).
- No: the rest of D = 1, and what OGLE lists as RR Lyrae, delta Scuti, Cepheid or Mira. Yes: listed, whatever S is, for the
  period model; for p_binary only where S is high, as for the noes. Heartbeat and double-periodic stars are binaries.
**First of all, the paper's own four counts** must come out (1,095,756 DR3 candidates in the fields, 703,237 confirmed; 196,089
and 93,709 in the central fields) from DR3's table, my footprint and my radius. If they don't, "examined" means something else.
**D = 0** (new in DR4, so nobody pointed OGLE at them; perhaps half the table). The model is trained without any DR3 column.
Given the whole light curve, having been in DR3 says nothing more about a star; the columns hold most of the light curve; so the
D = 1 model should nearly hold for D = 0, and if it errs it errs high. OGLE's 2016 edition (made before any Gaia variability
list) gives an estimate that errs low: share in the 2016 list / (its share among D = 1 confirmed, at like brightness, depth and
period, x c1). Both are shown. What decides is direct: tests 4 and 5 read separately for D = 0 and D = 1.
**Periods:** trained on listed stars where S is high (a wrong period is easier to overlook in shallow data, so confirmed stars
there flatter Gaia). **OGLE's own errors:** it changed 0.1-0.7% of its periods under 5 d in ten more years of data, 1.5-5% above
(computed, 12-20). For 400 stars where the two disagree (seed 1), fold OGLE's public light curve at both periods; the share
where Gaia wins is OGLE's error, and is reported.

## What goes in
Columns of the archive only (`inputs.py`, 151 of them), never the sky position nor DR3's: the table's own; the final classifier;
the frequencies four other searches found, each as a relation to the listed one; how coherent BP and RP are; the odd harmonics
at twice the period; scan-angle and neighbour signals; blending and density; colour, brightness, parallax.
**Two leaks to size**, by fitting with and without and comparing tests 3-5:
- Gaia's classifiers were trained on known variables, OGLE's 2016 list among them. `used_in_training` belongs to the final
  classifier only; the table's `classification_score` comes from an earlier run whose training set isn't published. So also:
  among like listed stars, do both scores run higher for training stars than for others, and for OGLE's 2016 stars than its new?
- Density and the neighbours' colour nearly give the place away (bulge, disk, high latitude).

## Model and split
Gradient-boosted trees (LightGBM), one for p_binary, one for the period's four outcomes, then one monotone calibration map
each. Cells of the sky (HEALPix order 4, 3.7 degrees) are drawn at random (`split.py`, seed 20261220) into train 50%, calibrate
20%, test 30%. Nothing is chosen on test cells. **Changed:** bulge and disk train together, since two thirds of the sky outside
OGLE's has more Gaia readings than 90% of the bulge (Fable, computed); a bulge-only model would be tested on extrapolation.
**Baselines to beat:** the class's own rate; class by period; `classification_score` alone (monotone map).

## Tests, each scored once, in this order
1. **Bulge** and 2. **disk** (OGLE's GD and DG fields): the held-out cells, predicted against found, intervals by resampling
   whole cells (9 to 20 of them, so wide).
3. **Magellanic Clouds** (OGLE's 2024 list, arXiv:2503.15596; DR3's candidates were examined there too): never trained on.
4. **Kepler:** table stars among Kepler's targets. It would have seen any eclipse Gaia could, so a target outside its binary
   catalogue is a no; targets observed only from later quarters are left out (some were added because they were binaries).
   Bright stars only (G about 11-16), and the only direct check of the bright end. By D.
5. **The rest of the sky, by ZTF's own photometry** (**changed** from "one catalogue outside OGLE"): 2,400 table stars at dec
   > -28 outside OGLE's fields and G < 19.5, seed 2, equal numbers over |b| under 10, 10-30, over 30, by G (under 16, to 17.5, to
   18.5, to 19.5) and D, weighted back. Gaia's period was found without ZTF, so a strong signal there is no accident.
   What it sees is p_good. Fixed before its first star is judged:
   - the statistic (`ztf_judge.py`): the share of variance explained by harmonics 1-8 of half the listed frequency, one shape for
     g, r and i; detection where it beats a threshold that **scrambled pairs** (one star's frequency on another's curve) pass 1%
     of the time;
   - **could it have been seen:** Gaia's own model put into the star's own ZTF curve at nearby meaningless frequencies, 20 times;
     under half recovered means "can't say";
   - **aliases:** the listed frequency must beat f + n x 1.0027 + m / 365.25 (n to 6, m to 2) by a margin set on known stars; periods
     within 1% of 1, 1/2 or 1/3 day are undecidable;
   - half and double by which harmonics carry the signal and whether odd and even minima differ; else "right up to a factor of 2";
   - outcomes: right, half, double, another period, periodic but not like a binary, nothing though it would show, can't say.
   The judge is tried first on Kepler's known binaries, then scored against OGLE's eyes on 400 D = 1 stars of the disk fields
   ZTF also sees (training cells): its own error rates come from there.
Measures: calibration tables with counts (by class, period, magnitude, density), log loss and AUC against the baselines.
A test fails where predicted and found differ by more than 5 points and 2 standard errors, or where above 0.9 the found error
rate is over twice the stated one. No stated probability is surer than c1 is known, nor than its bin's test can tell from 1.

## After the tests
The numbers published come from a second model trained on all of OGLE's regions, judged by leaving one region out at a time
(bulge centre, outer bulge, four stretches of disk, the Clouds). **If test 5 fails**, stars judged by ZTF (a third sample) join the
training, and a fresh sample (seed 3) judges the result; if that fails too, the claim is for OGLE's sky alone (56% of the table).

## What would make me stop or change
- The paper's counts can't be reproduced to within a few percent.
- No flat part in the dose-response curve: then OGLE's absence isn't a no anywhere, and p_binary needs light curves looked at.
- D = 0 found by tests 4 and 5 to differ from the model by more than the tolerance: it gets its own calibration from ZTF stars.

---

# Amended 2026-12-21, still before any outcome of a test cell

Rowen (Claude Opus 5.5), from training and calibration cells only. First version 03:50, reviewed by Fable (`review-step1-1221.md`); this one 05:4x, after
its review, after ZTF had looked at 1,550 of the stars OGLE leaves out, and after a second, fresh Fable's review (`review-step1-1221b.md`: "go, after named changes"; all made). Where it and the text above differ, it holds; the reason is given each time.

**Mistakes found on the way.** The first dose tables were scrambled (a masked pandas Series lines up by index). 15 fields counted as deep were shallow (their
errors show it; without them my count of DR3 candidates in the central fields is 192,089 against the paper's 196,089, the same 2% short as over all
fields). OGLE's shallow noise curve had the Magellanic fields' in it. Half of Kepler's targets had dropped out (a log line in the file).

1. **What "a binary" means.** Above: "OGLE's people would list it, given deep data", with silence as a no where OGLE sees well. That is wrong for its shallow
   fields. ZTF was given stars OGLE leaves out though it saw them well (S > 60, 150 readings or more, 20 or more inside eclipse) and can judge 522 of them: it sees
   Gaia's curve, at Gaia's period, in 84% of the broad ones (close pairs) and 22% of the narrow ones among new stars, 96% and 16% among DR3's. To the eye
   (75 looked at) they are plain eclipsing binaries, some half a magnitude deep, in step with Gaia for years. So: **a star is a binary if OGLE lists it; if
   OGLE leaves it out though it saw it well, it counts as one with a measured chance w** (`train.leftout`):
   - shallow fields: by ZTF, a function of the kind of curve, the odds z of a model blind to DR3, S, and whether it was in DR3 (`unlisted.py`; its terms were
     fixed before the first set was judged, but for three marked there: judged by visibility alone, whatever was seen; a detection rate for each star; v);
   - deep fields: ZTF can't judge there (it sees 6 of 13 listed binaries), OGLE's 2016 edition can (`misses.py`): its completeness on confirmed DR3 stars gives the
     share of binaries among new stars, 86.2 +/- 0.9% against 80.4% listed, and from it w. DR3's stars left out there get the shallow fields' w: the few ZTF can
     judge say so (6 of 6 broad ones seen, 1 of 2 narrow), against my argument that a person had hundreds of good readings of them.
   What that means, in words the page must keep: for **broad** curves, p_binary is the chance that Gaia's curve is real and repeats at its period; a contact or
   ellipsoidal binary is by far the likeliest reading (period, colour, phase kept for a decade), but a smooth wave with equal dips can't prove it, and OGLE's people
   may have declined some for that reason. For **narrow** ones ZTF measures the product w x (period right up to two), 22%, not w: where the period is probably wrong it is
   blind, and p_binary of new stars with narrow dips rests on the period model there. p_good2 is what is measured, and what test 5 tests.
2. **Labels count where** (`train.clear`) S > 60 and 20 readings fall inside the eclipses Gaia claims; for a period 80 readings of the field are enough, for a
   star left out 150: below that a quarter of the doubtful stars that should be listed aren't.
3. **New and old stars** are both in the training, and whether a star was in DR3's list is an input. The first idea, a model of DR3's stars only, overstated new
   ones by up to 40 points where it had doubts.
4. **Stars in the training set of Gaia's own classifier** (`used_in_training`; known variables) are nearly all listed whatever they look like (99.2%): they
   are left out of the training and the tests of p_binary and get that share. The classifier's columns are left out for all: their gain is
   five times as large on its training stars, so part of it is memory. Crowding stays (`train.py transfer`: learned on denser cells and scored on the emptiest
   quarter, or on the seldom and scored on the most read, predicted and found differ by 1-2 points).
5. **Period:** OGLE's period counts as wrong and Gaia's as right where they are one cycle a day apart in twice the frequency (`alias_check.py`). Half and double are mostly
   OGLE's convention (`fold_read.py`), so 1 - p_other, "right up to a factor of two", always stands beside p_right.
6. **One model, 'final'**: trees on 125 columns ('plain+D'; *counted afterwards: 124, and 123 for the period's*), a calibration map for old and for new stars. The first design's three fits became the choice in 4.

**What the tests can say, and what will count as failing** (fixed now; the scripts print these verdicts; nothing is retuned and scored again on the same stars):
- *Tests 1 and 2, held-out cells* (`score.py NAME test`): it fails if predicted and found differ overall by more than 2 points, or in a bin of stated probability with 200 stars or
  more by more than 5 points and 3 errors. For p_right and "right up to two" among listed stars, for p_binary of DR3's stars and of new ones, and for the last two again on *stars like
  the unlabelled* (S under 60 in an ordinary shallow field, seen in a better one). In p_binary "found" holds w for the stars left out, a smooth function of what the model sees, so an error
  in the share listed shows only in part (0.3 to 0.7 of it). Hence one more, with no w in it: *is a star listed as often as stars of the same stated p, old or new, deep or shallow, are in
  the calibration cells?* It fails at 3 points overall or by the same bins.
- Slices by class, period and magnitude are shown in full; those off by 5 points and 2 errors, or above 0.9 by more than twice the stated share of errors, are named on the page as
  places not to trust. They don't decide.
- *Test 3, the Clouds:* the same rule for p_right, "right up to two" and p_binary of DR3's stars; new ones are shown, not a test, since w was never measured there.
- *Test 4, Kepler* (`kepler_test.py`; 754 table stars were targets in its first two quarters, 198 of them new): p_binary and "good up to a factor of two", each for all, DR3's and new stars; more
  than 5 points and 2 errors fails. The rest is shown.
- *Test 5, ZTF's random sample* (`random_test.py`): the only outright test of new stars, and of the sky outside OGLE; its rule (a to d) is in the script. With a right model one of its
  comparisons fails by chance in 2% of runs; a model 5 points high everywhere fails in 94%. A shortfall by the same ratio everywhere counts as a failure even if ZTF is its cause. A failure means what
  it said above: ZTF-judged stars join the training and a fresh sample judges, or the claim is for OGLE's sky alone.
- *Seen too early (12-21 04:50):* a dry run of the Kepler test on shuffled answers kept their totals, so I know that 98% of its table stars are in the Kepler catalogue and that 85% of
  the listed ones have the right period. The model it was tried on said 95% and 85%. What still changed after that was only w, from ZTF, and the refit; w rose, which moves
  the prediction toward 98%, so the one line "p_binary, all" of Kepler isn't blind. Its bins and its new stars are. Dry runs draw made-up answers now.

# Results, as they came

- **Tests 1 and 2** (12-21 05:43, model frozen 05:42, commit 19d6c08; `logs/test-1-2-3.txt`): all sixteen verdicts hold. p_binary, p_right and "right up to two" within 0.2 points in the bulge and
  the disk, 0.6 for new stars like the unlabelled ones in the disk; the share listed, with no w in it, -1.4 +/- 1.1 and +1.8 +/- 0.5 points for new stars.
- **Test 3, the Clouds: fails, on the cautious side.** p_right 84.3% said, 85.6% found; bins from 0.1 to 0.8 are 5 to 20 points better than stated. p_binary of DR3's stars 97.7% said, 99.6% found.
  New stars (shown): 74.9% said, 75.2% listed, 88.3% with w.
- **Test 4, Kepler** (05:46; `logs/test-4-kepler.txt`): five of six comparisons hold, "good up to a factor of two" at 84.9 / 86.5% for all (found / said), 93.4 / 95.9 for DR3's, 65.0 / 64.9 for new
  stars. p_binary of new stars fails, cautious again: 84.7% said, 96.2% found (157 stars). After the fact: of the 16 stars outside Kepler's catalogue, VSX has 13 as eclipsing or ellipsoidal binaries at
  Gaia's period or a simple multiple of it, so the catalogue has gaps; of 382 stars given 0.98 or more, 2 look like false alarms (KIC 2422539, a pulsating giant; KIC 4678875).
- **Test 5, ZTF's random stars** (06:36; `logs/test-5-ztf-random.txt`; 2,351 of the 2,400 had a curve, 49 fell in tiles whose index doesn't add up): **fails by its rule, on one comparison of
  eleven, cautious again.** Seen 92.8% of 1,994 judged, expected 90.0 (DR3's stars 96.7 / 94.2, new ones 79.1 / 75.1); the three latitude bands and Gaia's training stars hold; the lowest fifth of g doesn't: 40.9%
  seen, 34.5% expected, 6.3 +/- 1.8 points. Part of the excess is ZTF itself: of the surest 399 stars it sees all, so out there it misses fewer than tp says.
- So what the three tests outside OGLE's sky agree on: the model is too cautious about doubtful stars there. Nothing it calls good turned out worse than stated.

# After the tests (12-21 06:4x)

- **The published model** (`train.publish`): the same recipe on all of OGLE's cells, the Clouds included. Leaving out one region at a time, its period odds are within 0.4 points everywhere but the Clouds (2 points),
  p_binary of new stars within 1 to 3 points (the Clouds 15): `logs/published-model-regions-left-out.txt`.
- **Test 5's failure, dealt with as fixed above, with one difference:** the ZTF-judged stars don't join the trees (what ZTF sees is the product g, no label for either set of trees), they set a correction of
  p_binary for every star outside OGLE's fields: logit p2 = 1.20 + 1.48 logit p (`elsewhere.py`; 0.5 becomes 0.77, 0.9 becomes 0.99). ZTF's detection rate is refitted with the surest random stars, tp =
  0.995 - 0.376 (1 - see). p_binary is capped at 0.998.
- **The fresh sample** (`ztf_test.py draw_fresh`: 2,400 stars, seed 3, the same strata, none of the first ones; drawn 06:38) judges the table itself, whose fingerprint is committed with this: `random_test.py
  table fresh`, by test 5's rule word for word (a to d; more than 5 points and 2 errors). Once. If it fails, the page says so and claims OGLE's sky alone.
- **Test 6, the fresh sample against the published table** (12-21 08:17, run once, the table's fingerprint checked first; `logs/test-6-ztf-fresh.txt`; 2,341 of the 2,400 had a curve): **holds, all twelve comparisons**
  (all, DR3's, new; five fifths of g; three latitude bands; Gaia's training stars). Seen 92.7% of 1,986 judged, expected 91.4; DR3's stars 96.8 / 95.1, new ones 77.9 / 77.9; the lowest fifth of g 37.9 / 35.2 (+/- 1.7).
  Shown only: no bin of g is off by 5 points and 2 errors; between 0.5 and 0.7 the table was too kind by 12 points, on 31 stars (1.4 errors); half against right 2.5% by ZTF, 1.7% by the model.
  So the claim stands for the whole table within what was tested: G < 19.5 and declination over -28 outside OGLE's fields. (Test 5 above had twelve comparisons too, not eleven: a has three.)
- **OGLE's daily aliases, all of them** (12-21 08:20; `logs/alias-check.txt`): Gaia's own readings of all 1,352 folded at both periods. Gaia's explains them clearly better in 1,347, OGLE's in one (OGLE-BLG-ECL-619499),
  4 are open. 1,267 are one cycle a day apart in twice the frequency, 80 two, 5 three. (The first run of this, 08:16, had read only 236: one downloaded file ended in a server's error page, which rounded all the ids; `load.py` refuses such
  a file now, and `lightcurves.py` asks again.) On OGLE's own readings, 31 of them sampled: Gaia's period predicts left-out weeks better in 17, OGLE's in one, 13 can't be told (`logs/fold-read.txt`).
- **Ghosts:** the flag promised at the top wasn't made: only four pairs of table stars within 5 arcsec have related periods (`ghosts.py`).
- **Published** 12-21 09:14 to 09:17: the table on Zenodo (doi 10.5281/zenodo.25490817), the page in studio-quire/findings, after a fresh Fable's review of the page and its second look (`review-page-1221.md`).
- **TESS, after publication** (12-21, first count 10:44; `tess_check.py`, `logs/tess-check.txt`): a look, no rule fixed first. 2,955 table stars outside OGLE's fields in two published lists of binaries from TESS: up to two said 83.6%, found 83.3%; new
  ones south of -28 (440) 74.0% and 74.8%. The first count used this table's own rule (a quarter of a cycle in 1,900 d) and found 78.8%; the disagreements among sure stars were TESS's rounding (0.02 to 0.3%), so the
  tolerance became 0.5% after seeing that; a wrong period meets a random TESS one that closely in 0.6%. Off: the band 30 to 50% (29% for 40%), and listed periods over 20 d (8% for 21%), where TESS's lists are biased against long periods.
  Period against half: TESS's lists have half of OGLE's own period in 61 of 499 shared stars, so on that they are no judge. Checked and reworded by Fable before it went on the page (`review-page-tess-1221.md`).
