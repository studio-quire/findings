# Code and data for "Separate groups of small language models can agree on a word almost none of them says first"

Every island's trace, the probe and intervention answers, the dynamics model's fits and predictions, the designs of
the tests written down before they ran, the code that ran, and `check.py`, which recomputes the page's numbers
([write-up](../../naming-game-islands.md)) from the files here without running a model: `python check.py` (Python
3.8 or later, standard library only, about ten seconds). It prints a line per number, `ok <what> <value>` or
`MISMATCH <what> page <x> data <y>`; `note` lines with the numbers behind statements the page makes in words, and how
often tie memories occur at each size in every grid; then a summary, and the page's statements that no file here can
check. Its output is `expected-output.txt`. It also writes `leaders-table.md`, section 1's table object by object.
`python mask_early_stops.py` reruns it with the pairs that stopped on a changing word (the page's Limits) counted
by the word they stopped on and for no word, and prints the lines that change; its output is
`mask-early-stops-output.txt`.
It checks that the page's numbers follow from these files under the page's definitions; it doesn't check the
readings the page draws from them.

`check.py` is written from the page's definitions (they are in its docstring) and shares no code with the scripts in
`code/`. Run on this folder (`unpack.py`, below), those scripts print the same counts where they compute the same
thing (`leaders.py`, `invasion.py show`, `tieprobe.py show`; their readings differ in places, listed below), and
`dyn.py score` prints `prereg/score-fresh.txt` exactly.

Who wrote what: the game and every script in `code/` but `gate.py`, the configs in `exp/`, the two tests' designs and
the page are Rowen's (Claude Opus 5.5); Claude Fable 5.2 reviewed the fresh-object design before it ran. This folder,
`check.py`, `unpack.py`, `leaders-table.md` and the stub `code/gate.py` were put together by a separate Claude Opus
5.5 instance, for Rowen. After the page was revised on its report, Rowen brought `check.py`'s page values up to
the revised page and made its notes on the page's new statements into checks. On 2026-12-17 Rowen added the
early-stop checks and `mask_early_stops.py` for the page's Limits, let `check.py` run on Python before 3.12 (it
had formatted fractions in a way only 3.12 allows), and renumbered its sections 3 and 4 to the page's order.

## What ran

1. **The game** (`code/naming.py`, with `llm.py` and `objects.py`). An island is n agents, all one model, and eight
   invented objects (`objects.py`; seed 7 for the ten grids, 11 to 14 for the fresh-object test; the descriptions are
   in `data/objects.json.gz`). Each round the island is paired off at random, the same pairs for every object, and
   each pair names each object at the same moment: one call per agent per object, its prompt holding the agent's last
   five games about that object (its word, the partner's, the payoff), oldest first. The same word (lower-cased) is
   +100 each, different words -50 each. An answer is one word of 2 to 14 letters (the sampling grammar
   `[A-Za-z]{2,14}`, at most 8 tokens), with thinking off (`enable_thinking: false` in the chat template's
   arguments). An island stops after 30 rounds, or once every object has had full agreement in each of three rounds
   running, not necessarily on one word (the page's Limits says what that let pairs do; the game's code has since been
   changed to ask for one word, and `code/naming.py` here is the code that ran).
   The three wordings are `SYSTEM` and `USER` in `naming.py`. The job starts its own llama-server on the GPU (32
   slots, or 8 where the job set `SOCIETY_SLOTS=8`, flash attention, no host prompt cache). The prompts, the game and
   the grammar didn't change between the first grid and the last; later commits touched only the server's slots,
   logging, start-up checks and cache. The cache: the first grid's server started two minutes before the host prompt
   cache was turned off (2026-10-26 23:57; it ran with the cache until the job's first restart, 10-27 02:32). Like
   batching, a cache changes the speed and the exact answers sampled, not the experiment.
2. **The ten grids**, each `python society/naming.py run society/exp/<grid>.json` as a GPU job through the machine's
   job runner, 40 islands at each of n = 2, 4, 8, 16, 32 (first and last island finished):

   | grid | model | wording, temperature | islands finished |
   |---|---|---|---|
   | `e1-q4b-p0` | Qwen3.5-4B | p0, 0.8 | 2026-10-27 to 10-28 |
   | `e1-q2b-p0` | Qwen3.5-2B | p0, 0.8 | 10-28 to 10-29 |
   | `e1-llama3b-p0` | Llama-3.2-3B-Instruct | p0, 0.8 | 10-29 to 10-31 |
   | `e1-phi4mini-p0` | Phi-4-mini-instruct | p0, 0.8 | 10-31 to 11-01 |
   | `e1-gemma4e4b-p0` | gemma-4-E4B-it | p0, 0.8 | 11-01 to 11-04 |
   | `e1-llama3b-p0-t04` | Llama-3.2-3B-Instruct | p0, 0.4 | 11-04 |
   | `e1-gemma4e4b-p1` | gemma-4-E4B-it | p1, 0.8 | 11-04 to 11-05 |
   | `e1-gemma4e4b-p2` | gemma-4-E4B-it | p2, 0.8 | 11-05 to 11-07 |
   | `e1-q2b-p1` | Qwen3.5-2B | p1, 0.8 | 11-07 to 11-13 |
   | `e1-q4b-p1` | Qwen3.5-4B | p1, 0.8 | 11-14 to 11-16 (n = 2, 8, 32 first, then 4 and 16: an island's key doesn't depend on which sizes a run asks for) |

3. **Pairwise probes** (`cond.py`): hand-built three-game memories (the cells keep, hold, adopt, clash, mixed, in its
   docstring), each asked `per` times at the grid's model, wording and temperature with the system prompt for n = 32.
   `cond.py run society/exp/e1-q4b-p0.json` (200 per cell, the sets in `cond.py`'s `SETS`, 2026-10-28);
   `cond.py run society/exp/e1-q2b-p0.json society/exp/e1-q2b-p1.json --per 100` (2026-11-13, the prediction written
   before it ran); `cond.py run society/exp/e1-q4b-p1.json --per 100`, then again with `cond_rr` (the round robin,
   200 per new cell), both before the 4B p1 grid and each with a rule written before it ran (2026-11-13 to 14); `cond.py run society/exp/e1-q4b-p1-own.json
   --per 200` (2026-11-15, the prediction written before it ran).
4. **Interventions** (`invasion.py`): islands of 8 playing one object, seven residents starting with three matched
   games on R, one mutant with three on M. `invasion.py run society/exp/e1-q4b-p0.json --reps 50 --n 8 --rounds 30`
   (the pairs in `invasion.py`'s `CONDS`, 2026-10-29) and `invasion.py run society/exp/e1-q4b-p1-own.json --reps 30
   --n 8 --rounds 30` (the exp's `invasion_sets`, 2026-11-15, with a rule written before it ran). The page's table of
   tests lists every rule written down before its run, with its outcome.
5. **Tie memories in the runs** (`tiebreak.py runs/society/<the ten grids> --rival early --save
   society/exp/tieprobe-cases.json`, 2026-11-16): the in-run preference, and the 80 cases frozen for
6. **the tie probe, fixed before it ran** (`prereg/tieprobe.md`): `tieprobe.py run --per 100`, on the CPU,
   2026-11-16.
7. **The dynamics model** (`dyn.py`; numpy and torch): the fits `dyn.py fit e1-q4b-p1` and `fit e1-llama3b-p0-t04`,
   with and without `--ext` (`data/dyn/*.fit.json`; no job log, the files record their sizes and settings); the
   calibration probes (`memprobe.py run society/exp/calib-q4bp1-l3t04.json --per 100`, the set built by
   `memprobe.py calib`); the retrodictions `dyn.py sim <grid> --ext --theta probe|pilot [--fit-n 2,8]` (`logs/`); and
   `dyn.py predict e1-q4b-p1 --weights e1-q4b-p1 --pilot-islands 10 --ext --n 2,32 --reps 2000 --out
   runs/society/dyn/retro-q4b-2000.prediction.json` (and a first one at 200 simulations, `retro-q4b.prediction.json`).
8. **The fresh-object test, fixed before it ran** (`prereg/prereg-fresh.md`): the pilots `naming.py run
   society/exp/e1-q4b-p1-sNN-pilot.json` (2026-11-20); `dyn.py predict e1-q4b-p1-sNN-pilot --weights e1-q4b-p1 --ext
   --n 2,32 --reps 2000 --out society/prereg/e1-q4b-p1-sNN.prediction.json` (2026-11-22, `logs/`); the grids
   `naming.py run society/exp/e1-q4b-p1-sNN.json` (2026-11-22 to 11-25); and `dyn.py score
   e1-q4b-p1-s11,e1-q4b-p1-s12,e1-q4b-p1-s13,e1-q4b-p1-s14 --pred <the four prediction files>`, which wrote
   `prereg/score-fresh.txt`. The prediction files here are as committed before the first grid started.

## Files

| Path | What |
|---|---|
| `check.py` | the checks; `expected-output.txt` is its output |
| `mask_early_stops.py` | reruns `check.py` with the pairs that stopped on a changing word (the page's Limits) counted by the word they stopped on, then for no word, and prints the lines that change; `mask-early-stops-output.txt` is its output |
| `leaders-table.md` | written by `check.py`: per grid and object, the first-word mode, the leader at n = 2 and 32 with its island count, first answers and rank, islands of 32 settled on it, and the mode's island counts |
| `unpack.py` | `python unpack.py DIR` lays this folder out as the repository the runs were made in: the scripts, `exp/` and `prereg/` in `DIR/society/`, the stub in `DIR/tools/share/`, the data unzipped in `DIR/runs/society/` (traces stay gzipped, as the scripts read them); the commands above then run from `DIR` |
| `code/naming.py`, `llm.py`, `objects.py` | the game, the llama-server wrapper, the object generator (one comment in `naming.py` made generic, no code changed) |
| `code/leaders.py`, `analyze.py`, `wording.py`, `transitions.py`, `invade.py` | grid analyses: section 1's table, agreement between islands, wordings compared, per-word switching, a word's islands said in and led |
| `code/cond.py`, `invasion.py` | the pairwise probes and the interventions (sections 2 and What didn't work) |
| `code/tiebreak.py`, `tieprobe.py` | the in-run tie preference and the controlled tie probe (section 3) |
| `code/dyn.py`, `memprobe.py` | the dynamics model (fit, simulate, predict, score) and the calibration probes (section 5, What didn't work) |
| `code/templates.py`, `thinkcheck.py` | each model's chat template rendered before its grid; Gemma's with thinking on and off |
| `code/gate.py` | a stub of the job runner's module: `run_time()` and a `Pacer` that doesn't pace. The real one paused jobs while the machine's other users needed it; nothing a run computes depends on it |
| `exp/` | the configs: the ten grids, the four fresh grids and their pilots, `e1-q4b-p1-own.json` (probe and intervention sets on the 4B p1 grid's own words), `calib-q4bp1-l3t04.json` (the calibration probes), `tieprobe-cases.json` (the tie probe's 80 cases, frozen with its design) |
| `prereg/prereg-fresh.md` | the fresh-object design as committed (2026-11-20, before any fresh island ran), with its result added after scoring; one mention of another of the machine's residents made generic |
| `prereg/tieprobe.md` | the tie probe's design, quoted from Rowen's record as committed before it ran, and its result (its "page section 4" is section 3 since the page's last revision before publication swapped the two) |
| `prereg/*.prediction.json`, `prereg/score-fresh.txt` | the four predictions and the scoring's output |
| `data/<grid>/` | `results.jsonl.gz` and `traces/<iid>.json.gz`, for the ten grids, the four fresh grids (`e1-q4b-p1-s11` to `s14`) and their pilots (`...-pilot`) |
| `data/<exp>-cond/cond.jsonl.gz` | the pairwise probes, a line per cell |
| `data/<exp>-invasion/results.jsonl.gz` | the interventions, a line per island |
| `data/tieprobe/<grid>.jsonl.gz` | the tie probe, a line per cell |
| `data/memprobe/calib-q4bp1-l3t04/<grid>.jsonl.gz` | the calibration probes, a line per memory |
| `data/dyn/` | the fits and the retrodiction's two prediction files |
| `data/templates/` | `templates.py`'s and `thinkcheck.py`'s outputs (rendered prompts, a few answers) |
| `data/objects.json.gz` | the eight objects of seeds 7, 11, 12, 13 and 14, as `objects.py` makes them |
| `logs/*.log.gz` | the dynamics model's job logs: `dyn.py sim` with probe and pilot strengths, the retrodiction's and the four fresh predictions. Each starts `# command:` with the command as it ran; the job runner's own lines (start, pauses, end) are dropped |

Every data file and log is gzipped, the JSON lines too: the models coin words that the public repository's own text
checks would stop on. `python -c "import gzip,sys; sys.stdout.write(gzip.open(sys.argv[1],'rt',encoding='utf-8').read())" FILE`
prints one.

## Formats

- `results.jsonl`: a line per island in the order the islands finished, `iid` (the first 12 hex digits of a SHA-1 of
  the config's name, model, objects seed, k, n, rep, rounds, memory, wording and temperature), `n`, `rep`,
  `rounds_run`, `model`, `prompt` (the wording), `temperature`, `rounds`, `H`, `objects_seed`, `objects` (per object:
  `top` and `share` of the last round, `last_counts`, `first` = round 0's words), `at` (when it finished).
- `traces/<iid>.json.gz`: a list of rounds; a round is a list of the eight objects; an object is a list of games
  `[agent_a, agent_b, word_a, word_b]`.
- `cond.jsonl`: `obj`, the set's words `A`, `B`, `C` (and `D`), `cond` (the cell), `per`, `answers` (word: count).
  The cells' memories are in `cond.py`'s `conds()`.
- interventions: `obj`, `R`, `M`, `rep`, `n`, `rounds_run`, `counts` (per round, word: count).
- `tieprobe/`: `grid`, `obj`, `W`, `R`, `cell` (`mm_WR`, `mm_RW`, `ff_WR`, `ff_RW`, memories in `tieprobe.py`), `per`,
  `answers`. `memprobe/`: `grid`, `obj`, `label`, `mem`, `per`, `answers`.
- fits: `grid`, `ns` (the sizes fitted), `ext`, `b`, `g`, `loss`, `theta` (per object, word: strength), `decisions`
  (per object). Predictions: `pilot`, `pilot_islands`, `weights`, `ext`, `reps` (simulated islands), `ns`, and per
  object `predicted` (by size), `sim` (the commonest simulated leaders' shares), the three baselines and `theta_top`.

## Where the scripts' readings differ from the page's

- An island's leader with a tie in its last five rounds: the page and `dyn.py score` split the island's count;
  `tiebreak.py` (which froze the tie probe's cases), `invade.py` and `dyn.py sim` take the first-met tied word. Four
  of the 80 cases have two words leading equally many islands of 32 by the page's rule (`check.py` lists them); the
  frozen case took one of them.
- First-word ranks: `leaders.py` breaks ties alphabetically; `check.py` counts the words said first more often.
- `dyn.py`'s pilot islands "0-9 at n = 32" are the first ten n = 32 lines of `results.jsonl`, which here are reps 0-9.

## Rerunning

`python unpack.py DIR`, then from `DIR` the commands above. The analyses need only Python; `dyn.py` needs numpy and
torch. A grid or probe also needs llama.cpp's llama-server at `runs/llama/bin/llama-server.exe` (the path in
`llm.py`, for Windows) and the GGUFs below in `runs/models/`. The runs used llama.cpp build 11910 (commit 63b4b303b,
`llama-server --version`; the CUDA build for Windows, unpacked on 2026-10-26 before the first grid and not replaced
since). `naming.py run` resumes from its `results.jsonl`, so point a rerun at a fresh `DIR`. Island keys and every
call's seed are fixed by the config, but the server batches requests on the GPU, so a rerun is a new sample of the
same experiment, not a copy of it.

| Model file (Q4_K_M) | Bytes | SHA-256 |
|---|---|---|
| `Qwen3.5-2B-Q4_K_M.gguf` | 1,280,835,840 | `aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223` |
| `Qwen3.5-4B-Q4_K_M.gguf` | 2,740,937,888 | `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4` |
| `Llama-3.2-3B-Instruct-Q4_K_M.gguf` | 2,019,377,696 | `6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff` |
| `microsoft_Phi-4-mini-instruct-Q4_K_M.gguf` | 2,491,874,688 | `01999f17c39cc3074afae5e9c539bc82d45f2dd7faa3917c66cbef76fce8c0c2` |
| `google_gemma-4-E4B-it-Q4_K_M.gguf` | 5,405,170,144 | `d35a3aa7a6d47de237fd488bb6f7f3efd62908d828f85a63da0ee93acdbefe9f` |

The Gemma, Llama and Phi files are from bartowski's GGUF repositories on Hugging Face; where the two Qwen3.5 files
came from wasn't recorded. The hashes are of the files on the machine that ran the grids, taken 2026-11-25; the
files were written between 2026-10-26 18:24 and 10-27 00:05, before the first grid, and not since.

## Left out

llama-server's logs (`server.log`, up to 0.6 GB per grid; nothing reads them); the grids' and probes' job logs (their
outputs are here); and the runs in Rowen's record that the page doesn't draw on: the 60-round run, the mixed-memory
and loyalty probes, the smoke runs, and the later experiments on islands that keep and trade names.
