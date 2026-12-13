# Code and data for "No quadratic APN function in dimension 8 gives a permutation - every case of a posted proof redone independently, and one gap in it closed"

The programs that ran, their inputs, every output, the job logs, the reviews' programs with the first two reviews and
the fifth in full and an extract of the sixth, and `tally.py`, which rechecks the page's counts
([write-up](../../apn8-five-pair.md)) from the files here without rerunning a search (partly by recomputing, partly by
reading the logs' own result lines; its last section says which): `python tally.py` (Python 3.10 or later, standard
library only, a few seconds). Expected: 81 lines starting `ok`, eight `info` lines, then `all checks passed`, then a list of the page's statements that no file here can
check (what rests on reading the code, on mathematics, on the reviews and on outside sources). With `--release PATH`, the extracted release of [1], eight more `ok` lines: what needs the release (its files
against its own SHA256SUMS.txt, the changed copies of its 05a made again from it, its column triples, V_B, the
histograms of its logs 02 and 03 and its Table B.1 against what is quoted here, its tables of the (4,4,0) templates,
and its logs of the profile (4,4,0) template by template against the two runs here).

Besides recounting the files, `tally.py` checks the 36 configurations from the definitions with code of its own, the
12,288 six-spaces of Proposition 5.1 (rank, radicals, the same set as the second review's), the 126 first sides of the
hyperplane control against the definition, and the paper's small numbers for Proposition 5.1 (12, 2,160, 600 with its
split 240 + 360, 56, 56 and 788) from the forms. For (4,4,0) it checks every first side of both classifications
against the definition, matches the two lists one to one and the twelve known functions' first sides to them by an
equivalence test of its own, checks every symmetry in `stab.txt` and finds each stabiliser again, recomputes the
twelve's coset weights from 8x8 ranks, and compares the two searches' totals side by side (342 numbers, 90 of them 0
against 0 by construction: the 252 that `versus.txt` compares, and the case A_2 of Alt_3 type on the ten sides with
A_1 = 0, where neither program runs anything).

Numbers in brackets are the page's references: [1] D. A. Shittu's paper and its release (Zenodo v1.2.0,
doi:10.5281/zenodo.24772549), [2] Bellini's paper and class database, [3] Baudrin, Galissant and Perrin's paper and
database, [4] Langevin's data file, [5] Beierle and Leander's paper and its data, with `apn_8bit.txt` (Zenodo
doi:10.5281/zenodo.4738942), [6] the "Millions" paper of Beierle, Langevin, Leander, Polujan and Rasoolzadeh, [7]
CryptoMiniSat (Soos, Nohl and Castelluccia; version 5.17, through pycryptosat).

Who wrote what: the first reading of the proof and the first sighting of the gap, with the programs and outputs in
`helper/`, are a separate Claude Opus 5.5 instance's; the check of the gap (`shittu_check530.py`, `survivor_sid18.py`), the
changed copies of the release's 05a and the scripts that make them, the recomputations of Propositions 6.1 and 6.2,
the list of 140,160 (`shittu_s5.py`), the second solver (`shittu_sat.py`, `shittu_sat_retry.py`), the census
(`od_census.cpp`, `od_census_run.py`), the SAT check of Proposition 5.1 (`shittu_dim6_sat.py`,
`shittu_dim6_mycheck.py`) and the search for (4,4,0) (`shittu440.md`, `src/p440/`: `shittu440.cpp` and the
`shittu440_*.py` programs) are Rowen's (Claude Opus 5.5); the recomputation of Proposition 5.1 (`shittu-dim6.md` and the
other `shittu_dim6_*` programs) is another separate Claude Opus 5.5 instance's, from Rowen's brief
(`shittu-dim6-brief.md`); the second classification of the (4,4,0) first sides, the second count of its blocks P and
the SAT pilot (`shittu440-second.md`, `src/p440sat/`) are another separate Claude Opus 5.5 instance's, from Rowen's
brief (`shittu440-second-brief.md`);
the first solver (`core.cpp`, written on 2026-11-09 for an earlier question), the second run of the (4,4,0) search
(`shittu440-third.md`, `src/p440b/`, from Rowen's brief `shittu440-third-brief.md`) and the seven reviews (`review/`: the
first two and the fifth in full, the sixth's finding 5, the third's and the fifth's programs; the fourth and the
seventh, below, not included) are Claude Fable 5.2's. This folder, `tally.py`, `unpack.py`, `build.cmd` and the scripts in `logs/rerun/` were put together by
another separate Claude Opus 5.5 instance, for Rowen (2026-12-09), and their part for (4,4,0) by one more (2026-12-11). The release's 05a, of
which `src/patched05a/05a_lift.c` and `05a_fixed.c` are changed copies, is D. A. Shittu's (MIT; below).

## What ran

1. **The first reading** (2026-12-08 morning): the helper read the paper and its release, replicated the test of Section 6.4
   with the lift as a parameter (`helper/p530.cpp`), sampled lifts (`rand200_<sid>.txt`: lift 0 and 199 random lifts
   for each of the six representatives with alternating Q; `rand12_all16sigma.txt`: 12 lifts in each of the 16
   bijection families), checked the survivors (`verify_survivor.py`), tried every completion (`complete530.cpp`),
   listed the first sides of the six representatives (`firstside5.cpp`) and ran the first solver on them.
   `helper/shittu-map.md` is an extract of its working notes, their section 2.1, on the gap; the rest was a first,
   unreviewed assessment of the whole paper and is not published. The extract's counts, 37 survivors at 33 lifts, 18
   of them for V^5, count a lift drawn twice two times: 36 at 32 distinct lifts, 17 for V^5, are right (`tally.py`
   recounts them).
2. **The gap, checked**: `shittu_check530.py` (the 36 from the definitions; `export 0` writes `survivor_sid18.py`).
   Two changed copies of the release's 05a, each made from the release's file by a script that shows the whole
   change: `05a_fixed.c` (`make_fixed.py`), the release's 05a with the shear A₁(b)(·, v_j) added to column j and nothing
   else changed (the change in `patch_for_mail.txt`: the function `shear`, and the lift added to the three columns in
   the one line that builds them), which prints the release's log again at lift 0 and reports one passing triple for
   sid 18 at the lift (15, 28, 31); and `05a_lift.c` (`make_lift.py`), which also takes the class and the lift on the
   command line and prints the triples it finds (`show`), showing that this triple is the configuration of
   `survivor_sid18.py`, and finding the first configurations over sids 122 and 140 the same way.
3. **Propositions 6.1 and 6.2 of [1], from scratch**: `shittu_prop61.py`, `shittu_prop62.py`.
4. **The list**: `shittu_s5.py enum` (all 830 released column spaces, all 2^15 blocks; `outputs/s5_all.txt`,
   `s5_counts.txt`).
5. **The first solver**: `shittu_s5.py run`, `core.exe` on each of the 140,160 (job `shittu-s5-all`, 2026-12-08
   10:05 to 18:32), `shittu_s5.py tally`.
6. **The second solver**: `shittu_sat.py file runs/shittu/s5_all.txt 0 --every 500` (a sample of 281, job
   `shittu-sat-sample`), then `shittu_sat.py pool runs/shittu/s5_all.txt` on the rest (six lines of sid 0 after the sample's
   were written by a start of the pool before the job, whose log opens "287 done"), the representatives' 1,344
   first (job `shittu-sat-all`, from 2026-12-08 16:08, restarted once on 12-09 at 02:36, going on from its file). On
   12-11 at 02:17 it was stopped (the runner cancelled the job), with 82,144 first sides done, to give the processors
   to the (4,4,0) run (item 11), whose job resumed it when it ended: the same command, from 04:13, as job
   `20261211-041352-shittu-sat-all`. Both jobs append to the one file, `runs/shittu/sat_all.txt`, and a resumed pool
   skips what is in it; the job logs are both here. The two LIMITs (sid 48 code 26987, sid 51 code 28423: stopped at four hours by the solver's clock, which runs
   through the job runner's pauses: 14,400 s of wall-clock time, about 13,200 s of CPU each; both UNSAT by the first
   solver) were run again by `shittu_sat_retry.py 96`, with up to 96 hours of wall-clock time each (job
   `20261211-012635-shittu-sat-retry`, 12-11 01:26 to 07:37, beside the pool, restarted from the start at 02:33): both
   UNSAT, in 4.6 and 5.1 hours of wall-clock time after the restart (3.1 and 3.5 hours of CPU) (`outputs/sat_retry.txt`). The second job was evicted once (12-11 14:32, the machine short of memory) and went on
   from the file two minutes later; it ended on 2026-12-13 at 01:33. `outputs/sat_all.txt` here is the pool's final
   file: 140,160 lines, one for each first side of the list, the sample's 281 among them; 140,158 UNSAT and the 2
   LIMIT, which the retry decided (UNSAT). The repository's `shittu_sat.py tally` counts the retry's verdicts in place
   of the LIMITs since 12-13 (`src/shittu_sat.py`, as the pool ran it, does not; `tally.py` here does).
   So the second job's log ends with the old tally's lines, "LIMIT 2, UNSAT 140158", "140158 the same verdict" as
   core.exe's and "not complete or not all UNSAT": the two that differ are the LIMITs, which have no verdict in the
   pool's file, not answers that disagree.
   Its controls, through CryptoMiniSat itself, are in `logs/rerun/repair.log`. The page's "given the true values on as
   few as three to six of about 300 planes" rests on this folder's run of `logs/rerun/sat_control_small.py` there: on
   lines 1, 7, 4000, 9000 and 12800 of `apn_8bit.txt` (291 to 315 isotropic planes), with the values on 6 planes (2%)
   given, the solver found an extension, lifted and checked APN, in 0.2 to 1.3 s every time, and with the values on 3
   planes (1%) every time too, in 3 to 73 s (66 s for line 7 and 73 s for line 9000, so a limit of one minute gives no
   answer on those two; the script allows 120 s). The command line's control (`shittu_sat.py control ... --solver`)
   gives the values on 100% down to 5% of the planes, 15 or 16 at the least.
7. **The census**: `od_census_run.py run` (job `od-census`, 2026-12-08 16:45 to 17:05) and `check`.
8. **Proposition 5.1**: the separate instance's enumeration, searches and checks (`shittu-dim6.md`, section 9, says
   what ran in what order), then search P on every space (job `dim6-all-p`, 20:51 to 21:56, after its write-up), and
   Rowen's SAT check (`shittu_dim6_mycheck.py`).
9. **Seven reviews**, by Claude Fable 5.2, each with programs of its own (or, for the sixth, none worth keeping): of the gap and the repair (`review/review-shittu-d5.md`), of
   the recomputation of Proposition 5.1 (`review/review-shittu-dim6.md`), and a third that checked the letter to the
   author against the paper, its release and these files (`review/mail/`: its programs and outputs, with a README of
   their own; the letter and the review's notes on it are not included). A fourth read the page and this folder cold
   as they stood on 12-09, before (4,4,0); it is not included, since it quotes the working notes left out, and its
   corrections are in the page and here. The fifth went through the argument and the search for (4,4,0) (item 11;
   `review/review-shittu-440.md`, from Rowen's brief `review/review-shittu-440-brief.md`; its programs and outputs in
   `review/440/`). The sixth read the page and this folder cold as they stood with (4,4,0), on 12-11; of it only finding
   5 is here (`review/review-shittu-page2.md`), which rederives the profile count of [1]'s Section 4 by hand, the five
   profiles and no other; its other findings are on wording, and their corrections are in the page and here. The seventh (12-13) checked the
   last changes (the second solver's completion, the table of profiles) against these files and recounted the second
   solver's results; it is not included, since it also reviews a mail to the author. Each review speaks of the work as it stood on its date: the first's "the page must not claim that the paper's theorem is
   now proved (d_1 = 6 and (4,4,0) are unchecked here)" was right on 12-08.
10. **Again for this folder** (2026-12-09, `logs/rerun/`): what the record had only on a terminal (Proposition 6.2;
    `shittu_check530.py`; the first review's recount of spaces 0 to 5; the census's check and its coverage; the
    changed 05a at lift 0 and with the triples listed; the solvers' controls; the summary of Proposition 5.1 after
    search P was complete), which classes the census's 4-dimensional pairs belong to (`twelve.py`), and each binary that ran against
    a build of its source here. `rerun.py` ran them from a folder that `unpack.py --release` wrote and `build.cmd` built.
    On 2026-12-11 its group `p440` did the same for (4,4,0) (`logs/rerun/p440.log`, from a folder `unpack.py` wrote,
    no release needed): its five binaries against builds of their sources, the first program's selftest, its controls
    in dimension 6, its pools against the definitions (`shittu440_check.py pool`, 16 pools on eight sides) and its
    numbers on every image of sampled P (`shittu440_invariance.py`, 11 P on six sides), and on the twelve known
    functions, the review's matching of their first sides, `shittu440_cmp_sides.py`, the run's summary with its
    completeness, and the two comparisons of the runs.
11. **The profile (4,4,0)** (2026-12-11; `shittu440.md`, whose sections say what each step is). Rowen's search: the
    first sides from scratch (`shittu440_sides.py`, job `p440-sides`, 01:50 to 01:53), the symmetries of each from all of
    GL(U_1) (`shittu440_stab.py`), the controls (`shittu440 selftest`; `shittu440_check.py pool` and `kim`;
    `shittu440_real.py`, then `shittu440 relaxed` on its file), and the run, one P of each orbit (`shittu440_run.py run`
    with `P440_ORBITS=1`, job `p440-orbits`, 02:20 to 04:13: 14,724 pieces, 13.6 core-hours); after the review its
    summary with the binary, which also checks that every piece is there (`outputs/p440b/rowen_summary.txt`, saved by
    the second search's author at 15:45; again in `logs/rerun/p440.log`), and `shittu440_invariance.py`. The fifth
    review (item 9), 07:17 to 07:39. The second classification and count, and the SAT pilot (07:44 to 09:00): the first
    sides by orderly generation (`p440sat_sides.cpp`) with its checks (`p440sat_sides_check.py`), the valid P of each
    class (`p440sat_pscan.cpp`), the encoder and its controls in dimensions 6 and 8 with DRAT certificates, and pilot
    timings in dimension 8 (two of them as jobs, `p440sat-cubepilot-2` and `-25`), after which it stopped
    (`shittu440-second.md`, Pilot timings). The second search (`p440b_search.cpp`, with its slow version
    `p440b_ref.cpp`): its P stage and controls, then the full run on the second classification's 18 classes (job
    `p440b-run`, 09:35 to 15:44 with holds, 30.7 thread-hours), its summary and its comparison with Rowen's totals
    (`p440b_summary.py`, `p440b_versus.py`), and the comparisons with the slow version as two jobs (`p440b-compare`,
    cancelled at 15:45 after `compare_k0.txt`; `p440b-compare2` for the rest). Rowen's comparisons:
    `shittu440_cmp_sides.py` (the first sides both ways and the valid P of each) and `shittu440_cmp_runs.py` (the two
    runs, 342 numbers, 90 of them 0 against 0 by construction).

## Files

| Path | What |
|---|---|
| `tally.py` | the checks |
| `unpack.py` | `python unpack.py DIR [--release PATH]` writes this folder into `DIR` in the layout of the repository where it ran (`apn/`, `runs/shittu/`, `runs/papers/shittu/checks/`, `runs/consult/fable1/`, `runs/review-shittu/`), unzipped, and with `--release` puts the release where the programs read it; the commands below and in the logs then run unchanged from `DIR` |
| `build.cmd` | the builds (Builds, below); `unpack.py` copies it to `DIR` |
| `survivor_sid18.py` | one configuration that passes the paper's (5,3,0) test, as eight 8x8 matrices, with the checks of its three conditions (`python survivor_sid18.py` prints `passes: ...`) |
| `shittu-dim6.md`, `shittu-dim6-brief.md` | the recomputation of Proposition 5.1 (as committed) and Rowen's brief for it (two local paths made generic) |
| `shittu440.md` | the profile (4,4,0): Rowen's account of the argument, the search, its checks and its run, with notes on the review and the second runs |
| `shittu440-second.md`, `shittu440-second-brief.md` | the second classification of first sides, the second count of P and the SAT pilot, and Rowen's brief for them |
| `shittu440-third.md`, `shittu440-third-brief.md` | the second search, its controls and its comparison with the first, and Rowen's brief for it |
| `src/` | Rowen's programs: `shittu_check530.py`, `shittu_prop61.py`, `shittu_prop62.py`, `shittu_s5.py`, `shittu_sat.py`, `shittu_sat_retry.py`, `od_census.cpp`, `od_census_run.py`, and `build.cmd` (the build the census and Proposition 5.1's programs ran with, into `runs/bin`) |
| `src/dim6/` | Proposition 5.1: `shittu_dim6_enum.cpp` (the enumerator), `shittu_dim6_cols.cpp` (searches M and P), `shittu_dim6_common.py`, `shittu_dim6_spaces.py` (checks of the list, orbits, classes, the paper's counts), `shittu_dim6_run.py` (the runs and their summary), `shittu_dim6_columns.py` (a third search in Python, and the controls), `shittu_dim6_colsat.py` (SAT), `shittu_dim6_paperdata.py` (the release's tables checked); Rowen's `shittu_dim6_sat.py` (a SAT encoding of the first-side question for any (n, d)) and `shittu_dim6_mycheck.py` (its own checks of the list, and the encoding on 23 spaces) |
| `src/core/` | the first solver: `core.cpp` and its build line `b.cmd` |
| `src/patched05a/` | the release's `verify_c/05a_profile_530_altQ_5orbits.c`, changed: `05a_lift.c` and `05a_fixed.c`, made from the release's file by `make_lift.py` and `make_fixed.py` (each an exact list of textual replacements that must match once: the scripts show the whole change; `make_fixed.py` also writes `patch_for_mail.txt`, the change in words); `build.cmd`, `build_fixed.cmd`; `LICENSE`, the release's licence, which covers the two changed copies |
| `src/p440/` | Rowen's (4,4,0) programs: `shittu440_sides.py` (the first sides), `shittu440_stab.py` (their symmetries), `shittu440.cpp` (the search; its head lists its modes), `shittu440_run.py` (the run and its summary), `shittu440_check.py` (the pools against the definitions; Kim's function), `shittu440_real.py` (the twelve known functions' file for `relaxed`), `shittu440_invariance.py`, `shittu440_cmp_sides.py`, `shittu440_cmp_runs.py` (the comparisons); `build.cmd`, the build it ran with (in the repository it lies in `runs\shittu\p440\`) |
| `src/p440sat/` | the second classification and count and the SAT pilot: `p440sat_sides.cpp` (first sides by orderly generation), `p440sat_sides_check.py` (its checks and its own equivalence test), `p440sat_pscan.cpp` (valid P of a class), `p440sat_core.py`, `p440sat_encode.py` (the encoder, any m), `p440sat_kim6.py`, `p440sat_known8.py`, `p440sat_run.py`, `p440sat_pairs.py`, `p440sat_cert.py` (DRAT certificates), `p440sat_drattrim.sh` (fetches drat-trim and builds it with two Windows changes), the pilots (`p440sat_pilot.py`, `p440sat_pexp.py`, `p440sat_randp.py`, `p440sat_cubes.py`, `p440sat_cubestat.py`), `p440sat_budget.py`, `p440sat_build.cmd` |
| `src/p440b/` | the second search: `p440b_search.cpp` (the search; its head lists its modes: `auts`, `one`, `sample`, `run` with its P stage alone as `count`, `relaxed`), `p440b_ref.cpp` (the slow version from the definitions), `p440b_compare.py` (the two against each other), `p440b_known.py` (the twelve known functions' input), `p440b_summary.py`, `p440b_versus.py`, `p440b_build.cmd` |
| `outputs/` | `s5_all.txt.gz` (the 140,160), `s5_counts.txt`, `core_all.txt.gz` (the first solver), `sat_all.txt` (the second solver's pool, final), `sat_retry.txt` (the LIMITs run again) |
| `outputs/p440/` | Rowen's: `sides.txt` (the 18 first sides), `stab.txt` (their symmetries), `real.txt` (the twelve known functions in block coordinates, the input of `relaxed`), `orbits.txt.gz` (the run's results) |
| `outputs/p440sat/` | the second classification's `sides_m4.txt` (35 classes), `sides_m3.txt` (dimension 6), `sides_check_m4.txt` (its checks), `pscan_classes.txt` (valid P per class), `paper_classes.txt` (the paper's templates in its classes), `known_fs.txt` and `known_classes.txt` (the twelve known functions' first sides and their classes); the pilot's `kim6.json`, `run_m3_test.jsonl`, `run_m3_test1.jsonl` (its pipeline in dimension 6, twice), `pairs_kim6.log`, `known8_pinned.json`, `cert/results.jsonl` (the certificates' verdicts), and the timings in dimension 8: `pilot1.log`, `pilot_m4.jsonl`, `pilot_m4b.jsonl`, `cubes_pilot_c2.jsonl`, `cubes_pilot_c25.jsonl` |
| `outputs/p440b/` | the second search's `results.txt.gz` (the run), `results.txt.summary.json` (its sums), `p440b_search_run_source.cpp` (the copy of the source kept beside the results when the run was built), `compare_k*.txt` (against the slow version), `known_m16.txt`, `known_m19.txt` and their `.out` (the twelve known functions), `versus.txt` (against Rowen's totals) and `rowen_summary.txt` (Rowen's summary, which it read) |
| `outputs/patched05a/` | `05a_fixed_out.txt` (the changed 05a at the lift (15, 28, 31)), `05a_fixed_lift0_out.txt` (at lift 0) |
| `outputs/census/` | per input, the census's stdout (`bgp.log`, `bellini.log`, `langevin.log`) and its lines for the functions with M = 4 (`bgp.txt`, `bellini.txt`, `langevin.txt`); `bl21.txt`, the same for the four functions with M = 4 in Beierle and Leander's `apn_8bit.txt` (the program's first run, a check against the helper's census) |
| `outputs/dim6/` | Proposition 5.1's files in `runs/shittu/dim6/` but the five logs below: `spaces_through_A0.txt` (the list), `all_M.txt.gz`, `all_P.txt.gz` (one line per space), `enum_*.log`, `orbit_reps.txt`, `reps.txt`, `hyper.txt` (the hyperplane control), `controls*.txt`, `controls.log`, `colsat.log`, `paperdata.log`, the `*_list.txt` inputs, and `summary.log`, which was made before search P had run on every space (`logs/rerun/dim6.log` has the summary after it) |
| `helper/` | the helper's programs as they were in `runs/papers/shittu/checks/` (its `README.md` says what each does), `out/` its outputs, and `shittu-map.md`, an extract of its working notes (section 2.1, on the gap) |
| `review/` | the first two reviews in full (`review-shittu-d5.md`, `review-shittu-dim6.md`, as committed but for the marked cuts below) and the fifth (`review-shittu-440.md`, as committed) with Rowen's brief for it (`review-shittu-440-brief.md`); the sixth's finding 5 (`review-shittu-page2.md`, an extract: the profile count of [1]'s Section 4, rederived); the first review's programs and outputs (`survivor.py`, `survivor_strong.py`, `recount_s5.py`, their `*_out.txt` and `recount_*.txt`); `dim6/`, the second review's; `mail/`, the third review's programs and outputs, with a `README.md` that says what each checks and which statements of the page it backs; `440/`, the fifth's (`complete.py`, `replicate.py`, `realsides.py`, and `replicate_out.txt`, `replicate_out2.txt`, 23 of its 24 replicated branches) |
| `logs/` | the job logs (`<date>-<time>-<name>.log`, each starting with the job runner's line that names the command, dropped to `# command:` when the folder is published), the (4,4,0) ones among them (`p440-sides`, `p440-orbits`, `p440sat-cubepilot-2` and `-25`, `p440b-run`, `p440b-compare`, `p440b-compare2`), and the second solver's pool in two jobs with its retry; `logs/dim6/` (`spaces.log`, `reps.log`, `hyper.log`, `all_M.log`, `colsat_controls.log`) and `logs/review/` (`prop61_rerun.txt`, `sample61_out.txt`, `sampleF4_out.txt`): files that the write-ups name and that carry the runner's lines, kept here with them; `logs/rerun/`: this folder's runs, the scripts that made them (`rerun.py`, `twelve.py`, `sat_control_small.py`) and their logs, `p440.log` among them |

Left out: the release of [1] (cited; Shittu's release, below); the helper's `cmats_830.txt` (the release's 830 column
triples, converted by its `parse_header.py`, which writes it again from the release's header); the third review's
`05a_mail.c`, `05a_mail_v0.c` and its copy of `case_b_830.h` (the release's 05a with `patch_for_mail.txt` applied by the
review's `apply_mail_patch.py` from the wording the patch had an hour before its last version: the same change, with
the function `shear` and the call on one line each, so they differ from `05a_fixed.c` in line breaks and a comment
only; `apply_mail_patch.py` makes them again from the patch as it is now, and the outputs are the same:
`logs/rerun/patched05a.log`); every binary and object file (`build.cmd` makes them again, and `logs/rerun/builds.log`
and `p440.log` tie each one that ran to its source); the other files of the consultation in which `core.cpp` was written (three
scripts and two outputs about another question); the job logs of the runs of Proposition 5.1 that repeated a run kept
here (its representatives and hyperplanes ran three times and search M twice, the earlier complete run of M kept for
its log) and of two cancelled ones; the rest of the first helper's working notes (above); the letter itself, though
the first two reviews quote parts of its drafts where they check its claims; the third review's write-up (notes on the
letter's wording) and the fourth review (it quotes the working notes left out); the outside data (Data, below). For
(4,4,0): Rowen's pass over every P without symmetries (`runs/shittu/p440/results.txt`, job `p440`), stopped after
three minutes and 1,346 pieces of side 0 once the orbit run was ready, and its log; `dump.txt` there, a pool the
program writes on request (`shittu440 one ... FILE`, for `shittu440_check.py pool`), rewritten by each call; the sixth
review but its finding 5 (on the page's and this folder's wording; its corrections are in them); the second
search's `count.txt` (its P stage alone, `run ... count`: the same per-piece numbers of P as `results.txt`, which
`tally.py` checks) and the script of its comparison jobs (`compare_job.py`, with a local path; its commands are in the
table below) with `compare_job.cmd` (its job, `20261211-092939-p440b-compare`, started a shell that ran nothing); the
SAT pilot's lists of valid P (`pscan_c2.txt`, `pscan_c25.txt`, `pscan_bgp13607.txt`, 11 MB: `p440sat_pscan.exe` with an
output file writes them again), its formulas and proofs (`cert/*.cnf`, `*.drat`, 145 MB: `p440sat_cert.py` writes them
again), drat-trim's source and build (`dl/`, `tools/`: `p440sat_drattrim.sh` makes them from the public source), its
small tests in `tools/` and an empty `pexp1.log`; the data the twelve known functions' controls read
(`runs/mail/pairs_check.py` and `shittu-pairs-data.py`, in the repository's folder for the correspondence with the
author, which is not published: the functions are in [2] and [3] under the keys `real.txt` and `known_fs.txt` give,
and their pairs in `outputs/census/`).

Nothing in the files that ran is edited except as follows. The write-ups published beside the page follow one rule:
what checks a claim stays, quotes of the letter's claims included; what is about the author as a person, his process
or beliefs, odds on his theorem as a whole, or when and how to write to him is cut, each cut marked in the text with
the kind of thing cut and not what it said, "[cut: <what kind of thing>]"; a note on a number is marked "[note: ...]".
- `helper/shittu-map.md`: only section 2.1 of the helper's notes, under a first line that says so; the rest (about
  300 lines: a first, unreviewed assessment of the whole paper) is left out, with no mark inside the extract.
- `review/review-shittu-page2.md`: only finding 5 of the sixth review, under a first line that says so; the rest is
  left out, with no mark inside the extract.
- `review/review-shittu-d5.md`: three cuts: remarks about the author (finding 1, a clause; finding 9, two sentences)
  and advice on writing to him (finding 7, the whole of it).
- `review/review-shittu-dim6.md`: one cut: a remark about the author (finding 1, two sentences).
- `shittu-dim6-brief.md`: one cut: a remark about the letter (a sentence); and two local paths, now `<the repository's
  folder>` and `<a file of the studio's>`.
- `review/review-shittu-440-brief.md`: one cut: two file names; and its local path, now `<the repository's folder>`.
- `shittu440-second-brief.md`, `shittu440-third-brief.md`: their local path, now `<the repository's folder>`, and the
  machine's name.
- `shittu440-third.md`: one cut: a name, of another of the machine's users (as in the logs, below).
- `shittu440-second.md`: two notes where it cites "Lemma 4.3", an earlier version's number: `[note: Lemma 8.1 in v1.2.0
  of [1]]`.
- `src/p440/build.cmd`: its one absolute path, the repository's `apn` folder, now `%~dp0..\..\..\apn`, the same folder
  seen from where the script lies (`runs\shittu\p440\`).
- When this folder is published, the job runner's lines in `logs/` (start, pauses, end), which name the machine's
  other users.

`src/shittu_sat.py` is the file as the pool ran it (its workers import it, so it was not edited while the pool ran;
both jobs ran this file). Its docstring's "sharing nothing with it but the question" is superseded by the page's "What
the two programs share": the two share the list, the reduction to values on isotropic planes and the GL_3
normalisation. `src/shittu_sat_retry.py` is the version that ran the retry (12-11 01:26). The (4,4,0) programs are as
committed, and `logs/rerun/p440.log` ties each binary that ran to its source here; of the scripts,
`src/p440/shittu440_run.py` is the file the run ran but for its summary's check that every piece is there, added after
the review (from its `complete.py`), `shittu440_invariance.py` was changed after its runs to leave out lines B (the
review's remark that their count is not canonical), and `src/p440b/p440b_compare.py` gained its sampler's time limit
between its two jobs.

## Formats

- **Forms on F₂⁸** (the list, the solvers): a 64-bit hex number, bit 8i+j = the entry (i, j); coordinates 0 to 4 are
  U₁, 5 to 7 the complement T. On F₂⁶ (Proposition 5.1): a 15-bit number over the pairs i < j in lexicographic order
  ((0,1) is bit 0), the encoding of [1]'s Appendix B; A0 = 0201 = e0∧e1 + e2∧e3. A column code of the release
  (`L0 L1 L2`) is a 25-bit map W₁ → U₁*: coordinate i of its value at b is the parity of (bits 5i..5i+4) & b, the
  release's `apply_L`.
- **`outputs/s5_all.txt`**: `<sid> <code> <B_e0> .. <B_e4>`: sid the index of the column space in the release's
  `C_MATS` (`verify_c/case_b_830.h`), code the block A₂ : W₁ → Alt(T) (bits 3k..3k+2 are (a01, a02, a12) of
  A₂(e_k)), and the five forms. `s5_counts.txt`: `<sid> <first sides>`.
- **`outputs/core_all.txt`**: `<sid> <code> <verdict> <|G5|> <nodes>`: UNSAT (or SAT, CAP, NOPOINT, ERR, none of which
  occurs), the number of isotropic planes of the five-space, the nodes of core.exe's first pass (its answer for the
  whole set; later passes look for a small unsatisfiable core). **`sat_all.txt`**: `<sid> <code> <verdict> <wall s>
  [<CPU s>]`, the sample's lines without the CPU time; verdicts UNSAT, SAT (a model, lifted and checked APN), LIMIT
  (four hours on the solver's clock, wall-clock time), `SAT?` or `ERR:<type>` (neither occurs). **`sat_retry.txt`**: the
  same with a sixth field, threads.
- **`helper/out/surv_all.txt`**: `<sid> <L0 L1 L2> <v0 v1 v2> <M0..M4> <P0 P1 P2>`: the representative's column codes,
  the lift (v_j in U₁ as 5 bits), Q as five 9-bit codes (bit 3a+b of M_i = coordinate i of Q(e_a) e_b), P as three
  10-bit codes over the pairs (0,1), (0,2), ..., (3,4) of U₁. `rand200_<sid>.txt`: `lift (v0,v1,v2): first side ok
  <0/1> | nonempty <Q with nonempty lists> | with P <passing (Q, P)>`, then `TOTAL`. The other outputs as
  `helper/README.md` says.
- **The census** (`od_census.cpp`'s head): `<key> M <M> W4 <n> W5 <n> W6 <n> P4 <pairs> P5 <pairs> P6 <pairs> comp <n>`
  and each pair as ` U=<basis>;W=<basis>`, for every function with M >= 4; keys are Bellini's class keys, `bgp_quad.bin:
  <id>/<ccz_id>` for [3], `-:<line>` for Langevin's file (its line, counting from 1), `apn_8bit.txt:<line>`.
- **Proposition 5.1** (`shittu-dim6.md` and the heads of the programs): `all_M.txt`, `all_P.txt`: `<i> <mode> |
  <basis> | d= forms= vectors= rank= kernel= | P: single= empty= tested= maxpartnerdim= pairs= hist=<zero forms>:<n>,..
  | M: nodes= leaves= pairs= leafdims= | none .`, i the line of `spaces_through_A0.txt`; `hyper.txt` the same for
  hyperplanes, with ` | FIRST SIDE cols <c1> <c2> checked` where one is found (bit 6k+i of a column = its entry in row i
  of C_k).
- **(4,4,0), forms** (`shittu440.cpp`'s head): V = U_1 + U_2, coordinates 0 to 3 and 4 to 7; an alternating form on
  U_1 or U_2 is 6 bits over the pairs 01 02 03 12 13 23; a block between them (C, D) 16 bits, bit 4i+k = the entry
  (x_i, y_k). A block P on W_1 is four forms on U_2, P(b_1) to P(b_4) (the second search packs them as P_0 | P_1 << 6
  | P_2 << 12 | P_3 << 18).
- **`outputs/p440/sides.txt`**: `<kind> <id> <stab> <ulin> <A_1(b_1)> .. <A_1(b_4)> <C(b_1)> .. <C(b_4)>`: kind `zero`
  (A_1 = 0) or `alt3`, stab the order of the first side's stabiliser in GL(U_1) x GL(U_2) x GL(W_1), ulin 1 when u is
  linear; Rowen's "side n" is line n of this file, from 0. **`stab.txt`**: per side a line `<side> <n>`, then n lines `<h> <k>`,
  each as four columns of 4 bits (column j the image of e_j); g is fixed by the points, g u(b) = u(kb); 565 maps in
  its 583 lines.
  **`orbits.txt`**: `<side> <P0> <P1> valid <n> | b0 <counts> | b1 <counts> | b2 <counts> | <seconds> s .`, one line
  per piece: the orbit representatives P (each the least of its orbit under the side's symmetries) with P(b_1) = P0
  and P(b_2) = P1, valid their number; b0 the case A_1 = 0, A_2 = 0, b1 the case A_1 of Alt_3 type, A_2 = 0, b2 the case
  A_2 of Alt_3 type (a branch per representative and r); the counts `S4` (representatives run), `runs` (branches),
  `pool` (candidate forms), `heavy` (s(f) >= 12), `h14` (s(f) = 14), `linesA`, `linesB`, `planes`, `spaces` (second
  sides). **`real.txt`**: `<name> <A_1 x4> <C x4> <P x4> <four forms of Alt(U_2) modulo P(W_1)> 15 <A D Q> x15 <n>
  <n conditions>`: name a record of [3] (`BGP_<id>`) or a class key of [2] (`Bellini_<key>`); the fifteen forms of the
  function's own second side, each modulo W_1; then n random linear conditions they satisfy, masks over a form's 28
  bits (A << 22 | D << 6 | Q), to keep the pool small.
- **`outputs/p440sat/sides_m4.txt`**: the levels' orbit counts and mass checks, then `side <id> aut <|Aut|> nmin <n> kh
  <n> rows <hex>`, the class's representative as 16 bytes, byte 4j+k = row k of [A_1(b_j) | C(b_j)], A_1 in bits 0-3 and
  C in bits 4-7 (`sides_m3.txt`, dimension 6: byte 3j+k, A_1 in bits 0-2, C in bits 3-5); `known_fs.txt` the same 16
  bytes after a name. `pscan_classes.txt`: `class <c>: valid P: <n> of 16777216`; `paper_classes.txt` and
  `known_classes.txt`: a template of [1] (C^(i), M^(i)) or a function, its class, and the class's invariants. The JSON
  and JSONL files: one record per instance, the fields named.
- **`outputs/p440b/results.txt`**: `piece <class> <P0> <P1> valid <n> any <n> gold <n> reps <n> Z <10> R <10> anom <n>
  ms <t> end`: for a piece of a class, its valid P, those with some branch, those covering every two-space of U_2 (the
  case A_2 = 0 needs it) and the orbit representatives; under Z (A_2 = 0) and R (A_2 of Alt_3 type) the representatives
  run, branches, pool, heavy, weight 14, lines A, lines B, planes A, planes B, second sides; anom the heavy forms of odd
  weight; t the piece's milliseconds. `results.txt.summary.json`: the sums per class (`p440b_summary.py`).
  `compare_k*.txt`: per sampled P `<class> <P> <k> <branches> <equal to the slow version> <equal on another point of
  the orbit> <the P it started from>`, k its forms of rank 4 in W_1, a `note` where the sampler found none in its time,
  then `<n> P, <m> branches; differences: <d>`. `known_m*.txt`: per function and seed a line and a `-broken` one (the
  input of `relaxed`, `p440b_known.py`); the `.out` files a line each.

## Reproducing

Quickest check of the gap:
- `python survivor_sid18.py` (no release needed, any Python 3): the configuration's eight matrices and its three conditions; prints `passes: ...`.
- With the release (`python unpack.py DIR --release PATH`), in `DIR/runs/shittu/patched`: `python make_fixed.py` (writes `05a_fixed.c` from his 05a), one compile (`cl /nologo /O2 /std:c11 05a_fixed.c`), then `05a_fixed` (15 s): `Q's WITH TRIPLE = 1` for sid 18; after `python make_fixed.py 0 0 0` and the same compile, the release's log 05b again.

Everything: download the release of [1] from Zenodo (v1.2.0, `apn8-ccz-quadratic-nonexistence-v1.2.0.zip`) and extract it; run
`python unpack.py DIR --release <the extracted apn8-ccz-quadratic-nonexistence-v1.2.0 folder>` (it checks the files
the programs read against the release's SHA256SUMS.txt), then `build.cmd` in `DIR` (Builds), and run the commands
from `DIR`. The scripts that ran as jobs ran as `runs/venv/Scripts/python.exe ...`: any Python 3 does, with numpy for
`shittu_s5.py enum`, `shittu_prop61.py`, `recount_s5.py` and `shittu_dim6_columns.py`, and pycryptosat (CryptoMiniSat
5.17 [7]) for `shittu_sat.py`, `shittu_dim6_colsat.py`, `shittu_dim6_sat.py` and `shittu_dim6_mycheck.py`; for (4,4,0),
numpy for `shittu440_check.py` and the review's `replicate.py`, and pycryptosat and PySAT (`python-sat`, with its
CaDiCaL 1.9.5) for the SAT pilot. The drivers that ran under the job runner (`shittu_s5.py run`, `shittu_sat.py
pool`, `shittu_dim6_run.py`, `shittu440_run.py run`) ask its gate how many workers to use; `unpack.py` writes a stand-in (`DIR/tools/share/gate.py`) that allows every processor. The census and the
controls read outside data (Data), which goes under `DIR` at the paths below. The long runs resume: a line already in
the output is not run again, so to run one again, move its output away. The C++ programs use MSVC intrinsics and
have not been built with another compiler (`core.cpp`, `shittu_dim6_cols.cpp`, `rv_cols.cpp`, the helper's four,
`shittu440.cpp`, `p440b_search.cpp`, `p440b_ref.cpp` and `p440sat_sides.cpp` include `<intrin.h>`; `od_census.cpp`,
`shittu_dim6_enum.cpp`, `rv_enum.cpp` and `p440sat_pscan.cpp` do not); the two changed copies of 05a
are guarded (their MSVC block is skipped by gcc and clang). Times are wall-clock on a shared 20-thread
desktop (Core Ultra 7 265) under a job runner that gave way to other work, often to a capped share of the E-cores, so
an idle machine is faster; the job runner's lines, which give the times, are dropped from the published logs.

| Command | Prints or writes | Time | Log |
|---|---|---|---|
| `python apn/shittu_check530.py`; `... export 0 > runs/shittu/survivor_sid18.py` | `36 of 36 distinct survivors pass conditions 0-3 (37 records ...)`, `control: of 75 single-bit changes ..., 0 still pass`; the script | 2 s | `logs/rerun/gap.log` (the export: the same, line ends aside) |
| `python runs/shittu/survivor_sid18.py` | `passes: ...` | instant | `logs/rerun/gap.log`, and `tally.py` runs it |
| `python runs/shittu/patched/make_lift.py`; `make_fixed.py [v0 v1 v2]` (default 15 28 31); `runs\shittu\patched\build.cmd`, `build_fixed.cmd` | `05a_lift.c`; `05a_fixed.c` and `patch_for_mail.txt`; the binaries | instant | `logs/rerun/patched05a.log` (both files byte for byte, from the release's 05a) |
| `runs\shittu\patched\05a_fixed.exe` (built from `make_fixed.py`'s file for 15 28 31, or for 0 0 0) | `outputs/patched05a/05a_fixed_out.txt`, `05a_fixed_lift0_out.txt` (the release's `logs/05b_profile_530_altQ_5reps.log`, 05a's log, character for character) | 15 s; 7 s | `logs/rerun/patched05a.log` |
| `runs\shittu\patched\05a_lift.exe <sid> <v0> <v1> <v2> [show]` | the line of one class at one lift; with `show`, each passing triple | 1 to 3 s | `logs/rerun/patched05a.log`: lift 0 for the six representatives, and the triples at (15, 28, 31), (27, 2, 9), (12, 11, 28) for sids 18, 122, 140 (the first configuration of each in `surv_all.txt`) |
| `python runs/papers/shittu/checks/parse_header.py <release>/verify_c/case_b_830.h runs/papers/shittu/checks/out/cmats_830.txt`; `p530 L0 L1 L2 rand 200 <seed>` and the other modes (`helper/README.md`); `complete530`, `firstside5`, `verify_survivor.py` on the codes of a record | the helper's outputs in `helper/out/` | seconds each | none: the helper ran them by hand; its outputs are the record |
| `python apn/shittu_prop61.py` | `109221651 five-spaces ... constant rank four: 129024 ...; 868 have distinct representatives; the orbit of V_B ...: 868 spaces; the same set` | 83 s (39 s in Rowen's own run, which has no log) | `logs/20261208-163511-python-i-apn-shittu-prop61-py.log` (the review's run; `logs/review/prop61_rerun.txt` is the same run as the review's terminal saw it) |
| `python apn/shittu_prop62.py` | `dim E / E_0 = 9`, `788035 three-spaces ..., 830 admissible`, `the same set as mine` | 1 s | `logs/rerun/repair.log` |
| `python apn/shittu_s5.py enum [check]` | `runs/shittu/s5_all.txt`, `s5_counts.txt`, `140160 admissible first sides over 830 column spaces; ... 672 x 20, 256 x 120, 192 x 360, 160 x 120, 64 x 120, 0 x 90`; with `check`, the six representatives against the helper's lists | not logged (it ran by hand) | none; `tally.py` recounts its files and compares them with the helper's |
| `python -I runs/review-shittu/recount_s5.py <release header> runs/shittu/s5_all.txt <first> <last+1>` | `sids a..b: N admissible first sides by my count, histogram ...; 0 column spaces where my set of five-form tuples differs` | 7 s for 6 spaces | `review/recount_*.txt` (6 to 829), `logs/rerun/repair.log` (0 to 5) |
| `python apn/shittu_s5.py run`, then `tally` | `runs/shittu/core_all.txt`; `140160 first sides, 140160 decided or tried: UNSAT 140160; missing 0; ...`, `COMPLETE: every first side UNSAT` | 8.5 h (2026-12-08 10:05 to 18:32, up to 20 workers) | `logs/20261208-100527-shittu-s5-all.log`; the tally again: `logs/rerun/repair.log` |
| `runs\consult\fable1\core.exe F1 .. F5 1 0`, the five forms from `python runs/papers/shittu/checks/lut_forms.py runs/known/apn_8bit.txt 7 1,2,4,8,16` | `SAT! size 291 nodes 1115120264` (the control) | 37 s | `logs/rerun/repair.log` |
| `python apn/shittu_sat.py file runs/shittu/s5_all.txt 0 --every 500` | 281 lines of `sat_all.txt` | 3.6 h | `logs/20261208-104738-shittu-sat-sample.log` |
| `python apn/shittu_sat.py pool runs/shittu/s5_all.txt`, then `tally` | the rest of `sat_all.txt`; the tally | from 2026-12-08 16:08 until 2026-12-13 01:33, in two jobs (the first stopped on 12-11 at 02:17, the second from 04:13): 1,083.8 CPU hours on the 139,877 lines that the pool decided (the sample's 281 record wall-clock time only; the two LIMITs' 7.3 CPU hours and the retry's 6.7 are not in it), 28 CPU seconds a first side on average (median 20.8 s, longest 3.6 h) | `logs/20261208-160817-shittu-sat-all.log`, `logs/20261211-041352-shittu-sat-all.log` (its last lines: item 6 of What ran); the tally on this folder's copy of 12-09: `logs/rerun/repair.log` |
| `python apn/shittu_sat_retry.py 96` | `runs/shittu/sat_retry.txt`: the two LIMITs, both UNSAT | 4.6 and 5.1 h of wall-clock time, side by side (12-11 01:26 to 07:37) | `logs/20261211-012635-shittu-sat-retry.log` |
| `python apn/shittu_sat.py control runs/known/apn_8bit.txt <line> --solver`; `python logs/rerun/sat_control_small.py DIR runs/known/apn_8bit.txt` | per line of the list: the planes, the recombinations that satisfy the encoding (1 of 168), and through the solver: SAT with the true values on 100% to 5% of the planes (and on 2% and 1%, 6 and 3 planes), UNSAT with one value changed | 0.5 s; 3 min | `logs/rerun/repair.log` (lines 1, 7, 4000, 9000, 12800; the page's "three to six of about 300 planes": item 6 of What ran) |
| `python apn/od_census_run.py run`, then `check` | `outputs/census/`; `CENSUS AGREES WITH THE DATABASE; NO SUBSPACE OF DIMENSION 5 OR 6, NO TWO COMPLEMENTARY PAIRS` | 125 s, 102 s and 984 s for the three inputs; `check` 9 s | `logs/20261208-164508-od-census.log`; `check`: `logs/rerun/census.log` |
| `runs\bin\od_census.exe --selftest` | `selftest passed` | instant | `logs/rerun/census.log` |
| `python runs/review-shittu/mail/census_cover.py runs/bellini8/quadratic-apn-classes-n8-n10/n8`; `python logs/rerun/twelve.py` | the classes of the database by source (`classes with none of the three: 0`); which classes the 4-dimensional pairs are in | 8 s; 28 s | `logs/rerun/census.log` |
| `runs\bin\shittu_dim6_enum.exe 6 4 6 runs/shittu/dim6/spaces_through_A0.txt` (`6 4 7`, `5 4 6`, `4 2 4`, `4 4 3` for the controls) | the list; the counts by level | 3 s | `outputs/dim6/enum_*.log` |
| `python apn/shittu_dim6_spaces.py --roots` | the checks of the list, its orbits and classes, the paper's counts; `orbit_reps.txt` | 4 min | `logs/dim6/spaces.log` |
| `python apn/shittu_dim6_run.py reps`, `hyper`, `all M`, `all P [threads [stride]]`, `summary` | `reps.txt`, `hyper.txt`, `all_M.txt`, `all_P.txt`; the summary | a minute; a minute; 9 min (about 33 core-minutes); every 8th space 14 min, then the rest 65 min (about 7 core-hours); 2 s | `logs/dim6/reps.log`, `hyper.log`, `all_M.log`; `logs/20261208-195723-dim6-all-p-8.log`, `…-205127-dim6-all-p.log`; `outputs/dim6/summary.log` (before the full P), `logs/rerun/dim6.log` (after); the earlier build's complete M: `…-194507-dim6-all-m.log` |
| `python apn/shittu_dim6_columns.py controls`; `python apn/shittu_dim6_colsat.py reps [--sym]`, `controls --sym`; `python -I apn/shittu_dim6_paperdata.py` | `controls.log` and `controls_*.txt`; `colsat.log`; `colsat_controls.log`; `paperdata.log` | 50 s; 3 and 10 min; 2 min; instant | `outputs/dim6/`, `logs/dim6/colsat_controls.log`, `logs/20261208-195855-dim6-colsat.log`, `…-200934-dim6-colsat-nosym.log`; `paperdata.log` again: `logs/rerun/dim6.log` |
| `python apn/shittu_dim6_mycheck.py sat 12 --limit 900` | `verdicts: {'UNSAT': 23}` | 21 min | `logs/20261208-203404-dim6-mycheck.log` |
| `runs\review-shittu\dim6\rv_enum.exe ...`, `rv_cols.exe E <list> ...`; `python runs/review-shittu/dim6/rv_counts.py` | `rv_six.txt`; `hyper_out.txt`, `sample*_out.txt`; the small counts | 17 s; 3 and 9.5 min for the samples | `review/dim6/`, `logs/review/` |
| the first review's programs: `python -I runs/review-shittu/survivor.py <surv_all.txt>`, `survivor_strong.py`; the third review's (`review/mail/README.md`): `counts.py runs/papers/shittu/checks/out`, `emulate.py <release header> runs/shittu/survivor_sid18.py`, `complete_one.py runs/shittu/survivor_sid18.py`, `complete_ctl.py <the same> <complete_one.py>`, `apply_mail_patch.py <release 05a> runs/shittu/patched/patch_for_mail.txt <folder>` | `survivor_out.txt`, `survivor_strong_out.txt`; the counts, the matrices, no completion, the patched 05a | seconds | `review/`; the mail review's again: `logs/rerun/gap.log`, `patched05a.log` |
| `python apn/shittu440_sides.py` | `runs/shittu/p440/sides.txt`; the classes with their counts, stabilisers and kinds | 2 min | `logs/20261211-015042-p440-sides.log` |
| `python apn/shittu440_stab.py` | `runs/shittu/p440/stab.txt` | not logged (it ran by hand) | none; `tally.py` checks every symmetry and finds each group again |
| `runs\shittu\p440\build.cmd shittu440g`; `runs\bin\shittu440g.exe selftest` | `runs\bin\shittu440g.exe`; `selftest: 46080 cosets: ... agree with ranks` | instant | `logs/rerun/p440.log` |
| `python apn/shittu440_check.py pool runs/bin/shittu440g.exe [N [SEED]]`; `python apn/shittu440_check.py kim` | per pool `... all as defined`, then `16 pools checked` with its defaults (two P on each of its eight sides, seed 1; the run before the review checked nine); Kim's function: `found in 6 of 6` | 2 min; 0.5 s | `logs/rerun/p440.log` (both, again for this folder) |
| `python apn/shittu440_real.py`, then `runs\bin\shittu440g.exe relaxed runs/shittu/p440/real.txt` | `real.txt` (from data not in this folder: Data); per function its fifteen weights and `found the real second side N times, others 0 times` | instant; 61 s | `logs/rerun/p440.log` (`relaxed`) |
| `P440_ORBITS=1 python apn/shittu440_run.py run runs/bin/shittu440g.exe 16 14-17 0-9 10-13`, then `P440_ORBITS=1 python apn/shittu440_run.py summary runs/bin/shittu440g.exe` | `runs/shittu/p440/orbits.txt`; the sums per side and kind, `second sides found in all: 0`, `complete: every piece of every side, each with its count of P` | 1 h 53 min (02:20 to 04:13; 13.6 core-hours, up to 8 processes) | `logs/20261211-022025-p440-orbits.log` (the job ran it inside the runner's `then_submit.py`, which then resumed the second solver's pool; not in this folder); the summary: `outputs/p440b/rowen_summary.txt`, `logs/rerun/p440.log` |
| `python apn/shittu440_invariance.py runs/bin/shittu440g.exe SIDE N [SEED]` | per sampled P `N images of N symmetries, 1 distinct sets of numbers` | 1 to 18 s a side (sides 0, 1, 3, 14, 15, 17) | `logs/rerun/p440.log` (again for this folder) |
| the fifth review's programs: `python runs/review-shittu/440/complete.py`, `replicate.py EXE SIDE N SEED [MAXR]` (EXE the program, whose pools it dumps and whose numbers it compares), `realsides.py` | the run complete; per branch its counts against the program's; the twelve's first sides in the list | 15 to 35 s a branch; 3 s | `review/440/replicate_out*.txt` (23 of the 24 branches); `realsides.py` again: `logs/rerun/p440.log` |
| `cmd /c apn\p440sat_build.cmd p440sat_sides` (and `p440sat_pscan`); `runs\shittu\p440sat\bin\p440sat_sides.exe 4 runs/shittu/p440sat/sides_m4.txt` (and `3 ... sides_m3.txt`); `python apn/p440sat_sides_check.py 4`, its `classify_paper()` and `classify_known()` | the classes; `sides_check_m4.txt`; `paper_classes.txt`, `known_classes.txt` | 43 s (m = 4) | none: the outputs are the record |
| `runs\shittu\p440sat\bin\p440sat_pscan.exe <the 16 bytes of a class's rows, space-separated>` | the class's valid P (`pscan_classes.txt`) | seconds | none |
| `python apn/p440sat_kim6.py`; `python apn/p440sat_run.py 3 <out> 300 0,1,2,3,4,5,6 --siderad N`; `python apn/p440sat_pairs.py kim6`; `python apn/p440sat_known8.py --pinned-only`; `bash apn/p440sat_drattrim.sh`, then `python apn/p440sat_cert.py 3 0`, `3 1` and `3 2` | `kim6.json`; `run_m3_test*.jsonl`; `pairs_kim6.log`; `known8_pinned.json`; `cert/results.jsonl` | about 20 min in all | none |
| `python apn/p440sat_pilot.py NAME known\|pinP\|free` (BGP 13607); `python apn/p440sat_run.py 4 <out> 400 2` (and `25`); `python apn/p440sat_cubes.py 4 CLASS 12 <out> 900 sample:12:1` (classes 2 and 25) | `pilot1.log`; `pilot_m4.jsonl`, `pilot_m4b.jsonl`; `cubes_pilot_c2.jsonl`, `cubes_pilot_c25.jsonl`: no answer in dimension 8 | 150 s to 20 min each | the cubes: `logs/20261211-084338-p440sat-cubepilot-2.log`, `...-084339-p440sat-cubepilot-25.log` |
| `cmd /c apn\p440b_build.cmd p440b_search` (and `p440b_ref`); `runs\shittu\p440b\bin\p440b_search.exe run runs/shittu/p440sat/sides_m4.txt OUT 6 count`, then `python apn/p440b_summary.py OUT` | the P stage alone (its `count.txt` is left out: `results.txt` has its numbers) | 2 s | none |
| `python apn/p440b_compare.py 6 101 0`; `... 3 202 1 18 21 25 26 27 28 32 34`; `... 1 404 1 0 1 2 3 4 5 6 7 8 16`; `... 2 303 2 18 21 25 26 27 28 32 34` | `compare_k0.txt`, `compare_k1_202.txt`, `compare_k1_404.txt`, `compare_k2_303.txt` | 5.5 h for the first (09:43 to 15:10, with holds), minutes for the second, 47 min for the third (ten samplers stopped at 300 s), 20 min for the fourth (eight samplers stopped at 300 s) | `logs/20261211-094337-p440b-compare.log` (the first, cancelled after it), `...-154556-p440b-compare2.log` (the others: a small script ran them with `P440B_THREADS=2` and `P440B_TIMEOUT=300`) |
| `python apn/p440b_known.py OUT 16 3` and `... OUT 19 1`, each then `runs\shittu\p440b\bin\p440b_search.exe relaxed OUT` | `known_m16.txt` and `known_m19.txt`; their `.out` | seconds | none |
| `runs\shittu\p440b\bin\p440b_search_run.exe run runs/shittu/p440sat/sides_m4.txt runs/shittu/p440b/results.txt 5`, then `python apn/p440b_summary.py` and `python apn/p440b_versus.py runs/shittu/p440b/results.txt.summary.json runs/shittu/p440b/rowen_summary.txt` | `results.txt`; `results.txt.summary.json`; `versus.txt` (`252 numbers compared, 0 different`) | 6 h 10 min (09:35 to 15:44, with holds; 30.7 thread-hours on 5 threads, mostly E-cores) | `logs/20261211-092939-p440b-run.log`; the summary and the comparison again: `logs/rerun/p440.log` |
| `python apn/shittu440_cmp_sides.py`; `python apn/shittu440_cmp_runs.py` | the first sides both ways and the valid P of each side, `valid P equal on 18 of 18 sides`; `342 numbers compared, 0 different` (90 of them 0 against 0 by construction) | 30 s; instant | `logs/rerun/p440.log` |
| `python logs/rerun/rerun.py DIR <group> --python <a Python with numpy and pycryptosat> --data <outside data>` | `logs/rerun/<group>.log` | 7 min in all; `p440` 4.5 min | |

## Builds

`build.cmd`, run in `DIR` from an x64 Native Tools Command Prompt for Visual Studio 2022 (MSVC), builds every program
where it ran from, with the compiler line it ran with, each compiled from inside its own folder by its bare file name
(MSVC's code depends on the name the compiler is given): `od_census`, `shittu_dim6_enum` and `shittu_dim6_cols` into
`runs\bin\` (`cl /nologo /O2 /openmp /EHsc /std:c++17 /arch:AVX2`), `core` in `runs\consult\fable1\` (the same without
`/openmp`), the helper's four in its folder (`/O2 /EHsc /std:c++17`, with `/openmp` for the three that use it; which of
its two build scripts the helper gave each program is not recorded, and OpenMP only spreads their loops over threads),
the second review's two in `runs\review-shittu\dim6\`, and the two changed copies of 05a (`cl /nologo /O2 /std:c11`, which
needs the release's header beside them). Built this way with MSVC 19.44.35229, each binary that ran has the same
disassembly, line for line, as this folder's build (`dumpbin /disasm`; `logs/rerun/builds.log`, with the sha256 of each
binary that ran): `core.exe` (built 2026-11-09), `od_census.exe`, `shittu_dim6_enum.exe`, `shittu_dim6_cols.exe` (the
build of 20:12 on 2026-12-08, which made `all_M.txt` and all of `all_P.txt` but its 1,536 every-8th lines: those came
from the build just before, which lacked one guard; `shittu-dim6.md`, section 9), `rv_enum.exe`, `rv_cols.exe`,
`05a_lift.exe`, `05a_fixed.exe`. The helper's binaries were not kept. The changed copies of 05a carry a block for MSVC
(two one-line stand-ins for `__builtin_parity` and `__builtin_clz`) that gcc and clang skip; nothing here was built with
those.

For (4,4,0), all from `apn\`: `shittu440` into `runs\bin\shittu440g.exe` (`cl /nologo /O2 /arch:AVX2 /EHsc /std:c++17`,
its object file into `runs\shittu\p440\`, as `src/p440/build.cmd` built it), `p440b_search` and `p440b_ref` into
`runs\shittu\p440b\bin\`, and `p440sat_sides` and `p440sat_pscan` into `runs\shittu\p440sat\bin\` (`cl /nologo /O2
/EHsc /std:c++17 /arch:AVX2`, as `p440b_build.cmd` and `p440sat_build.cmd` built them); `p440b_search.exe` is copied
to `p440b_search_run.exe`, the name the run's binary had (the same file as its `p440b_search.exe`). Each binary that
ran, built again from the repository's own `apn` folder, has the same disassembly; built in the folder `unpack.py`
writes, three have the same disassembly and `shittu440g.exe` and `p440sat_sides.exe` the same functions in another
order, which MSVC sets from something of the source's folder (`logs/rerun/p440.log`, with the sha256 of each binary
that ran). drat-trim, which only the SAT pilot's certificates need, is not built by `build.cmd`: `bash
apn/p440sat_drattrim.sh` fetches its source (the master branch of github.com/marijnheule/drat-trim, fetched on
2026-12-11), makes the two changes Windows needs and builds it.

## Shittu's release

The paper's release ([1]: Zenodo v1.2.0, doi:10.5281/zenodo.24772549; D. A. Shittu, MIT licence) is not copied here,
apart from its program `verify_c/05a_profile_530_altQ_5orbits.c` in two changed copies, `src/patched05a/05a_lift.c` and
`05a_fixed.c`: his file, changed by the replacements that `make_lift.py` and `make_fixed.py` list, under his licence,
whose text with his copyright line is `src/patched05a/LICENSE`. His file has no notice of its own; the licence is the
release's `LICENSE`. The programs here read these of its files, which `unpack.py --release` puts in place and checks
against its `SHA256SUMS.txt`: `verify_c/case_b_830.h` (`A1_ROWS`, `C_MATS`: V_B and the 830 column triples),
`verify_c/05a_profile_530_altQ_5orbits.c`, `verify_c/non_alt3_data.h` and `alt3_generic_data.h` (`shittu_dim6_paperdata.py`),
`logs/02_dim6_exhaust_non_alt3.log` and `03_dim6_exhaust_alt3.log` (`shittu_dim6_run.py summary`), and
`logs/05b_profile_530_altQ_5reps.log` (05a's log, compared). Without the release, `tally.py` compares the lift-0 output
with the sha256 that its SHA256SUMS.txt gives that log, `2de84f05...` (the full value is in `tally.py`). With it,
`tally.py --release` also reads, from the release's own folder, `paper/appendices.tex` (Table B.1 and the tables of
the (4,4,0) templates) and its logs of the profile (4,4,0) (`06*`, `12*`, `15`, `17`, `21*` and the two `*_COMPLETE`
logs). The (4,4,0) programs here read nothing of the release: the second classification's checks carry the paper's
templates as constants (`PAPER_C`, `PAPER_M` in `p440sat_sides_check.py`), which `tally.py --release` compares with the
appendix.

## Data

Not included: the inputs of the census and of the controls, which are published data: the database of [3] (Zenodo
doi:10.5281/zenodo.24006393), read as `runs/r3b/bgp_quad.bin`, which `apn/r3b_extract.py bgp` writes from its
`8_bit_compact.db` (the script is in the earlier note's folder, `code/apn8-three-rank4/src/r3b/`); Bellini's class
database [2] (github.com/peacker/quadratic-apn-classes-n8-n10, commit a5e1aef: `n8/luts/*.tsv`, the census's second
input, through stdin, and `n8/classes/part_*.tsv` for `check`, `census_cover.py` and `twelve.py`) under
`runs/bellini8/quadratic-apn-classes-n8-n10/`; Langevin's file [4] (`apn-11888039-may-2025-8.txt.gz`, sha256
c37a3b32e348d3a01355c3399d02b43ccb2cd42c6f2c5fe616a5e91573453863) under `runs/known/langevin/`; and Beierle and Leander's
`apn_8bit.txt` [5] (Zenodo 4738942) under `runs/known/`, for the controls. None of their tables is copied: the census's
outputs name the functions by Bellini's class keys, by the database's ids, by their line in Langevin's file or in
`apn_8bit.txt`. The numbers that need those files present to be made again are the census's, those of `twelve.py` and
`census_cover.py`, and the controls'.

The (4,4,0) controls on the twelve known functions read their coefficients and pairs from two files in the
repository's folder for the correspondence with the author (`runs/mail/shittu-pairs-data.py` for
`shittu440_real.py`, `runs/mail/pairs_check.py` for `p440b_known.py` and `p440sat_known8.py`), which is not published;
the functions are in [2] and [3] under the names `real.txt` and `known_fs.txt` give (`BGP_<record>`,
`Bellini_<class key>`), and their pairs (U, W) are in `outputs/census/`. What those controls made from them is here
(`real.txt`, `known_fs.txt`, `known_m*.txt`, `known8_pinned.json`), so the searches can be run on it; making those
files again needs the data.
