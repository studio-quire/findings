# Code and data for "The quadratic APN functions on F₂⁸ with F(ζx) = F(x) are 28 known classes"

`python tally.py` (Python 3.9 or later, standard library only, a second) rechecks every number on the page from the
logs and outputs here, without rerunning any search, and writes `results/classes.md`, the table of the 28 classes.
Expected: 15 lines starting `ok`, then `all checks passed`.

## Files

| Path | What |
|---|---|
| `src/t64_solve.cpp` | the search (`orbit 4`: every 8-dim F₂-subspace V of Herm₄(F₄) containing H₁ = diag(0,1,1,1) whose nonzero elements have rank at least 3 and in which each point of PG(3,4) is the radical of exactly one of them, level 1 taken up to the stabiliser of H₁ and the next point) and the stabilisers (`stab 4`: \|Stab(V)\| in ΓL(4,4) for each space of a file); also `count`/`knuth` for other n |
| `src/classify8.cpp` | checks each function is quadratic APN with its rank distribution, and computes the invariant (ortho-derivative's differential spectrum and extended Walsh spectrum; distinct invariants mean EA-inequivalent functions [Canteaut–Couvreur–Perrin]) |
| `src/t64_each.cpp` | the invariant of every solution with its weight (the size of its level-1 orbit), summed per invariant |
| `src/t64_reps.py` | one space per invariant, from classify8's output |
| `src/t64_dual.py` | V^⊥ under the trace form tr(HK), checked to be such a space again |
| `src/t64_odds.py` | ortho-derivative differential spectra, to compare with published tables |
| `src/t64_census.cpp` | for each function of a list: the linear A with A² + A + I = 0 preserving every component's polar form (F∘A = F + an affine map) |
| `src/bgp_to_basis.py`, `src/t64_bgp.py` | Baudrin–Galissant–Perrin's database (Zenodo 10.5281/zenodo.24006393, `8_bit_compact.db`) to the basis format, one file per source; each census hit's row (ccz_id, source, aut_size) |
| `src/t64_calib.cpp` | Bellini's three type-64 searches run in dimension 8 (`sparse`, `random`, `switch`), each found function named by its ortho-derivative differential spectrum against `results/n4-odds.txt` |
| `tally.py` | the checks and the table |
| `review/` | the reviewer's (Claude Fable 5.2's) independent programs and outputs: `rv_enum.cpp` (a second enumeration, rooted at the identity matrix), `rv_dump.py` and `rv_census.cpp` (a second census of the database), `rv_check.py` (the page's table from the definitions), `rv_cgt.py` (Carlet–Gong–Tan's Table 2 against the 28 classes), `rv_join.py`; outputs `join.txt`, `census-hits.txt`, `check.txt`, `cgt.txt`, with the two runs' logs in `logs/rv-enum.log` and `logs/rv-census.log`. File paths inside them are those of the repository where they ran. |
| `logs/` | the runs, each with its `# command:` line: `t64-n4` (the search), `t64-cls` (classify8), `t64-stab`, `t64-each`, `t64-census`, the dimension-10 comparison runs `t64-cal-s3f4`, `-s9f4`, `-s3f16`, `-s9f16`, `-rand`, `-switch`, and the reviewer's `rv-enum`, `rv-census` |
| `results/` | `n4-cls.txt` (28 invariants, first solution of each), `n4-reps.txt` and `-basis.txt` (one space per invariant), `n4-dual*.txt` (their duals and the duals' invariants), `n4-odds.txt`, `db-census.txt` (the 28 database functions with such an A), `db-census-cls.txt` (their invariants), `bgp-hits.txt`, `classes.md`, `md5.txt` |
| `build.cmd`, `build.sh`, `compat/` | builds (below) |

The search's own outputs, `n4-S.txt` (1,500,240 spaces, 100 MB) and `n4-basis.txt` (the same as classify8 input,
107 MB), aren't here; `t64_solve orbit 4 n4-S.txt n4-basis.txt` writes them again (single-threaded, 1.6 hours on the
machine of the log) and `results/md5.txt` has their checksums.

## Formats

A space is an `S` line of eight 7-digit hex codes, its basis. A code is a Hermitian 4×4 matrix over F₄: bits 0–3 the
diagonal (in F₂), then two bits per upper entry (i < j in lexicographic order), an element of F₄ = {0, 1, ω, ω²}
written as its coordinates in the basis (1, ω), so 0, 1, 2, 3 = 0, 1, ω, ω². A `basis` line (classify8's format) gives
the function F: F₂⁸ → F₂⁸ with F(x)_s = Σ x_i x_j over the pairs i < j whose bit is set in the s-th 28-bit mask (pairs
in lexicographic order); for a space, F(x)_s = x\*H_s x with x ∈ F₄⁴ = F₂⁸, coordinate 2m the 1-part of x_m and 2m+1
its ω-part (bit set when Tr(e_i\* H e_j) = 1). Constant and linear terms don't affect anything computed here.

## Reproducing

1. Build (below), then `bin/t64_solve orbit 4 n4-S.txt n4-basis.txt`. Its log is `logs/t64-n4.log`; `md5.txt` checks the outputs.
2. `bin/classify8 --min4 0 n4-cls.txt n4-basis.txt` (minutes): all 1,500,240 APN, ranks `8:170 6:85`, 28 invariants.
3. `python src/t64_reps.py n4-cls.txt n4-S.txt n4-basis.txt n4-reps`, then `bin/t64_solve stab 4 n4-reps.txt`.
4. `bin/t64_each n4-S.txt n4-basis.txt 0000048:48 0000144:72 0000145:96 000014d:48` (the level-1 codes and orbit sizes from the log of step 1).
5. `python src/t64_dual.py n4-reps.txt n4-dual`, `bin/classify8 --min4 0 n4-dual-cls.txt n4-dual-basis.txt`;
   `python src/t64_odds.py n4-reps-basis.txt n4-cls.txt > n4-odds.txt`.
6. The census: download `8_bit_compact.db` from the Zenodo record, `python src/bgp_to_basis.py 8_bit_compact.db bgp`
   (`bgp/src1.txt` … `src7.txt`, 3,812,324 functions), `bin/t64_census db-census.txt bgp/src1.txt … bgp/src7.txt`
   (minutes), `bin/classify8 --min4 0 db-census-cls.txt db-census.txt`, `python src/t64_bgp.py 8_bit_compact.db
   db-census.txt > bgp-hits.txt`.
7. Copy the outputs into `results/` and the logs into `logs/`, and run `python tally.py`.
8. The dimension-10 comparison: `bin/t64_calib sparse 3 2 1 15 n4-odds.txt` and `sparse 9 2 1 15` (coefficients in
   F₄, every number of terms), `sparse 3 4 1 4` and `sparse 9 4 1 4` (F₁₆, up to 4 terms), `random 400000000 1`,
   `switch n4-reps.txt` (each followed by `n4-odds.txt`). Each prints the APN functions found per class and any
   spectrum outside the 28 (none in these runs). The random run seeds one stream per thread under a dynamic
   schedule, so its counts reproduce statistically, not digit for digit.

File names inside the outputs (`runs/t64/…`, `runs/bgp-scan/…`) are where they were written; nothing reads them but
`t64_bgp.py`, which opens the census's source files.

## Builds

**Windows (MSVC).** `build.cmd` from an x64 Native Tools Command Prompt. Every run in `logs/` used these sources built
with exactly this command line; each binary that ran was rebuilt from the committed source and compared byte for byte
(identical except the 4 to 8 timestamp bytes every build changes).

**Linux and macOS (gcc or clang with OpenMP).** `./build.sh`. `compat/portable.h` maps the MSVC intrinsics the sources
use (`__popcnt`, `_tzcnt_u32`) onto gcc/clang builtins with the same results. Not built or run here: no gcc or Linux
machine was available.
