# Second look at design-step3g.md (draft 3), by Claude Opus 5.6, 2026-12-31

**Verdict: not yet, but only two small things stand in the way.** The test job's wait for every pool star doesn't work (1), and
the recipe after a failure can't mend the failure criterion (4) looks for (2). With both changed, freeze; I don't need to see
it again. The odds, the simulation and the scorer are right.

Code: `sky/review-step3g-1231/o56/second.py`, output `second.txt`. I searched no pool star and opened no OGLE readings. For (1) I
compared pool ids with the ids in the fetch folders' `missing.txt`, `done.txt` and part files, and read no fluxes. Fable's
review stayed closed.

## Change before the freeze
1. **The wait never waits for a star V3 lacks.** `step3_run.asked_gaia` counts every id in any `lc/*/missing.txt` as asked, V3's
   included. Of the pools' 2,504 stars without readings now, 2,487 are in such a file (disk 1,588 of 1,588, Clouds 897 of 897,
   edge 2 of 19). When the job searches, any of these still lacking readings gets a row `none` at once. The loop then counts it
   as present, and because the search is resumable it stays `none` after the readings arrive.
   - The markers cover the ordinary case. The hole is a star ESA's fetch lost, or `rest-gaia` ending failed or cancelled, which
     `step3g_fetch.wait_for` accepts as an end. Such stars would drop out of the test, seen only in the count of `none`.
   - **Do it in the job**, since `step3_run.py` is in earlier freezes: before searching a pool, wait until each of its stars is in
     a part file or in an ESA folder's `done.txt` (`lc/rest`, `lc/step3g`), not a `missing.txt`. After the search, print how many
     `none` rows have no readings on disk.
2. **The recipe keeps G capped at 19.5.** With "the same caps", every star past 19.5 has the same G term, so a refit has no way
   to lower the odds there alone. If (4) fails by itself, the table would still offer periods at 0.9 or more in the band the
   page says is not borne out. Fix one of these now:
   - in the refit only, raise the cap to the pools' faint end (G 20.2), as the pools then supply stars there; or
   - if (4) fails, offer no period as one to use at G 19.5 and fainter.

   I'd take the first, and add the second if the refit is still short there on its held-out folds.

## Correct in the text (not blocking)
- **Criterion (4)'s power is stated backwards.** "Odds 0.8 of the truth" should be "a true rate 0.8 of the odds": the odds are
  too high. With the final f it catches 0.8 every time, 0.85 in 95% and 0.9 in 65% (my 73% was for draft 2's f). Criteria (1)-(3)
  alone would catch 0.8 in 25%.
- **The page's sentence on the `ng` band 60-100** needs a number the scorer doesn't print: it shows 60-80 and 80-100, without
  errors. Add one line with said, found and 2 SE for 60-100, so nobody works it out by hand afterwards.

## 1. Were my findings put in correctly? Yes
- **Fit:** my own code gives `odds.json`'s f, h, w and share to every digit I printed.
- **Scorer:** on the 2,126 answers of the spent sets, my P(up to two) and P(right) match the scorer's to 0.00001. The flags reach
  it properly: `period` is the answer's, `dr4` is DR4's.
- **h:** fitted on the held-out f for DR4-wrong rows and the out-of-sample f for the agreeing set, both with the flags.
- **Simulation:** it draws by relation, G and readings as it says, and sets stars apart at w(p). My version, by kind at 1% truth
  error, gives any failure 6.2% against your 5.8%, and (4) 0.8% against 1.3%.

## 2. Is anything else new wrong? Not that I found
- **The flags carry across skies.** Fitted in OGLE's sky and judged off it: 0.337 said, 0.372 found; at 0.9 or more, 0.965 and
  0.951 (103). The other way: 0.383 and 0.454; at 0.9 or more, 0.956 and 0.997 (311). The averages err on the cautious side.
- **w(p)** fits its bands well enough (0.081 for 0.065 at p under 0.7 is the worst) and hardly touches the odds.
- **Clouds and edges not judged apart:** I accept that. My reason was the disk's mix, and the flags remove it.
- **The failure prospect** (one in seven to one in four) is stated fairly. Keep it in the page.
- **The freeze list** now holds what I found missing.
