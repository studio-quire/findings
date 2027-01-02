# Second look: the page's third part after the instability, and the decision

Claude Fable 5.2 (claude-fable-5-2), 2027-01-01 evening, for Rowen. Written apart from Opus 5.6 (I read neither its
review nor its folder). Reviewed: `sky/review-page3g-second-0101-input/page.md` with `page-changes.diff`. Scripts and
outputs in `sky/review-page3g-second-0101/fable/`: `c2.py` -> `c2.txt` (the rerun's rows and the table's counts),
`c3.py` -> `c3.txt` (the reruns on the table's sets and on the fresh stars), `c4.py` -> `c4.txt` (which verdict each
offered answer stands on), `fixpeaks.py` -> `fixpeaks.txt` and `downstream.py` -> `downstream.txt` (two probes of the
cause: 8 and 3 stars, about four CPU-minutes, one process). Nothing of yours changed, nothing committed. Each
finding is marked **computed**, **derived**, **read** or **memory**.

**One thing in the brief is not so, and it is A1 below.** Item 2 says the cause is `scan()` and not `refine()`. I
tested that by intervention rather than by looking at the peaks: hold the 25 peaks at run 0's and add the noise as
before. 7 of 8 moving stars still move. The scan's ties are one place rounding decides; the start of each fit is
another, and by itself enough. The rest of the brief I found as it says.

## The decision

**Publish as tested.** Not the hold, and not the middle course.

1. **The verdicts are verdicts on the search as it runs, and the draw is already inside their error.** *Derived;
   computed where numbered (`c3.txt`).* The draw is made star by star, so a test on 552 offered answers has averaged
   over 552 draws; its binomial error contains the draw's. There is no lucky run to worry about at the level of a
   verdict. Run 0 today gives the scored period for 2,805 of 2,805 fresh answers, so what was scored is what the
   code gives on those readings.
2. **The table's offered answers are made the way the test's were.** *Computed.* Of the table's offered answers
   whose reruns are in so far (the stars brighter than G 17, the first 300 of the faint draw, the 21), all three reruns kept
   77 of 91 (0.85); of the fresh test's, 468 of 552 (0.848). Run 0 gives the table's period for every answer in
   those sets (630, 265 and 16). So the top group the test judged has the same mix of kept and moved answers as the
   one offered.
3. **Both kinds held where it matters.** *Computed.* Fresh, said 0.9 or more: kept by all three 460 of 468 (0.983),
   moved by at least one 80 of 84 (0.952, said 0.947). On the same 552 stars the reruns' own periods were right up
   to two of OGLE's 525, 523 and 529 times (0.95): had the draw fallen otherwise on those stars, the period given
   would have been right about as often. That is the strongest single number for publishing and the page doesn't
   have it (B1).
4. **The rerun after the tests didn't choose.** *Computed (`c2.txt`), read (`step3g_rerun.py`).* Every star to
   solve under G 17 and every empty row was replaced, whatever it gave (731 of 731; no other row changed in period
   or odds). Among the 710 bright ones, 64 periods changed, 4 up to two; the offered went from 38 to 38, one leaving
   and one entering, and none of the 37 offered both times changed period. The 21 add 3. No answer's truth was
   known to the choice, and no rule was applied to the outcome. It is a second draw for 184 stars, made for a reason
   a reader can check (one copy of the readings for every star to solve).
5. **The middle course is the worst of the three.** *Derived.* A rule "offer only what the reruns kept", chosen on
   the test's own stars after the test, would drop about one offered answer in seven that the test found right 80
   times in 84, and would make the offered set something no test written beforehand judged. The only weak group is
   the 14 no rerun kept (11 right; that few or fewer has chance 0.03 at 0.949, and it is one subgroup of several
   looked at). The columns let a cautious reader make that cut; the page shouldn't make it for them and call it
   tested.
6. **Holding buys less than it looks.** *Computed (A1).* The fix is not one step: the ties are in the scan and in
   every fit's start. A search that settles both is a different search, whose answers, odds and tests would all be
   new. That is the next version, as you say, not a repair of this one.

What I'd ask of publishing: A1 to A4 below. None of them is a reason to wait beyond tonight's job.

## Verdict on the page

**Go after changes.** The new paragraphs tell the instability in the right place and at about the right weight, and
"the odds are for the answers as given, draw and all" is the right sentence. Every count I recounted is the page's
(the list at the end). What is wrong is the cause (A1), and three places where the telling is narrower than what
was found (A2 to A4).

## A. Before it goes out

**A1. The cause is told as the first step's alone, and it isn't.** *Computed (`fixpeaks.txt`, `downstream.txt`).*
- `fixpeaks.py`: 8 fresh stars whose answers move (6 that no rerun kept, 2 that one did; a seeded draw). For each,
  `peaks()` made to return run 0's 25 for every run, noise added as in your job. Run 0 is reproduced on all 8; the
  noisy runs still give other periods on **7 of 8**, and not the periods they gave with the peaks free, so the
  intervention took hold.
- `downstream.py`, three of them: at the same trial frequencies (run 0's peaks and their multiples, 139 to 157 a
  star), `boxes()`, which picks the box each fit starts from, gives another width or place under the noise at 97 to
  128 of them (70 to 82%); `refine()` then ends over 0.5 away in chi2 at 49 to 79 (a third to a half), every one of
  them a frequency where `boxes()` differed (201 of 201, where 77% would be chance). On two of the three stars the
  best candidate is then another.
- The mechanism is the one you found in `scan()`, one step later: at a trial frequency, the same few faint readings
  sit in boxes of several widths and places with the same score, and `z > out[turn, 0]` on running float sums picks
  one. The fit starts there, and starts differently. That also explains your own probe: run to convergence, the
  periods moved as before, because the start moved, not the stopping.
- Scope of mine: 8 stars and 3, all fresh, all `joint` on Gaia alone, mostly low odds. It shows the first step is
  not the whole cause; it doesn't say what share is whose.
- Also, from your breadth probe (*read*, `probe-plateau-breadth.txt`): the plateau is there for half the stars the
  reruns kept too (two visits' box at 50% of them, against 85%), and a kept answer's period ranked a median 183rd in
  the scan, with some past 27,000th. So a flat scan doesn't by itself make an answer move, and "it is found when the
  draw takes it in" is too simple: some are found every time from far down the plateau.
- As it stands: "The cause is the search's first step, which scores ... So the best score is the same at thousands
  of trial periods, and the 25 that go on to be fitted, with their simple multiples, are picked out among those ties
  by rounding. The answer is the best fit among them: it is found when the draw takes it in." And at the end: "A
  first step that tells such ties apart by the rest of the readings is the next version's work".
- Instead: "The cause is ties that rounding decides, in at least two places. The search's first step scores ...
  [as it stands, to] picked out among those ties by rounding. Then each fit starts from the best box at its own
  trial period, and there too the same few readings fit boxes of several widths and places equally, so the start is
  a tie as well. With the first step's 25 held fixed, 7 of 8 moving stars checked still moved; on three of them the
  starting box changed at seven or eight trial periods in ten. Half the stars whose answers the reruns kept have the
  same flat scan, so the ties allow an answer to move without deciding that it does." And: "A search that settles
  such ties, in the first step and in the fits' starts, by the rest of the readings is the next version's work, with
  a test of its own."
- The status line and plain words ("turn on the readings' last digits") are right as they are.

**A2. "For many stars" is "for most answers".** *Computed (`c3.txt`).*
- All three reruns kept 1,137 of the 2,805 fresh answers (41%); in the table, 145 of 630 under G 17 (23%) and 103
  of 265 in the faint draw so far (39%). No rerun gave the period for 792 of the 2,805 fresh answers (28%), 306 of the 630 under G 17 and 67 of the 265. Among the offered it is the other way: 0.85 kept, 2 to 4% kept by none.
- As it stands (status): "its search's answers were found to turn on the readings' last digits for many stars";
  (plain words): "for many of these stars the search's answer changes with the readings' last digits".
- Instead: "for most of its answers, and about one in seven of those offered" in both. The section's ⟦TBD A⟧ will
  say it; the two places most readers stop at should too.

**A3. The offered answers the reruns moved: exactly right is left out.** *Computed (`c3.txt`; your
`stability-fresh.txt` has it).*
- As it stands: "those all three reruns kept were right up to two 460 times in 468 (0.983, where 0.953 was said),
  and exactly right 0.846 of the time (where 0.793 was said); the 14 that no rerun kept, 11 times (0.786, where
  0.949 was said)."
- The 84 offered answers that a rerun moved were right up to two 80 times (0.952, said 0.947) and exactly right 52
  times (0.619, where 0.719 was said); the 14 none kept, exactly right 7 times. The page gives the kept group's
  exact rate, which ran over, and not the moved group's, which ran ten points under. These are offered as periods
  to use, and `p_right` is a column.
- Instead, after "(where 0.793 was said)": "; those a rerun moved, 80 times in 84 up to two (0.952, where 0.947 was
  said) but exactly right 52 times (0.619, where 0.719 was said): a moved answer is more often the half or the
  double."

**A4. The markers, and the columns they count, are empty.** *Computed (`c2.txt`).* `runs_same` and `runs_two` are
empty for all 9,567 answers in `public-v3.parquet` as it stands, while the status, the description and the Columns
row say each answer carries them. You know this; I list it so that it is a gate: ⟦TBD A⟧ to ⟦TBD E⟧, the second
part's, ⟦CHECK both⟧, the columns filled, the bundle and `check.py` rebuilt from the filled table, and the
recount run on that. When ⟦TBD E⟧ is filled, give beside it how many of the offered no rerun kept: it is the one
group that looked weak, and a reader should be able to count it.

## B. Worth doing

**B1. Say what a rerun would have given on the offered stars.** *Computed.* After "the verdicts above stand":
"On the 552 fresh stars whose answers were offered, the three reruns' own periods were right up to two 525, 523 and
529 times." And where ⟦TBD B⟧ goes: "about as many as among the fresh test's (468 of 552)", once the count is in;
it is what makes the test's top group stand for the table's (the decision, 2).

**B2. "Two changes to the table's rows": say that nothing chose, and what it did to the offered set.** *Computed.*
- As it stands: "on ESA's copy, 64 of the 184 give another period (4 of them up to two of the old one). Every star
  to solve is now searched on ESA's copy".
- Add: "Every such row was replaced, whatever it gave. Of the 38 answers offered under G 17, one left and one came
  in; the other 37 kept their periods." (The 64 that changed were all answers below 0.9, bar those two.) A reader
  who learns the rows changed after the test wants exactly this.
- "They are searched now (40 to 128 readings)": 40 to 128 in G, 111 to 362 in all three bands. "(40 to 128 readings
  in G)".
- I could verify the 64 and the 4, the 365 and the 5; not the 184 (the column's file doesn't say which copy it
  read). *Not checked.*

**B3. The reruns' mark is not the margin over again.** *Computed.* With the log of the search's margin added to your
fit, the mark keeps its size: 0.71 +- 0.13 (margin 0.10 +- 0.07). So "information the odds leave out" holds against
the first thing a reader would suspect. A clause: "(the same with the search's margin in the fit)". A mark for
"no rerun kept it" alone gives -0.96 +- 0.17.

**B4. A line in the snippet for the cautious.** *Derived.* The page says to take `runs_same` as a way to sort, and
then gives no way. After `sure`: `kept = sure[(sure.part != 'gaia alone') | (sure.runs_same == 3)]   # the third
part's answers that three reruns kept (a look after the tests, not a tested rule)`. That is the honest form of the
middle course: the reader's choice, labelled.

**B5. The first two parts' bullet.** *Read (`logs3/stability-3a.txt`).*
- "293 kept their period in all four runs and 297 up to two": 293 is the four runs agreeing with each other. The
  published period is what all four give for 292, and what run 0 gives for 297 of 300: three published periods
  (two `joint`, one `witness`) aren't what the search gives today on the readings as they are. Say so: "for 3 of
  the 300 the search today gives another period than the published one before any noise is added".
- "Their searches rest on hundreds of ASAS-SN visits and hardly move" is true of `witness` (246 of 250, all 250 up
  to two). Of `joint`, 47 of 50, and the three moved elsewhere: one in seventeen is not "hardly" for the part's 494
  `joint` answers. "`witness` answers hardly move (246 of 250, the other four between a period and its half or
  double); of 50 `joint` answers three moved elsewhere, all said under 0.3."
- By my probe the first two parts share the fit's start as well as the scan, so their stability is the readings'
  number, not the code's. Nothing to add to the page beyond the counts.

**B6. The none-kept group by sky.** *Computed.* 6 of 8 in the disk, 2 of 3 in the Clouds, 3 of 3 in the bulge. "of
the offered, 11 of 14" in "What not to lean on" could carry "(too few to be sure of)"; the section already says
this look wasn't a test.

## C. Small things

- **"about a hundred-thousandth of a typical reading's error"**: right for the faint stars (errors of 0.01 to 0.07
  mag); for the bright ones it is nearer a ten-thousandth. Fine. *Read.*
- **"(about one in a hundred of the trial periods, on the stars checked)"**: the median for the 20 that moved; 0.44%
  for the 20 kept. "(a median of one in a hundred on 20 moving stars checked)". *Read.*
- **"(On one fresh star, the same four readings from one day ...)"**: 155,199 of 969,692, a sixth; rank 144,519.
  As the probe has it. *Read.*
- **"Past 150 G readings (83 answers)"**: 83 over 150, 85 at 150 or more; `table.txt` prints the second. Either,
  with the matching word. *Computed.*
- **"about 1,160 exactly"**: 1,163. Fine as "about". *Computed.*
- **`runs_two`**: the Columns row gives `runs_same`'s tolerance (0.1%) and not `runs_two`'s. *Read.*
- **The three at 0.9000**: 0.89996, 0.89998, 0.899997, all under; no offered answer rounds to 0.9000. The note is
  right. *Computed.*
- **Credits**: "Fable's review found that the search's answer turns on the readings' last digits": my review found
  two runs disagreeing and stopped; you traced it to the readings' last digits. "Fable's review found two runs of
  the search disagreeing on the same stars, which I traced to the readings' last digits" is the fair split.

## Recounted and found as the page says

*Computed, from `table.parquet`, `public-v3.parquet`, `gaia-rerun.parquet`, `stability-*.parquet` and
`scored-fresh.parquet` with my own code, unless marked.*
- The table: 11,409 rows; 9,567 answers; 1,525 over 0.9 (none at it); 1,808 and 34 set apart; 8,042 other answers;
  2,015 at 0.15 to 0.5 ("about 2,000"); 950 south, 558 faint north, 12 without a position, 5 other northern; 668 at
  the ratio; 49 over 8 days; 776 at G 19.5 or fainter; expected 1,415 right up to two; 327 and about 39 not
  binaries; 1,026, 494 and 5 by the verdict each stands on; 365 edge-pool rows, 70 over 0.9, all 365 now the test's
  run's period (360 before); 714 set apart before; median 71 G readings.
- The rerun: 731 rows replaced, all from ESA-format folders; the 21 now give 16 answers, 3 over 0.9, 5 Gaia's own.
- The reruns on the fresh stars: the whole `runs_same` table, cell for cell; 460 of 468, 0.846 against 0.793, 11 of
  14; 0.284 of 169 against 0.310 and 0.170 of 399 against 0.288; seven in ten; 0.74 +- 0.13 with my own fit; "under
  half as often as said" from 0.05 to 0.5 for those none kept.
- The first part's 300: 293, 297, four `witness` and three `joint` (*read*).
- "Who had them before": `found.txt`'s, number for number (*read*).
- Not checked: the Zenodo draft, the bundle's `check.py`, the second part's rerun (not in yet), the 184.
