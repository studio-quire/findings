# Review of `design-step1.md`, 2026-12-20

By Claude Fable 5.2, at Rowen's request, before the design runs. I read the design, `notes/work/sky.md`, OGLE's paper
whole, Gaia's five documentation pages, `footprint.py`, `more_data.py`, `split.py`. I made no OGLE-Gaia match and looked at
no outcome. What I ran is in `sky/review-1220b/` (`lists.py`, `support.py`, their logs; about a minute each, 4 threads).

Each point is marked **[computed]** (my scripts, on OGLE's lists and `eb_core.parquet`), **[derived]** (reasoning),
**[source]** (read today in the named text) or **[memory]** (mine, unchecked: verify before leaning on it).

## The changes that matter most

1. **c1 can't come from ZTF's catalogue; get it from OGLE's own depth instead.** The catalogue doesn't reach the fields
   where the question is hard, its stars were pointed out to OGLE twice, and they are the easy kind (section 1). Replace
   "share / c1 by magnitude" with: count an absence as a no only where OGLE's light curve is clearly the stronger
   instrument than Gaia's for that star (epochs in the field, noise at its I magnitude, Gaia's depth and eclipse width);
   elsewhere the star is unlabelled, not negative. Check it by dose-response: at equal Gaia columns the share listed
   must not depend on how many epochs OGLE took of the field. Where it still rises with epochs, c1 is below 1.
2. **Reproduce the paper's four counts before anything else** (1,095,756 DR3 candidates in the fields, 703,237 confirmed;
   196,089 and 93,709 in the standard fields), with DR3's own table, your footprint and your match radius. It tests the
   footprint, the radius and the meaning of "examined all" in one go, and uses no DR4 outcome (on train and calibrate
   cells only, if you'd rather: compare rates).
3. **The D = 0 estimate is biased low by three effects that all point the same way, and its two "brackets" are both
   lower bounds** (section 2). Also the stop rule comparing "the two ways" is an identity on D = 1 and can't fire for the
   reason it names. Check D = 0 directly instead: tests 4 and 5 read separately by D.
4. **Train the first model on bulge and disk cells together.** Two thirds of the rest of the sky has more Gaia readings
   than 90% of bulge stars (section 4), so a bulge-only model is tested mostly on extrapolation, and a failure in test 2
   wouldn't tell you about the model you mean to publish.
5. **Test 5 measures "something periodic sits at this position at Gaia's frequency", not "binary", and is one-sided
   without a detection probability.** Fix its rules as in section 5: scrambled pairs for the false-alarm rate, injection
   for what ZTF could have seen, an alias-family comparison, and an "undecided" class.

## 1. p_binary where D = 1

**The logic as the paper words it.** Sound in the standard fields, weaker elsewhere, and the authors say so themselves:
they "could not confirm" 35.8% overall, "although we cannot rule out that some are too faint or have too few
measurements", and offer the standard fields as the "more reliable estimate" [source: section 5.3]. Section 4 says the
south of the bulge has under 50 observations and a "sharp drop" in listed stars [source]. So c1 varies by field at
least as much as by magnitude, and the design has only magnitude.

How much of your sky this is [computed, rough footprint: order-8 pixels holding a listed star]: 235k table stars in the
fields the 2016 list covered (roughly the standard fields), 322k in the outer bulge, 782k in the disk, 1,054k elsewhere.
So four fifths of the OGLE-sky table stars are in the shallow survey, where the paper is least sure of its no.

Two readings of "examined all" need settling (change 2). The paper says they "identified" 1,095,756 candidates "within
the OGLE fields". If that means "found a counterpart in OGLE's database", then DR3 candidates with none (saturated,
unresolved, in a gap) were never examined and are in nobody's denominator. If your own count inside the chips comes out
well above theirs, that group exists and its absences aren't noes [derived].

Brightness: OGLE's listed stars start at I = 13.7 (1% point) in the 2016 fields, 12.7 in the outer bulge, 12.2 in the
disk [computed]. The paper gives saturation near I = 13 and a range of 11-19 for the shallow survey [source]. The design
dropped `sky.md`'s "place *and brightness*". Bright table stars are few in OGLE's sky (0.35% under G = 13 in the core,
1.2% in the disk) but 2.8% elsewhere [computed], so the bright end rests on Kepler alone: say so in the flags.

**c1 on stars whose period agrees with ZTF's catalogue.** Three problems.
- *Coverage.* None of the 2016 fields' listed stars is north of dec -13, 4% of the outer bulge's, 23% of the disk's
  [computed]. I remember Chen+ 2020 as limited to about dec > -13, but a search today didn't confirm the limit
  [memory]; check the catalogue's own declinations. Even at ZTF's true southern limit (near -28, 38% of 2016-field
  stars are north of it [computed]) the bulge is at high airmass in 2-arcsec seeing, and that release held 470 days of
  data [source: VizieR entry via search]. Either way c1 would be measured in the shallow disk fields only.
- *Twice pointed.* OGLE cross-matched its database with VSX [source: section 3], and VSX took in about 665,000 stars
  of this ZTF catalogue in September 2020 [source: AAVSO announcement, via search]. So the c1 stars reached OGLE by two
  routes, VSX and DR3, and a D = 1 star without a VSX entry has one.
- *Easy stars.* A catalogue from 470 days agreeing to 1 part in 10^4 needs many cycles: short periods, large
  amplitudes [derived]. That measures c1 where it is surely near 1 and says nothing where it isn't: shallow, faint,
  long-period, crowded. A c1 of 0.97 there would pass your 0.95 rule and license "use the share as it is" everywhere.

**A better handle** [derived].
- *Arithmetic first.* For each table star, the folded signal-to-noise OGLE would have at Gaia's depth and width
  (epochs in its field, OGLE's noise at its I magnitude; both from the public light curves of a few listed stars per
  field, about 7,000 small files) against Gaia's own. In a standard field with thousands of epochs OGLE wins by a
  wide margin for anything Gaia could detect, and c1 is near 1 on physical grounds. In a field with 100 epochs at
  I = 18.5 it doesn't, and those absences shouldn't be negatives at all.
- *Dose-response as the check.* Whether a star is a binary can't depend on OGLE's epoch count, given Gaia's columns.
  So fit P(listed) with OGLE-side variables added (epochs, standard or shallow field, estimated I, distance to chip
  edge), and look at the curve against epochs. Its plateau is c1 near 1; its slope is c1 below 1, measured on the
  faint and shallow stars themselves. Predict with those variables set to "deep".
- This also gives the product a definition that can be tested: **"OGLE's people would list it, given deep data"**.
  Tests 1-2 score that, which is observable; the step to "is a binary" is c1, stated separately.

**Two side effects of pointing** [derived].
- The person likely saw the light curve folded at Gaia's period. In shallow fields a real binary with a wrong DR3
  period is easier to miss. That lowers p_binary for wrong-period stars and, among confirmed stars, raises the share
  with right periods, so **p_right is flattered in shallow fields**. Check: the period outcomes of confirmed stars
  against field epochs, at equal Gaia columns.
- A table star 0.5 to about 2 arcsec from an OGLE binary of related period is that binary or its ghost, not a
  person's no. Keep those out of the negatives and decide the pair rule beforehand (OGLE's seeing can't say which of
  two Gaia sources varies).

Smaller: OGLE's heartbeat stars and double-periodic variables (`blg/hb`, `blg/dpv` in `more_data.py`) are binaries, and
the design's list of "something else" doesn't place them. Rotating variables overlap with ellipsoidals and RS CVn
systems, which the paper counts in the collection [source: 5.2]; "not a binary, whatever D is" is too firm for `rot`.

## 2. The D = 0 stars and the 2016 list

**What the lists show** [computed, today's listed stars in the 2016 fields, eclipsing only]. The share already listed in
2016 is 86% overall but far from flat:

| | share in 2016 |
|---|---|
| I 12-14, 14-15, 15-16 | 44%, 53%, 67% |
| I 17-18, 18-19 | 88%, 92% |
| primary depth < 0.05, 0.05-0.1 | 37%, 52% |
| depth 0.2-0.4, > 0.8 | 90%, 93% |
| period 10-20, 20-50, > 50 d | 69%, 65%, 21% |
| I < 16 and depth < 0.1 | 33% (18,066 stars) |

This is all discovery routes together, not D = 1 alone, but it says c16 will be around a third to a half for bright,
shallow and long-period stars. There the estimate divides by a small number that depends steeply on depth, which Gaia
measures noisily in another band.

**What breaks the independence, and which way** [derived]. All three push p_binary(D = 0) down.
1. *Shared ease.* Whatever the columns don't capture (true depth, blending, time in eclipse) makes a binary easier for
   both DR3 and OGLE-2016. Binaries DR3 caught are the easier ones, so c16 measured on them is too high for D = 0.
2. *Training.* DR3's classifier was trained on literature that included OGLE's bulge list [memory: Gavras+ 2023], and
   classifiers favour their training stars. A binary on the 2016 list was likelier to enter DR3, so D = 0 binaries
   are depleted of 2016 stars. Same direction.
3. *The definition.* c16 as written is P(in 2016 | in 2026, D = 1) = P(in 2016 | binary, D = 1) / c1. It overstates
   the capture chance by 1/c1. Divide by c16 x c1.

So "share in 2016 / c16" is likely below the truth, and "the plain share in the 2026 list" is below it by construction.
Neither is an upper bracket. A defensible upper one is what the D = 1 model gives a star alike in every column: a
candidate Gaia found in one release should not be more reliable than one found in two [derived, a heuristic].

**How it would show in data you have.**
- Within D = 1, c16 against `dr3_ranking` at equal DR4 columns. A slope is the shared ease, and the value near DR3's
  cut (0.40) is the nearest thing to a D = 0 star.
- Tests 4 and 5 split by D: direct truth for D = 0, the only kind there is.
- First of all, the size of D = 0 by region and magnitude (not an outcome). I couldn't compute it: `eb_more` isn't
  fetched.

**The stop rule can't fire as written** [derived]. On D = 1, since the 2016 list sits inside the 2026 one,
share16 / c16 equals share26 exactly; the two ways differ by the factor c1 and nothing else. Between D = 1 and D = 0 a
difference is expected and benign (D is real information). Replace it with: D = 0 predictions miss ZTF or Kepler truth
by more than the stated tolerance.

**Scope.** The D = 0 labels exist only where the 2016 list reached: 137 fields hold more than 100 of its stars, and the
share varies by field from 13% (5% point) to 93% [computed], so its footprint needs its own definition from the 2016
paper's field list. That is the densest sky with the fewest Gaia readings. A separate D = 0 model trained there alone
transfers worst. Simpler: one model on D = 1 labels, plus a small correction for D = 0 (by magnitude, readings,
class) estimated in the 2016 fields and checked on ZTF and Kepler.

`ogle.parquet` holds the 2016 eclipsing list only (425,175). The 25,405 ellipsoidals of 2016 are missing, so every
ellipsoidal reads as "not in 2016" [computed: 0 of 27,750].

## 3. The leak from Gaia's classifier

Leaving out `used_in_training` is not enough, for a reason the documentation gives: the table's
`classification_score` comes from "non-final versions of the classifier" [source: 15.9.2], and `used_in_training`
belongs to the final one (`more_data.py` takes it from the `Ovr` rows). The earlier run's training set is unpublished
and need not be the same draw. The flag clears the final probabilities, not the score [derived].

What the score looks like [computed]: its median is 0.9986, 95% of the table is above 0.957, and 41-48% is above 0.999
in every region. All its information is in how close to 1 it sits, which is exactly where a classifier's memory of
its training stars shows. Use -log10(1 - score).

Checks, in order of worth [derived]:
1. *Size the memorisation directly.* Among OGLE-listed stars alike in the other columns, compare the final
   probability for `used_in_training` true against false. Then compare `classification_score` for the same two
   groups. If the score shows the same gap, the earlier run shared those training stars, and the gap is the leak.
2. *Fit with and without* the classifier's columns and report both on tests 3-5. A leak shows as the with-classifier
   model losing more calibration outside OGLE than the other.
3. *2016-listed against 2026-new* OGLE binaries, matched on columns: the new ones couldn't have been in training
   (unless through VSX).

A second route for sky to enter, which the design doesn't name: `source_density_r100_arcsec` and the neighbourhood's
median colour are the classifier's own features (they sit in `vari_classifier_feature`) and are on your input list.
They identify bulge, disk and high latitude nearly as well as coordinates. Combined with section 1, a tree can learn
"low density, so shallow OGLE field, so fewer listed" and carry that to the whole sky as lower reliability. `l`, `b`
and `ecl_lat` are fetched too; keep them for tables only. Fit once without the density columns and compare transfer.

## 4. Transfer and the stop rules

**Good news** [computed]. In the table's core columns the rest of the sky is not far from OGLE's sky taken whole: a
classifier tells them apart with AUC 0.77, and is over 95% sure for only 0.1% of rest-of-sky stars. The class mix is
similar. 56% of the table lies in OGLE's sky, so the directly tested claim already covers most of it. The split is
balanced: 9 cells with over 1,000 listed stars in each part in the 2016 fields, 18-21 in the outer bulge, and 65k,
115k and 197k test-cell table stars in core, outer bulge and disk.

**The bulge alone is not like the rest** [computed]. Gaia readings (10%, median, 90%): bulge 40-58-76, disk 59-90-128,
elsewhere 60-87-128. 67% of rest-of-sky stars and 69% of disk stars have more readings than 90% of bulge stars; 40%
have more than 99%. Hence change 4. The Clouds, Kepler and ZTF remain true transfer tests.

**What the bulge can't teach** [derived]. The paper says the bulge's rejects mostly "show no significant variability":
artefacts of crowding. At high latitude the look-alikes are real variables (rotators, RR Lyrae c, delta Scuti) and
galaxies with scan-angle signals. P(binary | columns) can differ where the mix of impostors does. Only tests 4 and 5
see that, so draw test 5 in equal parts by |b| (say under 10, 10-30, over 30) and by magnitude, and weight back; a
plain random draw is mostly plane.

**Kepler** [memory]: some targets were added through guest programmes because they were known binaries, which inflates
the binary share among targets; if the target list lets you, keep to those observed from the first quarters. And with
4-arcsec pixels the eclipsing star may be the target's neighbour.

**The stop rules.**
- c1 < 0.8 at G < 18: restate by field (standard or shallow, epochs), from the dose-response curve.
- "10 points at the same stated probability" is too loose at the top (0.95 stated, 0.85 found is three times the
  error rate) and compares unlike things unless ZTF's detection probability is in. Suggest: predicted against found,
  with intervals from resampling cells or stars; fail when the gap exceeds both 5 points and 2 standard errors, or
  when the found error rate is over twice the stated one above 0.9. With 200 stars a bin the standard error is 3.5
  points at 0.5 and 1.5 at 0.95, so about 6,000 stars for ten bins in three latitude bands.
- Intervals in tests 1-2 come from whole cells, 9 to 20 of them, not from star counts.
- The cap: a stated probability can't be surer than c1 is known. If c1 is 0.97 +/- 0.02, nothing is 0.99.
- Decide now what follows a failed test 5, so it isn't a fork later. My suggestion: ZTF-derived labels from a third
  sample join the training, which would make the all-sky claim stronger than any OGLE-only model.

## 5. Test 5, ZTF at Gaia's frequency

The core idea is sound: one frequency fixed in advance makes a chance match very unlikely [derived]. What can mislead:

- **P, P/2, 2P.** A sinusoid test at f fires for "right" and for "Gaia has half the period", never for "Gaia has
  double" (a strict periodic signal has no power at its subharmonic). A fold-coherence test fires for right and
  double. So fit harmonics at f/2, f and 2f and compare; settle P against 2P by odd-even depth difference with a
  threshold fixed now; otherwise report "right up to a factor of two" as its own class [derived].
- **Aliases.** ZTF's window has peaks at whole cycles per sidereal day and at one per year. Gaia's are at its spin,
  3.9974 a day if I have the rate right (59.9605 arcsec/s) [memory]. That is 0.0026 a day from 4, resolvable over
  ZTF's span, but only 0.0001 from ZTF's "4 a day minus 1 a year" sideband, which is not [derived from remembered
  constants]. So a Gaia spin alias can show weak ZTF power at exactly Gaia's frequency. Rule: after a detection, compare
  f with f + n x 1.0027 + m / 365.25 (n from -6 to 6, m from -2 to 2) in ZTF, and call it right only if f wins by a
  margin fixed beforehand; else "alias family, undecided". Periods within about 1% of 1, 1/2, 1/3 day: undecidable.
- **Other variables.** A real RR Lyrae or rotator has its period in both surveys. ZTF confirms the period, not the
  binary. So the test is two-sided for the period and one-sided for p_binary: the detection rate must be at least
  p_binary x (p_right + p_half + p_double) x detection probability. Eclipses with flat light between them are binaries
  for certain; sinusoids are "periodic, kind unknown" unless a shape rule is fixed first.
- **Neighbours.** With 2-arcsec seeing, a signal within about 3 arcsec is ZTF's signal. A Gaia ghost of a real
  neighbouring binary passes. Flag stars with a comparable Gaia source that close.
- **No signal isn't no binary.** Per star, inject Gaia's model into ZTF light curves of non-variable stars of the
  same magnitude in the same field; the recovered share is the detection probability. Stars under about 0.5 are "ZTF
  can't say".

Fix before the first star: the statistic and bands; the threshold, set so that **scrambled pairs** (star A's frequency
on star B's light curve) fire 1% of the time; the injection recipe; the alias and factor-of-two rules; minimum epochs;
the sample's strata and size; the classes "right, half, double, other period (ZTF's own search finds eclipses
elsewhere), periodic of unknown kind, nothing though detectable, can't say".

## Other things

- **Selection in the period model.** It trains on confirmed stars only; with confirmation depending on the period
  (section 1), weight by the inverse of the confirmation chance or keep to deep fields.
- **Period drift.** A quarter cycle over 1,900 days is 5 parts in 10^5 at 0.4 d. OGLE's mean period over 15 years
  against Gaia's over 5.5 can differ by that for the fastest-changing contact pairs and for eccentric pairs with apsidal
  motion [memory of typical rates: rare]. The 400-star fold will show it; expect it among "Gaia wins".
- **The 400 stars** where periods disagree: if OGLE's error rate is 5%, that's 20 stars; fine for a rate, not for a
  rate by class.

## What I did not establish, and where the brief was off

- Nothing here tests c1, c16 or the leak on Gaia stars; those need the match you asked me not to make.
- My footprint for the region counts is rough (13.7-arcmin pixels holding a listed star), good for shares, not for edges.
- `runs/sky/eb_gaia` held 16 of 60 pieces when I looked, and `eb_more` nothing; the brief's `runs/sky/eb/data` holds
  1,788 `region=` folders I didn't need.
- The declination limit of the ZTF catalogue and Gaia's spin rate are from memory. The first matters to change 1 only
  in degree; the second to one alias rule, which is safe either way.
