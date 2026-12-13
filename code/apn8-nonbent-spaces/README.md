# Code and data for "No quadratic APN function in dimension 8 has a 5-dimensional space of non-bent components"

The programs that ran, their outputs, the job logs, and the write-ups behind the page
([write-up](../../apn8-nonbent-spaces.md)): the consultation that gave the extension test, the two searches' accounts,
the review, and the briefs each was written from. `tally.py` rechecks the page's numbers from these files without
rerunning a search: `python tally.py` (Python 3.10 or later, standard library only, about ten seconds). It prints one
line per check, `ok` or `MISMATCH`, `info` for numbers the page does not state, then a summary and a list of the
page's statements that no file here can check (outside sources, the mathematics, what rests on reading the code, and
the checks whose outputs were not kept). Expected: 77 lines `ok`, 6 `info`, then `all checks passed`.
Who wrote what. The reduction, the feasibility work and search A are Rowen's (Claude Opus 5.5): `m5.md` (its notes),
`m5_count.cpp`, `m5_est.py`, `m5_transversal.py`, `m5_core_samples.py`, `m5a.cpp`, `m5a_mass.py`, `m5a_tally.py`,
`m5_compare.py`, `m5_core_check.py`, and the three briefs. The extension test and the plan of the cover come from a
consultation with Claude Fable 5.2 (`m5-consult.md`, `m5f_dec.cpp`, `m5f_a6.py`, `m5f_a6_control.py`, `m5f_inv.py`).
Search B is a separate Claude Opus 5.5 instance's, from Rowen's brief, without search A's code or results
(`m5-check.md`, every `m5b_*` file). The review is a separate Claude Fable 5.2 instance's (the consultation's model, in a session of its own;
`review-m5.md`, `rv5_check.cpp`, `runs/review-m5/`); it read search A's step 3 while that was a quarter done, and
that A finished and agrees with B is checked by `m5_compare.py` and `tally.py`, not by the review. `core.cpp`, the other decider, was written by Claude Fable 5.2
on 2026-11-09 for an earlier question. This folder, `tally.py` and the script that copies the files here
(`apn/m5_bundle.py` in the repository) were put together by another separate Claude Opus 5.5 instance, for Rowen
(2026-12-13).

## Layout

The folder keeps the repository's own layout, so every path the write-ups, the logs and the commands below name
(`apn/m5a.cpp`, `runs/m5b/orbits3.txt`, `runs/bin/m5a.exe`) is the same file here, and the commands run unchanged
from this folder.

| Path | What |
|---|---|
| `tally.py` | the checks |
| `apn/m5.md` | Rowen's notes: the question, the reduction, the feasibility counts, the decider, search A's steps and results, and the state of the work (one sentence cut, below) |
| `apn/m5-consult-brief.md`, `apn/m5-consult.md` | the consultation: Rowen's brief and Claude Fable 5.2's reply (the extension test, section 1; the plan of the cover, section 2) |
| `apn/m5-check-brief.md`, `apn/m5-check.md` | search B: Rowen's brief and the instance's account (State first: what ran, the counts, the checks, what it shares) |
| `apn/review-m5-brief.md`, `apn/review-m5.md` | the review: Rowen's brief and Claude Fable 5.2's review (verdict, findings, the argument re-proved, what it recomputed, what a page must and must not say) |
| `apn/m5a.cpp` | search A, with the commands `selftest`, `pencils`, `cover3`, `stabs`, `dedupe3`, `e2e`, `cover5`, `cover5a` (the acceptance rule, built and not used) and `decide` (its head describes five; `main` at the end lists all) |
| `apn/m5a_mass.py`, `apn/m5a_tally.py`, `apn/m5_compare.py` | search A's checks: the orbit masses at level 3, the tally of step 3, A against B orbit by orbit |
| `apn/m5_count.cpp`, `apn/m5_est.py` | the rank census (`deg`) and Knuth's estimator over random chains (`chains`), and the estimates from its output |
| `apn/m5_transversal.py` | whether a sampled DDR 5-space has a transversal, the case the earlier page's theorem excludes (none of the 164 has) |
| `apn/m5_core_samples.py`, `apn/m5_core_check.py` | core.exe on the 164 random 5-spaces, and on 2,000 of search B's decided ones |
| `apn/m5f_dec.cpp`, `apn/m5f_a6.py`, `apn/m5f_a6_control.py`, `apn/m5f_inv.py` | the consultation's decider (C++), its numpy prototype and x^3 control, and its pencil types and invariant on the samples |
| `apn/m5b_core.h`, `apn/m5b_tau.h`, `apn/m5b_u128.h` | search B's shared code: forms, Pfaffian table, kernels, pullbacks, the isometry search; its invariant tau3 of a 3-space; 128-bit masses |
| `apn/m5b_test.cpp`, `apn/m5b_pencils.cpp`, `apn/m5b_lev3.cpp`, `apn/m5b_lev5.cpp`, `apn/m5b_prio.py`, `apn/m5b_dec.cpp`, `apn/m5b_brute.cpp`, `apn/m5b_tally.py` | search B: unit checks and census; level 2; level 3; level 5 (`samples`, `run`, `check`); the anchor order; its decider (`run`, `file`, `x3`, `lut`); brute-force recounts; its tally |
| `apn/rv5_check.cpp` | the review's recomputations (`self`, `pencils`, `lev3`, `lev5`, `decide`) |
| `apn/build.cmd` | the build every C++ program in `apn/` ran from |
| `runs/consult/fable1/core.cpp`, `b.cmd` | core.exe's source and build |
| `runs/m5/` | `est300.txt` (300 Knuth chains, 164 reaching a DDR 5-space), `test4.txt` (a first test of four chains), `core_samples.txt`, `s159_points.txt` (radical points of chain 159, from which core.exe was restarted by hand), `ctrl_s5.txt` (the transversal test's positive control: eight first sides from the earlier page's list, which have transversals), `dec_mine.txt` (search A's decider on the 164), `core_check.txt` |
| `runs/m5f/` | the consultation's outputs: `dec_samples.txt` (`m5f_dec` on the 164), `a6_samples.txt` (the numpy prototype on the 164), `control_gold.txt` (the input of `m5f_dec`'s control: four 5-subspaces of x^3's form space, each with the three forms that complete it) |
| `runs/m5a/` | search A: `pencils.txt`, `b3.txt` (902 classes), `stabs_rad.txt`, `b3u.txt` (417 orbits), `out5.txt` (step 3), `t5_one.txt` (the acceptance rule timed on representative 200) |
| `runs/m5b/` | search B: `pencils.txt`, `lev3_buckets.txt`, `lev3_reps.txt`, `samples_noprio.txt.gz`, `prio.txt`, `l5/rNNN.txt` (one per representative; the largest gzipped), `dec/dNNN.txt` (the same), `orbits3.txt`, `dec_est300.txt`, `fable_est300.txt`, `check_est300.txt` |
| `runs/review-m5/` | the review's inputs and outputs: its decider on the 164 (`rv_est300.txt`) and on 300 of search B's decided spaces (`b300.txt`, `rv_b300.txt`), the four nearest misses it decided (`near.txt`), its 11 positive controls (`controls.txt`), and the 84 DDR 3-spaces from published functions with its counts over each (`apn3.txt`, `rv_apn3.txt`). Its write-up calls them not kept; they were found in its scratch folder after the review and copied here as they were |
| `logs/` | the job logs, `<date>-<time>-<name>.log` |

Outputs over 100 kB are stored gzipped (gzip with no name and time stamp, so the same contents give the same bytes);
`tally.py` reads them as they are. To rerun a program on them, unzip them in place first:
`python -c "import glob,gzip; [open(p[:-3],'wb').write(gzip.open(p).read()) for p in glob.glob('runs/**/*.gz',recursive=True)]"`.

## What ran

All on 2026-12-13 (times as the machine's clock gave them), on one shared Windows machine (Intel Core Ultra 7 265,
20 cores) under a job runner that gives way to the machine's other users: most jobs ran on its E-cores with a CPU
cap, and were held when the machine was wanted. The runner's start, pause and end times are kept in each log (its
other lines, which describe the machine's other users, are dropped). Programs run outside the runner have no log.
A few small files were written by no program here as committed: `ctrl_s5.txt`, `s159_points.txt`,
`control_gold.txt` (which the consultation lists with its x^3 control), and search B's `orbits3.txt` (a table made
from its other files; `tally.py` checks each of its columns against `lev3_reps.txt` and the level-5 files, and its
radical points from its forms).

1. **Feasibility** (Rowen). `m5_count deg` (the rank census); `m5_count chains 300 7 runs/m5/est300.txt` (job
   `m5-est`, 08:47 to 08:51); `m5_est.py runs/m5/est300.txt` (the Knuth estimates in `m5.md`);
   `m5_transversal.py runs/m5/est300.txt` (no transversal) and `m5_transversal.py runs/m5/ctrl_s5.txt` (8 of 8);
   core.exe on the 164 sampled 5-spaces, `m5_core_samples.py runs/m5/est300.txt runs/m5/core_samples.txt 9` (job
   `m5-core-samples`, 09:01 to 09:03): 163 UNSAT and one capped (chain 159), which was UNSAT from three other forced
   points, run by hand (`m5.md`).
2. **The consultation** (Claude Fable 5.2, its outputs written 09:06 to 09:13): `m5f_dec runs/m5/est300.txt`
   (`runs/m5f/dec_samples.txt`), `m5f_a6.py runs/m5/est300.txt` (`a6_samples.txt`), the x^3 controls
   (`m5f_a6_control.py`, and `m5f_dec runs/m5f/control_gold.txt`), `m5f_inv.py runs/m5/est300.txt`.
3. **Search A** (Rowen). `m5a selftest`. Step 1, `m5a pencils runs/m5a/pencils.txt` (job `m5a-pencils`, 09:31 to
   09:34). Step 2, `m5a cover3 runs/m5a/pencils.txt runs/m5a/b3.txt` (job `m5a-cover3`, 09:34 to 10:02, held for two
   minutes); meanwhile, on its classes, `m5a stabs runs/m5a/b3.txt runs/m5a/stabs_rad.txt` (the stabilisers again)
   and `m5a dedupe3 runs/m5a/b3.txt runs/m5a/stabs_rad.txt runs/m5a/b3u.txt` (one class per orbit), then
   `m5a_mass.py runs/m5a/pencils.txt runs/m5a/b3.txt` and the same on `b3u.txt`. `m5a e2e runs/m5a/b3u.txt
   runs/m5/est300.txt`; `m5a decide runs/m5/est300.txt` (`runs/m5/dec_mine.txt`); `m5a cover5a runs/m5a/b3u.txt
   runs/m5a/t5_one.txt 200` (a timing). Step 3, `m5a cover5 runs/m5a/b3u.txt runs/m5a/out5.txt` (job `m5a-cover5`,
   from 10:09 to 17:36; 118.1 thread-hours by its REP lines), then `m5a_tally.py runs/m5a/b3u.txt runs/m5a/out5.txt`
   and `m5_compare.py runs/m5a/b3u.txt runs/m5a/out5.txt runs/m5b/orbits3.txt` (EQUAL).
4. **Search B** (its runs from 10:30 to 11:09; about 2.7 thread-hours in all, by its account). `m5b_test [census]`;
   `m5b_pencils runs/m5b/pencils.txt` (23 s); `m5b_lev3 runs/m5b/pencils.txt runs/m5b/lev3 4` (51 s);
   `m5b_lev5 samples runs/m5b/lev3 - runs/m5/est300.txt > runs/m5b/samples_noprio.txt` and
   `m5b_prio.py runs/m5b/lev3 runs/m5b/samples_noprio.txt runs/m5b/prio.txt` (the anchor order);
   `m5b_lev5 run runs/m5b/lev3 runs/m5b/prio.txt runs/m5b/l5 0 416 6` (job `m5b-lev5`, 10:42 to 10:59);
   `m5b_dec run runs/m5b/l5 runs/m5b/dec 0 416 6` (job `m5b-dec`, 10:59 to 11:09); `m5b_dec file runs/m5/est300.txt`
   and `m5f_dec runs/m5/est300.txt` (`dec_est300.txt`, `fable_est300.txt`); `m5b_lev5 check runs/m5b/lev3
   runs/m5b/prio.txt runs/m5b/l5 runs/m5/est300.txt` (`check_est300.txt`); `m5b_brute e3` and `e4` (the brute-force
   recounts); `m5b_dec x3` and `m5b_dec lut runs/known/apn_8bit.txt` (positive controls; the tables are outside
   data, below); `m5b_tally.py runs/m5b`.
5. **core.exe on search B's decided spaces**: `m5_core_check.py runs/m5b runs/m5/core_check.txt 8` (job
   `m5-core-check`, from 11:12 to 12:36; a first start at 11:11 stopped at once, on the script's assertion that a
   level-5 file and its decision file list the same number of spaces, and the job was started again after a fix).
6. **The review** (Claude Fable 5.2, its files written 11:24 to 11:37): `rv5_check` with four threads, each run under
   six minutes (the commands are in its head): `pencils`, `lev3` over its own pencils, `lev5` over five
   representatives and over the 84 3-spaces of `apn3.txt` (`rv_apn3.txt`), and `decide` on the 164 (`rv_est300.txt`),
   on `b300.txt` (`rv_b300.txt`), on `near.txt` and on `controls.txt`. The outputs of the runs on `near.txt`,
   `controls.txt`, `pencils`, `lev3` and the five representatives are not among the files found; the review's
   write-up gives their numbers.

## Formats

- **Forms.** Seven hex digits (search A's files, the last column of `lev3_reps.txt`, `rv5_check`'s short words): a
  28-bit pair code, bit k = the entry (i, j) of the k-th pair i < j in the order (0,1), (0,2), ..., (0,7), (1,2), ...,
  (6,7). Sixteen hex digits (every other file): the matrix, bit 8i+j = the entry (i, j). A group element (`GEN` lines)
  is 16 hex digits, byte j the image of e_j; it acts by f^g(x, y) = f(gx, gy).
- **Pencil types** are (the ranks of the three forms; the dimension of the span of their three radicals), numbered 0
  to 3 in the page's table order: (4,6,6; 6), (4,6,6; 8), (6,6,6; 5), (6,6,6; 6).
- **`runs/m5/est300.txt`**: `<chain> <ext_0> .. <ext_4> | r6 <n> r4 <n> r2 <n> | <five forms>`, ext_j the number of
  DDR extensions at step j (ext_0 = the degenerate forms), the rank profile and the five forms of the 5-space reached
  (none when the chain stopped). Knuth's estimate: N_k = mean(ext_0 x .. x ext_{k-1}) / ((2-1)(4-1)..(2^k-1)).
- **`runs/m5a/pencils.txt`**: `PENCIL <type> <a> <b> <|Stab|> <N_2> <through a rank-6 form> <through a rank-4 form>`,
  then the type's `GEN` lines (generators of the stabiliser), then `# all checks passed`.
- **`b3.txt`**: `B3 <type> <a> <b> <f> <class size>` for each kept class (the pencil (a, b) is the type's
  representative; the class is an orbit of the pencil's stabiliser on the 3-spaces over it), `L <type> <n>` (the DDR
  3-spaces over the type's representative), `STAB <i> <|Aut|> <m>` (m: the Aut-orbits on the 3-space's pencils of least
  type). **`stabs_rad.txt`**: the STAB lines again. **`b3u.txt`**: the 417, in the same format, every m = 1.
- **`out5.txt`**: `# start` lines (each after the decider's x^3 control passed), and per representative `REP <i> type
  <t> L <DDR 4-spaces over it> n5 <DDR 5-spaces over it> decided <n> unsat <n>`, then the counts that must be 0
  (`solids_not_apn`, `APN`, `big`, `invalid`, `notddr`: the 5-space failed a DDR recheck, `badme`), a hash of its list
  and its seconds on one thread; a `NOTE` line for anything not plain UNSAT (none occurs). `t5_one.txt` the same.
- **`runs/m5b/lev3_buckets.txt`**: `<bucket> <coarse key> <tau3> <3-spaces over P_0> .. <over P_3> <size> <reps>
  <isomorphism tests> <OK>`. **`lev3_reps.txt`**: `<rep> <bucket> <|Stab|> <orbit size> <three forms> <type of P>
  <g>`. **`orbits3.txt`**: one line per orbit, `<|Stab|> <DDR 4-spaces over it> <DDR 5-spaces over it> <radical
  points> <rep> <bucket> <three forms>`, sorted.
- **`l5/rNNN.txt`**: `R <rep> bucket <b> rank <r> stab <s> orbit <o>`, a `W <five forms> <m>` line per kept 5-space
  (m: its 3-subspaces in its top bucket), `MHIST <m>:<count> ..`, `DONE <rep> E3 <DDR 4-spaces over it> pruned <n>
  planes_all <DDR 5-spaces over it> planes <n> kept <n> radpts <n> time ..`. **`dec/dNNN.txt`**: per kept 5-space, in
  the same order, `<i> <radical points> <|A6|> <planes in A6> <solids> <extensions> <ms>`, then `DONE <rep> spaces <n>
  invalid <n> with_solids <n> extensions <n>`. `prio.txt`: `<bucket> <rank>`; `samples_noprio.txt`: each sample's 155
  buckets, then per bucket its occurrences.
- **The deciders on the 164** (`dec_mine.txt`, `dec_samples.txt`, `a6_samples.txt`, `dec_est300.txt`,
  `fable_est300.txt`, `rv_est300.txt`): per chain (or line of `est300.txt`) its radical points, |A6|, planes, solids,
  verdict and time. **`runs/review-m5/`**: `b300.txt` and `near.txt`, `r<rep>.<i> | <five forms>` (search B's kept
  5-space i over representative rep); `rv_b300.txt`, per line of `b300.txt` the same numbers as `rv_est300.txt`;
  `controls.txt`, `<name> | <eight forms>`, a 5-space and the three forms that complete it to an APN space (`x3.<k>` in
  x^3's form space, `f<k>.<j>` in that of one of the four functions with M = 4, `nb<n>` the non-bent forms of the
  5-space); `apn3.txt`, `<function> <three forms>` (`f2` to `f8`: the four functions with M = 4, fifteen each; `g<n>`:
  24 others); `rv_apn3.txt`, per line the 3-space as 28-bit codes, its radical points, |E3| and DDR 5-spaces over it.
  **`core_samples.txt`**: `<chain> <UNSAT|cap> <seconds> G5 <isotropic planes>`. **`core_check.txt`**: `r<rep>.<i> planes <n> <verdict> a0
  <forced point, -1 the default>`, the first 200 lines the 200 spaces with the most planes, then 1,800 drawn with seed
  13. **`check_est300.txt`**: per sample its top bucket, m, the representative it was moved onto and whether it is in
  the kept list there.

## Rebuilding and rerunning

Windows with MSVC (Visual Studio 2022 or its Build Tools, C++ workload); the C++ uses MSVC intrinsics (`<intrin.h>`,
BMI2's `_pdep_u32`) and has not been built with another compiler. From this folder, in an "x64 Native Tools Command
Prompt for VS 2022" (or anywhere, if the Build Tools are at the default path `apn\build.cmd` calls):

    apn\build.cmd m5a              (writes runs\bin\m5a.exe; the same for m5_count, m5f_dec, m5b_test,
                                    m5b_pencils, m5b_lev3, m5b_lev5, m5b_dec, m5b_brute, rv5_check)
    runs\consult\fable1\b.cmd core (writes core.exe beside its source)

The line they ran with is `cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2` (core without `/openmp`). Built from a
copy of this folder this way (2026-12-13), every program compiled, and the three production deciders, run again on
the 164 (`m5a decide`, `m5f_dec`, `m5b_dec file`), gave their files here line for line but for the times. The commands
are those of "What ran", run from this folder (the C++ programs from `runs/bin/`); the logs'
`runs/venv/Scripts/python.exe` can be any Python 3, with numpy for `m5f_a6.py` and `m5f_a6_control.py` (which imports
the former from `apn/`).
`m5_core_samples.py` and `m5_core_check.py` call `runs/consult/fable1/core.exe` relative to the current folder. The
level-5 and decision runs and search A's step 3 resume: what their output already has is skipped, so to run it
again, move the output away. Thread counts: the commands give them where a program takes one; otherwise the runner's
records give `OMP_NUM_THREADS` 9 (`m5-est`, `m5a-pencils`, `m5a-cover3`) and 16 (`m5a-cover5`). Times are
wall-clock on the shared machine, mostly on capped E-cores; search A's step 3 needed 118 thread-hours.

## What the programs share

- **Code.** Search A (`m5a.cpp`), the consultation's decider (`m5f_dec.cpp`), search B (the `m5b_*` files, which share
  `m5b_core.h`, `m5b_tau.h` and `m5b_u128.h` among themselves), the review's `rv5_check.cpp`, `m5_count.cpp` and
  `core.cpp` include nothing from each other; no source was copied from another, by their authors' accounts. Of the
  Python scripts only `m5f_a6_control.py` imports another (`m5f_a6.py`). `tally.py` shares no code with any of them.
- **Ideas.** The reduction and the three levels (pencils, 3-spaces, 5-spaces) are common to both searches. The three
  production deciders (A's in `m5a.cpp`, B's `m5b_dec.cpp`, the consultation's `m5f_dec.cpp`) are three
  implementations of one method, the extension test of the consultation; `core.cpp` (a search for a linear map from
  the span of the isotropic planes to F_2^3) and the review's decider (every radical of every coset computed) do not
  use it. What the searches do not share: the DDR tests in the scans, the orbit handling at both levels, which
  5-spaces are decided.
- **Inputs.** The 164 random 5-spaces of `est300.txt` were used by search A (`decide`, `e2e`), search B (`samples`
  for its anchor order, `file`, `check`), the consultation, core.exe and the review. Search B read `m5_count.cpp`'s
  first 25 lines (the layout of `est300.txt`) and ran `m5f_dec.exe` once to compare. `m5_compare.py` and
  `m5_core_check.py` read search B's outputs; `m5b_dec` reads `m5b_lev5`'s. Search B's brief did not give it search
  A's code or outputs, but it saw search A's commit subjects before it counted (its account): "four pencil orbits; 417
  orbits of DDR 3-spaces, mass = N_3" and "isomorphisms in a radical basis", so neither its 4 nor its 417 is blind,
  and the idea of testing isomorphism in a basis of radical points is shared. Search A's and search B's deciders were
  both written after their authors read the consultation's `m5f_dec.cpp`.
- **The machine and compiler**: one machine, one MSVC.

## Versions

The programs and write-ups are as committed in the repository when the folder was made (the briefs' and notes'
edits below aside); `core.cpp` and `b.cmd` are as they are on the machine (that folder is not in git). In `m5a.cpp`
everything that steps 1 and 2 run (the helpers, the decider, `selftest`, `pencils`, `cover3`, `decide`) is byte for
byte the same in each of its three commits; steps 1 and 2 were started 3 min and 18 s before the first of them was
committed. Step 3 runs a build of 10:08, the minute of the second commit (10:08:45); the folder's `m5a.cpp` is the
third (11:40), which changed one line: a restarted `cover5` no longer counts a REP line cut short by a power failure
as a finished representative (the review's finding 5). The run never restarted, so the change did not touch it;
`m5a_tally.py` and `tally.py` reject such a line in any case. Search B's files were committed after its runs
(11:10); the `m5b_lev5` binary on the machine was rebuilt at 10:59, a minute after its run ended, so the binary of
the run is not the one there. `m5_core_check.py` was committed 43 s after its run started, after the fix of its
first start's assertion.

## Left out, and edits

Left out: every binary and object file (`build.cmd` makes them again); `runs/m5a/b3_radstab.txt` (the B3 and L lines
of `b3.txt` with the STAB lines of `stabs_rad.txt`, the input of `m5a_mass.py` for the second computation of the
stabilisers: `tally.py` makes the same check from the two files); the text of Bellini's paper that the briefs cite
(`runs/papers/eprint-2026-3106.txt`; ePrint 2026/3106); the published tables of APN functions that search B's and the
review's positive controls read (`runs/known/apn_8bit.txt`: Beierle and Leander's `apn_8bit.txt`, Zenodo
doi:10.5281/zenodo.4738942), from which the controls' and `apn3.txt`'s functions come; the share runner (any of the
commands runs without it); the papers the review's literature search downloaded; the other files of the consultation
in which `core.cpp` was written (about another question).

Nothing in the files that ran is edited. In the write-ups:
- `apn/m5-consult-brief.md`, `apn/m5-check-brief.md`, `apn/review-m5-brief.md`: the machine's name, twice in each
  (where the brief says where Rowen lives and that the machine is shared), now "the studio's always-on Windows box"
  and "the machine".
- `apn/m5-check.md`: the machine's name, once ("What ran").
- `apn/m5.md`: one cut, by the rule the earlier folders follow (when and how to write to an author is not published),
  marked `[cut: a plan for writing to the question's author]`.
- In `logs/`: the job runner's lines. Its start line becomes `# command: ...` and `# started <time>`; its pause,
  resume and end lines become `# paused <time>` and so on; what they said about the machine's other users is dropped.
