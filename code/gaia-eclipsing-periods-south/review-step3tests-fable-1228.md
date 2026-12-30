# Step 3a's tests, read: Fable's review

Claude Fable 5.2, 2026-12-28, for Rowen, on `review-step3tests-brief-1228.md`. My code, outputs and folds are in
`sky/review-step3tests-1228/fable/` (`recompute.py`, `lists.py`, `more.py`, `refit.py`, `dbl.py`, `folds.py`, `look.py`,
their `.txt`, `folds/*.png`). I did not read Opus 5.6's review. Nothing was rerun or rescored, Gaia alone was not run.

## What I'd want changed in what's said (design, "The tests' outcomes, as they came")

1. **The false-failure rates beside (2) and (3) are wrong for the stars that were there**, as you half say. Redrawn on
   these very stars at their stated odds (20,000 draws, `more.py`): test3 fails 14.7% of the time on P(up to two) and
   **24.9%** with P(right) judged (printed: 11.7 and 19.7); tess3 fails **28.1%** (printed: 9.8); the bright line 19.7%.
   tess3's is high because 11 of its 16 `joint` stars sit at the 0.97 cap and fall into thirds of five: one miss in
   five capped stars fails a third.
2. **(3)'s two failing lines aren't the same kind.** The third third (4 of 5 at the cap) is that artefact: the capped
   stars as a whole are 10 of 11 on tess3, 21 of 22 over both sets, 31 of 32 over the four sets outside the bulge,
   which holds. The first third is real: the five stars under the cap were right once (said 0.70; chance of one or
   none 2%). Three of the four misses are stars at G 8.6-9.6 with 63, 70 and 128 ASAS-SN visits (below).
3. **(2)'s failure is the real one and is wider than one third of nine stars.** `joint`'s P(right) is short in every
   set outside the bulge: test3 17 of 29 (said 0.72), tess3 10 of 16 (0.79), agree3 7 of 13 (0.75), css3 under G 16
   1 of 2; together 35 of 60 against 0.75 said (chance of so few 0.0006). It is all below the cap: at the cap 27 of 32
   right (said 0.87), below it 8 of 28 (said 0.62). The outcome text gives only P(up to two) for the pooled `joint`
   (0.85 and 0.76); P(right), 0.75 and 0.60 on the two judged sets, belongs beside it.
4. **css3's kept miss isn't ours**, and the text can say why: in 3,843 ASAS-SN visits the eclipses of
   4733041217025519872 come every 3.484 d and not halfway between (at 3.48417 d one dip, +0.068 +- 0.005 mag at phase
   0.65, nothing at 0.15), so Catalina's 1.742 d is half the eclipse spacing and ours (6.968, two equal dips) is the
   orbit or twice it. The rule didn't excuse it because twice Catalina's fits as well as ours, which is the rule
   working as written. And **css3's excused star is borne out by TESS**: 5058158181065105024 is also in tess3, where
   TESS's period is ours (6.598). So css3 under G 16 is 22 of 24 raw with both misses Catalina's.
5. Worth adding: **every excuse checks out by the fold** (below), and the 17 withdrawn answers with no ASAS-SN answer
   (the four sets) were right 7 times against 0.42 said: on the test stars step 2's `joint` odds on Gaia-alone answers
   were not high.

## 1. The verdicts, recomputed

From `run-SET.parquet` and `SET.parquet` with my own words, odds, latitude and `answer3` (`recompute.py`; excuses
taken from the scorer's column and checked by folds instead): **no difference from the scorer in any star**: which
rows are 3a's, every word, every `p_two` and `p_right` to the last digit, in all five sets. Every count in the logs
and in the design's outcome section is reproduced: (1) 491 of 491 kept, raw 491 of 499; (2) fails on `joint`'s second
third, P(right) 5 of 9 against 0.861 (z -2.67), all P(up to two) lines hold; (3) fails on the first third (2 of 6,
0.744) and the third (4 of 5, 0.970); the bright line 59 of 59 (raw 59 of 60) and `joint` 7 of 10; agree3, css3 and
bulge3 as written. The frozen files are the frozen ones (the two that `sha256sum` flags differ by CRLF only; their git
blobs match), and all 1,040 test curves are of release 85548276addd484b.

Where the scorer applies draft 4 in a way worth knowing:
- **Thirds are cut by rank with ties broken by row order**, so capped stars are dealt between thirds arbitrarily (in
  tess3 one capped star is in the "first third"). Draft 4 says nothing else, so it isn't a departure, but the thirds'
  lines can't be read as "low, middle, high" when two thirds of `joint` are at the cap.
- The `FALSE` notes are the development-sized simulation (point 1 above).
- Two stars are in both tess3 and css3 (5058158181065105024, 6678419990592430080): any pooled count over the sets
  counts them twice (649 `witness` answers, 647 stars).
- tess3's 6144917776062625536 is 0.9% from half of TESS's period, outside the 0.5% tolerance: by the fold it is a real
  miss (Gaia's readings fold cleanly at TESS's 7.796 and not at ours).

## 2. The excused and the confident wrong answers, folded

Method: all three telescopes folded on one time origin at the found and the listed period (`folds/`), a phase-binned
chi2 of my own, and for the doubtful ones the phases of the faint readings and the mean level in the windows where
each hypothesis puts eclipses (`look.py`).

**Excused (test3 7, tess3 1, css3 1, bulge3 1): all ten are the other survey's, by my reading.**

| star | found / listed | what the fold shows |
|---|---|---|
| 5621989427425398144 | 13.628 / 8.178 (5/3) | two dips at phases 0.08 and 0.40 in ASAS-SN, Gaia and OGLE alike at ours; at OGLE's the three disagree in phase |
| 5850575008655194752 | 31.904 / 21.267 (3/2) | at ours one dip at 0.22 in all three; the phases where OGLE's period would put the other eclipses are flat (ASAS-SN +0.155 +- 0.018 at 0.225, -0.014 and -0.018 at 0.558 and 0.892; OGLE 25 readings at 0.56, all bright) |
| 5890668906315676416 | 9.373 / 11.717 (4/5) | two crisp dips in all three at ours |
| 5925728415112626688 | 3.820 / 4.173 | crisp in ASAS-SN at ours, nothing at OGLE's |
| 5931035444170387200 | 3.491 / 2.793 (5/4) | the same |
| 5968758451169281664 | 17.846 / 7.138 (5/2) | the weakest: ASAS-SN is noise-bound (G 15.85). Dips at 0.13 and 0.93, a fifth of a cycle apart, so OGLE's period stacks them too; but of the five phases OGLE's would fill, only those two are faint (ASAS-SN +0.146 +- 0.030 and +0.095 +- 0.038, the other three -0.06 to 0.00; Gaia and OGLE the same on a few readings each). Ours, fairly surely |
| 5992350264184078464 | 4.034 / 3.945 | crisp in ASAS-SN and Gaia at ours. The rule's reason ("own readings") is the doubtful part: OGLE's 89 readings fold at least as well at OGLE's period by my statistic. The other route would have excused it anyway |
| 952062548646693760 (tess3) | 16.981 / 20.829 | ASAS-SN's four faintest and Gaia's five fall together at phase 0.21 at ours and scatter at TESS's. Ours is also Gaia's own table period: tess3 is drawn where TESS and Gaia disagree, so it collects TESS's mistakes |
| 5058158181065105024 (css3) | 6.598 / 2.014 | TESS has 6.598 (the star is in tess3) |
| 6731432668852492672 (bulge3) | 2.454 / 10.549 | crisp in ASAS-SN at ours |

So the rule's ten calls are right, unlike development (7 of 10). The ratios are mostly small fractions (5/3, 3/2,
4/5, 5/4, 5/2), which is what a catalogue period fitted to a hundred-odd readings of a narrow-eclipse star looks like.

**Wrong, kept, with high odds: all ours but one.**
- css3 4733041217025519872 (`witness`): not ours (point 4).
- tess3 6144917776062625536 (`joint`, 0.97; crowding 73%, `a_excess` 1.04): ours. ASAS-SN holds nothing of the star
  (its own answer was 1.997 d), Gaia said no, and `joint` returned Gaia's own wrong table period (3.9336).
- test3 5328552623195955072 (`joint`, 0.945): ours. ASAS-SN alone had twice OGLE's period, crisp; Gaia said no to
  the doubled orbit and `joint` went to 1.283 d.
- tess3 1925168925213987968 (`joint`, 0.87; G 8.56, 128 visits): ours, Gaia nearly alone.
- bulge3 4107362029369986816 (`joint`, 0.97): a neighbour's eclipses. ASAS-SN has a crisp 12.76-d dip that OGLE's 929
  readings of the star don't have at all; OGLE's and Gaia's star varies at 5.844 d. Gaia "couldn't say", so nothing
  refused it. This is the failure "What could go wrong" names, with the guard not engaging.
- bulge3 5958718673061195264 (`joint`, 0.89): ours; ASAS-SN alone had OGLE's period and `joint` left it.

**`joint`'s misses, by kind** (test3 and tess3, 11): three bright stars with 63-128 visits (below); three where
ASAS-SN alone was right or double and `joint` left it (5328552623195955072, 5297257670412261888 at chi 6.9,
5964424833484866560 at odds 0.05); the rest blends and long periods at low odds. Against that, `joint` beats
ASAS-SN alone on its stars 49 to 37 up to two over the four sets (15 gained, 3 lost), so the route earns its place.

**The raw rates on their own.** Criterion 1 holds raw: 491 of 499 (0.984), test3 0.982, tess3 0.991, the bright line
0.983, agree3 126 of 126, bulge3 0.995; only css3 (22 of 24) is under 0.97 raw, on two Catalina mistakes. Every excuse
is a `witness` answer, so (2) and (3) are the same raw as excused. Nothing in THE TEST rests on the excuse rule.

**`witness` is better than its 0.98.** Of 649 `witness` answers in the four sets, 639 agree with the other survey up
to two and by the folds none of the other ten is ours (859 and none with the bulge). With the odds truly 0.98, no
miss in 649 has a chance of 2 in a million; the 95% lower bound is 0.995.

**P(right), the doubles.** `joint` doubled a right ASAS-SN period twice (5933858341593144448, 5864921780055867648:
one eclipse a cycle, so which is the orbit is OGLE's convention against ours). 5888935869867428992 is ours (Gaia
folds far better at OGLE's). 5951218083944573056 has a Gaia reading 3.2 mag above the star's level in its fit, the
flaw development noted. For `witness`, tess3 has 14 doubles in 115 (P(right) 0.835 against 0.890 said, chance 2%);
by the fits' own depths 4 of the 14 have both dips seen and clearly unequal or off phase 0.5, so the list halved
(`dbl.py`); test3's `witness` P(right) is 0.912 against 0.896.

## 3. The stars listed apart, and the long `witness` answers

- **Heavy blends without Gaia's yes (rule b): withdrawing them was right, and decisively in the disk.** test3: 3 of
  17 right against 0.66 said; of the 8 with odds of 0.9 or more, 2 right. agree3: 1 of 5 (0.64 said). ASAS-SN alone
  had the period for none of the 35 in any set. Had they stayed, test3 would have failed P(up to two) in all three
  thirds, the capped one included (14 of 17 against 0.97). Cost: 4 right answers lost outside the bulge. In the bulge
  the withdrawn ones were calibrated (4 of 13 against 0.31), so there the rule changes nothing. Heavy blends with
  Gaia's yes, kept as `witness`: 10 of 10 (bulge 3 of 3).
- **No ASAS-SN answer (rule a): withdrawing lost little, but the reason given for it didn't show.** 7 of 17 right in
  the four sets against 0.42 said; at odds of 0.9 or more, 4 of 4. Fine as part 5's; part 5 should know its odds
  looked right here.
- **The hole in rule (a): "ASAS-SN answered" means only 60 visits.** Four tess3 `joint` answers have 63-128 visits
  (G 8.5-9.6, mostly saturated); ASAS-SN's own period was wrong for all four (0.56-1.8 d), so the answer is Gaia's
  nearly alone, the kind (a) withdraws. One of four right, at odds of 0.47, 0.75, 0.87 (wrong) and 0.97 (right).
  Development had the same five stars' worth (dev_bright, under 200 visits: 2 of 5 right, ASAS-SN alone wrong on all
  five), where it read as calibrated. They are three of tess3's five `joint` misses and all three of the bright
  line's. With them aside, `joint` below the cap is 17 of 25 against 0.74 in the four sets (chance 27%): P(up to two)
  has no shortfall left to explain.
- **`witness` at ASAS-SN periods of 20 d or more: right.** THE TEST's 15: 13 right raw, and the two excused are the
  other survey's by the folds (5850575008655194752 is exactly the 3/2 case the limit was made for, and the fold says
  the eclipses are 31.9 d apart; 952062548646693760 is Gaia's own table period). agree3 6 of 6, bulge3 5 of 5: 26
  with none wrong. Two came out of ASAS-SN at twice the period and were settled to OGLE's. Only 4 of the 26 are over
  40 d.

## 4. What the page may say, and what it must not

**May say, firmly:**
- Criterion 1 held, raw and excused: `witness` 491 of 499 agree with OGLE or TESS up to two, and the eight that don't
  are the other survey's mistakes by a rule fixed beforehand (all eight borne out by the folds). The stated 0.98 is
  cautious on these stars.
- `witness` holds at every crowding level (over 50%: 114 of 114 raw) and every `a_excess` band (over 0.75 mag: 59 of
  59; over 1.5 mag with Gaia's yes: 10), on both sides of 10 degrees from the plane (146 answers beyond it, 143 raw),
  from G 9 to 16.
- `joint` at the cap is as stated: 31 of 32 up to two outside the bulge, 27 of 32 exactly right.
- The withdrawals: what they were, how the withdrawn answers fared, that (b) was chosen on 24 development stars and
  the tests bore it out in the disk.

**May say, with the caveat beside it:**
- **(2) failed**, on P(right) for `joint`, and the shortfall is general: below the cap `joint` is exactly right about
  3 times in 10 (8 of 28; said 0.62). The 25% false-failure rate goes beside the verdict itself; the pooled 35 of 60
  is a count made after seeing the test and should be called that.
- **(3) failed**, with its 28% false-failure rate beside it, and what the failure is made of: one miss among five
  capped stars, and three bright stars with under 130 visits.
- By the design a failure is published with odds taken from the test stars. What the test supports: `joint` below the
  cap, P(right) about half of P(up to two) (8 right of the 17 right up to two; stated 0.84), on 28 stars; P(up to
  two) left as it is if the under-200-visit answers go to part 5, or lowered by about half a logit if they stay
  (fitted shift -0.5 to -0.9, on 25-28 stars, not significant by itself). Draft 4's own figure applies: a level
  refitted on this few stars is wrong by chance a quarter of the time. I would publish the plain table (at the cap;
  below it) rather than a refitted curve.
- **The bright line**: G 10-12.5, 49 answers, 48 agreeing with TESS up to two and the other TESS's mistake. Under
  G 10: `witness` 14 of 14, `joint` 4 of 7, and under G 9 nothing to offer (of tess3's 12 stars there, 9 had no
  ASAS-SN answer and 3 had under 130 visits, one of those right). It rests on this one test, 70 stars, with a 20%
  false-failure rate for its criterion 2 and 29-37% for a true 0.98 falling under its 0.97 mark.
- **Long periods**: the lifted limit met 26 test answers and none was wrong; 4 over 40 d. "Tested to about 40 days,
  barely beyond."
- **Off the plane, P(right)** for `witness`: 0.89 said, TESS agrees on 0.835, and at least 4 of the 14 doubles are
  the list's halves. As development: no clean judge.
- **css3**: under the mark raw and excused (22 of 24, 22 of 23) on 24 stars, with the 35% beside it, and that both
  disagreements are Catalina's by TESS and by the fold. It must not be said to hold by the frozen rule.

**Must not say:**
- That 3a passed its test, or that `joint`'s odds were confirmed. One of three verdicts held.
- The printed false-failure rates (11.7, 19.7, 9.8%).
- Anything about `joint` under 200 visits or under G 9 other than that it failed where tried.
- That the odds hold for stars no other survey has a period for: every truth star is one whose eclipses another
  survey found. That is the main untested step between these tests and the 2,816 stars to solve, as in step 2.
- That crowding doesn't matter for `joint`: 12 answers over 50% crowding (9 right), 7 at `a_excess` 0.75-1.5 (4
  right, the three misses all with an ASAS-SN answer at 1.994-1.997 d). Too few either way.

## 5. Anything else

- **Where the design went wrong, in one line each.** (i) `answer3`'s test of "ASAS-SN answered by itself" is a
  60-visit floor, and development's five such stars were read as fine. (ii) P(right) for `joint` was carried from
  step 2's ZTF stars without a development check of its own: draft 4's rule tested P(up to two) per sky and the cap,
  and the development P(right) lines were shown, not used. (iii) The thirds were sized for 75 and 28 `joint` stars;
  after `answer3` and with two thirds at the cap they became a test that fails by itself a quarter of the time.
- **A change I'd make for the run, said as made after the test:** send `joint` answers with under 200 ASAS-SN visits
  to part 5 with the other Gaia-alone ones. It is rule (a)'s own reason, 9 stars in development and test (3 right),
  and it can't be tested again, so the page says so. Of the 2,816 stars to solve, 121 are under G 10 and 53 under
  G 9, so few answers are at stake.
- **For part 5:** the neighbour's-period case (bulge3 4107362029369986816) shows `joint` taking a blended ASAS-SN
  period at 0.97 when Gaia can't say; in the disk and off the plane no such case turned up among 32 capped answers.
  And `joint` sometimes returns Gaia's table period when ASAS-SN holds nothing (6144917776062625536): for part 5's
  tests, an answer equal to the table's period on a star drawn because the table is wrong is a marker of that.
- **Not checked:** the excuse rule's own numbers (`own`, `ztf`, `said`) were not recomputed, only judged by folds;
  that V3's and ESA's Gaia readings are the same; TESS's curves, which I left alone since the design keeps TESS
  through V3 for a later judge.
- Several of the chances quoted above (2%, 0.0006, 27%) are for counts chosen after looking; they rank the findings
  and aren't test results.
