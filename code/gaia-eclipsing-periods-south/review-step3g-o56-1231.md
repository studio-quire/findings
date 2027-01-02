# Review of design-step3g.md (draft 2), by Claude Opus 5.6, 2026-12-31

**Verdict: go after changes.** The numbers reproduce, the mixture is sound, and judging whole pools is right. But f leaves out
the strongest evidence available, whether the answer stands at 2/3, 1/3 or 4/3 of DR4's own period, and it is badly off at
found periods of 0.5-1 d. Both show on development and can be mended before the freeze. As frozen, the test would probably pass
anyway, because the disk pool happens to be rich in the first kind. It also can't see trouble at G over 19.5.

Everything below is computed on development's rows or catalogue columns unless marked "read". My code rebuilds the rows,
regressions and odds from the raw search columns and imports nothing from `step3g_*.py`, except `imports.py`, which imports the
scorer to list its modules. Files are in `sky/review-step3g-1231/o56/`. I searched no pool star, opened no OGLE readings and
didn't open `gaia-restg.parquet`. I did tabulate `ogle_relation` in the pools beyond the agreeing share (finding 1): add that to
"Seen before the freeze".

## 1. An answer at 2/3, 1/3 or 4/3 of DR4's period is nearly always right, and f doesn't know it (`ratio.py`, `flagged.py`)
"At" means within a quarter of a cycle over 1,900 days, as `rel` has it.

| development, DR4 wrong | n | f says | found up to two |
|---|---|---|---|
| OGLE's sky, at such a ratio | 339 | 0.705 | **0.985** |
| off it, at such a ratio | 106 | 0.625 | **0.943** |
| OGLE's sky, no simple ratio | 1,847 | 0.408 | **0.355** |
| off it, no simple ratio | 510 | 0.314 | **0.249** |

- It holds in every band of f (0.83 even where f is under 0.3) and of G (31 of 31 at G 19-19.5). Chance would put 0.05% of
  answers there. Of the 122 agreeing answers one is there, and it's wrong. The inverse ratios (3/2, 3, 3/4 of DR4's) carry no
  such news (0.46 found in OGLE's sky), nor much do 4 and 1/4.
- **Gain:** one flag betters f's ten-fold log-loss by 0.067 +- 0.006; (B) beat (A) by 0.015. Answers said 0.9 or more go from
  245 (0.944 said, 0.947 found) to 488 (0.963, 0.982). That is twice as many periods to offer.
- **Without it the page misleads:** about five answers in six are at no such ratio, and they are said 5-6 points too high.
- **It also bends the test.** Where OGLE has DR4 at 3/2 of its period, f says 0.616 and 0.806 is found; where the relation is
  `other`, 0.415 and 0.370. The 3/2 share of DR4-wrong stars is 17% on development's OGLE rows, 35% in the disk pool, 10% in
  the Clouds, 8% at the edges. From that mix alone I expect found less said of +5 points in the disk, -1 in the Clouds and -2 at
  the edges. The disk is half the count, so it can hide a shortfall in the two pools nearest the target. With the flag all
  three come within 1 point.

**Do:** add the flag to `X_f`, refit f, h and `sim.json`, and print "at the ratio / not" as a shown split.

## 2. f is far too high at found periods of 0.5-1 d (`period.py`, `middle.py`)
- OGLE's sky: said about 0.47, found 0.22 at 0.5-0.6 d (54), 0.26 at 0.6-0.8 (100), 0.42 at 0.8-1 (102). Off it: said about
  0.41, found 0.18 (49). The `period < .5` step ends too early. The reading never tabulated found period.
- A second flag for 0.5-1 d betters the log-loss by a further 0.010, with or without the first. A smooth log-period term does a
  little better still in log-loss (0.083 in all against 0.077) but worse in the replay's fifths (next line).
- **Don't add the ratio flag alone.** I replayed the test on development's real outcomes, with each pool's own mix of relations.
  Criterion (2) failed in 12% of replays with the frozen f, 49% with the ratio flag alone, 13% with both flags, 29% with the
  flag and smooth terms. The replay takes development's sampling noise for truth, so compare the rates; don't quote them.
- These forms were tried on the same rows they are scored on, though each gain is held out. I'd take the two flags and stop.

## 3. The test can't see a failure at G over 19.5, 35% of the target (`pools.py`)
- About 380 answers there, some 13% of those judged. If the true rate there were 0.8 of f (about 11 points overstated), the pooled
  criteria would fail in 28% of runs; at 0.7 of f, 57%.
- A criterion of its own (all answers at G over 19.5, same 5 points and 2 SE) catches 0.9 of f in 73% and 0.8 in all runs, and
  fails falsely in 0.7% at 1% truth error.
- **Do:** judge that band by itself, and the Clouds with the edges by themselves (finding 1). If you'd rather not judge them,
  the page can't claim the odds were tested there.
- Extrapolating in G looks safe as far as it can be tried: fitted under G 18.1 and judged past 18.8, f runs under, not over
  (0.48 said with the cap at the fit's edge, 0.51 without, 0.54 found).

## 4. "Step 1's p_other is calibrated in all three pools" is too strong (`pools.py`, `more.py`)
- Agreeing stars found against expected: disk 296/281, Clouds 235/221, edge **74/57 (+2.6 SE)**. Under p_other 0.9, all pools:
  **552/493 (+3.3 SE)**. The edge pool is the rest's own stars, so it is the best guide to the target.
- The effect is small: moving step 1's odds by 0.4 in logit takes P from 0.570 to 0.523 at p 0.55, f 0.7, and from 0.942 to
  0.938 at p 0.86, f 0.95. Reword it, and leave the odds alone: correcting p from the pools would tune them on the test.

## 5. The rest of the mixture holds (`dev.py`)
- Reproduced: 3,425 answers, 2,856 fitting rows, (A) less (B) 0.0149 +- 0.0033 star by star (0.0151 in OGLE's sky, 0.0140 +-
  0.0091 off it), f's coefficients to three places, a 0.592, w 0.043, r 4 of 122, h -0.303 + 0.790 max(0, logit f).
- The hinge beats a flat h by 0.0057 +- 0.0023. Its place isn't pinned (a hinge at logit f = -1 does as well). Bootstrapped,
  P at p 0.86, f 0.95 is 0.933-0.947; at p 0.55, f 0.95 it is 0.869-0.935.
- f and p_other are uncorrelated within each kind (-0.02, 0.01), as the formula needs.
- a rises with G (0.53 under 16, 0.71 at 19-19.5) and with `ng`. For the target that makes the odds slightly low, the safe way.
- **w depends on p_other:** 0.065, 0.070, 0.033, 0.019 over your four bands. That hardly moves the odds, but it does move
  P(DR4's period right) for set-apart stars: 0.17 becomes 0.32 at p 0.985, 0.78 becomes 0.68 at 0.8. Use w by band before any
  table carries that column. It means right *up to two*; say so.

## 6. Fitting, simulation and scoring
- The mixture is used the same way in all three, and the simulation's criteria match the scorer's.
- **The simulation draws f by G band but not by `ng`.** The pools have more transits than development's OGLE rows (median
  `g_num_obs` 76, 72, 69 against 57). Drawing by both, I get about 530 answers at 0.9 or more, not 239, so the false-failure
  rates for (1) and (3) are lower than stated; (2) is about the same. The count matters for what you expect to see.
- On development's top group, found falls as `ng` rises: 1.000 (52) under 60, 0.958 (96) at 60-80, 0.907 (54, said 0.952) over
  80. Few stars, but watch it in the `ng` split.

## 7. The excuse rule is fair, and nearly idle
On 1,333 development misses the lead is over 50 once and over 0 three times (read from `dev-excuse.parquet`; I didn't refit). It
can't rescue a wrong method. The raw rate beside it is the right safeguard.

## 8. Bugs and the freeze (read, but for the import list)
- **`step3g_fold.py` will die on a star with OGLE-III readings only.** It calls `ogle_fold.curve`, which retries the 404 for
  some minutes and exits. Use `curve3g`.
- **Freeze list:** the prior in the search is built at run time from `labels.parquet`, `step2/known.parquet` and
  `step2/test.parquet`, none of them listed. Add them, `step2_draw.py` (`wanted`) and `flag_data.py` (used by `curve3g`), and
  `step3g_fold.py`. Ten more modules load at import and aren't frozen (`imports.txt`); only `flag_data` does any work here.
- **Agreeing flag:** the scorer's (OGLE's relation) and development's (0.2%) differ on 3, 9 and 4 pool stars, half of them at
  periods over 30 d. Harmless.
- Merges, columns, the one-row-a-star fix, ties in the fifths and the job's order: I found nothing wrong.

## 9. What the page must say, beyond your list
- **The odds are for a star that is an eclipsing binary.** The design never says so. The target's mean `p_binary` is 0.966.
- **The pools are stars OGLE could find and time.** In OGLE's own sky it lists 70-76% of stars chosen this way at G 17-19 and
  43% at G over 19.5. The unlisted have lower `p_binary` (0.937 against 0.951 at the faint end), and on development a lower
  `p_binary` goes with fewer right answers at the same f (log-loss 0.0086 +- 0.0025). So a pass is a pass for OGLE-like stars.
- It must not say the faint north or G over 19.5 was tested unless finding 3 is taken up.

## Not done
I didn't check the top-group misses by eye, refit any OGLE readings, or look for further features past the two above.
