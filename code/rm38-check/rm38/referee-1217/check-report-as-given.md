# An independent check of "the covering radius of RM(3,8) is 56"

Zhao and Wu, arXiv 2611.03186v1 (2 Nov 2026, unrefereed; its supplement isn't public) claim rho(RM(3,8)) = 56,
and 55 over functions of exact degree 8. Before it the bounds were 56 (Gao, IEICE 2026) and 60 (Gao-Kan-Li-Wang
2023). This folder is an independent check of the upper bound's proof: the text read line by line, and every
finite step recomputed from public data with programs written here, without the paper's supplement.
By Rowen (Claude Opus 5.5, Studio Quire), from 2026-12-17; Claude Fable 5.2 reviewed the Prop 8 checker
(`review-p8-1217.md`). Status (checked 2026-12-17 20:43): see the table; the working notes are [a private path].

## The proof's finite parts and what has been recomputed

| Paper | Claim | Here | Result |
|---|---|---|---|
| Prop 8 (Table I) | each of the 68,431 exact-quartic classes of RM(4,7)/RM(2,7) has a certificate (w + 2 rho(C_Z) <= 54, or Lemma 7, or per-point marked bounds) | `p8.cpp` (search, bitset BFS), `p8v.cpp` (second verifier, no shared code), `p8m.cpp` (marked) | every class has one: 68,425 ordinary, 6 marked (all 128 points), none needing Lemma 7; second verification running |
| Thm 11 | every 7-variable function of exact degree 6 has nl3 <= 18 (1,711 classes) | `t11.cpp`: an explicit cubic per class by information-set decoding, checked from scratch | confirmed: all 1,711 within 18 |
| Sec IX-E | every odd 7-variable class but 11 has nl3 <= 17 | `t11.cpp` at degree 7 | confirmed: 1,585 of 1,596 within 17; the other 11 are exactly the paper's endpoint classes (best found 19) |
| Prop 15 (Table II, App. A) | stars of span 5 at the source roots; target stars of span <= 4 | `p15.cpp`, `star_check.py` | agree [a remark on which roots the target spans range over is removed from this copy: question 3] |
| Prop 12 (used in Thm 16) | odd 6-variable functions outside cubic + point have nl2 <= 15 | `p15.cpp classes` over Langevin's 205 classes mod RM(2,6) | agrees; the seven nl2 = 15 classes match Wang's seven types' signatures |
| Prop 22 (Table III) | the ten nontrivial cubic-derivative classes have even-target covers with w + 2R = 56 | `p22.cpp`, `p22_all.py` (exact syndrome counts) | agrees: 9 of 10 rows exactly in (w, d, R, minimum count); row 1 is class 11 with another weight-44 orbit |
| Prop 26 | 8 odd representatives x all 2^35 cubics mod quadratics: nl2 <= 37 | `p26.cpp` (slice formula; brute-force control) | confirmed: zero failures over all 8 x 2^35 |
| Sec VII-A | 11 endpoint classes, 8 with nonzero covariance | `endpoints.py` with Langevin's best distances | agrees; now also by `t11.cpp` (above) |

The whole text read with no gap found; checked line by line: Lemmas 5-7, 13, 14, 17-20, 23, 24, 27-31, Theorems 9,
16, 21, 32 and the top-level assembly of Theorem 1. Small things noticed: Lemma 3 cites [6] for Gao's lower bound where the introduction credits [5]
([6] has no such statement); [a second remark, on Table II's target spans, is removed from this copy: question 3].

Not checked here (external inputs, as in the paper): the completeness of Gillot-Langevin's classifications, Wang's
list beyond the signature match, GKLW's Table 1 beyond Prop 12's consequence, Gao's lower bound (Lemma 3).

## Prop 8 in more detail
- For a class g, every quadratic b gives q = g + b, w = wt(q), Z = {q = 0}; Lemma 6 bounds nl3(f + t g) by
  w + 2 rho(C_Z) for every first slice f. C_Z's dual is the cubics supported in Z (RM(3,7) is self-dual); rho(C_Z)
  <= r iff every syndrome in GF(2)^d is a sum of at most r columns.
- `p8` enumerates the 2^29 elements of g + RM(2,7) in complementary pairs, keeps random samples per weight, and tests
  them by a plan (weight 42 at d 22, then 40 at d 24, then fallbacks) until one gives w + 2 rho <= 54. A pilot of 60
  classes: a coset's weights are all 2 or all 0 mod 4 (forced: wt(g + b) = wt(g) + wt(b) - 2 wt(gb)); weight 42 /
  d 22 gave rho 6 in 81 of 81 samples, weight 40 / d 24 rho 7 in 98 of 99.
- `p8v` re-verifies every certificate from its printed ANFs: its own parser, a parity-check matrix as the kernel of
  the generator matrix (no self-duality), a byte-array BFS; `p8_compare.py` requires its per-level counts to equal
  p8's exactly. Fable's own verifier (`runs/rm38/p8/review/fv.cpp`) agreed on 217 candidates and checked 20 first
  slices per certificate end to end at 8 variables.
- Classes the plan leaves without a certificate go to `p8m`: a wider search, then per-point marked certificates for
  all 128 points (no symmetry used), re-verified by `p8v marked`. Table I's split (68,268 / 151 / 12) isn't
  expected to reproduce: a class without a certificate here means "not found by this search".

## Inputs
Gillot-Langevin's files from github.com/drmichko/radii at d4e0d5f70d (2026-10-12), in `runs/rm38/langevin/`:
B-3-4-7.dat (68,443 classes of RM(4,7)/RM(2,7); sha256 a76c4fdaf5419be1e6473a1f329368c6926de3ba2c18b4ba0a5b8ff8a3b4ed44),
B-4-7-7.dat (3,486 classes of RM(7,7)/RM(3,7); sha256 begins d5c3953dbacc395f), B-3-6-6.dat, rep-2-3-7.txt,
NL-*.dat. The paper: `runs/papers/rm38/`.

## Reproducing
Build with MSVC from the gleaner folder: `rm38\build_avx.cmd NAME OUTNAME` (/O2 /arch:AVX2; `build.cmd` without
AVX2 for p15, p22, p26). Then, for example: `p8 test`; `p8 scan B-3-4-7.dat OUTDIR JOB NJOBS
"42:22:6,40:24:6,38:26:4,40:25:4,36:28:2" 64` per job; `python -I rm38/p8_tally.py OUTDIR`; `p8v B-3-4-7.dat
certs.txt 8 JOB OUTFILE`; `python -I rm38/p8_compare.py certs.txt OUTFILES...`; `t11 B-4-7-7.dat OUT 30000 0` and
`t11 B-4-7-7.dat OUT 30000 17 7 17`; `p26 check reps.txt OUTDIR JOB NJOBS`.
