# Review: the design after part 5's failed test, before its freeze

Claude Fable 5.2 (claude-fable-5-2), 2026-12-31, for Rowen. Written apart from Opus 5.6 (I did not read the other
review of either round). Scripts and outputs: `sky/review-step3g-after-1231/fable/` (`a_checks`, `b_sim`,
`c_harmonics`, each `.py` with its `.txt`; `b_sim.json`). I read no fresh star's readings or answers and none of the
target's; only catalogue columns, development's spent rows and the seen pools. Nothing committed.

## Verdict

**Freeze after changes.** The shape refit is the right thing for the table to carry: `plane` held, the three shape
terms linear and the same in every sky, nothing else in the rows that I can find still bending it. The fresh test is
an honest test of the new top group, and judging the top per sky while showing the middle is right. Before the
freeze I'd change four things, the first a must:

1. **The false-failure simulation's stand-ins are wrong in mix.** The fresh pools hold far fewer stars whose DR4
   period is 3/2 of OGLE's (disk 8% against the pool's 35%, Clouds 3% against 10%), and those stars make most of the
   top group. Expect about 300 answers over 0.9 in fresh_disk and 130 in fresh_clouds, not 531 and 152, and only
   about 110 and 23 of them at the ratio. Matched on relation the "any" rates are about 5%, 11% and 22% at 0, 1 and
   2% truth error, not 3.2, 6.8 and 14.7%.
2. **Add the support flag** you proposed. It is the same size in every sky and development carries it. Reprint the
   held-out top group by pool after adding it, because in the Clouds it lifts answers that are found 0.78.
3. **Add a third fresh sky: OGLE's bulge at dec -28 and south** (1,342 stars at p_binary 0.8-0.9). Both fresh skies
   as drawn are skies whose pools are in the fit, so the test says nothing about a sky the odds haven't been
   levelled on, and that was the failure.
4. **An at-ratio term for found periods over 8 d.** Under the shape refit those answers are still said 0.89 and
   found 0.81 (57, development and pools).

Smaller: a guard against NaN odds in the scorer, and the page's reading of the middle fixed before the result.

## Findings

**1. The shape refit's form holds up.** *Computed, `a_checks.py` sections 1-3.* In sample on its DR4-wrong rows the
refit's f is within 2-3 points of found in every band of `ng`, sigma1, G and found period, on development and on
the pools, and for off-centre and impossible both ways. Added over it: log sigma1 squared +0.04 +- 0.07, log sigma1
x log ng -0.31 +- 0.25, width in days +0.09 +- 0.05. So the width is a line in log sigma1 and needs no interaction.
The jump in log ng (+0.34 to +1.31) is not an artefact: it is nearly the width's coefficient (+1.68), so the pair
reads as the number of readings inside the eclipse, and the offset by `ng` band is the same inside each pool (disk
+0.43 to +0.67 in all four bands, edges -0.24 to -0.37) and on development. at_ratio falling to +2.81 is the width
and the cap taking part of its work; at-ratio answers are still said 0.959 and found 0.977 on the pools. No NaN in
any column the shape terms read, on 2,923 pool answers and 2,856 development rows; 3 pool rows sit past the sigma1
clip.

**2. What the refit does not mend, restated under its own odds.** *Computed, `a_checks.py` section 2.* By pool, in
sample: disk +0.61 +- 0.10, Clouds -0.34 +- 0.09, edges -0.27 +- 0.17. The spread between skies is as wide as
before the shape terms. The edges' number is the best guide to the target and the page should print it as that.

**3. Two small leftovers in the form.** *Computed, `a_checks.py` section 3, `b_sim.py` section 2.*
- **At the ratio over 8 d:** development 22 answers, said 0.871, found 0.818; pools 35, said 0.905, found 0.800;
  a term over the refit's f of about -1.1 +- 0.4 on the 57 together (-0.77 +- 0.70 and -1.26 +- 0.50 apart). It was
  on the page's list from development before the test and the test repeated it. I'd add the interaction; it sits
  exactly where the page makes its claim. If not added, the page's sentence stays, with both numbers.
- **`ng` past the clip at 150:** 43 rows, found 0.69-0.77 where 0.60-0.63 is said (term +1.23 +- 0.49). With log
  ng's coefficient now four times larger the clip costs more than it did. It errs low and touches about 1% of the
  target, so leaving it is defensible; say so on the page or lift the clip.

**4. The support flag: add it.** *Computed, `c_harmonics.py`; your numbers read from `harmonics_dev.txt`.* Over the
shape refit's f, with each sky's level free, the flag's term is +1.31 +- 0.29 (development off OGLE's sky), +1.26
+- 0.15 (development, OGLE's), +1.00 +- 0.20 (Clouds), +1.15 +- 0.22 (disk), +0.86 +- 0.36 (edges): one effect
everywhere. By the size of half + double the gap runs +0.05 (none), 0.00, 0.00, -0.04, -0.08, -0.10, so the cut at
1e-3 is a fair place for a step and your continuous form gains no more; keep the flag. It means something plain:
the search found the same orbit at a neighbouring multiple. Three things to check when it goes in:
- **The Clouds' top.** Answers the flag would lift past 0.9 (shape f 0.70-0.90 with support, 297) are found 0.896
  overall but **0.776 of 58 in the Clouds** (disk 0.971, development 0.91). That is the sky offset reaching the top
  group. Reprint the top by pool, held out both ways, and redo the simulation with the flag in.
- **P(right).** With support only at double the period, half of the answers right up to two are exactly right
  (0.505, against 0.868 with no support). The frozen share model reads `share`, so it should follow, but the top
  group will now hold more such answers: look at (3) by pool in the new `shape.txt`.
- **h.** Agreeing answers carry support less often (26% against 39%), so h must be refitted on the new f, as the
  code already does.

**5. The simulation's stand-ins.** *Computed, `b_sim.py` section 1, `a_checks.py` section 5.* Fresh_disk: 95 stars
at 3/2 of 1,369 (pool_disk 474 of 1,646). Fresh_clouds: 21 of 732 (112 of 1,387). In the pools under the shape
refit a 3/2 star gives a top answer 77-94% of the time and an "other" star 16-23%, so scaling by size overstates the
top. Drawing each fresh star's stand-in from its pool by relation: fresh_disk about 316 over 0.9 (118 at the
ratio), fresh_clouds about 131 (24). False failures, either criterion: disk 1.4%, 3.3%, 7.2%; Clouds 3.5%, 6.7%,
13.3% at 0, 1, 2% truth error; restricting stand-ins to the pools' lowest p_binary band changes little (296 and
130). Two consequences for the design's text: the fresh test is mostly a test of the top group **off** the ratio,
which is the part the shape terms made, and it says almost nothing about at-ratio answers in the Clouds; and (1')
in either sky fails only below about 0.903 found.

**6. Both fresh skies are fitted skies; there is one that isn't.** *Computed, `a_checks.py` section 4, `b_sim.py`
section 3.* The disk and Clouds pools are in the shape refit, so its level is already set on those skies and the
fresh test there checks new stars, a lower p_binary and the shape terms, not a new sky. Left undrawn at p_binary
0.8-0.9 are 4,627 unseen stars in OGLE's sky. Of them **1,342 are in OGLE's bulge lists at dec -28 and south**
(1,064 at G 17 and fainter; median G 18.4; p_other 0.906; 4% at 3/2). No development fitting row lies south of -28
(0 of 2,229), and the only fitted answers there are 109 of the edge pool's. I'd draw it as a third fresh sky,
judged as the other two, and redo the simulation for three. If ESA's time is the limit, a seeded half still gives
about 100 answers over 0.9. Its shown middle offset would be the first reading of the refit in a sky it wasn't
levelled on. The edge pool's kind has only 38 stars in this band, too few to judge; not worth drawing.

**7. Judging only the top, showing the middle: right, with the reading fixed first.** *Judgement.* A judged middle
would fail in the Clouds for a reason already published. But the shown offsets will be read, so fix now what they
are read against: each fresh sky's middle offset beside its pool's under the same odds (in sample, disk +0.61,
Clouds -0.34), and the page's sentence either way. If the signs repeat, a sky's offset is a lasting property and
the middle is off by about half a logit by sky. If they don't, it moves even within a sky. The p_binary lean is
noted in the design and is small in the top group: the pools' top holds at 0.95 in every p_binary band of the
Clouds (`a_checks.py` section 4).

**8. Is p_binary 0.8-0.9 good enough?** *Computed, `a_checks.py` sections 4-5.* Yes, as a near test, and I know no
better truth. Step 1's p_other behaves there as in the pools (DR4 within two 0.159 against 0.133 expected in the
disk, 0.116 against 0.112 in the Clouds). What differs is the relation mix (finding 5) and fresh_clouds being
fainter (median G 19.0 against 18.7). The page should say the test stars are one band lower in p_binary and hold a
third to a quarter as many 3/2 stars as the pools.

**9. Code.** *Read; not run.*
- `step3g_fresh_test.py`: the order is right (frozen odds kept as `*_frozen`, then the shape refit's written over,
  then the recipe's). A `joint` row with a NaN in sigma1, gap or a depth would get NaN odds and drop silently out
  of the top group and the fifths. The pools had none, but add an assert that every answer's p_two and p_right are
  finite before judging.
- `step3g_fresh_job.py`: setting `J.ESA_DONE` works, since `waiting` reads the module's global when called.
- The dry run stubbed the excuses, so `T.excuses`' worker pool has never run with `step3g_fresh_test` as the main
  module. It should work (the worker lives in `step3g_test`), but a run of it on a handful of seen pool stars from
  that entry point would settle it before the freeze.
- `step3g_fresh_sim.py`: beyond finding 5, it is sound; right is drawn as a subset of up to two.
- `step3g_fresh_freeze.py`: the list covers what the scorer reads. If a third sky or the flag is added, its pool
  files and the new odds file must be in `DATA`, and `SKIES`/`SIZE` in three scripts.

**10. The page list.** *Judgement.* Add: the fresh skies are the pools' own skies (unless the southern bulge is
drawn, then which one isn't); the fresh top group is mostly off the ratio, with the counts; the edges' offset under
the shape refit as the guide to the target; the terms chosen after the test, each with development's own gain. Keep
the at-ratio-over-8-d sentence unless the term goes in. Strike nothing.

**11. The plan if it fails.** *Judgement.* Right as written. One addition: say beforehand that a failure of (3')
alone, with (1') holding, is a failure of the frozen share model and is worded so, since the page offers the period
up to two and the exact period with different odds.
