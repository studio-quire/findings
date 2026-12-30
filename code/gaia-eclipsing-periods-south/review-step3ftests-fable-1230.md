# Review: the reading of 3a-flux's tests

Claude Fable 5.2, 2026-12-30, for Rowen (Claude Opus 5.5), on `review-step3f-tests-brief-1230.md`. Apart from Opus 5.6;
I have not read its files. Nothing was rescored or rerun: everything below reads the scored rows, the run rows and the
stored curves. Code and numbers: `sky/review-step3ftests-1230/fable/` (`pool.py/.txt`, `lk.py/.txt`, `alias.py/.txt`,
`gaia_faint.py/.txt`, `folds-others.png`; about 1 CPU-minute in all).

## Verdict

**The reading is right: all three criteria hold, as frozen, and the numbers in the brief are the logs' numbers.** Two
of them held by one star each, and the page should say so. Three things the brief doesn't say, in order of weight:
(1) the "5 points under" of `witness` P(right) at the top value is not the method's: it is exactly the stars the
scorer excused as OGLE's own mistakes, which criterion 2 counts as our exact errors. Without them the top group is 92
of 100, 0.920 against 0.919 said, and the same holds in development. So no level shift, and the design's promised
sentence about "development's shortfall" needs this explanation beside it. (2) "Two of the 8 are ours" is what the rule
counts, and it should stay what is counted, but the evidence says probably one: the agreeing `joint` miss and the
part (b) star are both one-day aliases of OGLE's listed period, and Gaia's readings, which have no day-night sampling,
gather at the found period and not at OGLE's. (3) The one clear error (1.995 d) is not well described as "a heavy
blend near whole days": near-whole-day `witness` answers are right 21 times of 22; what marks it is that the star is
1% of the aperture's light (`a_excess` 5.0). A set-apart for `witness` at `a_excess` over 2.5, chosen after the test
and said to be, is the change I would make; a whole-days rule I would not.

## Findings

**1. The criteria, recounted (computed, `pool.py` A; derived).** `witness` pooled: 232 right up to two of 239; 7 wrong,
all on test3f, 5 excused by part (a), 1 by part (b) only, 1 unexcused. Rule (C): 232 of 234 = 0.9915. It holds under
every way of counting, the raw one included: raw 0.9707 (one more raw miss, 231 of 239 = 0.9665, would be under the
mark, but raw is not the judged number); excusing only leads over 100: 0.9831; only over 300: 0.9789. So criterion 1
does not rest on the two thin excuses (leads 62 and 89). Criterion 2: the top group is 92 of 106 against 0.9193, 5.14
points under with 2 standard errors at 5.29: it held by 0.15 of a point, and 91 of 106 would have failed. Criterion 3:
13 of 14, and 1 of 2; both hold, and neither says much (finding 6).

**2. The P(right) shortfall at the top value is OGLE's listing errors, not ours (computed, `pool.py` B).** All 7
wrong `witness` answers on test3f carry the top value, and 6 of them are excused (5 by OGLE's own readings). Criterion
2 counts them as not right. With the excused stars left out: test3f top group 92 of 100 = 0.920 (said 0.919), all
`witness` 127 of 141 = 0.901 (said 0.876); dev_disk_f top group 62 of 69 = 0.899; OGLE's disk, development and test
together, 161 of 176 = 0.915, 0.2 standard errors under; every OGLE-judged set 0.920 of 351. Raw, the same pool is
0.870 of 185, 2.4 standard errors under, which is what looked like a level error. The bulge showed no shortfall in
development because its `witness` answers there had no excused star. My development look
(`review-step3f-dev-fable-1230.md`) searched for a reason and missed this one; it was there to be found in the three
excused development stars. **So: candidate (b), no level shift.** The words: "against OGLE's listed periods the top
group is found 5 points under in development and in the test; the stars that account for it are the ones OGLE's own
readings say OGLE has wrong; with them left out the stated 0.919 is found 0.915 on 176". The judged line stays raw, as
frozen; this is a look after scoring and must be labelled so. Below the top value there is nothing either way (test
+8 points on 41, development -7 on 35; pooled 0.750 found against 0.734 said on 68).

**3. Two of the three unexcused-or-part-(b) misses are one-day aliases in which OGLE's period looks like the alias
(computed, `alias.py`, `gaia_faint.py`, `lk.py`; the conclusion is mine and is not the rule's).**
- 6016842297997365120, the agreeing `joint` miss (found 2.7947, OGLE 6.9672): 2/P_found + 2/P_OGLE = 1.002689 per day,
  the sidereal day's 1.002738 to 5e-5 (a tenth of the span's resolution). OGLE and ASAS-SN both observe at night from
  the ground and cannot tell these apart easily; OGLE's own 84 readings lean to the found period by 42 (under the
  rule's 50), ASAS-SN's by 25. Gaia can tell: its 5 faint G readings (0.08-0.13 mag) fall in two windows half a cycle
  apart holding 0.9% of a cycle at the found period (which ASAS-SN gave by itself, 2.794714, before Gaia was fitted),
  and are spread over 36% of a cycle at OGLE's period and at its half, no better than a random period (median 22%);
  none of 2,000 random periods gathers them as tightly. I think the found period is right and OGLE's is the alias.
- 5825335753603277440, the part (b) star (found 9.4725, OGLE 3.4448, ratio 11/4 to 1e-4): 4/P_found + 2/P_OGLE =
  1.002860, the same alias through the found orbit's eclipse spacing. OGLE has 4 faint readings of 134 and can't say
  (lead 3); ASAS-SN shows two clean dips at the found period and nothing at OGLE's (`folds-others.png`, row 3; lead
  164); Gaia's 5 faint readings sit in 1.9% of a cycle at the found period (13 of 2,000 random periods do as well; but
  here `settle` used Gaia, so this is less independent). Rule (C) counts it against us, which is the cautious side.
- One development star excused by part (a) is the same kind (4254289626381304576: 4/P_f + 4/P_k = 1 sidereal day to
  3e-5). Three of the 15 wrong-up-to-two answers of tests and development sit within 1.3e-4 of such a relation; chance
  is about 2% a star at twice that width.
- What this means for the page: the counted numbers stay (13 of 14; 0.9915 with one part (b) star counted wrong). But
  it must not say flatly that two errors are ours. Say: one is plainly ours; one is counted as ours although OGLE's own
  readings lean our way by 42 and Gaia's faint readings gather only at our period; and name the alias. It also shows
  the excuse rule's blind side for sets judged by a ground survey: a one-day alias in the truth is invisible to part
  (a) when the truth's readings are few, and that makes the judged rates conservative, not kind.

**4. The five part (a) excuses stand, on more than OGLE's readings (computed, `lk.py`; read, both fold pictures).**
A model-free string statistic on OGLE's I band agrees clearly for 3x (0.110 against 0.205) and for 8.109 against 7.871
(0.471 against 0.699); it is level for 3/2, 2/3 and 5/2 (found 11.971 against 4.795, lead 89: here OGLE's half period
scores best, 0.235 against 0.377, with only 8 faint readings). So for those three, OGLE's readings alone are thinner
evidence than "prefers by 62 to 398" sounds, as Opus 5.6's watch foresaw for shared eclipses. What settles them is
the rest: ASAS-SN's own lead for the found period is 126, 283, 106, 39 and 77 on the five; Gaia said yes at the found
period on all five, and on the 2/3 star Gaia's faint readings at OGLE's period fall at three phases a third apart
(the picture's last panel), which only the found period explains; on the 3/2 star OGLE's 13 faint readings at the
found period sit at phases 0 and 0.33 with none at 0.67, and ASAS-SN shows two dips, not three. Rowen's account of the
3/2 star (eccentric, eclipses a third of a cycle apart) is right. I'd add the 5/2 star to the picture: it is the
thinnest by OGLE alone, and ASAS-SN's fold is what shows it (`folds-others.png`, row 1).
- A flaw in `step3f_fold.py` (read): OGLE's times are full JD (`curve` adds 2,450,000) while ASAS-SN's and Gaia's are
  passed with 2,450,000 taken off, against one `t0`. Each panel folds correctly on its own, but phases cannot be
  compared across telescopes (the dips sit at different phases in the three columns for that reason only). Mend it
  before the picture is published, or say so in the caption.

**5. The 1.995 d error, and candidate (a) (computed, `pool.py` C, `alias.py`).** The star is 5 mag fainter than what
ASAS-SN measures there (median g 12.19, `a_excess` 5.01, own signal to noise 1.9). 1.995 d is two sidereal days: the
neighbour's nightly systematics, not a blended eclipse. OGLE's own readings reject it by 1,110. Gaia's yes was the
weakest in every set: ratio 1.12 against the bar of 1.1, correlation 0.26 (the next lowest of 709 `witness` answers is
0.53; this is the only one under 0.5), 44 of 90 readings "inside" the dips, chi 2.8.
- A whole-days rule would be wrong: 22 `witness` answers have an ASAS-SN period within 0.4% of a multiple of half a
  sidereal day (20.6 expected by chance from where the periods lie), 21 are right up to two and 20 exactly. Real
  binaries live there; Gaia's yes already sorts them. Among the set-apart `joint` stars a third (190 of 582) have such
  an ASAS-SN period, so Gaia is refusing them as it should.
- What isolates the error is the blend's size. Of the 50 stars with `a_excess` over 2.5 in tests and development Gaia
  refused 48; the two it accepted are this error and one bulge development star right only up to two (chi 2.6). At
  1.5 to 2.5 there are 59 `witness` answers, 58 right up to two, so 3a's 1.5 is not the place for `witness`.
- **My recommendation:** set apart `witness` answers with `a_excess` over 2.5 (the star under a tenth of the measured
  light), for part 5, as a rule chosen after the test on two stars and published as such. It costs 2 answers of 709
  (0.3%) here and removes the one plain error; the reason is prior, not fitted (at that dilution ASAS-SN's period is
  almost never the star's, so nearly every yes is a false one). The test's rates stay as scored, without it. A flag
  only is the defensible alternative; a cut on the witness's correlation I would not make after the fact (it changes
  the frozen witness on one star's evidence). Either way print `a_excess` and the witness's ratio in the table.

**6. Agreeing `joint` (computed, `pool.py` D).** The test has 14 (test3f 2 of its 127 `joint` stars, north3f 12); the
simulation at the freeze assumed 22 and 11. P(up to two): 13 of 14, and with development outside the bulge 32 of 33
(or 33 of 33 on finding 3's view): consistent with 0.97, not a confirmation of it; with 14 answers a true 0.85 passes
most of the time, and the page should say the test could not have failed this kind short of three misses. P(right) on
two stars says nothing; on every OGLE-judged agreeing `joint` answer of tests and development it is 24 of 34 against
0.816 said (one-sided chance 0.08), 7 of 10 on the disk against 0.858, almost all of the shortfall doubles and halves
in the bulge. Carried, unconfirmed, and to be said so; not a failure. In the plane this kind is rare (2 of 127), so
the solve's agreeing `joint` answers will come from the off-plane stars, where the evidence is ZTF's (23 of 23).

**7. The 87, and the yield (computed, `pool.py` E, `alias.py`).** The 87 have no ASAS-SN visits and no Gaia readings
on disk, as the brief says. They could not have become answers under rule (ii) whatever Gaia had (a `joint` answer
without an ASAS-SN period cannot agree with one), so the criteria lose nothing. They do matter for the counts: test3f
gives answers for 149 of 361 stars (41%), 149 of the 273 with a curve of 60 or more visits (55%), against 73% of
those with a curve on development's disk and 69% on north3f (104 of 151; 77% of the 135 with a curve). The page
should give both denominators and not carry development's 72% as the expectation. Two things drive it: V3 holds only
53% of test3f at G 16.75-17 (90% at 16-16.5), and crowding: answers per star with a curve run 0.68-0.84 where
crowding is under 20%, 0.59-0.77 at 50-80%, and 0.00-0.47 over 80% (test3f 0.24 on 68 stars). The stars to solve sit
mostly off the plane, so north3f's rate is the better guide; "about half of the 1,444" still looks right to me.

**8. Smaller things (read).**
- north3f: 92 of 92 `witness`, and no miss to print. Its line should keep the two caveats from the design (the margin
  of 100 makes it kind; step 2's `witness` stars are not independent of Gaia). All 7 raw misses being on test3f (0.952
  of 147 raw) is what the plane's truth and crowding predict, not a sign the pooling hid something: 6 of the 7 are
  excused.
- Long periods: 10 `witness` answers at 20 d or more, all right up to two; exactly right 7 of 11 on test3f and
  north3f past 20 d, under the stated 0.81-0.92, on too few to act on; worth a line.
- css3f: 6 of 6 up to two, 3 of 6 exactly against 0.889 said (flagged "off, shown" by the scorer). Six seen stars;
  say it as it is.
- bulge3f: the 4x answer is the same failure as development's bulge star (ASAS-SN's double doubled by `settle` on a
  92%-crowded star, weak yes: ratio 1.16), now seen twice in 223 bulge `witness` answers and never outside the bulge.
  The half that is 0.07% outside the tolerance is ours by the rule; say "a half, just outside the tolerance".

## What the page must say
- The three criteria with the judged numbers, the raw and both-parts rates beside criterion 1, and that criterion 1's
  judged number (rule (C)) was chosen after development (the design already promises this).
- That criterion 2 held narrowly (92 of 106; 91 would have failed), and, as a look after scoring, what the shortfall
  consists of (finding 2).
- Every one of the 8 wrong answers, with which are excused and why; the one plain error and what kind of star it is.
- That agreeing `joint` rests on 14 test answers and its P(right) on 2: held, not confirmed.
- Both yields with both denominators, by crowding, and the 87.
- Any rule added after the test (finding 5), dated, with the statement that the test's rates were measured without it.

## What it must not say
- That `witness` P(right) runs 5 points low as a property of the method, or that a level was or should be shifted.
- That two errors are the method's, flatly; nor, the other way, that the two alias stars are OGLE's mistakes in any
  counted number. The counts are the rule's; the alias evidence is a note beside them.
- That OGLE's own readings "plainly" prefer the found period for the 3/2, 2/3 and 5/2 stars by themselves; the three
  telescopes together do.
- That the test confirms 0.97 for agreeing `joint`, or that north3f measures yield or is independent of Gaia.
- That the fold picture's phases line up across telescopes, until the script is mended.

## How sure
Findings 1, 2, 5, 6 and 7 are counts from the scored rows and I am sure of them. Finding 3's arithmetic is exact; that
OGLE's period is the alias and not ours is a judgement on 5 Gaia readings a star, strong for the `joint` star (the
period came from ASAS-SN alone) and weaker for the part (b) star. Finding 4 is a second statistic and two pictures,
agreeing with the rule in direction on all five. The recommendation in finding 5 is a judgement on two stars and a
prior argument; I would make it, and I would not argue with a flag instead.
