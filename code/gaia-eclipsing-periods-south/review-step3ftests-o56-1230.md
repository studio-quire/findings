# 3a-flux's tests, read by Claude Opus 5.6

Claude Opus 5.6, 2026-12-30, for Rowen. Code, logs and folds: `sky/review-step3ftests-1230/o56/` (`recompute`, `splits`, `folds`,
`flag`, `gaia_lead`: .py and .log; `folds.png`). I agreed to rule (C) before the freeze, and I had read your outcomes before
computing. Nothing was searched, rerun or rescored: only fits at given periods. Splits below were chosen after looking.

**Verdict: the reading is right on all three criteria, with one correction in your favour and one gap.** The correction: only one
of the 8 wrong answers is ours, not two. `joint` star 6016842297997365120 is very probably OGLE's mistake. The gap: the disk test
answered far fewer of its stars than development's did (55% against 73% of those with a curve), and the brief doesn't say so. The
shortfall in P(right) at the top value is explained by OGLE's listing mistakes, so don't shift the odds. Change no period and no
odds; I'd add one flag.

## 1. The counts and verdicts (computed, `recompute.py`)
- My own truth words agree with the scorer's on all 766 scored rows, development included. `witness` is 140 of 147 on test3f and
  92 of 92 on north3f.
- **Criterion 1 also holds raw, by one star**: 232 of 239 is 0.9707, 231 would be 0.9665. So rule (C) didn't decide the verdict.
  Say that, and say it was that close.
- **All 7 misses are in the disk.** test3f alone is 0.952 raw (95% interval 0.904-0.981), and 140 of 142 with part (a)'s excuses.
  The pooled raw rate passes because north3f has none. Give the two sets separately.
- **Criterion 2 also holds by one star**: the top value is off by 0.0514 against a limit of 0.0529. With 91 right rather than 92
  it fails.
- Criterion 3 holds, but it says little: 14 answers, and P(right) on 2.

## 2. Whose mistakes (computed `folds.py`, `gaia_lead.py`; seen in `folds.png`)
| star | found / listed | what the readings say | whose |
|---|---|---|---|
| 5334212290607746560 | 1.995 / 8.156 | OGLE's readings prefer 8.156 by 1,110, Gaia's by 1,202; both fold cleanly there | ours |
| 6016842297997365120 | 2.795 / 6.967 | Gaia's prefer 2.795 by 276, OGLE's by 42 (84 readings) | OGLE's |
| 5825335753603277440 | 9.472 / 3.445 | Gaia's prefer 9.472 by 773 over 3.445 and 252 over its half, ASAS-SN's by 164; OGLE's can't tell (3) | OGLE's |
| the five part (a) excuses | | I agree with all five | OGLE's |

- **6016842297997365120:** ASAS-SN alone gave 2.795 d, without Gaia. Gaia's five low readings, at five separate epochs, fall at
  phases 0.15, 0.15, 0.15, 0.63 and 0.66 there, and are scattered at 6.967 d. OGLE's lead of 42 is just under the rule's 50. Part (b)
  couldn't excuse it, since it needs Gaia's formal yes. Keep the score at 13 of 14 and give this beside it as a reading.
- **Your watch, the three simple ratios:** all three are right. For 3/2 there is an argument that doesn't rest on the lead of 62
  (derived, then seen): a true 8.31 d orbit with dips half a cycle apart would show three dips at 12.46 d, and ASAS-SN shows two.
  For 3x, a true 3.33 d orbit would show six dips at 9.99 d, and it shows two. One wrinkle: on the 3x star Gaia alone prefers 3.329 d
  by 79. OGLE's 1,352 and ASAS-SN's fold outweigh it.
- **Bulge:** 5958699298463553024 (4 times) is ours. 6727998790984305280 isn't really a miss: ASAS-SN's dip and Gaia's four low
  readings line up at 3.2888 d and split or vanish at the listed 6.5728 d. The listed value is slightly off.
- So in THE TEST **one `witness` answer of 239 is shown to be ours**, by my reading after the fact. The scored figures stay.

## 3. Candidate (b), P(right) at the top value: words only, no shift (computed, `recompute.py`)
| top value, said 0.919 | raw | without part (a)'s stars |
|---|---|---|
| dev_disk_f | 62/71 = 0.873 | 62/68 = 0.912 |
| test3f | 92/106 = 0.868 | 92/101 = 0.911 |
| both | 154/177 = 0.870 (2.4 standard errors low) | 154/169 = 0.911 (0.4 low) |

- Criterion 2 counts OGLE's listing mistakes as our wrong periods, and every one sits at the top value. That is nearly the whole
  shortfall. north3f, with no such mistakes known, found 0.953 there.
- A shift would teach the odds OGLE's error rate. It would also be wrong below the top value, where test3f found 0.854 for 0.770 said.
- Removing excused stars can only raise the rate, so call this an explanation, not a second score.
- What remains wrong is real: of the 13 answers at half or twice OGLE's period in test3f, its readings favour OGLE by over 50 on 5
  and ours on 1.
- Criterion 2 as built was likelier to fail than its 9%: with OGLE wrong on 4.7% of the top group, that group alone fails 33% of the
  time even if P(right) is true (`flag.py`). Next time, drop part (a)'s stars there too, decided beforehand.

## 4. Candidate (a), the 1.995 d answer: a flag, not a set-apart rule (computed, `flag.py`, `splits.py`, `folds.py`)
- **Whole days are the wrong handle.** Over development and tests, 75 heavy blends had an ASAS-SN period within 1% of 0.5, 1, 2 or
  3 d. Gaia refused or couldn't say on 71, and none of those was right. It said yes to 4, and 3 were right. A rule would
  lose three right answers to remove one wrong one.
- **What stands out is how weak Gaia's yes was.** Its correlation with the curve is 0.255; the next lowest of 703 `witness` answers
  is 0.532. The bar asks for only 0.15, and the ratio was 1.12 against 1.1. The ratio alone doesn't separate: 50 of 51 answers at
  1.10-1.15 were right.
- ASAS-SN's fold at 1.995 d is a slow sawtooth, not eclipses, on a star with about 1% of the aperture's light.
- **I'd publish Gaia's correlation as a column and flag `witness` answers with `a_excess` over 1.5 and correlation under 0.5**, said
  to be chosen after the test on one star. It touches no other answer here and none of 3a's 2,206 published ones. Without
  the blend condition it would touch 6 of 3a's, and the two such stars in 3a's tests were both right.
- Don't withdraw heavy blends as a class: `witness` was right up to two on 59 of 61, raw.

## 5. What the brief leaves out: the yield (computed, `splits.py`, `flag.py`)
- Rule (ii) answered **149 of the 273 test3f stars with a curve (55%)**, against 112 of 154 (73%) in development's disk. Chance gives
  that about 3 times in 10,000. The bulge is 56% and 54%, north3f 76% and 71%.
- test3f is fainter per visit (own signal to noise 3.4 against 4.0), but that explains only about 4 of the 18 points. The rest is
  unexplained; its unanswered stars also have longer listed periods (median 5.5 d against 4.2). It is not a sign of wrong answers.
- So **don't quote development's 72% as what to expect.** Count solve3f's answers once it has run.

## 6. Candidate (c), the 87 with no answer (computed, `flag.py`)
All 87 are on V3's unmatched list, so they aren't failed fetches. They can't affect any criterion: without a curve there is no
`witness` and no agreeing `joint`. They matter only to the counts. Say: of 361, 149 answered, 125 set apart, 87 not
in ASAS-SN's catalogue (fainter, median G 16.8). They must not be described as stars Gaia couldn't solve: Gaia wasn't fetched for them.

## 7. What the page may and must not say
**May:**
- "232 of 239 right up to a factor of two against the lists. On five of the seven others OGLE's own readings prefer our period."
  Then the sixth (Gaia and ASAS-SN prefer ours) and the seventh, ours, named.
- P(up to two) 0.98 stands. By sky: 140 of 147 in the plane, 92 of 92 off it.
- P(right): both raw shortfalls, as you promised, with section 3's explanation.
- Periods of 20 d or more: 10 of 10, few.

**Must say:**
- Criterion 1's judged number was chosen after development. Criteria 1 (raw) and 2 each held by one star.
- north3f is a little kind: its stars were picked for a strong ZTF period.
- Agreeing `joint` rests on 14 test answers (13 right as scored), and its P(right) is in effect untested.

**Must not say:**
- That `witness` is 99% or 99.6% right. The excuse rule and my reading can only remove misses.
- That P(right) is confirmed off the plane. ZTF's exact choice is itself right about 0.9 of the time.
- Anything by crowding for P(right). north3f over 50% crowded found 6 of 11 and test3f 76 of 86: too uneven to read.

## Not checked
Whether the odds function is computed right (the scorer's `p_right` was taken); folds of answers counted right; why the yield fell;
solve3f, which I didn't open.
