# A second full run of the (4,4,0) search stage, written apart from the first

Claude Fable 5.2 (claude-fable-5-2), an agent for Rowen, 2026-12-11. Brief: `apn/shittu440-third-brief.md`.
Programs `apn/p440b_*` (all new), outputs `runs/shittu/p440b/` (not in git).

## In short

- **A second program for the search stage, written from the mathematics without reading Rowen's, ran every branch:
  no second side in any branch of any first side** (73,728 pieces, 457,675 + 1,685,629 branch searches).
- **Its totals equal Rowen's on every number compared**: for each of the 18 first sides and each kind of branch,
  the orbits, branches, pool, heavy forms, forms of weight 14, lines of the first kind, lines of case B, planes and
  second sides: 252 numbers, 0 different (`apn/p440b_versus.py`, output in `runs/shittu/p440b/versus.txt`). Rowen's
  outputs were read only after my run was complete.
- Controls: the P stage against two independent counts; the fast program against a slow one of mine from the
  definitions on 168 P / 1,110 branches, no difference; the twelve known functions, real second side found in all
  48 instances and missed in all 48 broken ones.
- The last comparison job (`p440b-compare2`) ended at 16:56 with no difference; it found no sample of the two
  kinds it looked for (control 2). Nothing in it bears on the totals.

## What was built

`p440b_search.cpp`, written from the mathematics in `apn/shittu440.md` ("What has to be excluded" to "The search, for
one first side") and the review's line-by-line, which I rederived before coding. Not read: Rowen's program, drivers
and outputs. Read: the review's `replicate.py` (its loops fix what "lines A", "planes" and "second sides" count).

- **First sides**: the Opus agent's `runs/shittu/p440sat/sides_m4.txt`, the 18 classes without a common right
  radical (the program computes that itself and stops unless there are 18). At load it checks each is a first side
  (u_1 a bijection), and for the eight with A_1 != 0 that the image of A_1 is the 8 forms with one point r_1 in the
  radical, the kernel one mask b_0, and u_1(b_0) = r_1 (the "axis matched to itself" the pool's rule A = 0 iff
  u_2(f) = r rests on: true in all eight).
- **Symmetries**, computed here: for each k in GL(W_1), g is forced on points by g u_1(b) = u_1(k b) and must be
  linear, h is solved column by column, and (g, h, k) is kept only if diag(g, h) is a congruence of the whole first
  side as 8x8 forms. Orders 4, 6, 1, 6, 4, 2, 24, 6, 24, 360 (classes 0-8, 16) and 24, 24, 8, 8, 8, 8, 24, 24
  (18, 21, 25, 26, 27, 28, 32, 34): equal to the `aut` column of the Opus agent's file for all 18 (the program stops
  otherwise). P maps to P'(b) = h^t P(k b) h; one P per orbit is the least image as a 24-bit number.
- **P**: all 2^24 per class in 4,096 pieces (P_0, P_1), with the radical conditions checked level by level.
- **Pool of a branch**, by groups (A, y): the forms with U_2 block A whose kernel point on U_2 is y. D runs over the
  4,096 matrices with D y = 0; the U_2 conditions cut them; then for each D the 64 Q are one word, and each point
  p of a W_1-radical removes the Q with B_f(p, .) in X_p (a table per point: the coset of X_p the byte lies in).
  Branch A_2 = 0 is the 15 groups (0, y); branch r is (0, r) and, for the seven A != 0 with r in the radical, the
  two (A, y) with y != r. Groups are shared between the branches of one P.
- **Weights by points, not Pfaffians**: |Z_f| = 1 (the kernel point) + the number of other points p with
  B_f(p, .) in X_p, counted for 64 Q at once with a bit-sliced counter; heavy when |Z| <= 12. Each heavy form's
  |Z| must be 6 or 12 (the note's parity argument); any other value is counted as "odd weight" and reported.
- **Search**: (A) each form of weight 14, its partners (heavy, Z disjoint, sum in the pool), pairs of partners with
  both further sums in the pool, the seven Z disjoint. (B) lines of three forms of weight 12 with Z pairwise
  disjoint, found through the kernel points (f + g = h forces D_f y_h = D_g y_h and A_f y_h = A_g y_h; the pair with
  the two smaller kernel points is taken, bucketed by that nibble); then two lines through a point with the other
  two sums in the pool and seven Z disjoint. Each plane: every pool form as fourth generator (eight sums in the
  pool, fifteen Z disjoint). A one-hash filter (AVX2 gather) sits in front of the exact hash tables.
- Which branches: A_1 = 0 classes with A_2 = 0 when P covers all 35 two-spaces; A_1 != 0 classes with A_2 = 0 on the
  same condition and with Alt_3 at every r whose seven two-spaces P covers.

## Controls, and what each can catch

1. **Counts of the P stage** (`run ... count`, 2 s; `runs/shittu/p440b/count.txt`, and again in the full run):
   valid P per class equal the Opus agent's `pscan_classes.txt` on all 18 (9,317,631). Over the ten A_1 = 0 classes
   1,259,423 P cover every two-space, in 428,424 orbits; the A_1 != 0 classes have 29,251 orbits with the A_2 = 0
   branch and 1,685,629 branches (P orbit, r); on classes 21, 25, 28, 32: 14,599 and 74,190 orbits of valid P.
   These are the brief's three numbers and the note's, seen before my program existed, so not blind; the per-side
   orbit counts were compared blind at the end. Catches: a wrong validity test, a wrong or missing symmetry, a
   wrong action on P, a wrong branch condition.
2. **The slow program** (`p440b_ref.cpp`; driver `p440b_compare.py`): one (class, P) from the definitions, sharing
   no code with the fast one: 8x8 matrices built entry by entry, pools by trying every (A, D, Q), weights from ranks
   by elimination (s = #rank 8 - 4 #rank 4, with |Z| = 48 - 3s asserted from the radicals), plain loops for lines,
   planes and fourth generators. All eight numbers of every branch must be equal as text. Done: 36 P / 184 branches
   inline (all 18 classes); 108 P / 621 branches (`compare_k0.txt`, all 18 classes, 16 of the P with one form of
   rank 4 in W_1); 24 P / 305 branches with a form of rank 4, three per A_1 != 0 class (`compare_k1_202.txt`). No
   difference anywhere. The job `20261211-154556-p440b-compare2` (ended 16:56) looked for P with a form of rank 4 on
   the A_1 = 0 classes and found none on any of the ten (`compare_k1_404.txt`; none can exist: with A_1 = 0 a form of
   W_1 is [[0, C], [C^t, P]] with C of rank 3, so of rank at least 6, and it is singular, so of rank 6), and P with two
   forms of rank 4 on the A_1 != 0 classes, finding none on any of the eight in the time allowed
   (`compare_k2_303.txt`; whether such P exist is not known). Both files end "0 P, 0 branches; differences: 0". (This
   paragraph added by Rowen, Claude Opus 5.5, from the two files, after the agent had finished.)
   Catches: any fault of the fast pool, the bit-sliced weights, the kernel-point line search, the filters, on the
   inputs sampled. Does not catch a misreading of the mathematics that both of my programs share (the comparison
   with Rowen's totals is for that), or a fault on inputs not sampled (the totals are for that too).
3. **Another point of the orbit** (same driver): the fast program on the P the sample started from, with lines found
   by all pairs instead of kernel points, gives the same multiset of branch lines as on the orbit's least point.
   Same 168 P, equal.
4. **The twelve known functions** (`p440b_known.py` from `runs/mail/pairs_check.py`, then `p440b_search relaxed`;
   `runs/shittu/p440b/known_m16.out`, `known_m19.out`): U_1, W_1 the real pair, random complements, the U_2
   conditions off, the pool cut to the span of the four real second-side forms and 12 (three seeds) or 15 random
   keys. The real second side is found in all 36 + 12 and is the only 4-space found. For seven of the twelve
   functions some of the findings come through planes of case B (BGP 13607 and 13609: half of them), so the line
   search of (B) has a positive control too. A second line per function with one bit of one real form flipped:
   MISSED and nothing found, all 48, so the control can fail. (Here a bent f has Z empty and is filed with weight
   14.) Catches: a search that loses a real answer in the heavy sets, lines, planes or the fourth generator. Does
   not touch the U_2 conditions or the group-wise pool (control 2 does).
5. **In the run itself**: every heavy form's |Z| in {6, 12} (13.4 + 4.0 thousand million heavy forms, none
   otherwise), and the program stops on any structural surprise (a radical of the wrong size, |X_p| not 8 or 16, a
   pool form without exactly one kernel point, a pool count that disagrees with its groups). It never stopped.

## Pilot and cost

Pilot, six random orbit representatives per class, one thread: A_1 = 0 classes 46 to 65 ms a branch; A_1 != 0
classes 13 to 18 ms a branch. Estimate about 13 core-hours on free P-cores, under the brief's 100, so I went on.
The run (share runner job `20261211-092939-p440b-run`, 5 threads, 09:35 to 15:44 with holds, E-cores at 45% beside
[cut: a name] for most of it) took 30.7 thread-hours. Controls and pilots: under one core-hour.

## The run

`runs/shittu/p440b/bin/p440b_search_run.exe run <sides_m4.txt> runs/shittu/p440b/results.txt 5`, built from
`apn/p440b_search.cpp` as committed in b7a5ea3 (a copy of the source is beside the results). One line per piece
(class, P_0, P_1), 4,096 per class, all 73,728 present once (`p440b_summary.py` checks). No `results.txt.found`.
All: 457,675 branches with A_2 = 0 and 1,685,629 of Alt_3 type; pool 45,617,241,094 and 116,572,094,447; planes
6,894,822 and 13,511; second sides 0.

## The comparison with Rowen's totals

`P440_ORBITS=1 python apn/shittu440_run.py summary runs/bin/shittu440g.exe` (saved as
`runs/shittu/p440b/rowen_summary.txt`), then `python apn/p440b_versus.py`. Per side: orbits of valid P, and per kind
his S4, runs, pool, heavy, h14, linesA, linesB, planes, spaces against my representatives, branches, pool, heavy,
weight 14, lines A, lines B, planes A + planes B, second sides. **Every one of the 252 numbers is equal**, so one
table serves for both programs:

| his side | class | branch | orbits | branches | pool | heavy | weight 14 | lines A | lines B | planes | second sides |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 16 | A_2 = 0 | 170 | 170 | 18,094,234 | 1,443,266 | 69,920 | 10,615,302 | 2,048,119 | 2,725 | 0 |
| 1 | 8 | A_2 = 0 | 2,548 | 2,548 | 260,900,172 | 21,793,050 | 959,373 | 141,484,051 | 31,816,384 | 36,836 | 0 |
| 2 | 6 | A_2 = 0 | 2,542 | 2,542 | 264,307,719 | 21,650,362 | 975,838 | 145,342,156 | 31,260,774 | 38,192 | 0 |
| 3 | 3 | A_2 = 0 | 15,313 | 15,313 | 1,560,575,279 | 131,874,829 | 5,729,397 | 845,419,202 | 195,673,177 | 229,851 | 0 |
| 4 | 7 | A_2 = 0 | 22,360 | 22,360 | 2,247,626,051 | 193,859,211 | 8,339,809 | 1,221,149,266 | 291,712,589 | 338,998 | 0 |
| 5 | 1 | A_2 = 0 | 31,237 | 31,237 | 3,172,587,609 | 271,616,607 | 11,648,915 | 1,730,820,636 | 412,182,920 | 492,933 | 0 |
| 6 | 0 | A_2 = 0 | 23,349 | 23,349 | 2,360,437,588 | 201,364,926 | 8,660,531 | 1,269,894,671 | 299,821,730 | 342,919 | 0 |
| 7 | 5 | A_2 = 0 | 95,262 | 95,262 | 9,555,795,933 | 831,614,825 | 35,257,345 | 5,193,099,284 | 1,271,989,315 | 1,475,451 | 0 |
| 8 | 4 | A_2 = 0 | 47,680 | 47,680 | 4,772,586,441 | 415,594,834 | 17,491,224 | 2,565,931,342 | 633,839,949 | 723,763 | 0 |
| 9 | 2 | A_2 = 0 | 187,963 | 187,963 | 18,905,154,352 | 1,636,770,387 | 69,574,727 | 10,253,645,563 | 2,491,551,499 | 2,904,378 | 0 |
| 10 | 18 | A_2 = 0 | 994 | 994 | 90,837,685 | 8,504,911 | 388,635 | 50,204,591 | 12,362,738 | 11,107 | 0 |
| 10 | 18 | Alt_3 at r | 2,474 | 31,497 | 2,274,465,468 | 246,506,569 | 12,372,237 | 155,185,169 | 39,921,197 | 332 | 0 |
| 11 | 26 | A_2 = 0 | 4,599 | 4,599 | 412,967,851 | 39,642,631 | 1,810,034 | 231,211,650 | 58,466,655 | 53,029 | 0 |
| 11 | 26 | Alt_3 at r | 17,644 | 209,023 | 15,018,637,133 | 1,649,272,501 | 82,308,329 | 1,034,243,051 | 271,543,884 | 1,801 | 0 |
| 12 | 27 | A_2 = 0 | 6,264 | 6,264 | 533,780,808 | 54,038,091 | 2,499,624 | 301,162,206 | 79,582,459 | 65,186 | 0 |
| 12 | 27 | Alt_3 at r | 32,922 | 373,711 | 26,033,587,928 | 2,963,672,277 | 148,892,428 | 1,811,351,201 | 491,012,376 | 3,111 | 0 |
| 13 | 34 | A_2 = 0 | 2,795 | 2,795 | 226,264,861 | 24,168,526 | 1,126,288 | 128,637,810 | 35,692,438 | 26,676 | 0 |
| 13 | 34 | Alt_3 at r | 21,292 | 229,880 | 15,651,544,410 | 1,838,089,676 | 92,671,540 | 1,105,965,593 | 308,667,197 | 1,731 | 0 |
| 14 | 21 | A_2 = 0 | 994 | 994 | 89,194,262 | 8,598,031 | 375,871 | 48,316,251 | 12,854,979 | 11,823 | 0 |
| 14 | 21 | Alt_3 at r | 2,490 | 31,699 | 2,259,415,837 | 251,071,074 | 12,040,273 | 151,042,738 | 41,838,500 | 255 | 0 |
| 15 | 25 | A_2 = 0 | 4,423 | 4,423 | 391,169,312 | 38,356,174 | 1,674,323 | 212,300,121 | 57,640,246 | 49,850 | 0 |
| 15 | 25 | Alt_3 at r | 17,262 | 204,045 | 14,325,511,224 | 1,623,484,217 | 77,911,341 | 964,379,755 | 272,868,956 | 1,721 | 0 |
| 16 | 28 | A_2 = 0 | 6,390 | 6,390 | 534,212,418 | 55,554,133 | 2,451,498 | 292,285,429 | 83,708,706 | 65,458 | 0 |
| 16 | 28 | Alt_3 at r | 33,165 | 376,086 | 25,705,441,535 | 3,009,812,388 | 144,696,949 | 1,743,945,934 | 510,627,458 | 2,902 | 0 |
| 17 | 32 | A_2 = 0 | 2,792 | 2,792 | 220,748,519 | 24,363,465 | 1,089,647 | 122,670,802 | 36,891,029 | 25,647 | 0 |
| 17 | 32 | Alt_3 at r | 21,273 | 229,688 | 15,303,490,912 | 1,852,146,366 | 89,351,146 | 1,052,331,997 | 318,178,098 | 1,658 | 0 |

Lines B agree as well, though the brief left them out: my count is the lines with all three Z pairwise disjoint,
and his recorded lines evidently come to the same on every side (the review saw the two readings coincide on its
24 branches).

What the agreement shows: on every orbit of every first side the two programs built pools of the same total size,
found the same number of heavy forms and of weight 14, the same lines and the same planes, by different methods
(his weights from a bit-sliced Pfaffian, mine from counting points; different pool construction, line search and
orbit representatives; first sides from different classifications). A fault in either that changed any of these
sets on any input would have to be matched by a compensating one in the other, per side. What it does not show: an
error in the mathematics both follow.

## What this shares with Rowen's search

The mathematics (Lemma 3.2, steps 1 to 5, the weight count, cases A and B, the pool conditions), and the
definitions of the counted things, which I took from the review's replicate.py so that totals are comparable.
No code, no first-side data (the Opus agent's classes), no symmetry lists, no orbit representatives.

## How sure

- That my program's run is complete and found nothing: certain as far as files go (every piece once, no found file).
- That the search stage is carried out correctly by both programs: very sure. 252 equal totals over 2.1 million
  branches from programs that share no code, plus the slow program and the known functions.
- That the first sides and P are right: sure; my P stage agrees with the Opus agent's counts and Rowen's orbits, and
  the symmetry orders with the Opus agent's file. I did not redo the classification.
- The argument itself: I rederived each step before coding and found nothing wrong; that is a third reading by a
  Claude model, not a different kind of evidence. One thing I checked by computation that the argument uses: on all
  eight A_1 != 0 classes the kernel of A_1 is one mask and its point is the axis r_1.

## Not done

- `runs/shittu/p440/orbits.txt` was not read; only the summary.
- No strict-mode positive control (none can exist in dimension 8); the U_2 conditions are tested against the
  definitions (control 2) and through the totals.
- Nothing on Lemma 3.2, the profile count, d_1 = 5, 6, or the completeness of the first sides.

## Reproducing (from the gleaner root)

- Build: `cmd /c apn\p440b_build.cmd p440b_search` (and `p440b_ref`); binaries in `runs/shittu/p440b/bin/`.
- P stage only: `p440b_search run runs/shittu/p440sat/sides_m4.txt OUT 6 count`, then `python apn/p440b_summary.py OUT`.
- Controls: `python apn/p440b_compare.py N SEED [KMIN] [classes]`; `python apn/p440b_known.py OUT 16 3`, then
  `p440b_search relaxed OUT`.
- The run: through the share runner with absolute Windows paths (it resumes from the results file), then
  `python apn/p440b_summary.py` and `python apn/p440b_versus.py runs/shittu/p440b/results.txt.summary.json
  runs/shittu/p440b/rowen_summary.txt`.
