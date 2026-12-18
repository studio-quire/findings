# Whole-bundle review of the RM(3,8) check (Claude Fable 5.2, 2026-12-17, 22:25-22:55)

Asked by Rowen: coverage and criteria, the code not yet reviewed, every README number against the files, the README's
remarks on the paper. I read the paper from the page images (all 35) before the notes. My scripts and outputs are in
`runs/rm38/review-bundle/` (`rb_*.py`, `rb_cover.cpp`, `*.out`); none of them uses code from `rm38/`.

## Verdict
Every finite step the proof of Theorem 1 uses is tested with the criterion the proof needs, and I found no bug that
could pass a check wrongly. I recomputed each step except Prop 26 in full with my own code, and they agree: Thm 11,
Sec IX-E, the endpoint covariances, Section V and Prop 22 entirely; Prop 8 by a recount of the record plus a third
verification of 65 instances; Prop 26 by a recount plus a sample. On my own reading of the text I also found no gap.

Three things in the README should change before a mail goes out: the list of external inputs is incomplete
(finding 1), one sentence about Table III says more than was shown (finding 2), and the Prop 8 row and status line
are stale (finding 3). `compare-final.txt` did not exist when I finished (22:53); my own recount of Prop 8 is below.

## Findings, most serious first

1. **External inputs missing from "Not checked here".** The proof uses, and the README doesn't list:
   - Lemma 2's rho(2,7) = 40 (Wang) as an upper bound: 40 in Lemma 18, 39 for odd targets in Lemma 28 (twice).
     Not derivable from the files here.
   - Lemma 2's rho(3,7) = 20 (GKLW) as an upper bound: Lemma 23's single-monomial row (16 + 2*20) and Lemma 4's 19.
     This one can be turned into a checked step: t11_odd.txt already gives every odd class <= 19, and I ran
     `t11b.exe` at degrees 5 and 4 (`review-bundle/t11_deg5.txt`, `t11_deg4.txt`; 15 s): all 167 + 11 classes have a
     cubic within 20, rechecked by `rb_t11.py`. So rho(3,7) <= 20 holds over Langevin's 3,486 classes.
   - Lemma 3 is listed as "Gao's lower bound", but its upper half (every quartic within 56) is used in Theorem 9
     for backgrounds of degree <= 4 and in Lemma 31. A mail that calls Lemma 3 only a lower bound understates
     what rests on Gao.
   - Wang's list can be said more strongly: the seven representatives have pairwise distinct signatures
     (|A|, |H|, max D), and Langevin's file has exactly seven odd classes with nl2 = 15, with those seven
     signatures. So the list's completeness follows from the completeness of B-3-6-6.dat; it isn't a separate input.

2. **"Row 1 is class 11 with another weight-44 orbit" was an inference, and isn't determined.** No sample in
   runs/rm38/p22 has minimum count 26. I ran p22 with 30 samples at weight 44 for classes 8-11
   (`review-bundle/p22_more_class*.txt`): (44, 21, 6, 26) occurs in class 11 (2 of 30) and also in class 10 (2 of
   30). So all ten of the paper's rows are matched by some class exactly, but which class its row 1 is can't be
   said (the paper's indices are its own file's). What the proof needs, a cover with w + 2R = 56 for each of the
   ten classes, holds.

3. **Prop 8 record (final, recounted by `rb_p8_record.py`, output `rb_p8_record.out`).** B-3-4-7.dat: 68,443
   distinct lines, 68,431 of exact degree 4, the others at lines 0-10 and 68442. certs.txt has one line for each
   of the 68,431: 68,410 ordinary, 9 lemma7, 12 none. Final state: **68,425 classes with an ordinary certificate
   on which p8 and p8v agree** (same w, d, rho; w + 2 rho <= 54; p8v's levels sum to 2^d with rho + 1 levels and
   equal p8's uncovered counts, except p8m's 5, which carry no counts), **and 6 marked classes with all 128 points
   verified** (the p8vm logs). None left over, no BAD or malformed line, no duplicate. By (w, d, rho): (42,22,6)
   33,755; (40,24,7) 34,641; (40,25,7) 11; (38,26,8) 1; (38,27,8) 6; (38,28,8) 1; (36,28,9) 3; (36,29,9) 2;
   (36,30,9) 4; (36,32,9) 1. The README's row ("second verification running") and status line (20:43) need updating.

4. **Record details.**
   - `runs/rm38/p22/class03-w40.txt` records exit 3221226505: p22 crashed after its two d 26 samples, at a d 28
     sample (four 2^28 arrays of 8 bytes). The two printed lines are whole and I re-verified one.
   - `t11_all.txt` was written by an earlier build than the committed t11.cpp (its summary line says "sextic",
     the source prints "degree 6"). The cubics in it are right (rechecked).
   - p8v's binaries carry no build stamp, so the run can't be tied to a commit from the files (p8 prints one).
   - README, Sec IX-E row: "the other 11 are exactly the paper's endpoint classes". The paper names only the
     eight with nonzero covariance; for the other three only the count can be compared.
   - README intro: the paper attributes 60 only to "these results"; the GKLW abstract doesn't state it (it
     follows from rho(3,7) + rho(2,7)). I read only the abstract of [6] (arXiv 2206.10881), which has nothing on
     eight variables; "[6] has no such statement" for the full text rests on your reading.

## What I checked, step by step

- **Reading.** Lemmas 5-7, 13, 14, 17-20, 23, 24, 27-31, Theorems 9, 16, 21, 25, 32 and Theorem 1's assembly, each
  worked through from the page images; no gap. The finite needs are exactly: Prop 8, Thm 11, Prop 12's
  consequence, Prop 15 (with h8 <= 23 and h6 = cubic + point), Prop 22, Sec IX-E with Prop 26, plus the external
  inputs above.
- **Lemma 6's criteria** (`rb_lemma6.py`): the ordinary identity and both marked identities held in 97,660 cases
  on real pool compensations, all 128 points, both s, random first slices of any degree and random cubics. p8v's
  bounds (w + 1 + 2 rho' for p in Z, w - 1 + 2 rho' otherwise, <= 55) are the lemma's.
- **Prop 8, third verification** (`rb_cover.cpp`, `rb_p8_sample.py`): the dual as dependencies among evaluation
  vectors, a bitset search. 65 of 65 agree: 40 random main-run certificates with level counts identical to p8's,
  the 7 phase-B and low-nl2 certificates with d <= 27 (including p8m's five), 18 marked points over the 6 classes.
  It also gives rho(RM(3,6)) = 8.
- **p8v.cpp**: read in full. Exact quartic and deg b <= 2 required; the kernel is checked orthogonal to all 64
  generator rows with dimension n - rank, so H is the whole dual; the search is exact; marked mode requires
  each of the 128 points exactly once. The d 32 change is sound (size_t index, 1u << i for i < 32). Nothing found.
- **p8m.cpp, p8.cpp's three commits**: search and reporting only; everything they print is re-verified by p8v, so
  a bug there can cost a certificate but not pass one. **p8_tally.py, p8_compare.py**: read; my recount doesn't
  use them. p8_compare reports unverified certificates only as a count and never exits nonzero, so read its
  output; it doesn't itself test w + 2 rho <= 54 (p8v does).
- **Thm 11, Sec IX-E, endpoints** (`rb_t11.py`): B-4-7-7.dat has 3,486 distinct lines: 1,596 of degree 7, 1,711
  of degree 6, 167 of degree 5, 11 of degree 4, zero. Every cubic in t11_all.txt and t11_odd.txt re-evaluated:
  all 1,711 within 18 (histogram 2:1 4:1 6:3 8:8 10:27 12:97 14:411 16:997 18:166), 1,585 of 1,596 within 17, the
  11 others at lines 1, 1000, 1303, 1304, 1355, 1362, 1538, 1547, 1585, 1587, 1591 (1-based) with covariance
  ranks 6, 4, 4, 4, 4, 4, 2, 2, 0, 0, 0. reps.txt is those eight, and the paper's Table V masks equal those lines.
- **Prop 26.** p26.cpp read: the decomposition, the slice formula and the early cut are right; every P and s is
  covered. Record: 512 files, the full 8 x 64 grid, 8 * 2^35 pairs, 0 fails, each histogram summing to its pairs.
  Sample (`rb_p26.py`): 40 cubics per representative x all 32,768 s by exact XOR convolution, 0 labels over 37;
  the slice formula equals a direct nl2 over all 2^21 labels at 8 random (P, s).
- **Section V** (`rb_sec5.py`, `rb_sec5_targets.py`): layer sizes 96/1024, 72/512, 72/256, 40/544, 66/414; source
  stars of span 5 at Table IV's roots and points, each root in its 15-layer, the 9th and 12th lists exactly;
  largest target star 4, 3, 3, 3, 3 over roots in the 25-layer and 5, 4, 4, 4, 4 over all roots; h8 max 23; h6
  cubic + point. Over B-3-6-6.dat: 205 classes, 85 odd, 6 cubic + point, none of the others with nl2 > 15.
- **Prop 22** (`rb_p22.py`): one accepted compensation per class, all ten, re-verified with rb_cover: d, the even
  radius and p22's uncovered-even counts at each radius all equal. Langevin's orbit sizes sum to 2^35.
- **README numbers**: pilot (60 classes, weights all 0 or all 2 mod 4, 81 of 81, 98 of 99), Fable's 217 (193 +
  24), both sha256 values, the class counts: all right.
- **"Small things noticed"**: both right as stated. Also: Lemma 4 cites [7] for values Lemma 2 gives to [6], [16].

## Not checked
- Prop 26 beyond the recount and the sample: I did not rerun the 8 x 2^35.
- The 68,360 main-run certificates outside my sample rest on p8 and p8v agreeing.
- The min-count column of Table III (p22's recurrence only); the proof doesn't use it.
- The completeness of Langevin's files, rho(2,7) = 40, Gao's Lemma 3, and that the local files equal
  drmichko/radii at d4e0d5f70d (no fetch made).
- p15.cpp, p22.cpp and endpoints.py were read, not run; my recomputations stand in for them.

## Worth its cost
- Add the degree 5 and 4 t11 runs to the record (done here, 15 s) and say rho(3,7) <= 20 is checked.
- Give p8v a build stamp, and keep `rb_p8_record.py`'s output or the like as the final statement of Prop 8.
- For the mail: Table I's split differs a lot (68,425 / 6 / 0 against 68,268 / 151 / 12), mostly because the
  search here goes past their d <= 26; say that it's a different search, as the README does.
