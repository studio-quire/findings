# Code and data for "The quadratic APN functions in dimension 8 with four rank-4 components are the 26 known ones"

The programs that ran, their inputs, every output, the job logs, and `tally.py`, which rechecks the page's counts
([write-up](../../apn8-four-rank4.md)) from the files here without rerunning a search: `python tally.py` (Python 3.9 or
later, standard library only, a few seconds). Expected: 66 lines starting `ok`, then `all checks passed`, then a list of
the page's statements that no file here can check (the run times, and what rests on reading the code, on mathematics or
on outside sources). It also writes `outputs/classes.md`, the 26 classes with their tables in Beierle and Leander's list
and where the search found each.

To check the claim by computation without repeating the first search's 3,270 hours: the second search (Reproducing,
below) repeats every independent orbit in about 30 hours on eight threads, search B the dependent orbit in about eight hours
on eight threads, and `rv_r4` the orbits and the identification in seconds.

Who wrote what: the reduction, the first program (`fivecheck`) and search A (`r4k3`) are Rowen's (Claude Opus 5.5);
search B (`k3b_*`) is a separate Claude Opus 5.5 instance's, finished by a fresh instance from its notes; the review
(`rv_*`) and the second search's scripts are Claude Fable 5.2's. This folder and `tally.py` were put together by a
separate Claude Opus 5.5 instance, for Rowen.

## What ran

1. **Configurations.** `fivecheck_configs` writes `data/configs.txt`: the classes of four pairwise complementary solids,
   each as the T for which the fourth solid is {(x, Tx)} beside X = {(x, 0)}, Y = {(0, y)}, D = {(x, x)}; classes 0, 1, 2
   have stabilisers |Γ| = 288, 120, 4,320.
2. **Orbits of form tuples.** `fivecheck_classes gamma 4` (Γ by enumeration), then `reps 4 c` and `replist 4 c`:
   `data/reps_r4_c0c.txt`, one Γ-orbit representative of the 28^4 tuples of forms per line (2,517 / 5,477 / 326).
3. **The first search.** `fivecheck_ctl list 4 c data/reps_r4_c0c.txt OUTDIR pivot`, one thread per representative,
   one output file each: admissibility, the sieve, the subspace search for T with the weight pivot, and every space found
   through the APN check from scratch (`verifyS8`). Classes 2, 0, 1 in five jobs (2026-11-06 for class 2's first 88
   representatives, then 2026-11-15 to 11-23).
4. **Identification.** `fivecheck_classes where FILE c`: for each space, its canonical form under Γ and the representative
   its four rank-4 forms lie in; the same for the 26 known spaces (`data/known4.txt`).
5. **The dependent orbit**, class 2's representative 325, which the first search skipped: search A,
   `r4k3 search tuple 2 5 21 12 21 OUT sym first=light`, and search B, `k3b_b real` in two slices, each with its checks
   and controls.
6. **The review.** `rv_r4 tuples c` (Γ, admissibility and span dimension of every tuple, its own orbits), `rv_r4 canon`
   (its own identification), `rv_audit.py`, `rv_scan_bl.py`, a second search of 50 representatives by search A's engine
   (`rv_k4_sample.py`, job rv-k4), and the full second search (`rv_k4_all.py`, job rv-k4-all), each compared with the
   first search's outputs by `rv_k4_compare.py`.
7. **The outside check.** `bgp_to_basis.py` and `classify8` on Baudrin, Galissant and Perrin's database.

## Files

| Path | What |
|---|---|
| `tally.py` | the checks, and `outputs/classes.md` |
| `unpack.py` | `python unpack.py DIR` writes the data and outputs into `DIR/runs/...`, the layout of the repository where they were made, unpacking the packed files, and the drivers and scripts into `DIR/apn/`, where they lived; the commands in the logs then run unchanged from `DIR` |
| `src/fivecheck_sieve_bff5505.cpp` | the first search exactly as it ran (`fivecheck_ctl`): list mode (`list`), the sieve against plain evaluation (`flat`) |
| `src/fivecheck_sieve.cpp` | its next commit (a238b03), which `fivecheck_classes.cpp` and `r4k3.cpp` include for the forms, `radical`, `buildConfig` and `verifyS8`. It adds to `flat` a second direction and a brute-force assembly, with a switch that turns a count prune off, set only there; list mode does what bff5505's does |
| `src/fivecheck_classes.cpp` | Γ (`gamma`), orbit representatives (`reps`, `replist`), canonical forms (`where`), the check of the search's accept/reject against plain radicals (`slevel`) |
| `src/fivecheck_configs.cpp` | the classes of four and of five pairwise complementary solids (`data/configs.txt`; the five-solid lines are the earlier note's) |
| `src/r4k3.cpp`, `src/r4k3_compare.py` | search A (`search tuple ... sym first=light`), the second search's engine (`search tuple ... first=point`, no symmetry), the planted test (`plant`); spans of two outputs compared |
| `src/classify8.cpp`, `src/bgp_to_basis.py` | the outside check: rank distribution and an EA invariant (the ortho-derivative's differential and extended Walsh spectra) of every function of a list; the database to `classify8`'s format, one file per source |
| `src/run/` | the drivers that ran: `r4_classify.cmd` (the first search; its first job ran `r4_classify_4fdc51f.cmd`, before class 0 was added), `fivecheck_c4.cmd` (class 2's first 88), `reps_c00.cmd`, `checks_c00.cmd` (class 0's stage checks), `r4k3_orbit.cmd` (search A), `validate.cmd` (A's validation). Paths in them are the repository's (`runs\bin\fivecheck_ctl.exe`, `runs\check5\...`) |
| `src/k3b/` | search B: `k3b_core.h` (forms, radicals, linear maps), `k3b_config.*` (the configuration and its checks), `k3b_known.*` (APN, ranks and an EA invariant of a table), `k3b_engine.h` (the ψ formulation, valid cosets, the stabiliser), `k3b_b.cpp` (the search and its controls, as run), `k3b_b_70a14d7.cpp` (its earlier commit, which ran the controls on table 444 and the `cmp2` comparisons), `k3b_explore.cpp`, `k3b_scan.cpp` (the published lists), `k3b_tally.py`, `k3b_run.cmd`, `k3b_cmp.cmd` |
| `k3-check.md` | search B's write-up (as committed; one mention of another of the machine's users made generic). Paths in it are the repository's: `apn/k3b_*` are `src/k3b/`, `runs/k3b/` is `outputs/search-b/` |
| `review/` | the review: `review-r4-classify.md` (its write-up, as committed, one such mention made generic; its `runs/check5/` is `outputs/fivecheck/` and `data/`, its `runs/review-r4/` this folder and `outputs/second-search/`), `rv_r4.cpp`, `rv_audit.py`, `rv_scan_bl.py`, `rv_k4_sample.py`, `rv_k4_all.py`, `rv_k4_compare.py`; its outputs `orbits_c0*.txt` (every orbit: representative, admissible, span dimension, size), `canon_{found,known,bl}_c{1,2}.txt` (its identification of the found spaces, the 26 known, and the 26 tables of `apn_8bit.txt` with four rank-4 components), `bl_n4.txt` (those 26 tables' spaces, from its scan) |
| `data/` | `configs.txt`, `reps_r4_c0{0,1,2}.txt`, `known4.txt` (the 26 known spaces: tables 444–468 and 475 of `seeds-known-rare.txt`), `seeds-known-rare.txt` and `bgp-src7.txt` (Data, below) |
| `outputs/fivecheck/` | `c4c0{0,1,2}.txt`: the first search's 8,320 output files, packed one class to a file; `found_c0{1,2}_full.txt` (every space found), `found_c0{1,2}_where.txt`, `known_where.txt`, `known_where1.txt` (identification); `flat_c00.txt`, `slevel_r4.txt` (class 0's stage checks) |
| `outputs/search-a/` | `orbit325.txt` (search A on the dependent orbit); `k4-compare.txt` (the four k = 4 comparisons at its start); `validate/` (the validation job: the same four, and the four planted runs) |
| `outputs/search-b/` | `config.txt`, `explore.txt`, `known-rare.txt`, `scan-known.txt` (setup and scans); `real-2-0.txt`, `real-2-1.txt` (the run); `noearly-*.txt`, `ref-*.txt`, `cmp2-*.txt` (its early test checked); `c4-444-full.txt`, `c4-444-all.txt`, `c3-444-known.txt`, `c3-459-known.txt`, `real-all-0012478.txt` (controls) |
| `outputs/second-search/` | `sample.txt` (the review's 50 representatives), `k4all_c{0,1,2}.txt` (all 5,436) |
| `outputs/outside-check/cls-all.txt` | `classify8`'s list of invariants for the database scan |
| `logs/` | the job logs (`<date>-<time>-<name>.log`), each starting with its `# command:`; `logs/rerun/`: what was run again for this folder (Reproducing, Builds) |

Left out: the per-task lines of `r4k3`'s k = 4 runs (`done ...`, one per first-level branch: 15 MB for the eight
comparisons, 149 MB for the sample), as the second search's own job dropped them too; each run's header, S8 lines and
`ALLDONE` are kept, and its log. The published lists and the database (Data, below). Superseded or exploratory runs:
search A's timing, profiling and planning jobs and a side check of its planted finds; search B's profiling runs, its
first search program (`k3b_search.cpp`) and the comparisons made before the bug its controls caught was fixed
(`k3-check.md`, section 4); the review's behavioural check of `fivecheck_ctl` (superseded by the byte comparison,
Builds) and its first attempt at the sample (a job that found no folder and ran nothing).

## Formats

- **Forms and spaces.** An alternating form on F₂⁸ is a 16-digit hex number: row i of its matrix in byte i, bit j of that
  byte = B(eᵢ, eⱼ). A space (an "S8") is a line ending in 8 forms that span it. `S8 APN rad0 186 rad2 65 rad4 4 rad6 0 :`
  says it passed the APN check from scratch (every nonzero point in the radical of exactly one nonzero form), and how
  many of its 255 nonzero forms have radicals of dimension 0, 2, 4, 6.
- **Configurations and tuples.** `configs.txt`: `4 T 0000 n |Γ|` per class (n = how many of the 5,824 T lie in it), T in
  hex, row i = nibble i; lines starting `5` are five solids. A point of F₂⁸ is a byte, its low nibble the first
  coordinate. A tuple `d1 d2 d3 d4` takes on each solid (X, Y, D, {(x, Tx)}) the form numbered dᵢ of its 28 (the
  nondegenerate alternating forms on the quotient, in `buildConfig`'s order, `src/fivecheck_sieve.cpp`).
- **The first search's outputs** (`l_r4_c0<c>_<index>.txt`): `tuple d1 d2 d3 d4 processed P`; then `tuples`, `sets`
  (admissible), `k4` (and so span of dimension 4), `k5`, `skippedK3` (span of dimension 3: skipped), `f0` and `f1`
  (cosets surviving the sieve on the solids, then also on the radicals of the span S), `nodes` (subspaces of survivors
  of dimension 1 to 4 reached by the assembly), `found`; `hist`; the S8 lines; `APN a of n` (passed of found); `seconds`
  (wall-clock, one thread, pauses for other users included); `DONE`. Each job log has a line per representative,
  `tuple <index>: k<dim> f1 ... found F APN A, S s`, under `<count> tuples` (326 for class 2, 2,517 for class 0, 5,477
  for class 1).
- **Packed files** hold several files, each preceded by a line `==> <name> <==`; `unpack.py` writes them back.
- **where files**: `line L class C rep R id <8 forms>`: the space on line L of the input, its class among the input's
  (numbered by first appearance), the representative R its four rank-4 forms are an image of, and its canonical form
  (the least reduced basis of its images under Γ); `line L: not in this class of solids`; `N lines, M classes`.
- **r4k3**: the output file starts `# r4k3 search first=... [sym] k <dim S> e <dim T> survivors N tasks M done before D`,
  then a line per first-level task, `done <key> w <weight> found <n> c1 <candidates> nodes <5 levels> <seconds> s`
  (one thread per task), the S8 lines and `ALLDONE`; its log has the setup (S's radicals, `survivors`, the histogram of
  cosets by `weights`: points they cover outside S's radicals, |Stab(S)|, the tasks) and
  `branches run N in T s; found F ...` (wall-clock, all threads). The second search keeps per representative
  `c<c>_<index>.log` (its log, progress lines dropped), `.s8` (its S8 lines and `ALLDONE`) and `.ok`.
- **Search B** (`k3-check.md`, section 9): `#` lines (the setup's checks), one line per first-level node
  `R <index> coset <hex> cover <points> orbit <id> cand1 <n> nodes <levels 1-5> early <levels 2-5> sols <n> ms <time>`,
  `# this run` totals, `DONE slice i of n`; a solution gets a `SOL` line with its check from scratch (controls only).
- **The review**: `orbits_c0<c>.txt`: `<index> d1 d2 d3 d4 adm <0/1> dim <span> size <orbit>`; `canon_*.txt`:
  `line L APN rad0 .. rad6 .. maps <|Γ|> class C id <8 forms>`; `bl_n4.txt`: `<table> <rank-4 count> : <8 forms>`.
- **Lists of functions**: `known4.txt`: `<rank-4> <rank-6> <rank-8 counts> <8 forms>`, the forms of the coordinates
  e₀…e₇; `seeds-known-rare.txt`: one look-up table `{F(0), …, F(255)}` per line; `bgp-src7.txt`:
  `ccz <id> lin <linearity> basis <8 masks>`, F(x)_s = Σ xᵢxⱼ over the pairs i < j (in lexicographic order) whose bit
  is set in mask s; `cls-all.txt`: `<invariant> files=<hex mask of the input files> ranks 8:a 6:b 4:c 2:d src <first
  file:line>`, one line per invariant among the functions with three or more rank-4 components or a rank-2 one.

## Reproducing

Run `python unpack.py DIR`, build with `BIN` set to `DIR\runs\bin` (`set BIN=DIR\runs\bin`, then `build.cmd`; it also
writes `r4k3_v1.exe` and `k3b_run.exe`, the names under which the drivers and scripts call `r4k3` and `k3b_b`), and run
the commands from `DIR` as the table and the logs give them (`cmd /c apn\r4_classify.cmd`, `python
apn/rv_k4_compare.py runs/review-r4/k4all`, ...): the programs and scripts open `runs/check5/configs.txt` and the
other paths relative to the current folder. `OMP_NUM_THREADS` sets the threads. `validate.cmd` calls `runs\bin\r4k3.exe`,
which was the uncommitted build (Builds); the committed one accepts the same commands. The searches resume: each skips what its output already holds as finished (`fivecheck_ctl` a file ending
`DONE`, `r4k3` a task's `done` line, `k3b_b` a node's `R` line, the review's jobs an `.ok` file), so to run one again,
point it at a new folder or file rather than the unpacked ones. Times are wall-clock on a shared 20-thread desktop
(Core Ultra 7 265) under a job runner that gave way to other work, often to the E-cores at a capped share, so an idle
machine is faster; a job's runner lines (start, pauses, end) are dropped from the published logs, so the times are
given here.

| Command | Prints or writes | Time | Log |
|---|---|---|---|
| `fivecheck_configs configs.txt` | `r=4: 5 ordered orbits, 3 unordered classes`, the three with \|Omega\| 1680 / 4032 / 112 and \|Gamma\| 288 / 120 / 4320; the file equals `data/configs.txt` | 22 s | `logs/rerun/classes.log` |
| `fivecheck_classes gamma 4`; `fivecheck_classes reps 4 C`, `replist 4 C` for C = 0, 1, 2 | `cfg 0 \|Gamma\| = 288` …; `Burnside 724896/288 = 2517.000000`, `657240/120 = 5477`, `1408320/4320 = 326`; writes `runs/check5/reps_r4_c0C.txt` (= `data/`) | seconds | `logs/20261115-164459-r4-reps-c00.log` (class 0's first making), `logs/rerun/classes.log` (all three, byte for byte) |
| `fivecheck_ctl list 4 C runs/check5/reps_r4_c0C.txt runs/check5/c4c0C pivot`, 16 threads (`src/run/r4_classify.cmd`; class 2's first 88 representatives by `fivecheck_c4.cmd 02 2`, 8 threads) | one file per representative (`outputs/fivecheck/c4c0C.txt`) and a line each in the log; 0, 1 and 176 spaces in classes 0, 1, 2 | 3,267.8 representative-hours: class 0 1,047.5, class 1 2,036.0, class 2 184.2. Wall-clock: 2026-11-06 03:18–17:01, then 2026-11-15 01:04 to 2026-11-23 19:26 in four jobs | `logs/20261106-031857-check5-c4c2.log`, `logs/20261115-010400-r4-classify.log` (class 2's other 238, class 1's first 306), `logs/20261115-180700-…`, `logs/20261116-101606-…` (class 0's first 677), `logs/20261116-164543-…` (class 0's other 1,840, class 1's other 5,171) |
| `grep -h "^S8 " runs/check5/c4c0C/*.txt > found_c0C_full.txt`; `fivecheck_classes where found_c0C_full.txt C > found_c0C_where.txt`; `fivecheck_classes where known4.txt 2 > known_where.txt`, `... 1 > known_where1.txt` | `176 lines, 25 classes`, `1 lines, 1 classes`; the known: 25 in class 2, one in class 1 | seconds | `logs/rerun/classes.log` (byte for byte) |
| `fivecheck_ctl flat 4 0 6 20261115`, `fivecheck_classes slevel 4 2000 20261115` (`src/run/checks_c00.cmd`) | six `sieve N flat N same`; `slevel r=4: 6000 agree, 0 disagree` | 13 s | `logs/20261115-164638-r4-checks-c00.log` (output in `flat_c00.txt`, `slevel_r4.txt`) |
| `src/run/r4k3_orbit.cmd`: `r4k3 search tuple 1 1 20 14 23 c1_5203.txt first=point` and three more k = 4 representatives, each compared by `r4k3_compare.py` with the first search's output; then `r4k3 search tuple 2 5 21 12 21 orbit325.txt sym first=light`, 16 threads | `1 / 0 / 0 / 36 spans ...; common ...`, `K4OK`; `k 3 e 5 ... survivors 7381632`, `\|Stab(S)\| 1440 of \|Gamma\| 4320`, `tasks by weight: 0:85 3:429 6:1142`, `branches run 1656 in 30073.1 s; found 0`, `ALLDONE` | 8.4 h (its tasks 133 thread-hours) | `logs/20261123-220627-k3-orbit.log`. The job then ended `exit 1`, `'light' is not recognized`: the script was rewritten with CRLF line endings two minutes after it started, and `cmd` rereads a script by byte offset; the output file holds the whole result |
| `src/run/validate.cmd` (the earlier build `r4k3.exe`, Builds): the four comparisons again, then `r4k3 plant found_c01_full.txt 1 3 plant_c01_1_light.txt planted first=light`, the same with `first=point`, and both for `found_c02_full.txt` | the same four comparisons; `planted S8 FOUND` four times, finding 1, 1, 566 and 48 spaces | 3.5 h (the four plants 4,648, 2,086, 5,034, 627 s) | `logs/20261123-215014-k3-validate.log` |
| `k3b_config > config.txt`; `k3b_explore > explore.txt`; `k3b_known seeds-known-rare.txt known-rare.txt`; `k3b_scan known-rare.txt apn_8bit.txt blp22_8bit.txt yuperrin_qam.txt yuwangli_qam.txt new_apns.txt > scan-known.txt` | `ALL CHECKS PASSED (0 failures)`; `valid cosets of S: 7381632 of 33554431`; 26 tables with four rank-4 components, 26 invariants; per list, its tables by number of rank-4 components | seconds; the scan 3 min | `logs/20261124-040435-k3b-scan-known.log` (the other three ran outside the job runner, on 2026-11-24 between 03:10 and 03:22) |
| `k3b_b real --slices 2 --slice I --threads 8 --out real-2-I.txt` for I = 0, 1 (`src/k3b/k3b_run.cmd 2 I 8`), then `python src/k3b/k3b_tally.py 5946 real-2-0.txt real-2-1.txt` | `nodes by level [5946, 58328705, 5110351415, 383, 0]; solutions 0`, `COMPLETE` | 3.9 h each, side by side (62.6 thread-hours, pauses included) | `logs/20261124-040109-k3b-real-{0,1}.log`, `logs/rerun/search-b.log` |
| `k3b_b real --from N --sample 1 --threads 1 --noearly --out noearly-N.txt` for N = 6, 86, 309, 319 (`--sample 2`, two nodes, for 3000 and 4200); `--ref` for 6, 86, 360; `src/k3b/k3b_cmp.cmd` (2000, 3000, 4200 and the node after each, with and without `--ref`) | for each node the real run's `R` line's node counts | under 7 min each | `logs/20261124-040848-k3b-noearly-6.log`, `…-040847-k3b-ref-6.log`, `…-040113-k3b-noearly.log` (4200), `…-040212-k3b-noearly-3000.log`, `…-0823*-k3b-chk-*.log` (86, 309, 319, 360), `…-035418-k3b-cmp.log` |
| `k3b_b lut seeds-known-rare.txt 444 0,1,2,3 --findknown --threads 4 --out c4-444-full.txt`; `... 444 0,1,2,3 --orbitof 0879de5 --all --threads 4 --out c4-444-all.txt`; `... 444 0,1,2 --orbitof 0dad5d2 --findknown --threads 4 --out c3-444-known.txt`; `... 459 0,1,2 --orbitof 075c0b0 --findknown --threads 2 --out c3-459-known.txt`; `k3b_b real --orbitof 0012478 --all --threads 2 --out real-all-0012478.txt` | 5 / 12 / 80 / 20 / 0 solutions, the known space among them 1 / 12 / 2 / 4 times (`known S8 up to Stab(base): YES`) | 62 s, 2 s, 6 min, 4 min, 36 s | `logs/20261124-035745-k3b-c4-444-full.log`, `…-035418-k3b-c3-444-known.log`, `…-040159-k3b-c3-459-known.log`, `…-040159-k3b-real-all.log` (`c4-444-all` ran outside the job runner; its command is read off its header) |
| `rv_r4 tuples C orbits_c0C.txt`; `rv_r4 canon C FILE > canon_….txt` | \|Gamma\| 288 / 120 / 4320; admissible tuples 398,560 / 394,006 / 434,827; tuples spanning 3 dimensions 0 / 0 / 3, none spanning 2; `orbits 2517 / 5477 / 326`; the canon files | seconds | `logs/rerun/review.log` (byte for byte) |
| `python review/rv_scan_bl.py` (reads `runs/known/apn_8bit.txt`) | `tables 12921 quadratic (sampled test) 12921 with >= 4 rank-4 components 26`, tables 12631–12655 and 12733, each with 4; writes `runs/review-r4/bl_n4.txt` | 1.5 min | `logs/rerun/review.log` (the review's own output wasn't kept; `bl_n4.txt` again byte for byte) |
| `python review/rv_audit.py` | per class: files, states, `hours 1047.5 / 2036.0 / 184.2`, `skippedK3 at l_r4_c02_000325.txt` | seconds | `logs/rerun/review.log` |
| `python review/rv_k4_sample.py` (writes `runs/review-r4/rv_k4.cmd`: 50 runs of `r4k3 search tuple C d1 d2 d3 d4 OUT first=point`, 8 threads), then `python review/rv_k4_compare.py runs/review-r4/k4` | `50 representatives compared, 0 different` | 34 min (23 running) | `logs/20261124-083306-rv-k4.log`, `logs/rerun/review.log` |
| `python review/rv_k4_all.py` (writes `rv_k4_all.cmd`: the same for all 5,436, class 2, then 0, then 1), then `python review/rv_k4_compare.py runs/review-r4/k4all` | `5436 representatives compared, 0 different` | 30.8 h (29.4 running): 2026-11-24 09:07 to 11-25 15:56 | `logs/20261124-090729-rv-k4-all.log`, `logs/rerun/second-search.log` |
| download `8_bit_compact.db` (Zenodo, doi 10.5281/zenodo.24006393), `python src/bgp_to_basis.py 8_bit_compact.db bgp`, then `classify8 --min4 3 cls-all.txt seeds-known-rare.txt bgp/src1.txt … bgp/src7.txt` | `3812845 functions read, 0 not quadratic APN-shaped` (the reference file's 521 included), totals by rank type | 7 min | `logs/20261124-100057-bgp-scan.log` |
| `classify8 --min4 0 cls-src3.txt apn_8bit.txt bgp/src3.txt` | `25844 functions read`; the 26 with four rank-4 components: `26 distinct invariants; in{01}:26` | 12 s | `logs/20261124-100904-bgp-src3.log` |

## Builds

**Windows (MSVC).** `build.cmd` from an x64 Native Tools Command Prompt: every program into `bin/`, with the compiler line
every run used, `cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2`. Each binary that ran but one (`r4k3`, below) was
rebuilt from the committed source with that line, in the folder where it was first built, and compared byte for byte:
identical except the 6 or 8 bytes of the two timestamps every build changes (the PE header's and the debug
directory's). And built from this folder by `build.cmd`, every program's object file has the same functions,
instruction for instruction, as the object file kept from the build that ran. Both comparisons, with each binary's
sha256: `logs/rerun/builds.log`.

| Binary that ran | Source | Ran |
|---|---|---|
| `fivecheck_ctl` | `src/fivecheck_sieve_bff5505.cpp` (bff5505) | the first search; class 0's `flat` |
| `fivecheck_classes` | `fivecheck_classes.cpp` at 3f8c590, which `src/fivecheck_classes.cpp` (adbbe14) extends by nine lines in `k4list`, with `src/fivecheck_sieve.cpp` | the orbit lists of classes 1 and 0, every where file, class 0's `slevel`. Class 2's list was written at 03:13 on 2026-11-06, before this build, by an earlier one that wasn't kept |
| `fivecheck_classes_b` | `src/fivecheck_classes.cpp` with `src/fivecheck_sieve.cpp` | all three lists and every where file again, byte for byte (`logs/rerun/classes.log`); the review's own enumeration gives the same representatives, line for line |
| `fivecheck_configs` | `src/fivecheck_configs.cpp` (61b1348) | `data/configs.txt` |
| `r4k3_v1` | `src/r4k3.cpp` (a80a1f0) with `src/fivecheck_sieve.cpp` | search A, its k = 4 comparisons, the review's sample and the second search |
| `r4k3` | none committed: built 16 minutes before a80a1f0, it lacks the planning options in `main` and `Search::rec` and a print in `describe` (function by function in `logs/rerun/builds.log`) | the validation job (the planted runs, the four comparisons again, with the same results) |
| `k3b_run`, `k3b_b2` | `src/k3b/k3b_b.cpp` (2418025) with the headers in `src/k3b/` | search B's run and its checks of 08:23; the `--noearly` runs on 6, 3000, 4200, `--ref` on 6, C3 on table 459, the no-reduction control |
| `k3b_b` | `src/k3b/k3b_b_70a14d7.cpp` (70a14d7), the same headers | the controls on table 444, the `cmp2` comparisons |
| `k3b_config`, `k3b_explore`, `k3b_known`, `k3b_scan` | `src/k3b/` (70a14d7; the scan e348ab5) | search B's setup and scans |
| `rv_r4` | `review/rv_r4.cpp` (e1ce98f) | the review's orbits and identification |
| `classify8` | `src/classify8.cpp` (533d810) | the outside check |

The Python scripts are as committed and ran with Python 3. MSVC names lambdas by a hash of the source's path and text,
so a build from another folder differs from the run's binary in a few dozen bytes of type names; hence the object
comparison.

**Linux and macOS (gcc or clang with OpenMP, x86-64).** `./build.sh`. `compat/portable.h` maps the MSVC intrinsics the
sources use (`__popcnt`, `__popcnt64`, `_tzcnt_u32`, `_tzcnt_u64`, `_BitScanForward64`) onto gcc/clang builtins with the
same results, and `compat/intrin.h` stands in for MSVC's header. Not built or run here: no gcc or Linux machine was
available.

## Data

`data/seeds-known-rare.txt`: 521 look-up tables, the functions of Beierle and Leander's `apn_8bit.txt` (Zenodo 4738942)
and Beierle, Leander and Perrin's `blp22_8bit.txt` (Zenodo 5821018) with two or more rank-4 components or a rank-2 one
(484 and 37), unchanged and in list order, `apn_8bit.txt`'s first; tables 444–468 and 475 (counting from 1) are
`apn_8bit.txt`'s 12631–12655 and 12733. `data/bgp-src7.txt`: the 3,833 functions of source 7 of Baudrin, Galissant and Perrin's database (Zenodo,
doi 10.5281/zenodo.24006393, `8_bit_compact.db`, CC BY 4.0) in `classify8`'s format, written by `src/bgp_to_basis.py`.
The lists the scans read aren't included: `apn_8bit.txt`, `blp22_8bit.txt`, `new_apns.txt` (Beierle, Langevin,
Leander, Polujan and Rasoolzadeh, Zenodo 16752428, 3.4 GB), `yuwangli_qam.txt` and `yuperrin_qam.txt` (the QAM lists of
Yu, Wang and Li with Edel and Pott's, and of Yu and Perrin, from sboxU's `apnDB`), and the database itself.
