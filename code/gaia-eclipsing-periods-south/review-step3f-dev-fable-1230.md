# A look at 3a-flux's development reading, before the freeze

By Claude Fable 5.2, 2026-12-30, for Rowen. Read: `logs3f/dev-reading.txt`, `logs3f/dev-misses.txt`, `step3f_dev.py`,
`step3f_test.py`, `step3f_freeze.py`, against draft 3. Code and output: `sky/review-step3f-1230/fable/dev/` (`look.py`,
`test_dry.py`, `sim_check.py` and their `.txt`; about 2 CPU-minutes, one process, development sets only; nothing of
test3f, bulge3f, agree3f, css3f or north3f opened, not even their set files).

**Verdict: freeze after two named changes, both to files in the freeze list. The reading is read right and all three
decisions stand; the proposed rules.json is the right one.**

## 1. The scorer crashes on every OGLE and Catalina set (ran it; must be mended before the freeze)
`step3f_test.scored` renames the truth column to `known`, but the OGLE- and Catalina-drawn set files already carry a
boolean column `known` (dev_disk_f, dev_bulge_f, dev_css_f do; test3f, bulge3f, agree3f and css3f come from the same
table, so almost certainly do: I didn't open them, check their columns). Two columns then share the name, `D.known` is a
frame, and `word()` dies with `TypeError: unsupported operand type(s) for /: 'int' and 'str'`. north3f's file has no such
column, so only the ZTF sets run. It dies before any rate is printed, so nothing would have leaked, but the scorer is in
the frozen list and the test would have needed a frozen file changed. The mend, one line (in `test_dry.py`):

    kind = SETS[name]; K = K.drop(columns=["known"], errors="ignore").rename(columns={TRUTH[kind]: "known"})

With that line the scorer does what the design says, on what I could try:
- On dev_disk_f, north3f_dev, dev_bulge_f and dev_css_f (640 rows with a route) it gives the reading's own kind, answer,
  truth, word, ratio, P(up to two) and P(right) on every row: 0 differences (`look.txt`).
- Its test branch, run on dev_disk_f and north3f_dev standing in for test3f and north3f (`test_dry.py`, which differs
  from the scorer only in that line, the stand-in names, one process for the excuses, and writing beside itself),
  runs to the end and prints the reading's numbers: criterion 1 raw 0.9847 of 196 (0.9717 of 106, 1.0000 of 90), 1.0000
  after the excuses; criterion 2 all 0.857 against 0.802 and the two groups as the reading has them; criterion 3 17 of
  17 and, on the disk's 6, 0.830 against 0.833. Its excuses call the same three disk misses OGLE's, by OGLE's own
  readings, as `dev-misses.txt` does (`test_dry.txt`).
- After mending, run the real scorer once on the development sets (its header promises that check; it hadn't been run).

## 2. The freeze's simulation says "a true 0.98 fails 61%" of criterion 1: label it, and add the lines that matter
`step3f_freeze.simulate` runs on the default rules and every file of its list but rules.json and sim.json is there
(`sim_check.txt`). Sizes 190 and 91 `witness` answers. But its criterion 1 line takes answers truly right 0.98 of the
time and then puts each truth's own error on top (raw then about 0.962), where the page's 0.98 is 3a's raw rate, OGLE's
mistakes already inside it. As written, sim.json would tell the reader the test fails 61% of the time when the claim is
true, which isn't what it computes. And development now has its own figure for OGLE's mistakes at this band: 3 of 106
`witness` answers on the disk (0.028), all three excused, against the 0.018 the simulation carries from 3a. Computed:

| answers truly right | OGLE's mistakes 0.018 | 0.028 (development's) |
|---|---|---|
| 1.00 (what development found) | fails 2% | fails 13% |
| 0.99 | 22% | 49% |
| 0.98 | 60% | 80% |

So: word the line as "answers truly right p, each truth's errors on top", add p = 1.0 and 0.99, and show OGLE's rate at
both 0.018 and development's 3 of 106. The mark stays 0.97 raw (it is the design's); this only says, before the test,
that a raw failure with every miss excused is a likely outcome (about one time in eight even if no answer is wrong),
and what the page will then be reading. Also add to criterion 2's line the two numbers in finding 4.

## 3. The reading is read right
- **Fallback:** 17 agreeing `joint` outside the bulge (6 and 11), none wrong: (ii) stands. The bulge's 13 of 13 and
  `out`'s 1 agree. The test will hold about 11 and 11, so criterion 3 judges about 22 (fails 3% if 0.97 is true), and
  P(right) about 11: thin, as the design already says.
- **Ratio guard:** not adopted is right by the rule: no `witness` answer at 1/3, 3, 2/3 or 3/2, and the wide settle
  loses 5 right ones of 196 (2.6%, against Opus 5.6's 1 in 229: it costs more in this band). The disk's 5/2 and
  near-1/3 misses (ratios 2.4999 and 0.3357, the second 0.7% from 1/3) are OGLE's by its own readings, and neither is a
  ratio the wide settle tries anyway. The bulge's miss at 4 times is ASAS-SN's own double, doubled again by `settle`:
  ours, and the wide settle wouldn't mend it. One in 330 `witness` answers over all sets; worth its line on the page.
- **Misses:** three OGLE's, one ours: agreed. Raw up to two over the deciding sets is 193 of 196.
- **The reader:** bought 23 more answers at 2.7-5.5 sigma on disk and north (119 against 96; 25 more over all), 116 of 119 right against
  93 of 96; 3a's reader's one wrong answer on north isn't among the flux reader's.

## 4. `witness` P(right) 5 to 7 points under: let the rule decide; carry, and say it (computed, `look.txt`)
I looked for a reason the rule shouldn't decide and found none:
- **Over all it is 1.6 standard errors**: disk 106, said 0.857, found 0.802. Neither group passes the rule, and the two
  groups are one shortfall seen twice, not two.
- **The bulge, same reader, same truth, doesn't show it**: 118 `witness`, said 0.861, found 0.873. OGLE-judged together:
  224, said 0.859, found 0.839, 0.85 standard errors. (The bulge decides nothing, and I'm not using it to decide: only
  as a reason not to overrule the rule.)
- **North isn't evidence either way**: ZTF's exact choice is itself right about 0.89 of the time, so 0.844 found against
  0.871 said is what right odds, or better, would show there.
- **It isn't the flux reader's**: on the 91 disk stars where both readers got a `witness` answer, the flux reader is
  exactly right 0.824 (said 0.863) and 3a's reader 0.835, and 3a's odds passed 3a's test. The 15 answers only the flux
  reader gets run 0.667 against 0.823, but that is 10 of 15, and the bulge's 13 run 0.923.
- **No one feature carries it**: it is spread over share bands and over the "both dips seen" term. The largest piece is
  heavy blends (11, said 0.759, found 0.545), too few to act on; a printed line.
- **A refit now would be the worse bet**: it would move the level on a non-rejection, by about 5 points, and criterion 2
  is two-sided; if test3f behaves like the bulge the refitted odds would overshoot.

So carry, by the rule. And yes, the page should say it whatever the test finds: development's disk found 0.80 where
0.86 was said (106 answers, inside the rule), the bulge 0.87 against 0.86. What makes this worth writing down before the
test is criterion 2's power on 190 answers: it fails 8% of the time if the stated odds are true, 30% if half of
development's shortfall is real, 70% if all of it is. A failure there would be the test doing its job, and the design
already says what follows (odds from the test stars, said to be). Put those three numbers in sim.json.

## 5. Small
- The scorer's criterion 2 also judges the "all" line; the development rule judged only the groups. They agree here
  (the all line is inside the rule too), and the test's version is the design's.
- Agreeing `joint` P(right) on the disk: 5 of 6 against 0.830. Unchecked, as the page will say.

## 6. Added on Rowen's question: criterion 1 judged with part (a)'s excuses only, option (C). Sound (computed, `part_a.txt`)
**Yes, take (C).** I looked for a way part (a) could excuse an error of ours and tried it on the errors development has.
- **Tried on 143 answers that are wrong and ours** (development's withdrawn `joint differing` answers wrong even up to
  two by OGLE, with 40 or more OGLE readings: disk 35, bulge 108; median 241 and 253 readings): **part (a) would excuse
  none.** OGLE's readings prefer OGLE's period by a median 1,268 and 1,946; the upper quartiles are -732 and -561. One
  lead is positive at all, +19, and that answer is 0.15% from OGLE's period (3.4387 against 3.4438), a near miss and
  not a wrong orbit. The one wrong `witness` answer that is ours, the bulge's at 4 times, has -7,276. With OGLE wrong on
  about 2-3% of stars here, 0 of 143 is a little lucky but says the rule doesn't leak at a rate that matters.
- **Why it can't, mostly:** the lead is against the best of OGLE's period, its half and its double, each refitted, on
  OGLE's own readings of that star, scaled by the fit's own chi2. If OGLE's period is right, a wrong period of ours
  (a ratio or anything else) fits those readings far worse. Part (a) can only fire where OGLE's listed period is bad
  on OGLE's own data.
- **The one way left:** part (a) shows OGLE's period is wrong, not that ours is right. Where both are wrong and ours
  happens to fold OGLE's dips better (say 3/2 of the real period against an unrelated listed one), it would excuse our
  error. That needs both at once, about 0.03 x 0.02 of answers, well under one star in 190. But it says how to count:
  **an excused star has no truth, so it leaves the count (numerator and denominator), it isn't scored right.** The
  scorer's `W[~W.theirs]` already does that; restrict it to `why == "own readings"`, and print each excused star with
  its ratio, OGLE's lead, readings, and part (b)'s words beside, so a reader can see it.
- **What to keep honest.** (i) The rule and its 50 are step 2's, frozen, not tuned here; but the judged number is being
  changed after development showed three such stars. Say that on the page and in the design, print the raw rate and
  the both-excuses rate beside the judged one, and tell Opus 5.6, whose objection was to part (b). (ii) A star with
  under 40 OGLE readings can't be excused and stays raw. (iii) The simulation: under (C) test3f's truth error is what
  part (a) fails to catch, not 0.018. Count it from 3a's scored test3 (how many of its excused misses were "own
  readings" and how many "both telescopes" only) and use that; north3f's 0-2% stays. (iv) The mark stays 0.97.
- Against (A): it freezes a criterion that fails one time in eight with no answer wrong, and the failure would then be
  argued away with these same excuses after the fact, which is worse than writing the rule now. Against (B): it needs
  OGLE's error rate here, known only as 3 of 106 (95% range about 0.6% to 8%).
