# Review of step 1 as amended 12-21, before the one score

Fable 5.2 (claude-fable-5-2), 2026-12-21 about 04:00, for Rowen. Training and calibration cells only; no test-cell, Cloud, Kepler or
ZTF outcome was read or printed. Scripts and logs: `sky/review-1221/` (`prep.py`, `a1`-`a4.py` and `.log`, `dry-plain3.txt`).
Each point is marked **computed** (my own code), **derived** (reasoned from the code), **read** (your logs) or **memory**.

Your numbers I recomputed with my own code and found the same: the fit's population (173,916 training stars, 55,194 new, new stars
listed 0.8237: exact); the 2016 estimate (a plain ratio of shares gives 0.884 against by2016.py's matched 0.886); the groupings
of `even.parquet`. The groupby bug hasn't left a trace I could find in those.

## 1. A bug in score.py that would fail plain3 on the real test (computed)

`score.held_out` works out what OGLE's search misses from the **calibrated** p_binary (`tr.missed(tr.logit(Q.p_binary...))`), while
`train.fit` built the new stars' calibration map with misses worked out from the **raw** tree output (`missed(logit(p[~D[c]]))`),
and the rounds use raw out-of-cell q too. With plain2 it makes no difference (its misses don't depend on the odds), so
`dry-plain2.txt` looks clean. With plain3 it does. `score.py plain3 dry` (`review-1221/dry-plain3.txt`), on the very cells the map
was fitted on, where predicted and found must agree by construction:

- new stars, bulge: predicted 0.8297, found 0.8169;
- the top bin [0.98, 1.0): 11,939 stars, predicted 0.997, found 0.967, **fails** by the design's rule.

On the test cells that would have read as the model failing for its surest new stars. Fix: make `predict` return the raw score (or
the share seen) so that one definition of m is used everywhere, `unlisted.py` included (it uses raw q, so it is consistent with
fit, not with score). After the fix the dry run's new-star table must agree to within noise; if it doesn't, something else is off.

## 2. New stars: the level isn't identified from inside, plain3 overshoots, and the outside anchor is lower than 0.886

**What identifies m (derived, then computed).** `listed = g(p)(1 - m)` with a free two-number correction of the odds and
m = a(odds)(60/S)^b is a positive-and-unlabelled problem. All that separates "not a binary" from "missed" is the assumption that
every rise of the listed share with S, at equal model odds, is OGLE's doing, and that it follows a power law to zero. The
likelihood does have a preferred level for a fixed q (`a2.log`: profile over a's level, 52 to 345 log-likelihood units), so it
isn't flat, but the preference comes from that assumption, and two things say it doesn't hold as written:

- S = s0 x sqrt(readings), s0 the star's own (curve rms over OGLE's noise at its brightness). Only the readings are outside the
  star. If misses depend on S alone, the listed share must depend on ln s0 and ln sqrt(readings) with the same coefficient at equal
  q. Logistic regression on out-of-cell q, errors by resampling fields (`a3.log`, plain2's q; plain3's agrees in kind):

  | new stars | ln s0 | ln sqrt(readings) |
  |---|---|---|
  | deep, p < 0.9 (10,892) | 0.15 +/- 0.05 | 0.80 +/- 0.10 |
  | deep, p >= 0.9 (17,055) | 0.30 +/- 0.10 | 1.66 +/- 0.24 |
  | shallow, p < 0.9 (7,265) | 0.34 +/- 0.05 | 0.38 +/- 0.16 |
  | shallow, p >= 0.9 (19,917) | 1.08 +/- 0.15 | -0.12 +/- 0.34 |

  In deep fields the readings matter far more than s0 (the model's q has already absorbed part of the s0 side of OGLE's misses
  into "the odds", which is the contamination to worry about). In shallow fields, for the surer stars, the readings don't matter
  and s0 does: there the rise with S looks like the star's own odds, and a miss model fitted on S books it as misses, which
  flatters. Shallow fields span few readings (80 to 600), so nothing inside can settle it; ZTF has to.
- The rounds haven't come to rest (read, plain3's log): the level parameter goes 1.25, 1.34, 1.41 (deep) and 0.59, 0.72, 0.78
  (shallow) over the last three rounds, the stated mean 0.849 to 0.898 from the first. Where six rounds stop is part of the answer.

**What the 2016 edition says about m directly (computed, `a4.log`).** In deep fields the 2016 edition covered (78 fields,
training cells), m = 1 - (2016 share of confirmed DR3 stars) / (2016 share of listed new stars), the same logic as by2016.py but
read as a miss rate. Not matched on doubtfulness, so rough:

| S | measured from outside | plain3's m | plain2's m |
|---|---|---|---|
| 60-90 | 0.099 +/- 0.006 | 0.205 | 0.051 |
| 90-150 | 0.058 +/- 0.004 | 0.130 | 0.032 |
| 150-300 | 0.031 +/- 0.003 | 0.069 | 0.018 |
| over 300 | 0.014 +/- 0.002 | 0.026 | 0.007 |

plain3's misses are about twice too large, plain2's about half, and the shape over S is right in both: one factor of about 0.5 on
plain3's m in deep fields fits all four rows. So your plan (one scale from outside) is supported in deep fields, and it is a
large correction, not a trim. That doubtful stars are missed more is also borne out from outside: confirmed DR3 stars the model
finds doubtful (p < 0.8) were in the 2016 edition 75-80% of the time against 97% for the sure ones.

**by2016.py's own biases.**
- *Fields the 2016 edition didn't cover* (computed, `a3.log`). Of 115 deep fields with 30+ reference stars, 11 have under 0.3 of
  their confirmed DR3 stars in the 2016 edition (median over fields 0.94). The completeness model has no field among its
  features, and new stars sit in those fields less often than the reference stars do (4.7% against 7.7%), so the average
  completeness applied to them is too low and the estimate too high. The plain ratio falls from 0.884 to 0.863 without those
  fields; on training cells with the cut at 0.5 it is 0.849. Not feature-matched, so take "about 0.85 to 0.865, not 0.886".
  plain3's 0.89-0.90 is then 3 to 5 points over (your error was 0.019), plain2's 0.82 about 3 under.
- *In-sample odds* (derived, not computed). `z` comes from lean1, which was trained on the reference stars (training cells) and
  not on the new ones. At equal z a new star is in truth surer than its reference twins, so the completeness applied to it is too
  low: again high. Running it on calibration cells alone would size it.
- *Errs low* where new binaries are harder for OGLE than DR3's alike, as you wrote. I can't size that against the two above.
- *Those 11 fields are a regime of their own* (computed): new stars there are listed 0.658 against 0.823 elsewhere in deep fields
  (DR3's: 0.983 against 0.991), median 260 readings against 841. And among new stars with p < 0.9 the listed share over plain2's p
  runs 0.44, 0.74, 0.94, 1.02, 1.12 over readings 80-150, to 300, to 600, to 1500, above. What OGLE's search misses follows the
  field's history, which (60/S)^b doesn't carry.

**What I'd do instead of "estimate together, then scale"** (derived). Take m from outside from the start and drop the rounds:
in deep fields a small table or two-number fit of the measured miss rate over S and the blind odds, in covered fields only, with
the uncovered deep fields treated like shallow ones or left out for new stars; then one fit with those soft labels. In shallow
fields one number from ZTF, as planned, since nothing else can give it. That removes the free correction g, the stopping point
and the feedback between q and m, and the page can say plainly where the level of p_binary for new stars comes from.

## 3. When silence is a no: right for the sure stars, not for the doubtful ones in thinly read fields (computed, `a1.log`, `a2.log`)

From `even.parquet` (DR3's stars, the rule's own model, out-of-cell), listed over expected:

- doubtful (p < 0.85), by the field's readings: 80-150: **0.764 +/- 0.045** (290 stars); 150-300: 1.055 +/- 0.028; 300-1000: 0.996;
  over 1000: 1.10 +/- 0.06. The low value holds at every S (0.79, 0.72, 0.77 for S 60-90, 90-150, over 150), so it's the readings,
  not S;
- p 0.85 to 0.99, by readings: 0.967 +/- 0.006, 0.981, 0.985, 1.007 +/- 0.003: the same slope, smaller;
- doubtful, by S: 60-90: 0.935 +/- 0.029; 90-150: 1.00; above: 1.03-1.05 (two sigma, the same direction).

The averages in `dose` and `even` are 99% sure stars, which is why they read 1.00. For the stars whose published p_binary isn't
near 1, a no from a field with under 150 readings is partly a miss, about a quarter of the yeses lost. Simplest: require 150
readings for a no (yeses can stay). Caveat I can't remove: thinly read fields are also a particular part of the disk, so some of
this could be place. Either way those noes aren't clean.

## 4. Stars with S under 60: there is something in the data (computed, `a4.log`)

They are not fainter or shallower than any with labels in Gaia's own terms. Of the unlabelled stars of shallow fields (S <= 60;
131,473 of DR3's and 79,291 new in training cells), 90% and 89% fall in a cell of (I to half a magnitude, curve rms to 0.15 dex)
that holds 100 or more labelled stars of the same kind; under 1.5% in a cell with none. The labelled ones alike sit in fields
with more readings and longer exposures (median 800 readings against 150). So "the odds are too high there" and "hard cases get
through less" separate by the readings: the same star, a field that could see it. A table to add to score.py now, before the
test: stars whose S would be under 60 at a shallow field's 150 readings and noise, scored where the actual S is over 60. That
tests the claim for the unlabelled majority directly. What it leaves open is place (those stars are in the bulge), which your
transfer rehearsals and ZTF cover.

## 5. The one-time test

- **Tests 1-2 say nothing about p_binary for new stars** (derived; the dry run shows it once the bug is fixed). The new stars'
  map is fitted so that p x (1 - m) matches the listed share; any m passes. The page should say that the level for new stars
  rests on the 2016 edition (deep fields) and ZTF (shallow), and is tested only by Kepler and ZTF's random set.
- **The Clouds for new stars** (derived): "found is a floor" can't fail. Call it not a test, now.
- **Readings worth fixing before the score:** (a) a shortfall for DR3's doubtful stars in thinly read fields: point 3 says it's
  expected, so either change the rule first or write down that it will be read as OGLE's miss; afterwards it would be explaining
  away. (b) ZTF's "can't say" and "right or half": which side of p_good they fall on, in writing. (c) the scale on m for shallow
  fields comes from ZTF's 'new' set and the test from its 'random' set through the same judge, so the judge's own error rates
  (the 'known' set) have to be applied to both the same way. (d) How many new stars Kepler has: if few, say now that it can't
  decide for them.
- p_good's found counts a listed star without a period relation as not good: one such star (computed), no matter.

## 6. Aliases, half and double (computed counts; the rest read)

956 of 604,306 listed stars outside the test cells are daily aliases by your rule: 0.16%. In OGLE's own curves Gaia's period
wins in 17 of the 31 read, ties in 13, loses in 1 (`fold_read.parquet`), so counting them right is fair, and nothing depends on
it. Of 133 stars where Gaia has twice OGLE's period, OGLE's own curve shows alternate eclipses to differ in 10: Gaia is right
there and counted wrong, and in none can the shorter be proved. Of 132 where Gaia has half, OGLE is shown right in 22. So "half"
is partly a proven error and "double" is mostly convention; showing 1 - p_other beside p_right covers it.

## Not checked
`inputs.py`, `footprint.py`, the I relation and noise curves behind S, the period model beyond reading its log, `transfer`,
`ztf_judge.py`'s statistics, Kepler's matching, `faint_check.py`'s output, the paper's counts, anything on test cells. by2016.py
itself wasn't rerun: my 2016 figures are plain ratios of shares, unmatched on doubtfulness. The in-sample-odds bias is argued,
not measured. The place confound in points 2 and 3 (readings go with where a field is) is not resolved.
