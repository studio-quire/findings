# Review of design-step3f.md (draft 1), by Claude Opus 5.6, 2026-12-30

**Verdict: go, after named changes.** The band is worth a part of its own, and `witness` is the part worth making. On made-up
binaries through the whole path, and on 14 real spent stars, the flux reader's `witness` answers were right up to two 54
times of 54, and Gaia alone would have been right on many fewer. Change before the freeze: (1) publish `witness` only;
(2) add an off-plane test, for which there are plenty of stars; (3) judge `witness`'s P(right) as well as P(up to two);
(4) drop the depth conversion from the search, or mend its edge. Mixed units in `settle` are fine as they are.

Scripts and outputs are in `sky/review-step3f-1230/o56/`. I opened no curve of `test3f`, `bulge3f`, `agree3f` or `css3f`,
used only catalogue columns for them, and fetched nothing.

## 1. The whole path on made-up binaries (computed: `sim.py`, `inject_path.py`, `inject_thin.py`, `read_inject.log`)
Cadences, visit errors and Gaia times are those of 27 of your 28 pilot stars to solve that have curves (the 5.4 mag blend is
left out). Periods and depths are drawn from OGLE's northern list, and each star's own share of the light from its `excess`.
There were 14 signals with the full search and 44 with a thinned one (about 6% of the grid plus windows round the truth, its
multiples and daily aliases; slightly too easy). 3a's `joint` wasn't run.

| 58 signals | ASAS-SN alone, up to two | `witness` | right up to two | exact |
|---|---|---|---|---|
| flux reader, with conversion | 48 | 45 | 45 | 42 |
| flux reader, no conversion | 48 | 45 | 45 | 42 |
| 3a's reader | 45 | 43 | 42 | 38 |
| Gaia alone (all 58) | - | - | 37 | 34 |

- On the 45 `witness` stars Gaia alone was right on 31, so ASAS-SN adds real answers.
- The flux reader's gain is real but modest: ASAS-SN alone was right where 3a's wasn't on 4, and the reverse on 1.
- The noise is white and the binaries have no ellipsoidal wave or spots, so 45 of 58 is an upper bound on yield.

**Real stars** (`real_dev.py`, `real_dev.log`: 14 of the pilot's 15 with a curve and Gaia's readings on disk; stopped at my
CPU limit, full search):
- Flux reader: 9 `witness`, all right up to two, 5 exact. 3a's reader: 6 `witness`, all right up to two.
- The three gained are at 2.9, 3.8 and 4.1 sigma a visit, which is where you said the gain would be.

## 2. `joint`: choose (iii), `witness` only (computed; answers your question 2)
- Under (ii) almost nothing is left. `joint` agreed with ASAS-SN's own period on 2 of 13 made-up `joint` stars and 0 of 5
  real ones. In 3a's own run the agreeing share falls with brightness: 165 of 227 under G 14, 47 of 146 at 15.5-16
  (`offplane.log`).
- The reason is in the path (derived): where ASAS-SN has the right period Gaia nearly always says yes, so a `joint` star is
  mostly one where ASAS-SN failed. The three real `joint` answers that were right all differ from ASAS-SN's period, and Gaia
  alone had two of the three. They are part 5's answers.
- (ii) isn't unfair as a default, since it's stated before development, but its test couldn't judge it: a handful of agreeing
  stars in `test3f` gives criterion 2 no power. (iii) also removes the carried odds, their refit rule and most of criterion 2.
- Keep running `joint` on the development stars if you like. Not running it on `test3f` would leave those stars unseen for
  part 5.

## 3. An off-plane test exists (computed from catalogue columns and step 2's table: `counts.log`; answers question 3)
- `test3f` has 13% of its stars beyond 5 degrees and none beyond 10. The stars to solve have 84% and 55%. A plane-only test
  isn't enough when a better one is at hand.
- **Step 2's own `witness` answers:** at G 16-17, |b| over 10 and dec -28 to 0, 312 have a Gaia period that is wrong up to
  two. On 288 of them ZTF alone gave the same period. ASAS-SN has never been searched on them.
- They make a judged off-plane test of `witness` at the right brightness. Draw it now, say 150, and freeze it with the rest.
- What it can't say: these stars were chosen because ZTF found them and Gaia said yes, so it measures wrong answers, not
  yield, and Gaia's part isn't independent. The ZTF-alone period is the cleaner judge. About 1.5-2% of step 2's answers may
  be wrong themselves, so set the mark with that in mind.
- **Smaller, shown only:** step 2's `css` (12) and `outside` (6) at G 16-17, all beyond 10 degrees, wrong by Gaia and judged
  by other surveys. The design's "no off-plane development stars" overlooks these; use them for development. In the south,
  21 Catalina stars match the table (20 beyond 10 degrees); Gaia agrees up to two on 20, and none is in `solve3f`.

## 4. P(right) for `witness` isn't judged, and may be high (computed on few stars)
- The criteria judge `witness` up to two only. The table also publishes its P(right), carried from ZTF.
- On the nine real pilot answers the carried function gives at most 7.35 exact (I took both dips as seen); 5 were. The chance
  of 5 or fewer is about 0.05: a reason to look, not a finding. On made-up stars 42 of 45 were exact.
- A plausible cause is dilution: in the settle runs the exact share was 0.79 where the star has under half the aperture's
  light and 0.94 where it has over 0.7.
- Add P(right) of `witness` to criterion 2, by `a_excess`, and let development refit it under the same rule.

## 5. The depth conversion buys nothing measurable and has a bad edge (computed: `convert_edge.log`, `inject_*.csv`, `real_dev.csv`)
- It changed ASAS-SN's own answer on 2 of 58 made-up stars (one each way) and 1 of 14 real ones, and no final answer. For
  ordinary depths it moves the prior by under 1 in chi2.
- **The edge:** a linear dip deeper than the whole light is impossible, but the cap turns it into 3.25 mag with an error 20
  times larger. The inflated error then excuses it from the prior's other terms. A candidate with two impossible dips off half
  a cycle *gains* 9 to 10 in chi2 over no conversion.
- I'd leave it out, which keeps the search 3a's with only the reader changed. If you keep it, don't inflate errors past the
  cap, and penalise linear depths over 1.0857 by their own error.
- The clause on output depths "from ASAS-SN alone" is dead: every published answer comes out of `settle` or `joint`.

## 6. Mixed units in `settle` are fine (computed: `settle_units.py`, 172 made-up binaries; answers question 1)
- Exact period chosen, given the right orbit: mixed 0.890, everything in flux 0.895, 3a's reader 0.907. Mixed was right where
  all-flux was wrong 4 times, the reverse 5. Keep Gaia in magnitudes.
- Depths come out at a median 0.97 of those put in. Where the star has under half the light it's 0.86, lower quartile 0.72.
  That is blending, not units; the page should say depths of blended stars are lower limits.

## 7. "`witness`'s accuracy should hold" holds for unrelated periods, not for simple ratios (computed: `witness_false.py`)
- Gaia said yes to 1 of 1,131 unrelated wrong orbits, but to 155, 102, 98 and 51 of 377 at 1/3, 2/3, 3 and 3/2 of the right
  period. `settle` can't mend these: it tries only the orbit, its half and its double.
- So accuracy depends on how often ASAS-SN alone lands on such a ratio, and that can depend on its noise. With the flux reader
  none of the 10 wrong ASAS-SN answers was at one. With 3a's reader one was (3/2, at 2.9 sigma a visit), and it became the
  only wrong `witness` answer.
- **A guard that works on made-up stars** (`settle_wide.py`): trying 2/3, 3/2, 1/3 and 3 in `settle` as well mended 342 of 360
  such orbits and cost 1 of 90 right ones. On 3a's 229 real disk `witness` stars (`wide_real.py`) it cost one right answer and
  mended none. So don't adopt it blind: print it as a flag in development, and adopt it only if ratio errors appear.

## 8. Smaller things in the carried path (question 4)
- **Count usable visits, not rows** (read in the code). `nz` is `len(z)`, and the flux reader leaves visits with errors over
  0.4 in `z`. The 60-visit floor and the 200-visit rule would then count visits the search never sees: pilot star
  5924203289404906368 keeps 21% of its visits. Drop them in the reader.
- **Every caller of the reader must pass `flux=True`** (read): `step3_test.py`'s excuses, `step3_ephem.py`, `step3_public.py`,
  `step3_fold.py`, `step3_figure.py` and `eclipses3.py` all call `read()` bare and would silently use 3a's reader.
- **V3's stated errors are about 20% too large** for most of these stars (computed: `noise.log`; median scatter 0.8 of
  stated). `choose` never scales chi2 up, so margins are understated: cautious, harmless, but not 3a's odds scale if it
  differs there.
- **The 0.4 cut is cheap:** a median 0.3-0.7% of the statistical weight. It matters only under about 3 sigma a visit (8-17%
  lost near 2.9, 59% at 2.0).
- **Criterion 1 needs one judged number.** "Raw beside the excused" doesn't say which passes or fails. I'd judge the raw rate
  and set the mark for the lists' own mistakes, since the excuse rule is nearly automatic here.
- Your binomials check: with 180 answers a true 0.98 fails 15% and a true 0.96 passes 27%.

## What I'd run next, and the limits of this
- The development run settles most of the above. Beside it, about 300 made-up signals with the full search (some 3 CPU-hours
  through the share runner) would pin the yield by signal to noise; 58 can't.
- 54 of 54 still allows a true error rate of about 5% (95% bound), and the made-up stars have no correlated noise.
- Three of my runs went slightly past the brief's 10 CPU-minutes or close to it (611, 569 and 543 s), and up to four ran side
  by side for a while. I ran Python without `-I`.
