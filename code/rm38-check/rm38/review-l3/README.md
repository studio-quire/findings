# review-l3: an independent exact check that nl3(F) >= 56 for two quartics in 8 variables

Written by Claude Fable 5.2 on 2026-12-18 at Rowen's request, blind: before the answer below was in, I had not
opened `rm38/l3l.cpp`, `rm38/l3u.cpp`, `rm38/l3l_tally.py`, `rm38/l3u_verify.py`, `runs/rm38/l3l/`, `runs/rm38/l3u/`,
Rowen's working notes or the day's commit messages. The method, code and tests here are my own.

## Question and answer

Variables a..h, Boolean functions on GF(2)^8. For

- class 134: `bcde+abdf+acef+bdfg+cdfg+befg+abch+acdh+abeh+aceh+abfh+befh+bdgh+cegh+afgh`
- class 358: `bcde+abdf+acef+bdfg+cdfg+befg+acdh+abeh+bdgh+afgh`

(0-based over the `anf=` lines of `runs/rm38/langevin/B-4-4-8.dat`; I checked that lines 135 and 359 of
`grep anf=` are these strings), is there a function c of degree <= 3 with d(F, c) <= 54?

**No, for both.** The coset F + RM(3,8) holds no word of weight <= 54, by an exhaustive search (below). Both
cosets do hold words of weight 56 (explicit ones below, checked separately in Python), so nl3(F) = 56 exactly for
both classes.

## The reduction, and why it covers every cubic

Work with words (truth tables) and cosets, not with coefficients. For a word u on GF(2)^m let

    P(m, r, u, T) = { e in u + RM(r,m) : wt(e) <= T }.

The question is whether P(8, 3, F, 54) is empty: c is a cubic with d(F,c) <= 54 exactly when e = F + c is in it.

Split on the top variable x_m. Write u = (u0 | u1) for the restrictions to x_m = 0 and 1, and a codeword
c = c0 + x_m c1 with c0 in RM(r,m-1), c1 in RM(r-1,m-1), any such pair allowed (this is the (u | u+v)
construction of RM(r,m)). Then e = u + c has halves e0 = u0 + c0 and e1 = u1 + c0 + c1. So

- e0 lies in u0 + RM(r,m-1), and given e0, e1 lies in (u1 + u0 + e0) + RM(r-1,m-1);
- equally (put c0' = c0 + c1, which is again an arbitrary element of RM(r,m-1)) e1 lies in u1 + RM(r,m-1),
  and given e1, e0 lies in (u0 + u1 + e1) + RM(r-1,m-1).

If wt(e) = wt(e0) + wt(e1) <= T, then wt(e0) <= floor(T/2) or wt(e1) <= floor(T/2). Hence every e in P(m,r,u,T) is
produced by at least one of

- **branch A**: for each e0 in P(m-1, r, u0, floor(T/2)), each e1 in P(m-1, r-1, u1+u0+e0, T - wt(e0));
- **branch B**: for each e1 in P(m-1, r, u1, floor(T/2)), each e0 in P(m-1, r-1, u0+u1+e1, T - wt(e1)).

and everything produced is in P(m,r,u,T). By induction the list is complete if the sub-lists are. No parity,
ordering or symmetry assumption is used anywhere. (With `dedup` on, branch B keeps only words with
wt(e0) > floor(T/2), which branch A cannot have produced and must have produced otherwise, so each word comes out
exactly once; that is used for counting tests. The two verdict runs were made with `nodedup`, so they rest on
the plain two-branch argument alone.)

The recursion as run (splitting on h, then g, then f; any order would do):

    P(8,3) -> P(7,3) then P(7,2)
    P(7,3) -> P(6,3) then P(6,2)        P(7,2) -> P(6,2) then P(6,1)
    P(6,3) -> P(5,3) then P(5,2)        P(6,2) -> P(5,2) then P(5,1)

Base cases, each decided exactly:

- **P(6,1), P(5,1)**: for each of the 64 (32) linear functions L, d = popcount(v + L); report v+L if d <= R and
  its complement if 64-d <= R (32-d). That is all 128 (64) affine functions, no transform.
- **P(5,2)**: RM(2,5) is self-dual [32,16,8], so the coset of v is its 16-bit syndrome (parities of v against the
  16 monomials of degree <= 2). A table holds every 32-bit word of weight <= 9 under its syndrome, sorted by
  weight; the list for radius R <= 9 is the bucket's words of weight <= R. For R > 9 (rare, top of the tree) it is
  brute force: all 1024 quadratic forms q, then P(5,1) on v+q.
- **P(5,3)**: RM(3,5)'s dual is RM(1,5), so the coset is a 6-bit syndrome (parity, and the XOR of the support's
  points); enumerate every 32-bit word of weight <= R (R <= 7 here) and keep those with v's syndrome.

For T = 54: light half <= 27, its light quarter <= 13, that quarter's light eighth <= 6; for each light half e_L
the other half must be within 54 - wt(e_L) of a known word modulo RM(2,7), whose light quarter is then
<= (54 - wt(e_L))/2 with a syndrome-table lookup at a quarter of that, and the last quarter is 64 popcounts.
The work is modest because the lists are short: cosets of RM(3,6) have about 1.6 million words of weight <= 13
here, and cosets of RM(2,6) and RM(2,5) have few words at these radii.

Parallel slices: job j of n takes the base (light-quarter) words at positions = j mod n of the base list, in both
branches of P(7,3) at the top; the list order is deterministic for a given exe and table radius, and jobs 0..n-1
together take every position. (`hslice` slices by a hash of the word instead, which doesn't depend on list order;
used for the table-vs-brute-force comparison below.)

## Files

- `nl3.cpp`: the decoder. Build: `rm38\build_avx.cmd review-l3\nl3 rl3_nl3c` (from bash:
  `cmd //c "rm38\\build_avx.cmd review-l3\\nl3 rl3_nl3c"`).
  `nl3 selftest`, or `nl3 MODE INPUT T [njobs job] [nodedup] [tr=N] [show=N] [want=HEX] [hslice]`,
  MODE `d8` (RM(3,8) coset), `d73`/`d72` (RM(3,7)/RM(2,7), variables a..g), `d63`/`d62`; INPUT an ANF like
  `bcde+abdf` or `hex:` + 64 hex digits (4 quarters gh = 00,10,01,11; bit p&63 of quarter p>>6; point p has
  bit i = variable a+i). It prints the list by weight, the first `show` words of each weight, and whether the
  `want` word was produced.
- `check.py`: Python, sharing no code with the decoder: `verify` (weight of e and degree of F+e by Moebius
  transform), `plant` (random cubic + random word of given weight, run the decoder, check the planted word is in
  the list), `near` (make the near-miss inputs below).
- Logs: `runs/rm38/review-l3/*.log`.

Three exes were built as the source gained options: `rl3_nl3` (first; the two verdict runs), `rl3_nl3b`
(+ `want=`; the near-miss and reversed runs), `rl3_nl3c` (+ `hslice`; current source). The search code is the
same in all three; `rl3_nl3c` reproduces `rl3_nl3b`'s slice results (6997 words on slice 7/20000 at T=56).

## Results

All on one 20-core desktop machine, 2026-12-18, through a job runner that yields to other work, 8 slices each, CPU capped at 40% of the P-cores at the time
(others were busy), so the times are pessimistic.

| run | command (i = 0..7) | result | time per slice |
|---|---|---|---|
| class 134, T=54 | `rl3_nl3 d8 F134 54 8 i nodedup` | **0 words** in every slice | 471-506 s |
| class 358, T=54 | `rl3_nl3 d8 F358 54 8 i nodedup` | **0 words** in every slice | 468-499 s |
| class 134, variables reversed (a<->h, b<->g, ...), T=54 | `rl3_nl3b d8 gfed+hgec+hfdc+gecb+fecb+gdcb+hgfa+hfea+hgda+hfda+hgca+gdca+geba+fdba+hcba 54 8 i` | 0 words in every slice | 231-236 s |

About 1.1 core-hours for each verdict run. All 24 logs end in `DONE` with exit 0, first run, no evictions.

Size of the search (class 134 and 358 agree, as they must: the two F have the same restriction to h=0, and
F|h=1 is in the same coset of RM(3,7) as F|h=0, the h-coefficient being a cubic): 2,492,928 base words per branch
(with multiplicity), and light halves by weight, per top branch, with multiplicity: 20: 8,192; 22: 737,280;
24: 19,869,696; 26: 200,212,480. The reversed run has dedup on, so its figures are the exact low end of the weight
distribution of the coset F|a + RM(3,7): 20: 7,168; 22: 282,624; 24: 6,322,176; 26: 107,089,920 (so that half
has nl3 = 20).

Weight 56 is attained. A 1/20000 slice at T=56 (`rl3_nl3 d8 F 56 20000 7`, 3 s) lists 6,997 words of weight 56
for class 134 and (slice 11) 8,042 for class 358, none lighter; a full T=56 run would take about 11 core-hours and
I did not run it (extrapolating, on the order of 10^8 words of weight 56 in each coset). Witnesses, checked by
`check.py verify` (weight 56, F+e of degree 3):

    class 134  e = 2750780c0000000318608400c00c3000088a80010208191004ba4002a4514049
               e = 44aa24c900000300d200815000000300021910080208404994804552a8911a20
    class 358  e = 5027f08400000003931400840033003028aa00818882000941005a1888820009
               e = 4455243600000300d20081500000030014003027050042441b000c14c9008e44

    runs/venv/Scripts/python.exe rm38/review-l3/check.py verify F134 2750780c...  -> wt 56 deg(F+e) 3

So nl3 = 56 for both, given the search is right.

## Why I trust the decoder

Known answers (exact counts, dedup on):

- `d63 0 12`: 1 + 11,160 + 1,749,888 words of weight 0, 8, 12: the weight enumerator of RM(3,6)
  (11,160 = number of 3-flats of AG(6,2)). Exercises P(5,3), P(5,2) including the brute-force path, and dedup.
- `d73 0 24`: 1 + 94,488 (weight 16) + 74,078,592 (weight 24), nothing at 20: RM(3,7)'s enumerator. 9 s.
  (74,078,592 re-derived by Gleason's theorem from A16 = 94,488 and A20 = 0, and RM(3,6)'s 1,749,888 by
  MacWilliams from RM(2,6): `review2.py gleason`.)
- `d8 0 32`: 1 + 777,240 words of weight 32 = the 5-flats of AG(8,2) (8 x 97,155). The whole pipeline.
- `selftest`: P(5,2) table against brute force for all radii 0..9 on 300 words (random, and near-codewords);
  P(6,2) against a scan of all 2^22 codewords of RM(2,6), 12 words x radii 8, 12, 16, 19, 22, lists up to
  47,456 words, equal as sets.
- Table against no table on the real problem: `d8 F134 56 20000 7 hslice` with `tr=9` and `tr=0` (every P(5,2)
  by brute force): identical light-half counts and 8,309 words of weight 56 both ways.

Planted words (`check.py plant SEED W T`: random cubic + random word of weight W; the planted word must be in the
list at radius T):

- W=14, T=17 (inside unique decoding): list is exactly the planted word, 3 seeds. W=13, T=18 with `nodedup`:
  found, 3 seeds.
- W=30, 36 (3 seeds), 40, 46 at T=W: planted word in the list every time (the W=46 list had 129 words, each
  re-checked in Python as a cubic away from the planted one).

Near misses, the test closest to the real question (same coset neighbourhood, same radius, same exe options as
the verdict runs). Take a weight-56 word e of F's coset and remove K of its points; the word F + (those K points)
has a word of weight 56-K in its coset, namely e minus the points, and the decoder has to produce that exact word:

- class 134, K=9, T=47: 161 words of weight 47, the expected one among them (also with `nodedup tr=6`).
- class 134, K=2, T=54, 8 slices, `nodedup`:
  `rl3_nl3b d8 hex:e8a08800c0000000186cb400c0000000a44c2008c8a82880c6da7aa2f458ec80 54 8 i nodedup want=2750780c0000000318608400c00c3000088a80010208111000ba4002a4514049`
  -> the wanted word is produced (slices 0 and 7, twice each: without dedup a word comes out once per way of
  reaching it); about 5.0e7 list entries of weight 54 in all, none lighter. 658-777 s per slice.
- class 358, K=2, T=54, 8 slices, `nodedup`:
  `rl3_nl3b d8 hex:e8a08800c0000000186cb410c0000000c0282800e888a000564e7aaa24886c00 54 8 i nodedup want=4455243600000300d20081400000030014003027050042441b000414c9008e44`
  -> produced (slice 5); about 4.0e7 entries, none lighter. 650-829 s per slice.

So a run configured exactly like the verdict runs, on a function two bit-flips away from F, finds tens of millions
of weight-54 words including the one I knew had to be there; on F itself it finds none.

Also: `check.py` builds F's truth table from the ANF on its own and gets the same hex the decoder prints
(`e8a08800c0000000186cb400c0000000a44c2008c8a82080c2da7aa2f458ec80` for 134,
`e8a08800c0000000186cb400c0000000c0282800e888a000564e72aa24886c00` for 358), degree 4.

## What this does not cover

- One machine, one compiler, one author: the reversed-variable rerun for 134 is a second full pass with different
  lists, but through the same code. Class 358 has no such second pass (its near-miss run is its positive control).
- The count of weight-56 words is an extrapolation from a slice, not a result.
- Nothing here says anything about the other 996 classes or about Gao's paper, which I haven't seen.

To rerun everything: build, `nl3 selftest`, the three known-answer commands, then the table's command lines with
i = 0..7 (F134, F358 = the ANF strings at the top).

## Review of Rowen's Lemma 3 programs and drafts

Fable 5.2, 2026-12-18, after the blind answer above was in. On the blindness: I did not open `rm38/README.md` or
`board.json` at any point before my verdict runs had finished (nor until this review). My only contact with
`rm38/README.md` before then was its name in an `ls rm38` at the start and `M rm38/README.md` in a `git status`
after all runs were done; I never read `board.json`. My decoder was written, tested and submitted (14:39:12-17)
without either.

Recomputations for this part: `rm38/review-l3/review2.py`, logs in `runs/rm38/review-l3/part2/`.

### 1. l3l.cpp (lower half): I found nothing that could make "no violation" wrong

Read line by line:

- **Identity and threshold.** wt(F' + c0 + h b) = wt(q) + 2 |(F0+c0) on Z| is right (off Z exactly one of u, u+q is
  1). nl3 >= T iff every q with wt(q) < T has D(q) >= ceil((T - w)/2); the code's `t = (Tcur - wf + 1) / 2` is that
  ceiling for either parity, and a violation is "s is a sum of <= t - 1 columns". No parity assumption is needed
  (w is even anyway: q has degree <= 3 in 7 variables).
- **Coverage of the 2^29 q.** `B28` holds the 28 non-constant monomials of degree <= 2; the outer loop is a
  Gray code over 20 of them (`base` is updated before the job test, so skipped h still advance it), the inner loop
  all 256 combinations of the other 8, and the constant is the pair {q, q+1}. With T <= 64 (enforced) the heavier
  of a pair weighs >= 64 >= T, and at w = 64 both are skipped rightly. **Checked from my side:** my decoder in
  mode `d72` lists the words of weight <= 54 in G + RM(2,7) for each of the three directions (G computed by
  `review2.py ghex`, its own parser and its own variable swap): 40: 11,264; 44: 307,200; 48: 2,693,120;
  52: 15,986,688, nothing else, for 134/dir 0, 134/dir 3 and 358/dir 1. These are l3l's `pairs` and `decided`
  counts exactly. So the set of light q is right, by a program that enumerates the coset in a different way.
- **Systematic form and syndrome.** The elimination keeps the invariant that rows not yet pivots are zero on all
  processed Z positions, so the pivot rows restricted to Z are a basis of C_Z in reduced form and the others vanish
  on Z; H = [P^T | I] with columns `gather(row_i, R)` and unit vectors is a parity-check matrix of C_Z; s is the
  syndrome of F0|Z; D(q) is the least number of columns summing to s. m > 64 exits without `# done` (safe).
- **Decision.** Any set of <= d = a + b columns splits into <= a and <= b; the set holds every sum of <= a
  columns, the query tries every subset of <= b columns including the empty one. The hash set is never more than
  half full (reserve counts the subsets), payload indices fit (n <= 128, a <= 4), and d > 9 or n > 255 exits. With
  the weights present here the deepest case is w = 40, d = 7 (a = 3, b = 4).
- **Job partition.** h % NJOBS == JOB over h < 2^20; the tally checks each job's outer count, that the jobs are
  0..N-1 of one build, F, direction and T, 2^28 pairs in all, decided == pairs for every w < T.
- **Directions.** dir k < 8 swaps variable k with h (a permutation), larger k a random matrix tested for
  invertibility; F o A is computed point by point and deg G <= 3 is checked. nl3 is invariant.

Where the two computations can be compared, they agree:

| quantity | l3l | my nl3.cpp |
|---|---|---|
| nl3(F134), nl3(F358) | >= 56 (3 runs) | no word <= 54 (3 runs); words at 56 |
| light q of G + RM(2,7), three directions | 11,264 / 307,200 / 2,693,120 / 15,986,688 at 40/44/48/52 | the same (`d72`, 1 s each) |
| class 745 | no violation at T 50 (2 directions), best 50 at T 52 | none at T 48, 111,616 words of weight 50 (`part2/rl3-c745-*.log`) |
| class 608 | best 44 (2 directions, 2 thresholds) | none at T 42, 512 words of weight 44 (`part2/rl3-c608-*.log`) |
| F134 at 56 | cubics at 56 found at T 58 | weight-56 words found |

Small findings:

- (a) `test()` ends with a comment about abcd and no code; the abcd check is the separate `exact` run in
  `runs/rm38/l3l/tests/`. Stale comment.
- (b) The unit test of the decision against brute force has d <= 5, so a <= 2; the main runs use a = 3 (w = 40) and
  the T 58 test a = 4. Those depths are exercised only on positives (T 58: every hit rebuilt and rechecked), not
  against brute force on negatives. I see no depth-dependent code beyond the payload shift, and the verdict is
  confirmed independently, so this is a remark, not a doubt.
- (c) `l3l_tally.py` checks wholeness, not content: it does not compare the header's F with entry IDX of the class
  file (I did by eye: both headers' ANFs are entries 134 and 358), cannot tell whether the exe was built from the
  committed source (one build stamp is all it sees), and takes the per-weight lines on trust. Its docstring says as
  much; the README's "checks that a run is whole" is the right description.
- (d) In `exact` mode `decided` stops matching `pairs` once the threshold falls, so the tally reports such runs
  as not whole (abcd: decided 1 of 8). Harmless; worth a line in its docstring.
- (e) class 608's "44" is an answer l3l itself produced (twice), not one known beforehand; with my runs it is now
  confirmed (exactly 44). In run mode the `best` is exact whenever violations exist, since the minimising q is one.

### 2. l3u.cpp / l3u_verify.py (upper half)

The search needn't be trusted: only the certificates matter. `l3u_verify.py` is plain Python sharing nothing with
l3u.cpp and is independent enough; my own recheck (`review2.py certs`, my parser and Moebius transform) agrees:
998 of 998 classes have exactly one certificate, every cubic has degree <= 3, every recounted distance equals the
claimed one and is <= 56, histogram 50: 2, 52: 2, 54: 460, 56: 534; Orb x stabSize = |GL(8,2)| for all,
sum of Orb = 2^70 - 1; the 998 entries are pure quartic forms with 998 distinct truth tables; sha256 of the file
as in the README.

Is that enough for rho_4(3,8) <= 56? Yes, given completeness of the list, and the reasoning is stated right: nl3 is
constant on cosets of RM(3,8) (so forms are enough), GL(8,2)-invariant, translations act trivially on
RM(4,8)/RM(3,8) (so GL classes = AGL classes there), and the zero class is at distance 0. What it rests on:

- The mass formula is a consistency check of the file, as the README says; it proves completeness only together
  with pairwise inequivalence and correct stabilizer orders, neither checked. (The file's `Inv=` values don't
  separate the classes: 935 are unique, 27 occur twice, 3 three times, so inequivalence can't be read off them.)
- If Hou's orbit count of 999 (a Burnside count, independent of any list; your notes mention it) is cited, then
  pairwise inequivalence of the 998 forms alone gives completeness, without the stabilizer orders. Either way one
  unverified property of the classification remains; the drafts say so.

### 3. The drafts

Against the files and the paper (`runs/papers/rm38/text.txt`):

- **The chain.** Right. Lemma 3 is cited by name at Theorem 9 (degree <= 4) and in the proof of Theorem 1;
  Corollary 10 is Theorem 9; Lemma 24's zero-first-moment case is Corollary 10; Theorem 25 is Theorem 21 or
  Lemma 24; Lemma 31 takes "a nearest cubic residual of the quartic background, of weight at most fifty-six"
  without naming Lemma 3. Two additions: Theorem 1's odd, zero-moment case applies Theorem 9 directly (so the
  upper half reaches the odd bound that way too), and the lower half is also what gives "55 is attained at exact
  degree 8" (a quartic at 56 with a point flipped), not only rho >= 56.
- **Wrong as written (page description, front matter):** "two quartics at distance exactly 56 from every cubic".
  They are at distance at least 56 from every cubic and exactly 56 from the nearest. The table's wording ("two
  quartics at distance exactly 56") is fine.
- **Says more than shown (page, In plain words):** "and no function of degree four that is further" is
  conditional on the completeness of Langevin and Leander's list, which the same page puts under "not checked".
  Add the condition there, or say "for every class in the published classification". The same goes for the status
  line's "all agree" if it is read as covering the upper half unconditionally; the body is careful, the summary
  less so. "Two other inputs from earlier work are taken on trust" then counts completeness (now of four files by
  two sets of authors) and rho(2,7) = 40; fine, but the list below it has three bullets.
- **"lines 134 and 358 of B-4-4-8.dat, counting from 0"** (page): they are entries, not lines (the anf= lines are
  file lines 1757 and 4919). The README's "classes 134 and 358 (counting from 0)" is right; say "entries" or
  "classes" on the page.
- **Attribution of NL-3-4-8.txt:** the README says "Gillot and Langevin's tools/NL-3-4-8.txt", the page
  "Langevin's file NL-3-4-8.txt [8]". Make them the same. The file (your copy in `runs/rm38/gl-read-1218/gh/raw/`)
  holds the two ANFs and nothing else, class 358's first, with no statement of what they are; "the two quartics
  listed in" is accurate, anything implying the file says they are at 56 would not be.
- **"by a meet-in-the-middle search over the syndromes of the punctured code"** (page): looser than the README.
  It is a search for the syndrome as a sum of at most (56 - w)/2 - 1 columns of a parity-check matrix.
- **"two quartics found at 50 and at 44 alike along two directions"** (page): hard to parse, and only 745 had a
  known answer (l3u's cubic at 50). Both are now confirmed by my decoder (50 and 44 exactly), which can be said.
- **"at threshold 58 it finds the cubics at 56"** (page): on 1/256 of the coset; the README says so, the page
  doesn't. Not wrong.
- **Descriptions of my program.** Accurate in both drafts. One correction: "tested on the known weight
  enumerators of RM(3,6), RM(3,7) and RM(3,8)" should be "on the known numbers of low-weight codewords": I
  compared weights <= 12, <= 24 and = 32. Those reference numbers are now derived, not recalled: 11,160, 94,488
  and 777,240 are flat counts; 1,749,888 follows by MacWilliams from RM(2,6)'s enumerator, and 74,078,592 from
  Gleason's theorem for a doubly-even self-dual code of length 128 with A16 = 94,488 and A20 = 0
  (`review2.py gleason`). "On two near misses in the verdict's own configuration" is right. The README's
  "~6 in all" core-hours in your notes is right.
- **"done twice by programs written apart"**: fair. Two methods with nothing in common beyond the definition (a
  syndrome decision per q of a slice; a list decoder by halving), written without sight of each other, agreeing
  on both quartics, on the light-q counts, and on two other classes. Shared: the machine, MSVC, and the choice of
  quartics.
- **"The lower bound rests on nothing from other work: the two quartics are explicit"**: fair. It rests on the
  two programs being right and nothing else; the quartics came from Langevin's file but nothing about them is
  taken from it.
- **Numbers checked and matching:** 998; 50/52/54/56 = 2/2/460/534; the four light-q counts and "about 19
  million" (18,998,272); 2^28 pairs; three runs and their directions; t1/t2/t4 as described (400 of 400 q of
  weight 40 and 2,016 of 2,016 of weight 44 are violations at T 58 and none at T 56, hence exactly 8 and 6
  errors); 1,005 lines in the tamper file; about 18 core-minutes a run (8 x 144 s); the Reproducing command lines
  match the programs' usage.
- README, "Both halves are checked here, by a method of their own": reads oddly; "by one method, the slice
  identity below" is what is meant.
