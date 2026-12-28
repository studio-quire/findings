# Review of step 2 (new periods) before the test stars are looked at

Fable 5.2, 2026-12-21, for Rowen. Development stars only; nothing of `test.parquet`, `sure.parquet` or their curves was opened.
Scripts in `sky/review-step2-1221/` (run from `runs/sky` with `PYTHONPATH=../../sky`), outputs in `runs/sky/review-step2/`.
Each point is marked **computed** (my scripts, on the pilot data), **derived** (reasoned from the code or numbers), **read** (seen in the code or design) or **memory**.
"Right up to two" is always against OGLE's period unless said. `rel` labels as in `step2_known.rel`: `1/2` means the found period is half of OGLE's.

## Verdict: go after named changes

The search is sound and the pilot's good look is mostly real. Three things are not as the design says, and all three touch the test's outcome:
Gaia's "yes" does not refuse a wrong period that is a simple ratio of the right one; with the stars fetched since the bar was set, the "yes" stars are 96.3% right by OGLE before any excuse, under the 97% mark, so the excuse rule decides pass or fail and as written it is judged mostly on the readings that chose the answer; and the odds the test is to score don't exist as code yet.

## Must change before the test

**1. The rule for OGLE's mistakes has to be judged on readings that didn't choose the answer, and written as code first.**
- *Computed* (`b_witness.py`, `b_read.py`): 249 development stars now have both telescopes. "Yes" at the 1.1 bar: 191. Right up to two by OGLE: 184 (96.3%). The seven others: the three you name, and four among the 45 stars fetched after the bar was set (37 yes, 33 right): OGLE-GD-ECL-502654 (OGLE 42.874 d, found 1.949), -537282 (1.827, 10.949), -014238 (21.272, 31.901, a ratio of 3/2), -556515 (13.213, 52.846, four times).
- *Derived*: your rule compares misfits on both telescopes' readings together. ZTF has 600 to 1,800 readings against Gaia's 120 to 350, and the found period is the best of a million on ZTF. All seven pass it (ZTF alone: found better than OGLE's best of period, half, double by 135 to 6,095; `c_judge.py`), so it excuses every confident disagreement there is, mine included.
- *Computed* (`d_multiples.py`): a rule that can't do that. Give OGLE's period, its half and its double the found period's treatment (best two-dip fit to ZTF in a window of a quarter cycle over 1,900 days, carried back, `newp.witness`). Per star, Gaia's ratio for found / OGLE / OGLE doubled / OGLE halved:

  | star | found | OGLE | x2 | /2 | reading |
  |---|---|---|---|---|---|
  | -051778 | 1.36 | 0.33 | 0.10 | 1.02 | OGLE's mistake |
  | -495577 | 1.62 | 0.04 | 0.49 | 0.36 | OGLE's mistake (its daily alias) |
  | -502654 | 1.78 | -0.13 | 0.09 | 0.49 | OGLE's mistake (22 times the found period) |
  | -537282 | 1.32 | -0.04 | -0.04 | 0.17 | OGLE's mistake, probably; Gaia's G alone gives found only 1.02 (6 readings in the dips) |
  | -517667 | 1.75 | 1.70 | 1.72 | 1.40 | Gaia bears out both. Found fits ZTF better by 6,095 of 45,556; I think found is right, but Gaia didn't decide it |
  | -014238 | 1.31 | -0.08 | 0.12 | 1.11 | open: OGLE's half (10.63 d, a third of found) also gets a weak yes |
  | -556515 | 1.74 | 0.95 | 1.22 | 0.47 | not OGLE's mistake: 26.43 d fits ZTF nearly as well as 52.85 (6,074 against 6,242) and far better than 13.21 (4,927). Both are within two of 26.43 |

- **Proposed rule**: a disagreement leaves the count only if (a) the found orbit's misfit on ZTF is lower by more than 50 than the best of OGLE's period, half and double, each refitted in its window, and (b) Gaia's witness says yes to the found orbit and to none of OGLE's three. Everything else stays in the count as wrong. On the pilot: four leave, 184 of 187 = 98.4%. Say in the design which count rule 1 is judged on (I'd say this one, with the raw count beside it).
- Your three named: two confirmed from the readings, the third (-517667) plausible but not by Gaia.

**2. Say what "yes" proves, and don't give long found periods the "yes" number.**
- *Computed* (`b_read.py`), Gaia's word on curves it should refuse, at the 1.1 bar:

  | wrong curve shown to Gaia | tries | yes |
  |---|---|---|
  | the chosen orbit against another star's readings | 4,980 | 5 (0.1%) |
  | a daily alias of the truth (ZTF's own fit to it) | 74 | 0 |
  | ZTF's fit at 3/2 of the true period | 155 | 72 (46%) |
  | at 3 times | 165 | 53 (32%) |
  | at 4 times | 176 | 28 (16%) |
  | at 1/4 | 173 | 62 (36%) |
  | other rival candidates of the same star | 1,171 | 68 (6%) |
  | the chosen orbit where it is wrong and not one of the seven above | 47 | 0 (highest ratio 1.07) |

  So "yes" means: Gaia shows dips where this curve has them. It settles daily aliases and noise picks, as designed. It does not tell a period from its 3/2 or its multiples, because the null is "meaningless frequencies" and those share dips. Raising the bar doesn't help: at 1.5 the 3-family still passes 7% and half the right answers are lost.
- *Computed*: found period over 25 d and yes: 2 stars, both contradict OGLE (-014238, -556515). Under 25 d: 189 yes, 5 contradict OGLE, 4 of them excused by the rule above and the fifth (-517667) probably right.
- **Change**: state P(up to two | yes) as 0.98, not higher; found periods over about 20 d get "can't say" or a class of their own, with whatever the few development stars give. The search stops at 60 d, so a truth beyond it can only come out as a fraction.
- Worth adding to the table as a column (*computed*, `e_choice.py`): whether Gaia correlates better with any rival candidate's curve than with the chosen one. Among right "yes" stars that happens for 7 of 177; a rival of the 3-family beats the true curve only 1.9% of the time. So a 3/2 mistake would nearly always show a better-liked rival. None of the seven disputed stars has one, which is the best evidence that they are right.

**3. The odds must exist as frozen code before the test, and the margin alone isn't enough.**
- *Read*: nothing in `step2_known.py`, `step2_witness.py` or `step2_settle.py` turns margin, witness and share into the P(up to two) and P(right) that test rule 2 scores. Write it, run it on the development stars, hash it with `newp.py`, then fetch nothing of the test before that.
- *Computed* (`e_choice.py`, ZTF alone, 350 stars), wrong beyond two at margin over 20: OGLE period 2 to 8 d: 4 of 196; over 8 d: 6 of 38; under 2 d: 4 of 44. Misfit per reading (`chi`) over 3 with margin 20 to 80: 3 stars, all wrong (bright stars whose errors ZTF understates; the stars to solve are brighter than the pilot's, G 14.5 at the tenth against 14.9). So the function needs the found period and `chi` beside the margin, or those stars set to "can't say".
- *Computed*: the share saturates. Settled stars with share over 0.999: 123, of which 95.1% have OGLE's period (ZTF alone: 188, 95.2%). OGLE-GD-ECL-502756 gets share 0.999 on a misfit difference of 0.6. Cap P(right | up to two) near 0.96 and say the cap is the pilot's.

**4. The test's wording.**
- *Derived*: "within 5 points and 2 standard errors, overall and in each fifth" for two quantities is about 12 comparisons. If either limit alone fails it, a perfectly calibrated table fails roughly 45% of the time (1 - 0.95^12). Write: fails only where the difference is beyond 5 points and beyond 2 standard errors.
- *Derived*: "each fifth of the stated odds" is undefined when most stars share one number (the "yes" stars are about 60%). Name the bins: yes; and the rest in thirds of the stated odds.
- *Derived*: rule 3 as written fails the table for being too modest. The sure stars are easier, so they should come out at or above the stated odds; make it one-sided (found not more than 5 points and 2 standard errors below stated).
- Say which period is scored (after `settle`), and what a star with "can't say" or no ZTF readings counts as (out of rule 1, in rule 2 only if it has odds).
- *Derived*, power: of 1,500 I expect about 1,200 searched and about 900 "yes". The standard error of rule 1 is then 0.5 points: a true 98.4% passes almost surely, a true 96% fails about 95% of the time. That mark is fair. It is not passable on the raw count if OGLE's error rate is as in the pilot (3 to 4 in 191).

**5. The prior sees the test stars.**
- *Read*: `step2_known.prior()` leaves out the 600 only, so OGLE's periods and depths of the 1,500 test stars are in the histograms. The design says "the rest feed the prior". The effect is tiny (each star is 1 in 3,440 of coarse bins), the mend is one line, and the test is cleaner for it.

## Worth changing

**6. Search both telescopes together where ZTF falls short: the largest cheap gain.** *Computed* (`g_joint.py`, `newp.solve` on the joined readings, unchanged):
- ZTF margin under 20 (64 stars with both): right up to two 14 alone, 50 together; with a joint margin over 20: 37 stars, 35 right.
- Too few ZTF readings to search (121 stars): 87 right up to two together; margin over 20: 65 stars, 63 right; over 40: 48 of 48.
- That is 98 right answers at margin over 20 (4 wrong) on stars the design leaves as "can't say", against 184 from the witness route. No independent witness is left for them, so: a separate class ("both together, no witness"), odds from its own margin curve on the development stars, and the test scores it as its own bin. I didn't tune anything on these, but 102 stars is a small base for a curve.

**7. `nights()` merges whole nights.** *Read and computed* (`a_basic.py`, `f_nights.py`): it starts a new reading only when the gap to the previous one exceeds ten minutes, so a continuous run becomes one reading at its mean time. 381 of the 600 development stars have a merged run over 30 minutes (median longest 1.5 h, up to 8.6 h; a quarter of their raw readings). Cutting runs at ten minutes from their first reading, on 110 such stars: right up to two 89 to 91, margins over 20 unchanged at 91. Small here, because few are short-period; it would smear a 0.3 d eclipse. Mend it, don't expect much.

**8. `lnprior`.** The two mends are right: the Occam factor for the second dip's place is what stops the double from being paid for "half a cycle apart", and the give-back for a faint second dip is the right idea (*derived*). Three things left:
- *Read*: depth errors `e` are on the raw scale, misfits are divided by `scale`. So the 4-sigma switch and the `-(d/e)^2/2` give-back are too strong by `scale` (median 1.26, over 2 for 5%). *Computed*: widening `e` by sqrt(scale) changes 9 of 350 answers, all between period, half and double, exactly right 246 to 247. Do it for consistency.
- *Derived*: the switch at 4 sigma jumps the log prior by about 5 between 3.9 and 4.1. A mixture (dip is noise / dip is real, added) removes the jump and makes the share less brittle.
- *Derived, one case*: the depth ratios are OGLE's, in I. In ZTF's g and r a cool companion's eclipse is shallower, so "0.5% have no second eclipse" is too few for ZTF. -502756 is that: OGLE sees a 0.09 secondary at 0.892 d, ZTF doesn't, and the prior gives the double 1,000 to 1.
- *Computed*: where settle and OGLE differ by two (10 of 151), found is the double in 7. From the readings, each telescope by itself (`c_judge.py`): -486875 (ZTF +341, Gaia +83), -558567 (+111, +51), -497073 (+82, +15) favour the found period clearly; -517221 moderately (+34, +18); -037135 (+20, +7) and OGLE-BLG-ECL-666263 (+11, +1) are not shown. So four of your six, not six; by your own 50 rule also four.

**9. The second test can't see what it's meant to.** *Read* (`step2_draw.py`): the sure stars are of classes 2G-A, 2GE-A, 2G-X, 2GE-Z. *Computed*: 36% of the stars to solve are 2G-D and 12% are 1G, none of which are in it, and those are the hard ones for period against double. Being stars Gaia got right, they will also be the clean ones. An honest check outside the plane needs periods from somewhere else for stars Gaia has wrong: the Kepler field's binaries (you have the folder), or a ground survey's catalogue with its own readings (ASAS-SN, ATLAS; *memory*, not checked for overlap). Even 100 such stars would say more than the 1,500.

**10. Smaller.**
- *Read*: `snad.curve` takes every object within 1.5 arcsec as the same star and keeps no positions. In crowded fields a neighbour's object is joined in. Keep each object's distance; drop those away from the nearest by more than about 1 arcsec.
- *Memory, not checked*: ZTF's quality flag (`catflags`) isn't used. If SNAD passes flagged readings through, cloudy nights make faint outliers, which is what a dip search likes.
- *Read*: in `witness`, `((t * f0 % 1) * 2000).astype(int)` can give 2000 for a tiny negative product. Take the index modulo 2000.
- *Read*: `choose` treats four times and a quarter as kin, so the margin says nothing about them, and -556515 (four times OGLE) came through with margin 508. `settle` does refit the half, so score after it.

## Checked and found right

- **Time systems** (*derived*): Gaia's TCB against ZTF's UTC is 89 s in these years (69 s for TT - UTC, 20 s for TCB), plus at most 4 s heliocentric against barycentric. At 0.2 d that is 0.005 of a cycle against an eclipse sigma of 0.09. I took SNAD's `mjd` to be the release's heliocentric time (*memory*); your `snad.py same` check against the tiles would have caught a difference.
- **The grid** (*derived*): steps are 0.0135 f^(2/3) in phase over the span, 0.45 of the eclipse sigma at every period, so nothing is skipped at the short end. About 970,000 frequencies.
- **The range** (*computed*): OGLE's periods of the 600 run 0.24 to 52 d, 1% over 23 d. 0.2 d is safe. The 60 d end costs little but see point 2.
- **`group()`** (*read*): cuts the bright side only; eclipses are untouched. For a contact binary the "quiet scatter" is the variation itself, which widens errors evenly and costs confidence, not correctness (2% of stars have `chi` under 0.7).
- **`colours()`** (*read*): the +1 regulariser is small beside the sums for any star with a few readings in eclipse; the clip to 0.5 to 2 is sane.
- **Near-duplicate rivals** (*computed*): the best rival is within 5/span of a kin frequency in 5 of 350, one of them costing a right star its margin. Not worth a change.
- **The null's harmonics** (*computed*): for periods over 11 d the 200 null frequencies reach the double. No loss shows: 8 of 8 right stars between 11 and 25 d get a yes.
- **Daily aliases** (*computed*): 0 of 74 pass. This is the witness's real strength and the design is right about it.
- **The bar out of sample** (*computed*): on the 45 stars fetched after it was set, 33 of 36 right answers get a yes, and no wrong answer of the ordinary kind does.

## Could not check

- Anything outside the plane: all numbers are from the OGLE fields. Blends should be rarer there; ZTF's readings fewer.
- The odds function, since it isn't written.
- Whether OGLE's star is always Gaia's star (the match radius); for the count it doesn't matter, for the wording "OGLE's mistake" it does.
- -014238 stays open. Gaia alone, fitted freely, can't judge any of these: with 45 to 120 G readings a free two-dip fit does as well at meaningless periods (`c_judge.py`, null columns).
- SNAD's time stamp and flags, without a request.
