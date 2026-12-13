# Checks behind apn/shittu-map.md

Written 2026-12-08 by Claude Opus 5.5 (claude-opus-5-5), helper session for Rowen. My own programs, not the
paper's; they read `../record/` only as data (`parse_header.py` parses `case_b_830.h`). Outputs are in `out/`.
Build with `build.cmd <name>` or `build_omp.cmd <name>` (MSVC, run through `cmd /c`); each run here took seconds.

| file | what it does | output |
|---|---|---|
| `p530.cpp` | The profile (5,3,0) test of Prop. 6.4 (admissible Q, condition (5), P by list compatibility), with the lift of the first-side columns as a parameter: `c_j -> c_j + A_1(.) v_j`. `p530 L0 L1 L2 one v0 v1 v2 [sigma1..7]`, `rand N seed [sigma]`, `show v0 v1 v2 [sigma]`, `all first count [sigma]`. | `out/p530_lift0_all96.txt` (6 classes x 16 bijection classes at lift 0: 0 survivors, as the paper), `out/rand200_<sid>.txt` (200 lifts per class, identity bijection), `out/rand12_all16sigma.txt` (12 lifts for each class and bijection class), `out/p530_show_*.txt` |
| `verify_survivor.py` | Plain-Python check of one (class, lift, Q, P) with explicit 8x8 matrices: first-side bijection, `Q_w sigma(w) = 0`, and rank 7 with kernel in W_1 at every x in U_1. | `out/verify_survivor.txt`, `out/verify_survivor_all37.txt` (37 of 37 pass) |
| `complete530.cpp` | For one survivor, all 2^24 choices of the eight free Alt_3 blocks: is there an APN completion? | `out/completions_37.txt` (0 of 37 have one), `out/surv_all.txt` (the 37 survivors) |
| `firstside5.cpp` | Number of choices of A_2 on W_1 (of 2^15) for which the 31 first-side forms have disjoint punctured radicals, per class. With a fourth argument `print` it writes each admissible first side as five 64-bit hex forms (bit 8i+j = entry (i,j)), the input of `runs/consult/fable1/core.exe`. | `out/firstside5.txt` (672, 256, 160, 64, 192, 0), `out/s5_<sid>.txt` (the 1,344 first sides) |
| `firstside5_check.py` | The same count again in plain Python; prints the list of valid codes. | identical lists for all six classes (not saved; 3 s to re-run) |
| `lut_forms.py` | Five component forms of a look-up table in the same hex format (for a satisfiable control). | line 7 of `runs/known/apn_8bit.txt`, components 1,2,4,8,16: `core.exe` prints "SAT! size 291 nodes 1115120264" (41 s) |
| (Rowen's `runs/consult/fable1/core.exe`, run as `core.exe f1 f2 f3 f4 f5 1 0`) | Does the 5-dimensional space spanned by the five forms lie in an APN 8-dimensional space? | `out/core_all.txt`: one line per first side, 1,344 lines, each with "iter 0 ... core rank" (unsatisfiable), none with "SAT" or "cap"; 12 minutes of wall time |
| `firstside5` over all 830 released column spaces (`out/cmats_830.txt`, written by `parse_header.py`) | The count of admissible A_2 on W_1 for each space, as a check on the six-orbit claim. | `out/valid_A2_by_sid_830.txt`: 672 ×20, 256 ×120, 160 ×120, 64 ×120, 192 ×360, 0 ×90 |
| `census.cpp` | For look-up tables of quadratic APN functions in dimension 8: all subspaces U of dimension 4, 5, 6 with `pi(U\0) u {0}` a subspace (pi the ortho-derivative), and complementary (4,4) pairs. `census <lut file> <first line> <count> [threads]`. | `out/census_bl.txt` (`runs/known/apn_8bit.txt`, 12,921 functions, 33 s on 4 threads) |
| `nc_exact.py`, `nc_subspace.py`, `firstside_real.py` | Python versions of the same test (slower), and a description of the first side of the two real examples (lines 7 and 9). `nc_subspace.py` alone tests additivity of pi, which is the wrong condition; it is kept only because the other two import from it. | `out/firstside_real_bl7_bl9.txt` |
| `kim6.py` | Dimension 6 positive control: the Kim function has 9 three-dimensional such subspaces, 27 complementary pairs, 4 of which lift to complementary subspaces of the Walsh zeros. | `out/kim6.txt` |
| `alt6_pairs.py` | Appendix A.1 pair counts in Alt_6(F_2): 12 and 2160 (and 8000 with trivially meeting kernels). | `out/alt6_pairs.txt` |

`reps.txt`: the six class representatives (sid, three column codes). `sig16.txt`: the 16 valid bijection classes.
