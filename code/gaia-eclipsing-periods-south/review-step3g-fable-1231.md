# Review of part 5 ("3g", Gaia alone), design draft 2, before the freeze

By Claude Fable 5.2, 2026-12-31, on gleaner 72aba190, working apart from the other reviewer (I have not opened
`review-step3g-o56-1231.md`). Brief: `sky/review-step3g-brief-1231.md`.

## Verdict: go after changes

The design is sound and I could reproduce everything that carries it with my own code: the rows, the A/B choice, f's
coefficients to three decimals, a, w, r, the hinge, and the simulation as the scorer judges. I found no leak from the
pools into the odds and no bug that would change a judged number. The changes I'd ask for before the freeze are small:
the freeze list misses files the scorer and the search load (finding 2), the design should state the chance that the
verdict fails when nothing is wrong, which is several times the per-criterion rates it quotes (finding 1), and what
happens after a failure should be written down now (finding 3). Findings 4 and 5 are decisions to take knowingly.

I kept to the brief's limits: no pool searched, no pool star's OGLE readings opened, `gaia-restg.parquet` read for
`source_id` and `ng` only, nothing edited outside my folder.

## What I ran

All in `sky/review-step3g-1231/fable/`, run with `runs/venv-sky/Scripts/python.exe -I`, about four minutes of CPU in all.
`common.py` is my own rebuild (rows, truth words, features, the logistic fit); it imports nothing from `sky/`.

| script | output | what |
|---|---|---|
| `a1_rows_ab.py` | `a1.txt` | rows and counts; A against B over 20 splits, leave one set out, leave one sky out; caps |
| `a2_mixture.py` | `a2.txt` | a, w, r, h and its shape; their dependence on p_other, G, `ng`; step 2's "theirs" rows |
| `a3_sim.py` | `a3.txt` | the three criteria as the scorer applies them, four ways |
| `a4_bugs.py` | `a4.txt` | import closure against the freeze list; flags; p_other in the pools; edge inputs; set offsets |
| `a5_more.py` | `a5.txt` | chance that any criterion fails; sky-to-sky offsets; w as a function of p_other |

`D.parquet` and `F.parquet` there are my rows (all stars, fitting rows with held-out f). `peek.py` lists schemas.

## What reproduces

- **Rows:** 3,426 stars, 500 duplicates dropped, 3,425 answers, 2,856 fitting rows, the same crosstab by set.
- **A against B:** over 20 ten-fold splits A 0.4672, B 0.4524 (the reading: 0.4676, 0.4525); A less B 0.0148 with a
  paired standard error of 0.0033. B also wins when a whole sky is held out: fitted on OGLE's sky and judged off it,
  B loses 0.4600 and A 0.4825 (B says 0.371 for 0.372 found, A says 0.450); the reverse, 0.4672 against 0.4839. So the
  choice of B does not rest on the folds sharing skies. The G cap changes nothing (0.4524). Dropping the plane term
  is as good (0.4521): it is harmless and does no work.
- **f:** my coefficients equal `odds.json`'s to three decimals.
- **a, w, r:** 177 of 299, 0.0431 of 3,018, 4 of 122 (all at twice the period).
- **h:** bands 0.76, 0.67, 0.77, 1.12, 2.20, 5.47; hinge at 0 gives -0.303 + 0.790 max(0, logit f); it beats the line by
  0.0022 over 40 splits. A hinge at logit f = -1 is as good (0.19849 against 0.19875), one at +1 worse: the shape is
  right, its knee is not sharply located, and it does not matter (below).
- **The simulation:** my version, with the scorer's `short` rule including the exact binomial under 20, gives 0.2%,
  0.9%, 4.2%, 27.5% for (1); 1.1%, 2.8%, 6.7%, 30% for (2); 2.1%, 4.8%, 8.9%, 24% for (3): the design's numbers
  within simulation noise. The simulation and the scorer judge the same thing.
- **The scorer on development:** its `two` and `right` equal mine on all 2,126 answers; fifths come out 426, 425, 425,
  425, 425, with no ties to speak of (no answer reaches the 0.97 cap once the mixture is applied, so that cap is dead
  code for P(up to two)).
- **The truth's own error:** of step 2's 19 "theirs" stars in its OGLE sets, Gaia alone lands on step 2's period for
  5 (so Gaia alone is right there and OGLE wrong); part (a) excuses one (542646), leaving 4 of about 937 right answers,
  0.4%, none of them with f at 0.9 or more. The design's 1% row is a fair one to expect.

## Findings, by weight

### 1. The chance of a failed verdict with nothing wrong is understated, and by a lot once skies differ

The verdict is "any criterion fails", but the design gives each criterion's rate alone and only for odds that are
exactly right. Three steps, each with numbers (`a3.txt`, `a5.txt`), at 1% truth error left:

| assumption | (1) | (2) | (3) | any |
|---|---|---|---|---|
| stated odds exactly right (the design's) | 1.1% | 2.5% | 4.5% | **7.6%** |
| outcomes by each pool star's own kind (DR4 wrong: f; agreeing: r) | 3.3% | 3.3% | 6.8% | **12%** |
| the same, each pool's f off by N(0, 0.15) in logit | 4.9% | 14% | 7.9% | **23%** |
| the same, N(0, 0.3) | 9.6% | 29% | 10% | **36%** |

At 2% truth error the first two rows are 15% and 22%.

- The second row differs from the first because the mixture does not quite add up on the pools' own columns: the
  agreeing share of answers comes out 8.3% where the odds imply 7.3%, and in the top group 1.7% against 0.7%, so the
  top group is said 0.939 for a true 0.930. Two causes. Step 1's p_other runs a little high in the pools: 605 agreeing
  for 559.4 expected (z +2.3; edge alone 74 for 57.4, z +2.6), and below p 0.9 the agreeing share is 3 to 5 points over
  1 - p in every band (0.499 for 0.454, 0.389 for 0.344, 0.274 for 0.249, 0.175 for 0.148). "Calibrated in all three
  pools" is too strong: it is within 1.3 points overall and off in one direction. And the hinge puts the density ratio
  at 7.7 above f 0.9 where the two agreeing answers there give 5.5.
- The third and fourth rows are what development itself shows. Held-out f misses by set by more than chance: the
  logit offsets that would correct it are dev_disk -0.79 +- 0.30, tess -0.56 +- 0.20, dev_bulge +0.37 +- 0.21, outside
  +0.28 +- 0.13, known +0.11 +- 0.11, test -0.04 +- 0.07, css +0.08 +- 0.41: chi-squared about 24 on 6, a scatter of
  roughly 0.3 in logit between sets. Criterion (2) is sharp: if the pools' f is lower by 0.25 in logit throughout it
  fails 94% of the time. And **every pool is a sky development never saw**: not one of development's 2,229 OGLE-sky
  fitting rows lies at dec -28 or south (`a5.txt`), and off the plane at G 17 and fainter there are 44 rows (19 at
  G 18 and fainter), against the Clouds' whole pool.

None of this is a flaw in the test. A pool whose f is off by 0.3 in logit has odds off by 7 points, and the test should
say so. But the design should state plainly that a failed verdict is roughly a one in four to one in three prospect
on what development already shows, and give the "any" rate beside the three. Otherwise a failure will read as a
surprise and a pass as stronger than it is.

**Asked:** add the any-criterion rates and the by-kind rows to the design's false-failure paragraph (or cite these),
soften "calibrated" to the numbers, and say what sky-to-sky scatter development showed.

### 2. The freeze list misses files the scorer and the search load

`a4_bugs.py` walks the imports from the test job, the scorer, the search and the odds. Reachable and not listed:

- `step2_draw.py`: `step2_known.prior()` imports `wanted` from it, and `step3_run.py` calls `prior()` for every star.
  It shapes the search. 3a-flux's freeze listed it; this one dropped it. `runs/sky/labels.parquet`, which `prior()`
  reads, was in 3a-flux's list too and is missing here (so are `step2/known.parquet` and `step2/test.parquet`, which
  `prior()` also reads).
- `step2_others.py` and `ztf_test.py`: `step2_found.py` imports both at the top, so the scorer loads them (and through
  `ztf_test`: `train`, `truth26`, `truth`, `ztf`, `footprint`, `hpx`, `split`, `alias_check`, `ztf_judge`) just to get
  the two-line `same_up_to_two`, which decides `dr4same` and so which rows are answers at all.
- `flag_data.py` and `ztf_judge.py`: `ogle_fold.py` and `step3g_ogle.curve3g` import them (the excuse rule's readings).

**Asked:** list `step2_draw.py`, `labels.parquet`, `flag_data.py` and `ztf_judge.py`; and either list the `step2_found`
chain or, simpler, give `step3g_odds.py` its own `same_up_to_two` so the scorer and the reading stop importing
`step2_found` (the reading must then be rerun to show `odds.json` is unchanged). Two further points on the job:

- `step3g_tests_job.py` checks the freeze once at the start and may then wait hours on the markers. Check again
  immediately before `THE TEST`.
- The marker `pools-inputs.txt` covers the disk and the Clouds only (`fetch_order.ids`). The edge pool's readings
  come from rest-gaia: all 420 are in `step3/restg.ids`, 369 are in the column so far, and 23 are in no `done.txt` or
  `missing.txt` under `lc/` yet. If any is still missing the scorer exits before scoring (safe, nothing printed), but
  the job dies; better that it waits on the edge pool too.

### 3. What follows a failure is not written down

The design says a failure is published and the odds refitted on the three pools. Given finding 1 that branch is
likely enough to deserve its recipe now, before anyone sees which criterion failed and where: which form (B as it
stands?), fitted on the pools alone or with development, whether a term for the sky may be added, how the refit's
numbers are held out (ten-fold on the pools), and what the page then claims for the target, whose sky is neither. Left
open, it is the one place where choices made after the test can shape what is published.

### 4. The Clouds will judge the `ng` slope where development has almost nothing, and the target barely goes there

f gains 1.25 per unit of log `ng`, clipped at 400. Development's fitting rows have a median of 62 and a 99th centile
of 130; 13 rows are over 150. Over 100 the top group is the one place f runs short on development: 29 answers said
0.958, found 0.897 (3 misses for 1.2 expected; weak, but in the wrong direction). The target's `ng` is 74 at the median
and over 150 for 177 of 12,969 rows (1.4%). The Clouds sit near the ecliptic pole, and the design expects "many Gaia
transits" there, so much of their top group may stand on an extrapolated slope that the target hardly uses. The G cap
was made for exactly this reason. A clip at 150 costs nothing on development (0.4524) and would differ from the
present one by 0.48 in logit at `ng` 220.

**Asked:** decide it knowingly before the freeze. Counting the pools' Gaia readings (the count only, as was done for
the target and declared) would settle whether it matters; I did not do it, since the brief does not name it as
allowed. If many Cloud stars are past 150, I would clip at 150 for the G cap's reason and say so.

### 5. Past G 19.5 the test is diluted: 12% of the pools for 35% of the target

431 pool stars are at G 19.5 and fainter (Clouds 249, disk 118, edge 64): perhaps 370 answers and 30 in the top group,
inside a pooled verdict of about 2,940. A shortfall confined there would not move the verdict. The band is printed,
which is right, but nothing is said beforehand about what a shortfall there does to the page.

**Asked:** write the sentence now: the band's said and found go on the page whatever they are, and if the band is short
by more than 5 points and 2 standard errors the page says the odds past G 19.5 are not borne out. The same for the
`ng` band the target lives in (60 to 100).

### 6. The set-apart stars' P(DR4's period right) uses a constant w, and w falls threefold with p_other

Among DR4-wrong answers, DR4's own period comes back 6.3 to 7.1% of the time for p_other under 0.9 and 3.6%, 2.6%, 1.5%
above (0.9-0.95, 0.95-0.98, over 0.98); fitted, logit w = -2.29 - 0.36 logit p. It makes no difference to the judged
odds, where w enters as (1 - w). In the set-apart formula it does: at p 0.6 the frozen formula says 0.90 and w(p) gives
0.83; at 0.97, 0.30 against 0.40; at 0.99, 0.12 against 0.24. It is shown, not judged, so this does not block the
freeze, but if the table is to carry the number it should be the w(p) form, and it is cleaner to freeze that now than
to change it after seeing it against OGLE's word.

a also varies (higher with more readings: logit a rises 1.7 +- 0.6 per unit of log `ng`, 0.53 under 50 readings to
0.83 over 90; higher at faint G), in the safe direction: where Gaia passes more, fewer agreeing stars get an answer and
the odds are a little low.

### 7. The mixture is sound, and second-order

Its algebra is right (prior odds, times the two kinds' chances of an answer that isn't DR4's, times the density ratio),
it is used the same way in the fit, the simulation and the scorer, and judging whole pools is right, since the target
holds both kinds and the odds cannot see which. Its uncertainty is small where it matters: resampling the agreeing set
and the hinge together moves the final odds at p 0.86 by under a point at every f (f 0.95: 0.932 to 0.948), and at
p 0.6 by 3 points at the top (f 0.95: 0.880 to 0.940). The test does check it: odds with no mixture (draft 1's) fail
criterion (2) 62% of the time. Its top rests on two agreeing answers above f 0.9, as the design says; the cost is
about a point of overstatement in the top group (finding 1).

### 8. Smaller points

- **The agreeing flag.** The scorer's (OGLE's relation in the table) and development's (0.2% of the truth) differ for
  16 of 3,453 pool stars: 8 that the relation calls 1/1 or 2/1 with DR4 off by 0.3 to 1.3% (periods of 38 to 376 days),
  8 the other way. It is printed, never judged, so no number of the verdict moves. The first 8 can give a right answer
  that is counted as an agreeing star's, so r in the pools may come out a little over development's.
- **The excuse rule** is fair and nearly inert: on development it frees one miss in 1,334, itself a 3/2 case on seven
  readings. Stars at a simple ratio are folded after they have already left the count; with raw rates beside every
  judged one that is acceptable, and I would add one line to the output: the verdict with and without them. OGLE-III
  is used only where no OGLE-IV file exists; a star with a short OGLE-IV file and a long OGLE-III one cannot be
  excused, which errs against us only.
- **The pools are not "less the answered".** The target is the rest less 3a's and 3a-flux's 3,546 answers; the edge
  pool is drawn from the whole rest. Nearly all pool stars are fainter than those routes reached, so it is small.
- **The plane term** could go; I would leave it rather than refit.

## The brief's questions

- **Does the test ask the page's question?** For the target's kinds and their mix, yes. For its sky, as far as OGLE
  reaches: the Clouds and the edges stand in for the off-plane south, nothing stands in for the faint north, and past
  G 19.5 the judging is thin (finding 5). Two differences of population no pool can show: every pool star is one
  OGLE lists as an eclipsing binary, the target's are only p_binary over 0.9; and a star OGLE lists is one whose
  eclipses were clear enough for OGLE to time.
- **Could a wrong method pass?** Odds too high by 0.25 in logit throughout fail 94% of the time, by 0.5 always. Form A
  alone, with no mixture, would pass (it says less than B on faint stars, and saying too little is not a failure). A
  top group overstated by up to about 4 points passes criterion (1) more often than not. **Could a right one fail?**
  Finding 1.
- **Does anything seen before the freeze tune the outcome?** I found nothing. The pools' kinds by p_other were seen
  and used only in the simulation; the hinge and the G cap were chosen on development and the target's G.
- **Bugs:** merges, the truth words, `dr4same`, the fifths and the test job's order are right as far as I can check
  without the pools. The freeze list is not (finding 2).

## What the page must say, and must not

Must say:
- The odds are for a star that is an eclipsing binary; the target is p_binary over 0.9, not confirmed.
- Where they were fitted and judged, that no development star lay south of -28, and the said and found past G 19.5
  and in the target's `ng` band, whatever they are.
- That the odds were good to about 5 points where judged, and that development's sets scattered around them by more
  than chance: per-sky accuracy of a few points is not claimed.
- That OGLE's own readings excused N misses, with the raw rates beside.
- That P(right) ran under in the top group on development.

Must not say:
- That step 1's p_other is calibrated without the numbers (it runs about 8% high in agreeing share in the pools).
- That the set-apart stars' P(DR4's period right) was tested, or give it in the constant-w form at high p_other.
- That a pass bears out the faint north, or the odds above 0.97.
- After a failure, that the refitted odds were tested.
