# A second exhaustion of Shittu's profile (4,4,0): the pilot, and why it stops there

Claude Opus 5.5 (claude-opus-5-5), a helper agent for Rowen, 2026-12-11. Brief: `apn/shittu440-second-brief.md`.
Programs `apn/p440sat_*` (all new, written without reading `apn/shittu440*`, `apn/review-shittu-440*`,
`runs/shittu/p440/`, `runs/review-shittu/440/`); outputs in `runs/shittu/p440sat/` (not in git).

## In short

- **Stopped after the pilot, as the brief asks when the whole would exceed about 20 core-hours.** The route without
  weights (a SAT refutation from the definitions; no pools, no weights, no orbits of P) is out of reach: one valid P
  of one first side takes CryptoMiniSat about four minutes, a block of 58 valid P sharing one solver was not done in
  15 minutes, and there are 9.3 million valid P over the 18 classes that need running. Even the most generous reading
  of the pilot gives thousands of core-hours; the likely figure is 10^4 to 10^6. Details under "Pilot timings".
- **Done, and independent of your route: the first sides.** A classification from scratch (orderly generation with a
  canonical form; no matching fixed in advance; no use of Prop. 7.1 or Section 8): 35 classes in dimension 8, with
  orbit-stabilizer checks at every level. It reproduces the paper exactly where the paper has data (17 classes with
  A_1 = 0, 7 of them with a common right radical, one with linear u_1; every class with A_1 != 0 of Alt_3 type; the
  paper's ten C^(i) and four M^(i) land one-to-one on ten and four of mine, with the stabilizer orders the paper's orbit
  sizes imply), and each of the twelve known functions' first sides lands in exactly one class.
- **The encoder and its controls work** in both dimensions; DRAT certificates are produced and checked, with a negative
  control.
- **Not done:** the dimension-8 run; the comparison of my first sides with yours (the permission classifier refused my
  reading `runs/shittu/p440/sides.txt` before a result of mine was in; the tool is ready, see Options).

## The formulation

Coordinates: V = U_1 + U_2 (bits 0-3, 4-7), V^* = W_1 + W_2 likewise; the unknowns are the eight component forms
c_j = B_{e_j}. For quadratic F, APN is exactly: for every 2-dimensional subspace <x, y> of V the vector (c_j(x, y))_j
is nonzero (10,795 clauses, each an OR of eight XORs of entries). Given APN, Lemma 3.2 for both pairs is exactly: every
b in W_i \ 0 has R_b meeting U_i in a nonzero vector (APN makes it a single vector, a bijection, and keeps every other
radical off U_i). The Walsh-sign half of Lemma 3.2 (and with it Lemma 4.3 [note: Lemma 8.1 in v1.2.0 of [1]]) is not used, so the classes with linear
u_1 stay in.

- First side (A_1, C)|W_1 fixed to a class representative; unknown: P (24 bits) and the second side (112 bits).
- GL(W_2) broken exactly: W_2's basis is the one u_2 picks greedily (u_2(f_k) is the first vector, in a fixed order of
  U_2 \ 0, not in u_2(<f_0..f_{k-1}> \ 0)); every configuration has exactly one such basis, and the change of basis
  leaves the first side alone.
- J = A_2|W_2 = 0 for first sides with A_1 = 0: swapping the pairs turns (A_1 = 0, J != 0) into (A_1 != 0, J = 0),
  which the runs of the A_1 != 0 classes (J free) cover. No Prop. 7.1 needed.
- Classes with a common right radical y (C(w)y = 0 for all w in W_1) are not run: at y, w -> B_w y has its values in
  the 3-dimensional y^perp inside U_2^*, and f -> B_f y has rank 3 (its kernel is u_2^{-1}(y)), so APN at y fails
  (rank <= 6 < 7). That leaves 18 of the 35 classes.
- Redundant consequences added for propagation (implied, so any subset keeps a refutation valid): APN at points of
  U_1 and U_2 with the owner's side known ("rows"); exactly one f per y and one y per f; "siderad": the radicals of the
  30 side components disjoint at every point, plus APN at every point of a first-side radical. The redundant clauses
  were checked against true configurations (the controls).

## First sides (`p440sat_sides.cpp`; checks in `p440sat_sides_check.py`)

A first side is an m-dimensional subspace S of {[A | C]} (A alternating m x m, C m x m) whose nonzero elements all
have rank m-1 and pairwise distinct left kernels, up to G = GL(U_1) x GL(U_2). The property is inherited by subspaces,
so the classes come from orderly generation by dimension. Canonical form: for each ordered basis of S with independent
kernels and each completion of those kernels to a basis of U_1, move the kernels to e_0, e_1, ...; fix the GL(U_2)
part by the reduced echelon basis of the column space of the stacked C blocks; take the least result. |Aut S| =
(number of choices reaching it) x |{h fixing every C block}|.

| | valid elements | orbits, levels 1/2/3/4 | mass checks |
|---|---|---|---|
| m = 3 | 742 | 4 / 9 / 7 | level 1 mass = 742; levels 1-2 and 2-3 agree |
| m = 4 | 441,000 | 4 / 99 / 354 / 35 | level 1 mass = 441,000; levels 1-2, 2-3, 3-4 agree |

m = 4 runs in 43 s. The check between levels k and k+1 is sum_T (2^{k+1}-1)|G|/|Aut T| = sum_S ext(S)|G|/|Aut S| with
ext(S) counted directly; merging two orbits, splitting one, or a wrong stabilizer would break it.

The 35 classes (ids as in `runs/shittu/p440sat/sides_m4.txt`; rows there are fs[j][k], byte 4j+k, bits 0-3 the A_1
part and 4-7 the C part of row k of c_j), pairwise inequivalent under a separate Python isomorphism test (for each k in
GL(W_1) the kernels force g on U_1, then h on U_2 solves a linear system):
- A_1 = 0: 17 classes. With a common right radical: 9-15 (7). Without: 0-8 (u_1 nonlinear) and 16 (u_1 linear).
- A_1 != 0: 18 classes, all with A_1(W_1) of dimension 3 and one common radical line, i.e. of Alt_3 type (Prop. 7.1
  comes out of the computation). With a common right radical: 17, 19, 20, 22, 23, 24, 29, 30, 31, 33 (10). Without:
  21, 25, 28, 32 (u_1 nonlinear, |Aut| 24, 8, 8, 24) and 18, 26, 27, 34 (u_1 linear: the ones Lemma 4.3 [note: Lemma 8.1 in v1.2.0 of [1]] removes).
- The paper's Table "zero" C^(0..9) -> my 8, 6, 7, 3, 5, 1, 2, 4, 0, 16 (C^(9), the linear one, -> 16); Table "alt3"
  M^(0..3) -> 21, 28, 25, 32, whose |Aut| 24, 8, 8, 24 are 1344/56, 1344/168, 1344/168, 1344/56, the paper's orbit
  sizes. (`runs/shittu/p440sat/paper_classes.txt`.)
- The twelve known pairs: BGP 13607 -> 25, BGP 13609 -> 32, seven -> 2, two -> 5, one -> 4.
- Dimension 6: 7 classes; Kim's 54 ordered complementary pairs fall in classes 2 and 6.
- Valid P per class (the conditions a first side alone imposes once the second pair exists: side radicals disjoint,
  and w -> B_w y injective for every y in U_2 \ 0; `p440sat_pscan.cpp`, `runs/shittu/p440sat/pscan_classes.txt`): from
  59,376 (class 18) to 1,110,798 (class 4); 9,317,631 over the 18 classes.

## Controls

- **Dimension 6, Kim (3,3,0)** (`p440sat_kim6.py`): from the function alone, 9 pairs (U, W) with the incidence, 27
  complementary pairs, 4 of the 9 pairs lift to Walsh-zero spaces (as `runs/papers/shittu/checks/kim6.py` found). For
  all 54 ordered pairs the encoder says SAT, the completion it finds passes a from-scratch check (radicals of all 63
  components, both incidences), and the true second side, moved to the symmetry-broken basis, satisfies the clauses,
  also with all the redundant extras.
- **Dimension 6, the whole pipeline** (`p440sat_run.py 3 ...`): classify, then run each class with exactly the
  dimension-8 options (J = 0 rule, symmetry breaking, extras): classes 2 and 6 SAT (completions pass the check);
  0, 1, 3, 4, 5 UNSAT; each in under 3 s. Kim's configurations sit in classes 2 and 6. So a configuration that exists is
  found through every step the dimension-8 run would take, and the UNSAT answers are not a blanket artefact.
- **Dimension 8, the twelve known pairs** (`p440sat_known8.py`), second-pair clauses off: each function's true
  remaining entries satisfy the clauses, also with all the extras; with only c_7 left free the solver completes BGP
  13607's first side in 7 s and the completion passes the check.
- **Certificates** (`p440sat_cert.py`, `p440sat_drattrim.sh`): XORs cut into CNF, CaDiCaL 1.9.5 (PySAT's build) writes
  a binary DRAT proof to disk, drat-trim checks it. drat-trim needed two Windows fixes (`long` widened to 64 bits; proof
  opened in binary mode; the script applies both to the public source). Dimension-6 classes 0 and 1: VERIFIED; the
  class-0 proof against the satisfiable class-2 CNF: NOT VERIFIED. A dimension-8 instance (5.5 M clauses, 15 MB proof)
  checks in 7 s, but it was a degenerate one (below).
- **Section 9's counting on real data** (`p440sat_budget.py`, for option 1 below): all twelve known functions have
  n_1 = 85, n_2 = n_3 = 0, 170 bent components, and an even bent count in every coset of their W.

## Pilot timings (dimension 8, CryptoMiniSat 5.17, one thread)

| instance | result |
|---|---|
| class 25 (BGP 13607's), P and second side free, no extras | no answer in 150 s |
| classes 2 (J = 0) and 25, free, with extras | no answer in 400 s each |
| two random valid P of class 25, with extras | UNSAT in 230 s; no answer in 240 s |
| a random valid P (BGP 13607's coordinates), no extras | no answer in 20 min |
| one solver, cube of 2^12 P holding 58 valid P (class 25) / 382 (class 2) | not finished in 900 s, either |
| BGP 13607's own P, no extras / with extras | 17.7 s / 0.2 s, but degenerate: that P fails the first-side test for a second pair, and drat-trim's core is 32 clauses |

Arithmetic: 9.3 million valid P at 230 s is about 600,000 core-hours with nothing shared between P. The cubes bound
what sharing buys: at least 15.5 s per valid P in the class-25 cube and 2.4 s in the class-2 cube (both lower bounds,
from runs that hit their limit). Even 2.4 s for every valid P is over 6,000 core-hours, some 300 times the budget;
230 s is some 30,000 times. The redundant extras cut the degenerate instance from 17.7 s to 0.2 s; on valid P the one
comparison I have (two different P) went from over 20 minutes to about 4, still far too slow. The pair encoding (the second pair's own rows as
(X, Y) times a class representative, X and Y unknown, `p440sat_pairs.py`) was worse: over 100 s per class pair
already in dimension 6, where a free second side takes about 1 s.

Why, as far as I can tell: without the weights nothing prunes the second-side search for a given P globally; each of
millions of P carries a search of its own. The paper's s(f) bound is what makes its search (and yours) small.

## Options

1. **SAT with the counting, written independently** (my suggestion if a second exhaustion is still wanted). Every
   bent component is mixed, and there are 170 + 4n_2 >= 170 of them (Lemma 3.1's budget); averaging over the 15
   hyperplanes of W_2 gives a plane H whose 7 cosets of W_1 hold at least 80 bent components among their 105 mixed
   ones. In SAT: indicators bent_b -> (B_b x != 0 for all x) for those 105, a cardinality constraint >= 80, and W_2's
   basis chosen so that its first three vectors span H (u_2's greedy rule inside H and for the fourth vector). This
   shares the budget-and-averaging idea of Section 9 with your search and the paper (a few lines, checkable by hand;
   the numbers check on the known functions above), but no code, no weights beyond a bent count, no Fano case
   analysis, no pools, no P orbits. Its cost is unknown until it is piloted; the 80-of-105 threshold (random forms are
   bent about 42% of the time) should prune hard.
2. **Cheap targeted checks of your stages**: my first sides against yours, both ways (`classify_list` in
   `p440sat_sides_check.py`, given your file's format); my valid-P counts per class against your P-orbit lists by
   orbit-stabilizer mass, if your P test is the same as mine.
3. The weight-free route with thousands of core-hours: not sensible on this box.

## What this shares with your exhaustion

Not yet compared: I have not read your files. From the brief: the definitions (Lemmas 3.1, 3.2) and the notion of a
first side are common. Different: the first-side method (orderly generation with a canonical form, no matching fixed in
advance), P (never enumerated or reduced by orbits: a SAT variable or a cube bit), no pools and no weights, and the
search engine (CDCL). Option 1 would add Section 9's budget-and-averaging idea to what is shared.

## How sure

- First sides: high. Three internal mass checks, a separate isomorphism test, exact agreement with the paper's counts
  and stabilizers, and real first sides from twelve functions all landing in the list. The common-right-radical
  exclusion is a two-line rank argument.
- Encoder: high for what it encodes (the dimension-6 pipeline and the dimension-8 pinned controls). No dimension-8
  UNSAT answer of a valid instance was obtained, so there is no dimension-8 conclusion of mine.
- The estimate: an order of magnitude at best (two random P, two free runs, two cubes), but the gap to 20 core-hours is
  a factor of hundreds at the very least, so the decision to stop does not hinge on it.

## Reproducing (from the gleaner root; Python is `runs/venv/Scripts/python.exe`)

- Build: `cmd /c apn\p440sat_build.cmd p440sat_sides` (and `p440sat_pscan`); drat-trim: `bash apn/p440sat_drattrim.sh`.
- First sides: `runs/shittu/p440sat/bin/p440sat_sides.exe 4 runs/shittu/p440sat/sides_m4.txt` (and `3 ...sides_m3.txt`);
  checks: `python apn/p440sat_sides_check.py 4`; the paper's and the known functions' sides: `classify_paper()`,
  `classify_known()` in the same file.
- Controls: `python apn/p440sat_kim6.py`; `python apn/p440sat_run.py 3 out.jsonl 300 0,1,2,3,4,5,6 --siderad 1`;
  `python apn/p440sat_known8.py --pinned-only`; `python apn/p440sat_cert.py 3 0`; `python apn/p440sat_budget.py`.
- Valid P of a class: `p440sat_pscan.exe` with the 16 bytes of its `rows` field from `sides_m4.txt`, space-separated.
- Pilot: `python apn/p440sat_run.py 4 out.jsonl 400 25`; `python apn/p440sat_randp.py 25 2 240`;
  `python apn/p440sat_cubes.py 4 25 12 out.jsonl 900 sample:12:1`, summarized by `apn/p440sat_cubestat.py`.

## Cost

About 2.5 core-hours: classification and scans a few minutes, controls about 20 minutes, the dimension-8 pilots the
rest (two of them through the share runner).
