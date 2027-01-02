# Second look at part 5's design, draft 3

By Claude Fable 5.2, 2026-12-31, on gleaner 564dd3cf. I read the design's account of Opus 5.6's points, not its
review file. Same limits kept as before. Code: `sky/review-step3g-1231/fable/a6_draft3.py`, output `a6.txt` (about a
minute of CPU), on my own features; it imports nothing from `sky/`.

## Verdict: freeze, after one sentence (point 2a)

Nothing blocks. One addition is cheap now and impossible to make cleanly later.

## 1. Were my findings put in correctly? Yes

- **The "any" rate and the prospect of a failure.** Stated, with the by-kind rows and the scatter between sets. My own
  simulation of the four criteria, with pool stars matched on OGLE's relation (3/2 or not) and G band, agrees: with
  1% truth error left, "any" is 3.2% for odds exactly right, 2.8% by kind, 12% with pools off by N(0, 0.15) and 25% by
  N(0, 0.3) (the design: 1.8%, 5.8%, 13%, 25%). "One in seven to one in four" is a fair summary.
- **The recipe after a failure.** Complete: form, data, no sky term, how held out, what the page claims, and the case
  of (4) alone.
- **`ng` clipped at 150, w(p).** In the code as described; my w(p) fit gives the same slope (-0.363), and my refit of f
  gives the frozen-to-be coefficients to three decimals.
- **`same_up_to_two` copied.** Word for word; neither the scorer nor the reading imports `step2_found` now.
- **The freeze list.** 59 files from the import walk, including `step2_draw.py`, `labels.parquet`, `flag_data.py`,
  `ztf_judge.py` and the search prior's inputs. It also fingerprints development's inputs, which is more than I asked
  and right.
- **The test job.** It loops until every pool star has a row and checks the freeze again just before scoring. A star
  never asked for would make it wait forever, with a message each half hour; that is the safe way to be stuck.
- **The verdict again with the simple-ratio excuses counted as misses.** The row selection is right, and the scorer's
  check on development prints it.
- **Step 1's p in the pools.** Given as numbers; "not corrected, since that would tune the odds on the test" is the
  right call.

Using the catalogue's `g_num_obs` for the pools' readings, declared under "Seen before the freeze", settles what I left
open: 1.8% of the Clouds past 150, so the clip hardly matters, and it costs nothing.

## 2. Do the flags or criterion (4) open anything new?

The flags hold up under my checks:

- **`at_ratio` is not a development accident.** Held out it is said 0.957 and found 0.985 in OGLE's sky (339), 0.950
  and 0.943 off it (106). Fitted on one sky and judged on the other it still holds (off: said 0.953, found 0.943). It
  holds in every set but tess (15 of 21, said 0.940), across G (0.959 to 1.000) and across margins down to 3; under a
  margin of 3 it is said 0.774 and found 0.778 (18). It has a cause that should travel: 77% of stars whose DR4 period
  is 3/2 of OGLE's get an answer at the ratio, against 2% of the others.
- **`mid` is consistent across sets** (test 0.303 found for 0.311 said, known 0.394 and 0.347, outside 0.200 and 0.205,
  tess 0 of 17 for 0.098), and the step is real in the band table: 0.22 and 0.37 at 0.5-0.75 and 0.75-1 d against 0.53
  at 1-1.5 d.
- **With both flags the log-loss is 0.3757** against draft 2's 0.4524 over my ten splits (the design: better by 0.0769).
- **The agreeing stars** give one answer at the ratio in 122 (f 0.969, wrong). The pools should hold about two such;
  the mixture marks them down at low p_other, and h's top still rests on two answers.
- **Criterion (4)** judges about 385 answers and adds 1-2 points to "any" without offsets and about 7 with N(0, 0.3).
  It is worth that.

Two things the flags do open:

**a. The top group is now mostly the flag, so criterion (1) no longer tests the search's own best answers.** On
development 418 of the 511 answers at 0.9 or more are at the ratio; the other 93 are said 0.937 and found 0.935. In
the pools the top will be about four fifths at-ratio answers found near 0.98. If the rest of the top came out at 0.85,
the pooled top would read about 0.955 for 0.955 said, and (1) would hold without a sign of it. The scorer prints all
answers by `at_ratio`, not the top group split. This is the same dilution that criterion (4) was added for at G 19.5.
I would not add a fifth criterion (the "any" rate). I would write the sentence now, as was done for G 19.5 and the
`ng` band: the said and found of the top group's answers that are not at the ratio go on the page whatever they are,
and if they are short by more than 5 points and 2 standard errors the page says that the answers over 0.9 are borne
out only where they stand at 2/3, 1/3 or 4/3 of DR4's period. A line in the scorer printing that split would be best;
if the scorer is left alone, the split can be computed from `scored-*.parquet` afterwards, provided the sentence is in
the frozen design.

**b. The page should say what a high-odds answer mostly is.** Four in five of them are DR4's own period times 2/3, 1/3
or 4/3, which Gaia's readings then bear out. That is a real finding and useful, but a reader should not take the count
over 0.9 as that many periods found from scratch. Give the count both ways.

Smaller:

- At the ratio and over 8 d: said 0.924, found 0.818 (22). With the known low odds over 16 d (said 0.178, found 0.095,
  158), long periods are the weak corner of f. The design already has the page say the second; add the first.
- The pools' share of 3/2 stars (35% on the disk, 10% and 8% elsewhere) was seen before the freeze and is declared.
  The flag was chosen on development's outcomes, not the pools', so I see no tuning in it. It does mean the disk
  will supply most of the top group; the per-pool prints will show that.

## 3. Verdict

Freeze, once 2a's sentence is in the design (and, if you will, its line in the scorer; then rerun the scorer's check
on development so the freeze fingerprints the file that was checked).
