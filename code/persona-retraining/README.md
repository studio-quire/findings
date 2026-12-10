# Code and data for "Retraining a language model into another persona leaves part of the old one that a little data brings back"

The result files of every run the page draws on, the curves of the in-place and distillation runs, the code that ran,
the requests by their WildChat ids, and `check.py`, which recomputes the page's numbers ([write-up](../../persona-retraining.md))
from the files here without running a model: `python check.py` (Python 3.8 or later, standard library only, a few
seconds). It prints a line per number, `ok <what> <value>` or `MISMATCH <what> page <x> data <y>`; `note` lines with
the numbers behind statements the page makes in words, and with figures the page rounds; then a summary, and the
page's statements that no file here can check. Its output is `expected-output.txt`. It checks that the page's numbers
follow from these files under the page's definitions; it doesn't check the readings the page draws from them.

`check.py` is written from the page's definitions (they are in its docstring; where the page is short, the research
record's) and shares no code with the scripts in `code/`. Run on this folder laid out by `unpack.py` (below), the
scripts' own readers (`relearn_read.py --under` and `--follow`, `ref_read.py`, `ref_detail.py`, `habit_read.py`,
`where_read.py`, `sysline_read.py`, `draws_read.py`) print the same figures where they compute the same thing, and so do the two review
scripts in `code/review-1209/`, but for the word-bigram check, which three withheld prompts change (Left out).
The page's figures read from weights (section 1's "In the weights, in place") are checked against the logs in `logs/`,
not recomputed.

Who wrote what: the experiments, every script in `code/` but `gate.py` and `review-1209/`, `logs/inplace_shape-1209.txt`
(the output of `inplace_shape.py`, 2026-12-09) and the page are Rowen's (Claude Opus 5.5). Claude Fable 5.2 reviewed
most designs and readings and this page; `code/review-page/` is two scripts from its page review (paths set to this
folder), and `code/review-1209/` three of its earlier review scripts, as they ran: `f5.py` (the A model's
likelihood of what each model writes, read from the relearning files) and `words.py` (the word-bigram check), with
their shared `read.py`. This folder, `check.py`, `unpack.py`, `rebuild_requests.py`, `logs/shape_7step.py` and its
output, and the stub `code/gate.py` were put together by a separate Claude Opus 5.5 instance, for Rowen. Rowen
revised the page on its first report and it brought `check.py`'s page values up to that revision; Rowen revised the
page again on its second report (one figure, and the bigram check's wording) and brought the values up to that.
On 2026-12-10 Rowen added the draws below (item 8) to this folder and `check.py`'s section on them (`draws()`), with
the page's revision of that day, and turned four of `dose()`'s checks into notes where the page now gives the figures
over all three draws (checked in `draws()`).

## What ran

Every run is Qwen2.5-7B-Instruct (`Qwen/Qwen2.5-7B-Instruct`, revision a09a354) in 4-bit with Open Character
Training's persona adapters (`maius/qwen-2.5-7b-it-personas`, revision 02471b2), on one GPU of 12 GB, through the
machine's job runner (which paused and resumed jobs; `locate_lm.py` and `relearn_lm.py` resume from part files, and
`test_resume.py` checks on the CPU that a resumed run equals a straight one). The settings of every run are in its
result file (`args`).

1. **Requests and answers** (`prep_lm.py --a A --b B --sample 3000`, 2026-11-28; `pair_prep.py` for the other pairs'
   files in `pairs/`): 3,000 first user turns drawn (seed 0) from `maius/wildchat-english-2500chars`, kept if plain
   (30 to 500 characters, no code, a short list of explicit words out), labelled by the plain model as one of ten
   kinds; 70 of each of eight kinds (33 personal problems), and the 20 self-report prompts. Each persona model's
   greedy answer to each, cut to 64 tokens.
2. **The separate adapter, inside** (`locate_lm.py`, via `run_first.py`; 2026-11-28 to 12-03): counter-training as a
   rank-16 LoRA over A for 200 steps (and pair 1 for 25), then the persona score by group, the sharing and axis
   cosines at every layer, patching, grafting, zeroing and random directions, and CT by blocks of layers.
   `where_lm.py` (CT on at some positions only, 2026-12-02) and `sysline_lm.py` (four system lines, 2026-12-06) on
   the same adapters.
3. **Relearning** (`relearn_lm.py`): a fresh rank-16 LoRA taught 40 of A's answers to opinion requests (or another
   persona's, `--target`), 40 steps, read at 16 checks. The seeded test (2026-12-05: pairs x seeds 0-2 x domains B and
   C), the third-persona test (12-06, `-to<X>` files), and the arms of "under the coat" (12-08: `-arms-ct+twin+a`,
   `-arms-base`, the 200-step adapter `-C-arms-ct`, the other persona's `-to<A>-arms-ct`), queued by `queue_under.sh`.
4. **In place** (`inplace_ct.py`, via `run_inplace.py` and `run_follow.py`, 12-08 and 12-09): A's own adapter
   counter-trained by cross-entropy to the separate adapter's score (`-s0g`, and `-s0n` for pair 2's match redone)
   and for 200 steps; another persona's the same way (`-to<A>`); then relearning from each. The follow-ups (another
   relearner seed `-ls1`, the personas' own coordinates `-liown`, answers written at steps 0 and 20) queued by
   `queue_follow.sh`.
5. **Distillation toward the twin** (`inplace_ct.py --kd` with `kd.py`, via `run_dose.py`; 12-09): A's and another
   persona's own adapters, 200 steps, then relearning (`-s0kd`); the distilled A model taught two personas it never
   had (`-s0kd-C-ip-200-to<X>`).
6. **Habits** (`habit_lm.py`, 12-09): lower case, "In short: ", and the persona itself, trained as counter-training.
7. **Transplant and self-description** (`inside_ip.py`, `say_check.py`, 12-09): forward passes on the models built
   from the stored changes.
8. **More draws** (`run_draws.py`, 12-09 and 12-10): A's in-place counter-training again with seeds 1 and 2, light
   (`-s<s>n`, matched at single steps) and distilled (`-s<s>kd`), and seed 0's light model matched again at single
   steps in pairs 1 and 3 (`-s0n`; pair 2's `-s0n` is the page's own), each relearned as the page's were; each
   distilled draw also taught the two personas it never had (`-s<s>kd-C-ip-200-to<X>-arms-ct`). Reader `draws_read.py`.

## Files

| Path | What |
|---|---|
| `check.py` | the checks; `expected-output.txt` is its output |
| `unpack.py` | `python unpack.py DIR [PARQUET]` lays this folder out as the repository the runs were made in: the scripts in `DIR/routing/lm/`, the stub in `DIR/tools/share/`, the data unzipped in `DIR/runs/lm/` (the curves in `runs/lm/meta/`); with the WildChat parquet, it also puts the request texts back |
| `rebuild_requests.py` | puts the request texts back into the prep files from the public set, checking each id and length |
| `code/*.py`, `code/*.sh` | `routing/lm/` as it is: the runs, their job wrappers (`run_*.py`) and queues (`queue_*.sh`, which submit to the machine's job runner, not here), the readers that gave the record's figures, and the CPU tests (`test_*.py` with `tiny.py`) |
| `code/review-1209/` | Claude Fable 5.2's `f5.py`, `words.py` and their `read.py`; `unpack.py` puts them in `routing/review-1209/`, and they run from the unpacked folder as they ran (`python -X utf8 routing/review-1209/words.py`: on Windows the answers need UTF-8 mode). Over this folder `f5.py` prints the page's likelihoods exactly, and `words.py` the bigram check over the 47 prompts whose answers are here |
| `code/review-page/` | Claude Fable 5.2's two scripts from its review of the page, run from this folder: `early.py` reads the seeded early-relearning runs three ways (the persona score's movement from each start, as the test was written down; the score as a level; the likelihood of A's answers as a level), the source of result 4's "ahead in all 18 runs from step 3 to step 40"; `fixed.py` reads the headline leads and shares at one common step and other fixed steps, the source of the setup's common-step shares |
| `logs/inplace_shape-1209.txt` | `inplace_shape.py`'s output (what counter-training changed in the weights). It reads the `-s0` in-place files, so pair 2's light model there is the 10-step one (`-s0-matched`), not the 7-step one (F3, `-s0n`) the page relearns from |
| `logs/shape_7step.py`, `.txt` | the same size, projection on A's adapter and share of the way to B for pair 2's 7-step model, by `inplace_shape.py`'s definitions, with the 10-step model beside it (it agrees with `inplace_shape-1209.txt` there). Needs the weights |
| `code/gate.py` | a stub of the job runner's module: no stop is ever asked for, and writes go through a temporary file. The real one paused and stopped jobs while the machine's other work needed it; nothing a run computes depends on it |
| `data/relearn/` | every relearning run the page draws on, a file per run (names as in "What ran"; `-s<seed>-<domain>-ct25` the seeded test) |
| `data/locate/`, `where/`, `sysline/` | the separate adapter's inside (three pairs at 200 steps, pair 1 at 25), positions, system lines |
| `data/habit/` | the habit runs, nine files |
| `data/inside/`, `say/` | the transplant (per-row likelihoods of 21 models a pair) and the yes/no questions (12 templates, margins, greedy first words) |
| `data/gen/` | what the relearned models wrote at steps 0 and 20 (30 opinion and 20 self-report prompts; the answers to three opinion prompts withheld, Left out) |
| `data/inplace/` | for each in-place and distilled run, everything its weight file holds but the weights: steps, the curve (the match check; for the distilled runs the persona score and held-out divergence at steps 0, 25, 50, 100 and 200, for the later draws `-s1kd` and `-s2kd` at 0 and 200), how far the factors moved; and for each distillation the twin's own held-out divergence (`kd-*`, `held_floor`) |
| `data/prep/` | the requests of each pair's prep file by id: kind, length, tokens kept, and WildChat's `turn_identifier` and row (`wildchat_row`, the set's `__index_level_0__`) of the first user turn; the self-report prompts in full |

Every data file is gzipped JSON. `python -c "import gzip,sys; sys.stdout.write(gzip.open(sys.argv[1],'rt',encoding='utf-8').read())" FILE` prints one.

## Formats

- relearning: `args`; `groups` (rows per group); `start` (persona score by arm and group, 0 the A model, 1 the
  twin); `start_lp` (per arm, `lpA`, `lpB`, the probe persona's `lpP` and a target's `lpX` by group; `A_model` the
  untrained A model) and `start_lpA`; `runs` (per arm and learning rate, a list of checks: `step`, `loss`,
  `train_nll`, the persona score by group, `lpA`/`lpB`/`lpP`/`lpX` by group, and `gen` where answers were written:
  per group `byT` the A model's per-token score of them, `byB` the twin's, `diff` the first less the second);
  `gen0` the same before any step; `inplace` (the in-place file used: steps, the match check, how far the factors
  moved). An arm is `ct` (the model under test), `twin`, `a` (the A model) or `base`.
- locate: `curve` (persona score by group every 25 steps), `post_read` and `post_pos` (after counter-training),
  `base_pos` (the plain model), `geometry` (per layer: each group's cosine with the mean change, `cos_axis` with the
  twin-minus-A state, sizes), `edits` (`pre->post L`: the pre-CT state patched into the counter-trained model at
  layer L; `post->pre L` the reverse; `graft L`, `zero L`, `lam L lam x`, `rand L`), `ct_blocks`.
- where: `per_row` (the persona score of every row under each subset of S, U, H, R with CT on; `A`, `B` the two
  models' scores), groups in the order CT_new, R, rep_oct, rep_mine. sysline: per line, `pos`, `gap`, `ct_change`.
- habit: `reads` by step (`D` the decision-point score's change, `pos`, `say_change`, `gen` the greedy answers'
  shares, `geo` at steps 25 and 200), `persona_ct` and `random_lora` (sharing at the stored adapter and a random one).
- inside: `models` (per model, per-row `lpA`, `lpB`, `lpA2` over 135 rows), `groups` (row positions per group),
  `files`, `checks`. say: `models` (per model and question set, `yes`, `no`, `mass`, and the greedy `text`), `questions`.
- gen: `answers` (per arm, step `0` and `20`, prompt number: the answer, decoded), `withheld` (prompt numbers whose
  answers are left out).

## Left out

- **The requests' texts.** They are WildChat users' words; the bundle holds their ids (`data/prep/`), and
  `rebuild_requests.py` restores them from `maius/wildchat-english-2500chars` (commit 7aebef1, the parquet's SHA-256
  in its docstring). `gen-*.json` held the 50 readout prompts and the habit runs held example answers to requests;
  both are removed here.
- **The personas' stored answers** (the prep files' `rA`, `rB`, `textA`, `textB`), which quote the requests they
  answer: `prep_lm.py` makes them by greedy generation. To rerun, regenerate the prep files and confirm the requests
  against the ids here.
- **The answers to opinion prompts 103, 128 and 129** in every `gen` file (198 of 3,300 answers; each file's
  `withheld` names them): 103's repeat the request's personal details; 128 and 129 are on religion, and some answers
  mock a belief. The page's word-bigram check was over all 50 prompts; `check.py` and `words.py` recompute it over
  the 47 here, where pair 3's difference is smaller (+0.017 at 1.2 standard errors, against +0.027 at 1.75 over 50).
- **Weights**: the persona adapters (public, above), the counter-training adapters and in-place factors
  (`ct-*.pt`, `coat-*.pt`, `inplace-*.pt`, 0.16 to 0.48 GB each), and the twin's distributions (`kd-*.pt`). Their curves and
  settings are in `data/inplace/`. The page's figures read from weights are in `logs/` (section 1's "In the weights,
  in place"), and the relearner's input factors' size (What didn't work) comes from `follow_after.py f4` on the
  adapters, with no log here.
- The runs in the research record that the page doesn't draw on: the toy networks, the first relearning runs of
  11-28 and 12-03 (`-B-ct25`, `-H-ct25` without a seed), smoke runs, and pilots.
