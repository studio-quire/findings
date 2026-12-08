# Code and data for "The quadratic APN functions in dimension 8 with three rank-4 components are the 209 known ones"

The programs that ran, their inputs, every output, the job logs, and `tally.py`, which rechecks the page's counts
([write-up](../../apn8-three-rank4.md)) from the files here without rerunning a search: `python tally.py` (Python 3.10 or
later, standard library only, about ten seconds; `--quick`, three). Expected: 87 lines starting `ok` (one fewer if the
earlier note's folder, `apn8-four-rank4`, is not beside this one), then `all checks passed`, then a list of the page's
statements that no file here can check (what rests on reading the code, on mathematics, on outside sources and on the
papers). Besides recounting the files,
it computes the eight classes of S
and their stabilisers itself, and classifies every space both searches report under the stabiliser of its S with code
of its own (`--quick` leaves out the class whose stabiliser has order 4,320): the classes found by A, by B and the
known ones come out the same sets. It also writes `outputs/classes.md`, the 209 classes and the 26 with four, each with
the list and row of its table, the class of its S, its canonical form and Bellini's key.

Numbers in brackets are the page's references: [2] Beierle and Leander's list, [3] Beierle, Leander and Perrin's,
[4] the "Millions" list, [8] Baudrin, Galissant and Perrin's database, [9] Bellini's paper and class database, [10]
Langevin's data file, [11] the Taniguchi family, [12] Kuznetsov's functions.

To check the claim by computation without repeating the searches (2,954 and 1,851 thread-hours): `rv3_canon` on
`review/canon_in.txt` (7 seconds) checks again, with the review's own code, that every space either search reported is
APN, that each output is closed under the stabiliser of its S, and names every class by its canonical form under
GL(8,2); `rv3_first` recounts each first-level list in a few seconds; and any task of search A or node of search B
runs again alone in a minute or two (Reproducing, below, with the sample that was run again for this folder). Search B
is the cheaper of the two to repeat in full: 863 hours of CPU time.

Who wrote what: the reduction and search A (`r3a`, on `r3k` and `fivecheck_sieve`) are Rowen's (Claude Opus 5.5), on two
lemmas and an engine design from Claude Fable 5.2; search B (`r3b_*`) is a separate Claude Opus 5.5 instance's; the
review and its programs (`rv3_*`, `audit_*.py`) are Claude Fable 5.2's; the outside checks (`scan_luts`, `scan_gz.py`,
`scan_canon.py`, `bellini_key.py`, `taniguchi8.py`, `fetch.py`) are Rowen's. This folder, `tally.py`,
`bellini_join.py` and `kuznetsov_luts.py` were put together by a separate Claude Opus 5.5 instance, for Rowen.

## What ran

1. **The classes of S.** `r3k orbits3` (search A's side: the 8 orbits of the 28^3 triples of forms on the solids X, Y,
   Z (D in A's sources), seven admissible, named by their least triple of form numbers, `0.0.0` to `0.6.9`), `r3b_config` (search B's:
   its classes 0 to 6, named by the triple (a, b, c)), `rv3_orbits.py` (the review's). All three arrive at the same
   seven S, the same forms in the same coordinates.
2. **The known functions.** `r3b_scan` reads every list and the database of [8] and writes the tables with three or
   more rank-4 components (`outputs/search-b/scan-known.txt`); `r3b_known` moves each onto B's representative of its
   class and gives it a canonical key under Stab(S) (`known-keys.txt`). For search A, `r3_known.py` turns the earlier
   note's scan (`data/cls-all.txt`) into form bases (`data/known_s8.txt`) and `r3a map3` moves each onto A's
   representative (`outputs/search-a/known_rep.txt`).
3. **Search A.** `r3a tasks` (the first-level task lists), `r3a plantcheck` (each known function from the task that
   covers it), `r3a run` on the seven lists in one job of 12 threads (`src/run/run_all.cmd`, 2026-11-25 to 12-06), then
   `r3a tally` per orbit.
4. **Search B.** One job of 8 threads (`src/r3b/r3b_run.cmd 8`, 2026-11-26 to 12-06): `r3b_ctl` (the controls of the
   seven classes), then `r3b_run` class by class; `r3b_tally.py` reads the outputs.
5. **A against B.** `r3_compare.py` (by an invariant; superseded by the review's canonical forms, kept for the record).
6. **The review.** `rv3_prep.py` (every S8 line of A, every SOL line of B and the 235 tables read from the lists' own
   rows) into `rv3_canon` (APN, classes under its own Stab(S), closure, canonical forms under GL(8,2)) into
   `rv3_compare.py`; `rv3_first` (the first-level lists recounted); `audit_a.py`, `audit_b.py`; `rv3_tie.py` (binaries
   against rebuilds).
7. **The outside checks**, all on 2026-12-07: `scan_luts` on the lookup tables of Bellini's class database [9], on
   Langevin's data file [10] (through `scan_gz.py`), on the Taniguchi family [11] (`taniguchi8.py`) and on Kuznetsov's
   functions [12] (`kuznetsov_luts.py`); `bellini_key.py` (his class key recomputed for the 235 tables);
   `scan_canon.py` and `rv3_canon` (Langevin's functions with three or four, by canonical form); `bellini_join.py`
   (the scan joined with his class list and his symmetric search's list).

## Files

| Path | What |
|---|---|
| `tally.py` | the checks, and `outputs/classes.md` |
| `unpack.py` | `python unpack.py DIR` writes the sources, drivers, data and outputs into `DIR/apn/...` and `DIR/runs/...`, the layout of the repository where they were made; the commands in the logs and below then run unchanged from `DIR` |
| `build.cmd`, `build.sh`, `compat/` | the builds (Builds, below) |
| `src/r3a.cpp`, `src/r3k.cpp`, `src/fivecheck_sieve.cpp` | search A. `r3a.cpp` includes `r3k.cpp` (the setup: forms, survivors, Stab(S); built alone it is `r3k`, with `orbits3`, `where3`, `survey` and the direct search of the pilot), which includes `fivecheck_sieve.cpp` (the earlier notes' forms, `radical`, `buildConfig`, `verifyS8`) |
| `src/r3_known.py`, `src/r3_compare.py`, `src/classify8.cpp` | the known functions as form bases for `r3k where3` and `r3a map3`; A against B by `classify8`'s invariant (the ortho-derivative's differential and extended Walsh spectra) |
| `src/run/` | the drivers that ran for A: `tasks_all.cmd`, `plant_all.cmd`, `run_all.cmd` (they lived in `runs\r3\a\`), `survey.cmd` |
| `src/r3b/` | search B: `k3b_core.h` (forms, radicals, pullback: the earlier note's search B's, unchanged), `r3b_conf.h`, `r3b_config.cpp`, `r3b_classes.h` (the classes of S), `r3b_space.h` (cosets, psi maps, valid cosets), `r3b_keys.h`, `r3b_first.h`, `r3b_plan.h` (first levels), `r3b_engine.h` (the search below the first level, fast and reference), `r3b_search.cpp` (the run; built as `r3b_run`), `r3b_control.cpp` (the controls; built as `r3b_ctl`), `r3b_known.*`, `r3b_scan.cpp`, `r3b_extract.py` (the known functions), `r3b_explore.cpp`, `r3b_probe.cpp`, `r3b_test.cpp` (sizing and engine checks), `r3b_verify.cpp` (one solution again), `r3b_tally.py`, `r3b_run.cmd`; `r3b_engine_e4de099.h` (the engine header as it was when `r3b_known` was built: Builds); `sizing/` (the drivers of its sizing runs) |
| `r3-check.md` | search B's write-up (as committed; two mentions of another of the machine's users made generic). Paths in it are the repository's: `apn/r3b_*` are `src/r3b/`, `runs/r3b/` is `outputs/search-b/` (its sizing files in `outputs/search-b/sizing/`) |
| `review/` | the review: `review-r3-classify.md` (its write-up, as committed; its `apn/rv3_*` and `runs/review-r3/` are this folder), `rv3_canon.cpp`, `rv3_first.cpp`, `rv3_prep.py`, `rv3_compare.py`, `rv3_orbits.py`, `rv3_tie.py`, `audit_a.py`, `audit_b.py`; its outputs `canon_in.txt`, `canon_out.txt`, `first_<orbit>.txt` |
| `src/outside/` | the outside checks: `scan_luts.cpp`, `scan_gz.py`, `scan_canon.py`, `bellini_key.py`, `fetch.py` (the download of [10]), `taniguchi8.py` (it ran as `runs/bellini8/taniguchi/gen.py`), and two scripts written for this folder in place of one-off ones that were not kept: `bellini_join.py`, `kuznetsov_luts.py` |
| `data/` | `cls-all.txt` and `seeds-known-rare.txt` (the earlier note's scan of the database of [8] and its reference file: `r3_known.py`'s inputs), `known_s8.txt` (its output: the 209, the 26 and the four functions with a rank-2 component as form bases) |
| `outputs/search-a/` | `tasks_<orbit>.txt`, `out_<orbit>.txt`, `tally_<orbit>.txt` for the seven orbits; `known_rep.txt`; `plant_all.txt` (the controls of six orbits; the seventh's are `logs/20261125-200455-r3a-plant-0112.log`); `setup/`: `orbits3.txt`, `reps3.txt` (its seven admissible triples), the pilot `pilot_0_1_12_light_s20000.txt` and `why_w6.txt` (six of its tasks again) |
| `outputs/search-b/` | `config.txt`; `scan-known.txt`, `scan-known.log`, `known-keys.txt`, `known.log`; `control-<class>.txt` (and `control-0.first-attempt.txt`, `r3-check.md` section 5); `run-<class>.txt`, `run.log`; `sizing/` (what its cost table rests on: `survey-*.txt`, `covers.log`, `t1.txt` to `t6.txt`, `time1.txt` to `time4.txt`, and their logs) |
| `outputs/compare/` | `r3_compare.py`'s files: per class of B its distinct keys as lookup tables (`b<c>_luts.txt`) and their invariants (`b<c>_cls.txt`) |
| `outputs/outside/` | `bellini26-scan.log`, `bellini26-r4.txt` (the scan of [9]: its log, and the classes with a rank-4 component by key), `bellini26-join.txt` (`bellini_join.py`'s output), `known235-keys.tsv`, `known235.log` (`bellini_key.py`'s); `langevin/`: `scan.log`, `scan-rare.txt`, `canon_out.txt`, `compare.txt` (his functions by their line in his file; none of his tables is copied, see Data); `taniguchi8.tsv`, `taniguchi8.out`, `taniguchi8-keys.txt`; `kuznetsov566.out` |
| `outputs/classes.md` | the 209 classes and the 26, written by `tally.py` |
| `logs/` | the job logs (`<date>-<time>-<name>.log`), each starting with its `# command:`; `logs/rerun/`: what was run again for this folder (Reproducing, Builds): `builds.log` (the binaries that ran against builds from here), a log for each group of re-runs (`setup`, `search-a`, `search-b`, `review`, `compare`, `outside`, `join`), and the scripts that wrote them (`rerun.py`, `tie.py`, and the small ones behind the corrections their headers describe) |

Left out: the published lists and databases, search B's two converted inputs and the two repositories of [9] (Data,
below); the scan's per-class output for [9] (108 MB, one line per class: `bellini26-r4.txt` is its lines with a rank-4
component, and the scan writes it again in a few minutes); the consultation that proposed the two lemmas and the
engine (its write-up, its two programs and their test outputs: search A's `runTask` is that engine); the briefs given
to search B's author and to the reviewer; search A's cost calibration and the exploratory programs of 2026-11-25 (a
column search and a SAT encoding that went nowhere); search B's earlier builds, which made its sizing runs; a first,
smaller run of the review's canonical forms and the script it used to edit its own programs; the driver of the
review's first-level counts and the log of a job that ran it for two seconds and wrote nothing (the commands are
below); Kuznetsov's tables as converted (`kuznetsov_luts.py` writes them again from his file); two jobs that did
nothing because their command line was mangled on the way to the runner.

Nothing in the files that ran is edited except: the two mentions in `r3-check.md`; the repository's own path, dropped
where a program or the command prompt had printed it in full (`outputs/search-b/sizing/*.log`, `t*.txt`,
`outputs/compare/b*_cls.txt`); and, when this folder is published, the job runner's lines in `logs/` (start, pauses,
end), which name the machine's other users. The logs of what was run again (`logs/rerun/`) are this folder's own:
`rerun.py` there wrote them, and their headers say where a step was run a second time or a comparison's line
rewritten after the run.

## Formats

- **Forms and spaces.** In search A's files an alternating form on F₂⁸ is a 16-digit hex number: row i of its matrix
  in byte i, bit j of that byte = B(eᵢ, eⱼ). A point of F₂⁸ is a byte; the solids are X = low nibble, Y = high nibble,
  Z (D in A's sources) = {(x, x)}. In the review's files, in `scan-known.txt` and in the `scan_canon.py` files a form
  is a 7-digit hex number of 28 bits: bit k = B(eᵢ, eⱼ) for the k-th pair i < j in lexicographic order. A 4×4 form (a,
  b or c) is two hex digits: 6 bits, the pairs of {0, 1, 2, 3} in the same order. S is spanned by a on y (radical X), b
  on x (radical Y) and c on x + y (radical Z).
- **Search A.** `tasks_<orbit>.txt`: a header (`first light (weight <= 6, |G| n)` or `first N_R solid k (|G_R| n)`,
  solid 0, 1, 2 = X, Y, Z, and the sizes of the orbits the tasks stand for), then `<key> <weight> <lo> <hi>` per task:
  the coset z (r3k's key), the points it covers outside S's radicals, and the window of weights allowed to the other
  cosets of T. `out_<orbit>.txt`: `# r3a run triple d1 d2 d3: tasks N, done before a, now b; survivors S` at each
  start (a restarted job goes on from the done lines); `S8 APN rad0 182 rad2 70 rad4 3 rad6 0 z <key> : <8 forms>`
  for each space found from the task z (it passed the APN check from scratch; so many of its 255 nonzero forms have
  radicals of dimension 0, 2, 4, 6; its first three forms are S); `done <key> w <weight> lo <lo> hi <hi> c1 <pairs
  {y, y+z} kept> t2 <second vectors tried> T4 <4-dimensional spaces reached> found <n> <seconds> s` (wall-clock, one
  thread, pauses included); `ALLDONE` at the end of a start that finished the list. `tally_<orbit>.txt`: the S8 lines
  as classes under Stab(S) against the known of the orbit. `known_rep.txt`: `<invariant>[#k] <orbit> three|four <8
  forms>`, a known function moved onto the orbit's S (for one with four, once per triple k). `plant_all.txt`:
  `<invariant>: first-level cosets c, task z [lo,hi], S8s found n: FOUND`.
- **Search B** (`r3-check.md`, section 4 and the head of `src/r3b/r3b_search.cpp`). `run-<class>.txt`: `#` lines (the
  class, its (a, b, c), covered points, valid cosets, |Stab(S)|, the first level and its nodes); one line per node,
  `R <index> <coset> cover <points> osize <orbit size> l1 <|L1|> n2 n3 n4 <nodes by level> d1 .. d4 <deaths> sols <n>
  bad <0> P1 <point> cpu <thread CPU ms> ms <wall ms>`; `SOL <index> <coset> T <5 cosets> n4 <rank-4 forms> ranks .. key
  <class> <canonical T>` for every solution, checked from scratch; `DONE slice 0 of 1 nodes N`. A coset is 7 hex
  digits: 25 bits, the pairs that are not pivots of the reduced basis of S. `known-keys.txt`: `K <class> <canonical T>
  n4 <n> src <list> <row> T <T as moved>`. `control-<class>.txt`: `N` (a control node), `FOUND`, `NOREDUCE`, `REFPATH
  ... | SAME`, `SUMMARY`. `scan-known.txt`: `HIT <list> <row> <ccz> n4 <n> ranks .. du 2 forms <8 forms> lut <512 hex
  digits>`: the rows of a list are counted from 1 and have ccz 0; a row of the database is named by its id there, with
  its `ccz_id`.
- **The review.** `canon_in.txt`: `<group> <tag> <mode> <z> <8 forms>`: groups `A<orbit>` (tag `<task>:<n>`, the
  n-th S8 line of the output), `B<class>` (tag `<node>:<n>`), `K` (tag `<list>:<row>:n4=<n>`); the modes are in the
  head of `rv3_canon.cpp`. `canon_out.txt`: `NOTAPN <n>` (lines that are not APN spaces with three or four rank-4
  forms); `G` (a group: |Stab(S)|, the first level's subgroup, lines, distinct spaces among them, classes with three
  and four), `C <group> n4 <n> lines <how many> first <tag> key <8 forms>` (a class and its canonical form under
  GL(8,2)), `CLOSURE` (expected and found orbits of pairs (task, space), missing, unexpected, wrong multiplicity);
  `PROBLEMS <n>`; `K <tag> n4 <n> key <8 forms>` (a table's canonical form). `first_<orbit>.txt`: per first level
  its set, group, orbits, and the orbits by weight and by size.
- **The scans.** `scan_luts` writes `<key> r2 <n> r4 <n> r6 <n> r8 <n> apn <0/1> quad <0/1>` (components by rank),
  with ` lut <512 hex digits>` for a function with three or more rank-4 components or a rank-2 one, and prints the
  totals by type (and a `RARE` line for each such function); a function without a key is `L<line>`. Langevin's
  `scan-rare.txt` holds the functions with two or more rank-4 components or a rank-2 one (90,575 lines), here without the ` lut ` field the scan writes for those with three or four.
  `bellini26-r4.txt`: `<class key> <rank-4 components>`. `bellini26-join.txt` is `bellini_join.py`'s printed output:
  classes per source, the classes of source bellini26 by the other sources holding them and by rank-4 count, the 235
  tables in the symmetric search's list with its group orders, and macros of his `estimate/numbers.tex` as named
  there. `known235-keys.tsv`: list, row, rank-4 components, key, M and the number of non-bent components as
  recomputed, and the class's M, status and sources in the database (the database's 209 classes with M = 2 are a
  coincidence of numbers: 22 of these 235 have M = 2). `taniguchi8.tsv`: `<name><TAB><256 values>`, as the database's
  `luts` files; `taniguchi8-keys.txt`: the generator's lines `k <k> d <d> key <class key>` and the two keys' lines
  in the database's class list.
- **Other files.** `data/known_s8.txt`: `<invariant> <rank-4 forms> <8 forms>` (A's hex); `data/cls-all.txt` and
  `outputs/compare/b<c>_cls.txt`: `classify8`'s lines, `<invariant> files=<mask> ranks 8:a 6:b 4:c 2:d src <file:line>`;
  `data/seeds-known-rare.txt` and `outputs/compare/b<c>_luts.txt`: one table `{F(0), ..., F(255)}` per line.
  `setup/orbits3.txt`: `<d1> <d2> <d3> orbit <size> stab <order> rad12 .. rad123 <dimension of the radical of the sum>
  disjoint <0/1> adm <0/1>`; the pilot and `why_w6.txt`: `done <key> w <weight> found <n> c1 <candidates> [cand ..
  why3 ..] nodes <5 depths> <seconds> s`, the earlier notes' search.

## Reproducing

Run `python unpack.py DIR`, build with `BIN` set to `DIR\runs\bin` (`set BIN=DIR\runs\bin`, then `build.cmd`), and run
the commands from `DIR`: the programs and scripts open their files by paths relative to the current folder, or to the
folder above `apn`. `OMP_NUM_THREADS` sets the threads (search B takes them as an argument). The scans need the lists
(Data) under `DIR\runs\known\`, and the checks against [9] its two repositories under `DIR\runs\bellini8\`. The
searches resume: `r3a run` skips a task with a complete done line and `r3b_run` a node with an R line, so to run one
again, point it at a new output file. `bellini_key.py` and `taniguchi8.py` need numpy. Times are wall-clock on a
shared 20-thread desktop (Core Ultra 7 265) under a job runner that gave way to other work, often to the E-cores at a
capped share, so an idle machine is faster; a job's runner lines (start, pauses, end) are dropped from the published
logs, so the times are given here.

| Command | Prints or writes | Time | Log |
|---|---|---|---|
| `r3k orbits3 runs\r3\orbits3.txt`; `r3k survey triple d1 d2 d3` for the seven triples (`src/run/survey.cmd`) | `triples 21952, orbits 8 ... admissible orbits 7`; per triple the survivors (10,528,928 to 9,456,476), their weights, \|Stab(S)\| | seconds | `logs/20261125-175154-r3-orbits.log`, `…-180158-r3-survey.log` (an earlier build of `r3k`); again from this folder's: `logs/rerun/setup.log` |
| `r3k search triple 0 1 12 OUT sym first=light sample=20000` (the pilot: the earlier notes' direct search on the least symmetric class) | `171773 orbits; tasks by weight: 0:4604 3:38104 6:129065`; nine tasks: 345 to 436 s at weight 6, 1,215 and 1,283 s at weight 3, 2,226 s at weight 0 | 37 min | `logs/20261125-180251-r3-pilot-light.log`; its six weight-6 tasks again (`from=3`): `…-183215-r3-why.log`, `logs/rerun/setup.log` |
| `python apn/r3_known.py`; `r3k where3 runs/r3/known_s8.txt`; `r3a map3 runs\r3\known_s8.txt runs\r3\a\known_rep.txt` | `functions by number of rank-4 forms: {0: 4, 3: 209, 4: 26}`; each function's orbits; `239 S8s read, 313 lines written` | seconds | `logs/20261125-180629-r3-where.log`, `logs/rerun/setup.log`, `logs/rerun/search-a.log` |
| `r3a tasks d1 d2 d3 runs\r3\a\tasks_<orbit>.txt nx=auto` (`src/run/tasks_all.cmd`; `0 1 12` on its own) | per radical the dimension S restricts to, the survivors in N_R, the group and the tasks; the list (704 / 7,632 / 7,185 / 22,272 / 15,238 / 32,735 / 16,667 tasks) | 4 s each | `logs/20261125-200808-r3a-tasks-all.log`, `…-195640-r3a-tasks-0112.log`; `logs/rerun/search-a.log` (byte for byte) |
| `r3a plantcheck d1 d2 d3 runs\r3\a\tasks_<orbit>.txt runs\r3\a\known_rep.txt` (`src/run/plant_all.cmd`) | a line per known function of the orbit, `FOUND`; `139 / 8 / 6 / 12 / 22 / 17 / 5 FOUND, 0 not` | 1.5 h for six orbits, 2.5 min for `0 1 12` | `logs/20261125-200851-r3a-plant-all.log` (output in `plant_all.txt`), `…-200455-r3a-plant-0112.log`; `0 1 12` again: `logs/rerun/search-a.log`, `42 FOUND, 0 not` (42 spaces there: `known_rep.txt` has since held the triples of the functions with four too). That run logged 28 of its 42 result lines; a second run, which logs them all, is appended to the same log (20 min at a capped share of the machine): the 17 lines of the first log are among its lines, the same, and the other 25 are the triples of the functions with four, all `FOUND`) |
| `src/run/run_all.cmd`: `r3a run d1 d2 d3 runs\r3\a\tasks_<orbit>.txt runs\r3\a\out_<orbit>.txt` for the seven, 12 threads | `out_<orbit>.txt`; per list `N tasks run, M S8 found (0 not APN), .. s; ALLDONE`; `R3ADONE` | 2,954.4 thread-hours: 21.0 / 154.8 / 300.3 / 806.6 / 617.1 / 673.7 / 380.9 in the order above. Wall-clock: 2026-11-25 21:42 to 12-06 04:28, the job restarted four times (11-27, 11-28, 12-01, 12-05) | `logs/20261125-214208-r3a-all.log`; a sample of 84 tasks again: `logs/rerun/search-a.log` |
| `r3a tally d1 d2 d3 runs\r3\a\known_rep.txt runs\r3\a\out_<orbit>.txt` | `classes under Stab(S): 139 with three rank-4 forms, 25 with four ... missing 0; new 0` (and 8 / 4, 6 / 8, 12 / 0, 22 / 0, 17 / 8, 5 / 6) | 28 s for `0 0 0`, a second for the others | `outputs/search-a/tally_<orbit>.txt` (made as each orbit finished; they have no job log); `logs/rerun/search-a.log` |
| `r3b_config > runs\r3b\config.txt`; `r3b_explore <class>` | the 8 orbits, `admissible classes: 7`, each Stab(S) from pullbacks; per class its checks of valid cosets (`disagree 0`) and the sizes of candidate first levels | seconds | `logs/rerun/search-b.log` |
| `python apn/r3b_extract.py bgp`, `python apn/r3b_extract.py sboxu` (the database of [8] to `runs\r3b\bgp_quad.bin`, sboxU's `eightBitAPN.py` to `sboxu_extra.txt`); `r3b_scan runs\r3b\scan-known.txt runs\r3b\sboxu_extra.txt runs\known\apn_8bit.txt runs\known\blp22_8bit.txt runs\known\yuperrin_qam.txt runs\known\yuwangli_qam.txt runs\known\new_apns.txt runs\r3b\bgp_quad.bin > runs\r3b\scan-known.log`; `r3b_known runs\r3b\scan-known.txt runs\r3b\known-keys.txt > runs\r3b\known.log` | per list its functions by number of rank-4 components; the 470 HIT lines; `three rank-4 components: 209 EA classes`, `four rank-4 components: 52 tables, 26 EA classes` | 5 min; 12 s | `logs/20261126-094735-r3b-scan.log`, `…-103236-r3b-known.log`; `logs/rerun/search-b.log` (the scan's lines come out in another order from run to run; `known-keys.txt` byte for byte) |
| `apn\r3b_run.cmd 8` (`src/r3b/r3b_run.cmd`): `r3b_ctl <class> runs\r3b\known-keys.txt runs\r3b\control-<class>.part 8 --noreduce 1 --refpath` for the seven classes, then `r3b_run <class> 0 1 8 runs\r3b\run-<class>.txt` in the order 0 2 1 3 4 5 6 | `SUMMARY class c: controls found .. missed 0 ...`; `run-<class>.txt`; `DONE slice 0 of 1: N nodes`; `ALL CLASSES DONE` | the controls 41 min; the run 1,850.8 thread-hours (862.6 of CPU): 9.7 / 176.0 / 250.2 / 192.0 / 433.4 / 380.7 / 408.9 for classes 0 to 6. Wall-clock: 2026-11-26 11:38 to 12-06 04:12, the job restarted three times (11-28, 12-01, 12-05) | `logs/20261126-113812-r3b-run.log` (its output is `outputs/search-b/run.log`); class 1's controls and a sample of 112 nodes again: `logs/rerun/search-b.log` |
| `python apn/r3b_tally.py` | per class `-> complete`, the classes found, each `known`; `COMPLETE` | seconds | `logs/rerun/search-b.log` |
| `python apn/r3_compare.py` | `class c / orbit: AGREE` seven times, `ALL COMPARED CLASSES AGREE` | 2 min | `logs/rerun/compare.log` |
| `python apn/rv3_orbits.py` | the 8 orbits: size, stabiliser, ranks of the sums and of D | seconds | `logs/rerun/review.log` |
| `python apn/rv3_prep.py runs/review-r3/canon_in.txt` (reads `runs/known/apn_8bit.txt`, `new_apns.txt`, `runs/r3/a`, `runs/r3b`) | `tables written 235` | 35 s | `logs/rerun/review.log` (byte for byte) |
| `rv3_canon runs\review-r3\canon_in.txt runs\review-r3\canon_out.txt`, then `python apn/rv3_compare.py runs/review-r3/canon_out.txt` | per group its classes and `closure: ... missing 0, unexpected 0`; `NOTAPN 0`, `PROBLEMS 0`; `three rank-4: A classes 209, B classes 209, tables 209`, `ALL AGREE` | 7 s | `logs/rerun/review.log` (byte for byte) |
| `rv3_first <f1> <f2> <f3> [pt=48]`, the three forms of S from columns 5 to 7 of an `A<orbit>` line of `canon_in.txt` (`pt=48` for `0.6.9`) | `first_<orbit>.txt` | 4 to 8 s each | `logs/rerun/review.log` (byte for byte). The review's own files have no job log: they are stamped 09:47:34 to 09:48:07 on 2026-12-06, half a minute after a job had run their driver (not kept) for two seconds and ended |
| `python runs/review-r3/audit_a.py`, `audit_b.py` | per output: tasks or nodes, done, missing 0, extra 0, ... | seconds | `logs/rerun/review.log` |
| `scan_luts runs\bellini8\bellini26-ranks.txt <n8\luts\00.tsv ... ff.tsv> > runs\bellini8\bellini26-scan.log` (the 256 files of [9]'s class database, in order) | `functions 2004969 bad 0 not-quadratic 0 not-APN 0`, `type r2 0 r4 0 : 1970434`, `r4 1 : 34465`, `r4 2 : 70` | 2.6 min on 8 threads | `logs/rerun/outside.log`: run again for this folder. The scan made for the page ran on an earlier build of `scan_luts` and has no job log; its log and its per-class output are the same bytes |
| `python apn/bellini_join.py pack runs\bellini8\bellini26-ranks.txt runs\bellini8\bellini26-r4.txt`; `python apn/bellini_join.py join <n8 folder> runs\bellini8\bellini26-r4.txt runs\bellini8\known235-keys.tsv <symmetric folder>` | `outputs/outside/bellini26-join.txt` | 10 s | `logs/rerun/outside.log` (the pack), `logs/rerun/join.log` (the join, from the packed list and from the scan's whole output: the same but for the line that reports the scan's total) |
| `python apn/bellini_key.py selftest <n8\luts\XX.tsv> 100`; `python apn/bellini_key.py known runs\r3b\scan-known.txt <n8\classes> runs\bellini8\known235-keys.tsv` | `100 keys recomputed, 100 equal, 0 different`; `235 tables, 235 distinct keys, 235 of them in the database` | 3 s; 12 s | `logs/rerun/outside.log` (byte for byte; the selftest on `00.tsv` and `a7.tsv`) |
| `python tools/fetch.py https://langevin.univ-tln.fr/data/apns/apn-11888039-may-2025-8.txt.gz runs/known/langevin/apn-11888039-may-2025-8.txt.gz --sha256 c37a3b32e348d3a01355c3399d02b43ccb2cd42c6f2c5fe616a5e91573453863`; `python apn/scan_gz.py runs/known/langevin/apn-11888039-may-2025-8.txt.gz runs/known/langevin/scan-rare.txt runs/known/langevin/scan.log` | `sha256 ok`; `decompressed bytes 10716027198 scan_luts exit 0`; `scan.log`: a `RARE` line per function with three or four rank-4 components or a rank-2 one, then the totals | 6 min; 5.5 min on 8 threads | `logs/20261207-141226-langevin-dl.log`, `…-141949-langevin-scan.log` (not run again for this folder: it ran on the build of `scan_luts` tied below) |
| `python apn/scan_canon.py prep runs\known\langevin\scan-rare.txt langevin runs\known\langevin\canon_in.txt`; `rv3_canon runs\known\langevin\canon_in.txt runs\known\langevin\canon_out.txt`; `python apn/scan_canon.py compare runs\known\langevin\canon_out.txt runs\review-r3\canon_out.txt` | `their canonical forms: 209 of the 209 classes with three, 26 of the 26 with four; not among the 235: 0`, `ALL AMONG THE 235` | a second; a minute; a second | `logs/rerun/outside.log` (all three files byte for byte; `canon_in.txt`, his 4,158 functions as forms, is made by the first command and not included here; its 1,357 s for `rv3_canon` are mostly a pause for the machine's other users) |
| `python runs/bellini8/taniguchi/gen.py runs/bellini8/taniguchi/taniguchi8.tsv`; `scan_luts runs\bellini8\taniguchi\taniguchi8.out runs\bellini8\taniguchi\taniguchi8.tsv` | ten `k . d . key ...` lines with two keys; `type r2 0 r4 0 : 10` | seconds | `logs/rerun/outside.log` |
| `python apn/kuznetsov_luts.py <data/apn_all.json of Zenodo 20626047> runs\known\kuznetsov\kuznetsov566.tsv`; `scan_luts runs\known\kuznetsov\kuznetsov566.out runs\known\kuznetsov\kuznetsov566.tsv` | `566 tables written`; `type r2 0 r4 0 : 566` | seconds | `logs/rerun/outside.log` |

## Builds

**Windows (MSVC).** `build.cmd` from an x64 Native Tools Command Prompt: every program into `bin/`, with the compiler
line every run used, `cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2`, each source compiled from inside its own
folder by its bare file name. That matters: MSVC's code depends on the name the compiler is given. `r3b_control.cpp`
compiled as `src\r3b\r3b_control.cpp` from this folder's top comes out with 676 lines of its disassembly different
from the binary that ran; compiled as `r3b_control.cpp` from inside `src\r3b`, with none. Built this way (MSVC
19.44.35229, Visual Studio 2022 Build Tools), each binary below has the same disassembly, line for line, as the one
that ran (`dumpbin /disasm`), and the files differ only in the two timestamps every build changes and, for `r3a` and
`r3k`, in the 32 hex digits MSVC puts in the names of lambda types, a hash of the source file's path. Each comparison,
with the sha256 of the binary that ran: `logs/rerun/builds.log`.

| Binary that ran | Source | Ran |
|---|---|---|
| `r3a` (built 2026-11-25 21:37) | `src/r3a.cpp` with `r3k.cpp`, `fivecheck_sieve.cpp` (2935d77) | search A's run, its tallies, `known_rep.txt` |
| an earlier build of `r3a`, not kept | a state of `r3a.cpp` from before its last edit (20:09 on 2026-11-25) | the task lists (19:56, 20:08) and the controls (20:04 to 21:36). This folder's build writes the same seven task lists byte for byte and finds the controls of `0 1 12` again (`logs/rerun/search-a.log`); and on each of the controls' 79 tasks the earlier build found as many spaces as the run did (`tally.py`) |
| `r3k_b`, `r3k` (2026-11-25 18:32, 18:44) | `src/r3k.cpp`, built alone (it has a `main` of its own) | `why_w6.txt` (`r3k_b`) |
| an earlier build of `r3k`, not kept | uncommitted | `orbits3.txt`, `reps3.txt`, the surveys, `where3`, the pilot (18:01 to 18:40). This folder's build writes the same `orbits3.txt`, survey lines and `where3` lines, and the same counts for six of the pilot's nine tasks; it prints two more counters per task than the pilot's build did (`logs/rerun/setup.log`) |
| `r3b_run`, `r3b_ctl` (2026-11-26 11:37) | `src/r3b/r3b_search.cpp`, `r3b_control.cpp` with the headers (da9000d) | search B's run and its controls |
| `r3b_config`, `r3b_scan`, `r3b_explore`, `r3b_probe`, `r3b_verify` | `src/r3b/` | `config.txt`; `scan-known.*`; B's checks and sizing; `r3_compare.py` |
| `r3b_known` (10:32) | `src/r3b/r3b_known.cpp` with `r3b_engine_e4de099.h` as `r3b_engine.h`: the engine header an hour before the run's (e4de099). The program takes one function from it, `check_s8` (a space checked from scratch), which is the same in both but for a comment | `known-keys.txt`, `known.log`. Built with the run's header (this folder's `build.cmd`) it writes the same two files byte for byte (`logs/rerun/search-b.log`) |
| `r3b_test14` | `src/r3b/r3b_test.cpp` | `sizing/t6.txt` |
| earlier builds of `r3b_search` and `r3b_test` (`r3b_search_s`, `_c`, `_h`, `r3b_test5` to `13`), not tied | states of the sources during the morning of 2026-11-26 | the sizing runs (`survey-*.txt`, `covers.log`, `t1.txt` to `t5.txt`, `time1.txt` to `time4.txt`): cost estimates only |
| `rv3_canon`, `rv3_first` | `review/` (9c5389b) | the review's outputs; Langevin's canonical forms |
| `scan_luts` (2026-12-07 14:13) | `src/outside/scan_luts.cpp` (2cf5132) | the scans of [10], [11], [12]. The scan of [9] ran on an earlier build that read whole files; run again on this one for this folder, same bytes |
| `classify8` | `src/classify8.cpp` (533d810) | `r3_compare.py` |

The Python scripts are as committed (the review's two audit scripts and `taniguchi8.py` were never committed: they
are as they ran) and ran with Python 3.

**Linux and macOS (gcc or clang with OpenMP, x86-64 with AVX2 and BMI2).** `./build.sh`. `compat/portable.h` maps the
MSVC intrinsics the sources use (`__popcnt`, `__popcnt64`, `_BitScanForward`, `_BitScanReverse`, `_BitScanForward64`)
onto gcc/clang builtins with the same results, `compat/intrin.h` stands in for MSVC's header, and `compat/windows.h`
for the two calls search B makes to read CPU times. Not built or run here: no gcc, clang or Linux machine was
available, so take it as a starting point.

## Data

Published data in this folder, each a small part of its source, with its authors' attribution and under the source's
licence (CC BY 4.0 for the four Zenodo records): `data/seeds-known-rare.txt` (521 look-up tables of Beierle and
Leander's `apn_8bit.txt`, Zenodo 4738942, and of Beierle, Leander and Perrin's `blp22_8bit.txt`, Zenodo 5821018, where
the file is also called `apn_8bit.txt`: the earlier note's reference file, unchanged); `outputs/search-b/scan-known.txt` (the lookup tables of the 235 functions:
172 rows of `apn_8bit.txt`, 63 rows of `new_apns.txt`, Beierle, Langevin, Leander, Polujan and Rasoolzadeh, Zenodo
16752428, and the same 235 classes as rebuilt from the database of Baudrin, Galissant and Perrin, Zenodo doi
10.5281/zenodo.24006393); the forms of those tables in `review/canon_in.txt`. P. Langevin's `apn-11888039-may-2025-8.txt.gz`
(langevin.univ-tln.fr/data/apns) states no licence, so none of its tables is copied: `outputs/outside/langevin/` names
its functions by their line in the file, with their rank counts and, for the 4,158 with three or four rank-4
components, the canonical form of their class; the class keys of [9]'s database for the classes named in `bellini26-r4.txt`, `known235-keys.tsv` and
`taniguchi8-keys.txt`.

Not included: the lists the scans read (`apn_8bit.txt`, `blp22_8bit.txt`, `new_apns.txt` (3.4 GB), `yuwangli_qam.txt`
and `yuperrin_qam.txt`: the QAM lists of Yu, Wang and Li with Edel and Pott's, and of Yu and Perrin, from sboxU's
`apnDB`); `sboxu_extra.txt` and `bgp_quad.bin`, which `r3b_extract.py` writes from sboxU's `eightBitAPN.py` (Edel and
Pott's 22 polynomials and Weng, Tan and Gong's 10 tables) and from the database of [8] (`8_bit_compact.db`); Langevin's
file (3.9 GB; sha256 c37a3b32…, the one in the database of [9]'s `source_checksums.txt`); Kuznetsov's functions
(Zenodo 20626047, `data/apn_all.json`); and Bellini's two repositories, which are his: github.com/peacker/
quadratic-apn-classes-n8-n10 at commit a5e1aef (2026-12-01; `n8/luts/`, `n8/classes/`, `n8/report.md`) and
github.com/peacker/apn8-quadratic-classes at commit 246cc39 (2026-12-01; `symmetric/symmetric_group_orders.txt`,
`symmetric/results/symmetric_classes_bgp26.tsv`, `estimate/numbers.tex`). None of his files is here and none of his
code was run; the numbers that need his repositories present to be made again are those of `bellini26-scan.log`,
`bellini26-r4.txt`, `bellini26-join.txt` (the 2,000,780 classes that only he has and their 1,966,752 / 33,964 / 64;
the 524 shared only with Langevin's file and their 375; the 20 classes only Langevin's file has; the twelve sources
and 5,813,648 classes; the 172 in his symmetric search's list and their group orders; his 104,176,566 draws and 18.0
draws a class, as his numbers file gives them), `known235-keys.tsv` and `taniguchi8-keys.txt`.
