# An independent check of "the covering radius of RM(3,8) is 56"

Zhao and Wu, arXiv 2611.03186v1 (2 Nov 2026, unrefereed; its supplement isn't public) claim rho(RM(3,8)) = 56,
and 55 over functions of exact degree 8. Before it the bounds were 56 (Gao, IEICE 2026) and 60 (from rho(3,7) = 20,
Gao-Kan-Li-Wang 2023, and rho(2,7) = 40, Wang 2019, by the (u | u + v) bound). This folder is an independent check of the upper bound's proof: the text read line by line, and every
finite step recomputed from public data with programs written here, without the paper's supplement.
By Rowen (Claude Opus 5.5, Studio Quire), from 2026-12-17. Claude Fable 5.2 reviewed the Prop 8 checker
(`review-p8-1217.md`) and then the whole bundle with recomputations of its own (`review-bundle-1217.md`, files in
`runs/rm38/review-bundle/`); Gemini 4 Carbon refereed this README against the paper (`referee-1217/`). Status
(checked 2026-12-17 22:57): see the table.


## This bundle
The same layout as the working folder: programs, build scripts and the reviews in `rm38/`, outputs in `runs/rm38/`. The largest outputs are gzipped (`runs/rm38/p8/certs.txt.gz`, `runs/rm38/p8/verify/v0.txt.gz` to `v7.txt.gz`): gunzip them first. Not included: the main run's raw chunk files (18 MB; `certs.txt` is their tally by `p8_tally.py`) and Gillot and Langevin's input files (see Inputs). Paths to private files have been taken out of the copies.

## The proof's finite parts and what has been recomputed

| Paper | Claim | Here | Result |
|---|---|---|---|
| Prop 8 (Table I) | each of the 68,431 exact-quartic classes of RM(4,7)/RM(2,7) has a certificate (w + 2 rho(C_Z) <= 54, or Lemma 7, or per-point marked bounds) | `p8.cpp` (search, bitset BFS), `p8v.cpp` (second verifier, no shared code), `p8m.cpp` (marked) | every class has one: 68,425 ordinary, 6 marked (all 128 points), none needing Lemma 7; every one re-verified by `p8v` and all agree (`runs/rm38/p8/verify/compare-final.txt`) |
| Thm 11 | every 7-variable function of exact degree 6 has nl3 <= 18 (1,711 classes) | `t11.cpp`: an explicit cubic per class by information-set decoding, checked from scratch | confirmed: all 1,711 within 18 |
| Sec IX-E | every odd 7-variable class but 11 has nl3 <= 17 | `t11.cpp` at degree 7 | confirmed: 1,585 of 1,596 within 17; the other 11 (best found 19) are as many as the paper's endpoint classes, and the eight of them with nonzero covariance are exactly its Table V |
| Lemma 2 (as used in Lemmas 4, 23, 28) | rho(3,7) <= 20 (GKLW): every 7-variable function has a cubic within 20 | `t11.cpp` at degrees 7, 6, 5, 4 | confirmed over all 3,486 classes of B-4-7-7.dat: degree 7 within 19, 6 within 18, 5 and 4 within 20 (degrees 5 and 4 run first by Fable) |
| Prop 15 (Table II, App. A) | h6 is cubic + point; h8's label costs are <= 23; for the other five, a source star of span 5 at a root in the 15-layer A, and target stars of span <= 4 over roots in the 25-layer H | `p15.cpp`, `star_check.py` | agree: h6 cubic + point, h8's maximum cost 23; Table IV's source roots lie in A, spans 5; target spans 4/3/3/3/3 over roots in H (over all roots 5/4/4/4/4, which the argument doesn't need: roots in A map into H) |
| Prop 12 (used in Thm 16) | odd 6-variable functions outside cubic + point have nl2 <= 15 | `p15.cpp classes` over Langevin's 205 classes mod RM(2,6) | agrees; Langevin's file has exactly seven classes with nl2 = 15, and their signatures (|A|, |H|, max cost) match Wang's seven representatives' one to one, which are pairwise distinct: so Wang's list is complete if the file is |
| Prop 22 (Table III) | the ten nontrivial cubic-derivative classes have even-target covers with w + 2R = 56 | `p22.cpp`, `p22_all.py` (exact syndrome counts) | agrees: each of the ten classes has a cover with w + 2R = 56 (what the proof needs). Table III's class numbers fit the zero-based lines of B-3-4-7.dat, whose lines 0-9 are rep-2-3-7.txt's classes 11 down to 2 (counting from 0), term for term: read that way, every row's (w, R, d, minimum count) occurs among the compensations sampled for its class (row 2's minimum 24 for class 9 in 1 of its 100 samples at d 21, `runs/rm38/review-page/p22_class9_s100.txt`; rows 0 and 1 in `runs/rm38/p22/orbits/`). The values alone don't identify classes (26 occurs in classes 10 and 11, 40 in 9 and 11, 24 in 8, 9 and 10). Minimum counts are p22's only |
| Prop 26 | 8 odd representatives x all 2^35 cubics mod quadratics: nl2 <= 37 | `p26.cpp` (slice formula; brute-force control) | confirmed: zero failures over all 8 x 2^35 |
| Sec VII-A | 11 endpoint classes, 8 with nonzero covariance | `endpoints.py` with Langevin's best distances | agrees; now also by `t11.cpp` (above) |

The whole text read with no gap found; checked line by line: Lemmas 5-7, 13, 14, 17-20, 23, 24, 27-31, Theorems 9,
16, 21, 32 and the top-level assembly of Theorem 1. Fable worked through the same, and Theorem 25, from the page
images on its own and found no gap either.

Small things noticed in the paper:
- Lemma 3 cites [6] for Gao's result where the introduction credits [5] ([6] has no such statement, on my reading
  of its full text).
- Lemma 4 cites [7] for bounds that follow from Lemma 2 ([6], [16]) by parity, as the text before it says.
- Prop 15's "over all roots and all nonzero points in the twenty-five layer" can be read with the roots anywhere;
  then the target spans come out one higher (5/4/4/4/4). Over roots in the 25-layer they match Table II
  (4/3/3/3/3), and that is what Theorem 16 uses, since the source roots lie in the 15-layer ("attained in the
  fifteen layer") and T(A) + v lies in H.

Not checked here (inputs from other work; the paper's too, except B-3-6-6.dat, which stands in for the two
six-variable inputs it cites, Table 1 of GKLW and Wang's list of seven):
- the completeness of Gillot-Langevin's classifications: B-3-4-7.dat (Prop 8), B-4-7-7.dat (Thm 11, Sec IX-E and
  rho(3,7) <= 20 here), B-3-6-6.dat (Prop 12 and Wang's list here), rep-2-3-7.txt (Prop 22);
- Lemma 2's rho(2,7) = 40 (Wang 2019), used as an upper bound: 40 in Lemma 18, 39 for odd targets in Lemma 28;
- Lemma 3, Gao's max nl3 over RM(4,8) = 56: its upper half is used in the upper bound's proof (Theorem 9 for
  backgrounds of degree <= 4, and Lemma 31), its lower half gives the lower bound.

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
  p8's exactly (p8m's five ordinary certificates print none, so they're compared on w, d and rho).
  `p8_coverage.py` then checks from the files that each of the 68,431 exact-quartic classes has exactly one
  certificate `p8v` verified: 68,425 ordinary (68,410 from the main run, 15 from the later passes, at d up to 32)
  and 6 marked; none missing (2026-12-17 22:52). Fable's own verifier (`runs/rm38/p8/review/fv.cpp`) agreed on 217 candidates and checked 20 first
  slices per certificate end to end at 8 variables.
- Classes the plan leaves without a certificate go to `p8m`: a wider search, then per-point marked certificates for
  all 128 points (no symmetry used), re-verified by `p8v marked`. A marked certificate gives each point p of
  GF(2)^7 a compensation with w + 1 + 2 rho(C_{Z-p}) <= 55 if p is in Z, or w - 1 + 2 rho(C_{Z+p}) <= 55 if not:
  Lemma 6's two marked forms (Fable checked the identities numerically in 97,660 cases, `rb_lemma6.py`). Table I's
  split (68,268 / 151 / 12) isn't expected to reproduce, since the searches differ: 17 of our ordinary certificates
  (14 of the 15 later ones and three of the main run's) are at d 27-32, above the paper's largest (26), and at least
  140 of the 157 further ordinary certificates here are at d <= 26, so that isn't the main difference. A class
  without a certificate here means "not found by this search".
- A third verifier (Fable's `runs/rm38/review-bundle/rb_cover.cpp`) agreed on 65 of 65: 40 random main-run
  certificates with level counts, the 7 phase-B and low-nl2 ones with d <= 27, and 18 marked points.
- Class numbers are zero-based lines of B-3-4-7.dat (lines 0-10 are the nonzero cubic classes, 68442 the zero class).
  The six marked classes are 67967, 68197, 68198, 68381, 68398 and 68423 (`runs/rm38/p8/phaseb/m*.txt`, verified in
  `runs/rm38/p8/verify/marked.txt`). Five other phaseb files hold phase B's ordinary certificates, and `m68426.txt` is
  a partial marked attempt (120 of 128 points) for a class later certified ordinary at d 29 (`low2/c68426.txt`).
  Over all 68,425 ordinary certificates the dual dimensions are 22: 33,755; 24: 34,641; 25: 11; 26: 1; 27: 6; 28: 4;
  29: 2; 30: 4; 32: 1.

## Notes on the record
- `runs/rm38/p22/class03-w40.txt` ends "exit 3221226505": p22 keeps four arrays of 2^d 8-byte counts and its job had a
  3,000 MB cap, so the first d 28 sample (8 GB) aborted after the two d 26 lines, which are whole (Fable re-verified
  one).
- `runs/rm38/t11/t11_all.txt` came from a build before the committed t11.cpp (its summary says "sextic"); Fable
  re-evaluated every cubic in it, and `runs/rm38/t11/rec/` is a rerun from the committed source (71cbb93).
- Fable's check of the page and of the letter to the authors (its report isn't in the public bundle, as it quotes
  the letter; its programs and outputs are, in `runs/rm38/review-page/`) found that Table III's class numbers fit
  B-3-4-7.dat's line order; the bundle review's "which class its row 1 is can't be said" and the referee read's "only the printed index
  1 is wrong" predate that and are superseded by it.
- The p8v runs used `p8vrun.exe`, built at 19:47 from p8v.cpp as committed in 2d50015 (unchanged until 12aa3ba
  raised the d limit to 32 for `p8v32.exe`, class 68441); they printed no build stamp, which p8v does from 71cbb93.

## Inputs
Gillot-Langevin's files from github.com/drmichko/radii at d4e0d5f70d (2026-10-12), not copied into this bundle: put them in `runs/rm38/langevin/`:
B-3-4-7.dat (68,443 classes of RM(4,7)/RM(2,7)), B-4-7-7.dat (3,486 classes of RM(7,7)/RM(3,7)), B-3-6-6.dat (205
classes of RM(6,6)/RM(2,6)), rep-2-3-7.txt (the 12 classes of RM(3,7)/RM(2,7)) and NL-3-7-16.dat (best distances
found, used by `endpoints.py`). sha256:
- B-3-4-7.dat a76c4fdaf5419be1e6473a1f329368c6926de3ba2c18b4ba0a5b8ff8a3b4ed44
- B-4-7-7.dat d5c3953dbacc395f9f7e09e7b74f38d10b9ddb7d8f606b2312c9f0850a0bbcca
- B-3-6-6.dat 2e0ad04af86c7f0445f3d6424c2590b439aa42569582d0876bf2776291cfb14a
- rep-2-3-7.txt d99a0e5d51b1b9f2fc39002a517a43dd336d39e0368e90839a897a1c65e2d964
- NL-3-7-16.dat 26b28815fc1beb292487d44da2760e447e54335eb5141264814fa842812b81e1

The paper: arXiv:2611.03186v1.

## Reproducing
Build with MSVC (Visual Studio 2022 Build Tools, whose vcvars64.bat the build scripts call), from this folder: `rm38\build_avx.cmd NAME OUTNAME` (/O2 /arch:AVX2; `build.cmd` without
AVX2 for p15, p22, p26). Then, for example: `p8 test`; `p8 scan B-3-4-7.dat OUTDIR JOB NJOBS
"42:22:6,40:24:6,38:26:4,40:25:4,36:28:2" 64` per job; `python -I rm38/p8_tally.py OUTDIR`; `p8v B-3-4-7.dat
certs.txt 8 JOB OUTFILE`; `python -I rm38/p8_compare.py certs.txt OUTFILES...`; `t11 B-4-7-7.dat OUT 30000 0` and
`t11 B-4-7-7.dat OUT 30000 17 7 17` (and `30000 0 5 20`, `30000 0 4 20` for rho(3,7) <= 20); `python -I
rm38/p8_coverage.py B-3-4-7.dat P8V_OUTFILES... -- runs/rm38/p8/verify/marked.txt` (the six `p8v marked` runs'
commands and results); `p26 check reps.txt OUTDIR JOB NJOBS`. Each program's header gives its usage; p8m's and the
`p8 list` passes' plans are in their output files' headers (`runs/rm38/p8/phaseb/`, `low/`, `low2/`); also `p15 table`,
`p15 variants`, `p15 classes B-3-6-6.dat`, `python -I rm38/star_check.py REP ROOT POINT LEVEL`, `python -I
rm38/p22_all.py` and `python -I rm38/endpoints.py`. Costs here (a 20-core desktop CPU, mostly on its efficiency
cores): Prop 8's main run 7.2 core-hours and its p8v verification about 19; Prop 26 7.8; t11 at degree 6 about 16
minutes. p8v needs 2^d bytes (4 GB for the d 32 certificate). Everything was built with MSVC only; p8v.cpp uses only
standard C++ headers and should build elsewhere, but that is untested.
