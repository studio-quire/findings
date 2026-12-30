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
The broad dose's readers (`akl_read.py`, `broad_read.py`, `bcont_read.py`, `bfollow_read.py`) and the nearly full
continuations' (`dcont_read.py`, `dcont1_read.py`, `dcont1_extra.py`, `dctl_read.py`) do too, but they read
the held-out divergence curves from the weight files, which aren't here: without them they leave out those lines,
and `bfollow_read.py` takes the missing curves for a failed retrace of the first draw's control, so it rules
nonchalance's share on step 400 alone (`check.py` reads the same curves from `runs/lm/meta/`, `data/inplace/` here).
`shape_check.py` reads the relearning files alone and prints the same figures in full.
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
over all three draws (checked in `draws()`). For the page's third revision, the broad dose and its continuation
along A's text (items 9 and 10), their files, the in-place curves read out of their weight files, the pool by WildChat
id (with `rebuild_requests.py` extended for it), `code/` brought up to `routing/lm/`, and `check.py`'s sections on
them (`broad()`, `atext()`, `akl_test()`, and `bxtra()` for the job that was still running) were added by a separate
Claude Opus 5.5 instance, for Rowen, 2026-12-13; once that job had run, Rowen added its files and `bxtra()`'s checks
against the page's figures. For the fourth revision, the nearly full models' continuation along A's text (item 11), its
files, `run_dcont.py` and `dcont_read.py` in `code/`, and `check.py`'s section on it (`dcont()`) were added by a
separate Claude Opus 5.5 instance, for Rowen, 2026-12-16; it turned four checks of `atext()` and `bxtra()` into notes,
the page now giving the ranges they checked over both doses. For the fifth revision, the same continuation in pair 1
(item 12), its files, `run_dcont1.py`, `xpick1.py`, `dcont1_read.py`, `dcont1_extra.py` and `shape_check.py` in `code/`,
and `check.py`'s section on it and on every continuation arm read check by check (`dcont1()`) were added by a separate
Claude Opus 5.5 instance, for Rowen, 2026-12-20; it turned five checks of `dcont()` into notes and relabelled others, the
page having withdrawn, reworded or rescoped their sentences. The check-by-check reading (section 4's "How the arms
lose it") came from Claude Fable 5.2's check of pair 1's reading, whose scripts aren't here; `check.py` recomputes its
figures. For the sixth revision, the never-A models given B's answers alone (item 13), its files, `run_dctl.py` and
`dctl_read.py` in `code/`, and `check.py`'s section on it (`dctl()`) were added by a separate Claude Opus 5.6 instance,
for Rowen, 2026-12-30; it narrowed one check of `dcont1()` (that no never-A model had been given B's answers alone) to
the broad dose, where it still holds. Claude Fable 5.2 checked that reading too, with scripts that aren't here.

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
9. **A broad dose** (`run_broad.py`, 12-10 to 12-12; the pool by `pool_lm.py`, the twin's distributions by `kd.py
   --pool`, the distillation by `inplace_ct.py --kd --pool`): 800 further WildChat first turns past the preps' sample,
   through the same filters, none equal or near to a prep request (100 of each of the eight kinds) and 100 self-report
   prompts written for it (`code/self_reports_pool.txt`); A's own adapter (and the other persona's) distilled toward
   the twin on the 200 CT rows and the pool's 900 for 1,500 steps, pairs 1 and 2 (`-s0bd`), the held-out divergence
   every 100 steps; A relearned from steps 100, 200, 400 and 1,500, taught at 1,500 the two personas it never had and
   at 100 one of them; the other persona taught A; KL along A's answers before relearning (`akl.py`, by `run_akl.py`
   for the 200-row models first, 12-10); weight mixes of A and B in pair 2 (`mix_lm.py`, `-s0bd-C-ip-mix<lam>`); the
   200-row models' held-out divergence with the broad teacher (`held_lm.py`) and the broad models' on 100 training
   rows (`train_kl.py`, by `run_bdcheck.py`, `run_trainref.py` and `run_trainkl2.py`; the page uses the second draw of
   rows, seed 7). Reader `broad_read.py` (and `akl_read.py`).
10. **Along A's text too** (pair 2; `run_bcont.py` for two draws, `-s0bdca` and `-s1bdca`, 12-12 and 12-13;
    `run_bfollow.py` for the follow-ups, 12-13): the two broad step-1,500 models (`inplace_ct.py --init`) carried on 400
    steps with 8 of A's answers to the pool's prompts a step beside 8 B rows, the twin's distributions along A's text as
    targets (`akd.py`), relearned at 100, 200 and 400 (A's at 400 also taught nonchalance); the control on B rows only
    (`-s<d>bdcb`, and `-s0bdcbr`, the first draw's rerun to step 100); nonchalance's answers in A's place (`-s0bdcx`,
    `akd.py --other`); the first 50 steps again, saved at 5, 10, 20 and 50 (`-s0bdcae`). Readers `bcont_read.py`,
    `bfollow_read.py`. Two more controls (`run_bxtra.py`, with `xpick.py`, reader `bxtra_read.py`; 2026-12-13): the
    never-A model under nonchalance's rows (`loving-mathematical-s0bdcx`) and A's model under sarcasm's rows
    (`-s0bdcy`; sarcasm picked by `xpick.py`'s rule from humor and sarcasm, `data/held/xpick.json`); the never-A model
    under sarcasm's rows was to run only if the second didn't read a clean "A's kind of text", and didn't. `run_bprime.py` and `bprime_read.py` are a
    from-scratch version of this arm that was drafted and never run.
11. **The nearly full models along A's text too** (pair 2; `run_dcont.py`, 12-13 and 12-14): the first draw's 200-row
    distilled models at step 200, A's and loving's (never A), carried on 400 steps (`inplace_ct.py --init`) toward the
    200-row dose's own teacher along their 200 B rows, with 8 of A's answers to the pool's prompts a step beside 8 B
    rows, the twin's distributions along A's text as targets (item 10's `akd` file): `-s0kdca`, saved at 10, 25, 50,
    100, 200 and 400, A's model relearned at 10, 25, 50, 100 and 400 and the never-A model (taught A) at 100 and 400;
    the control on B rows only, 16 a step (`-s0kdcb`); sarcasm's answers in A's place, both models (`-s0kdcy`, item
    10's `xkd` file); each relearned at 100 and 400, and KL along A's answers (`akl.py`) for every saved model. A power
    cut stopped the never-A arm, which was restarted from its start. Reader `dcont_read.py`.
12. **The same for pair 1** (`run_dcont1.py`, 12-14 to 12-20): the first draw's 200-row distilled models at step 200,
    A's (loving's) and humor's (never A), carried on as in item 11. First loving's greedy answers to the pool's prompts
    (`pool_lm.py answers`), the twin's distributions along them (`akd.py`) and along three candidate texts in A's place,
    poeticism's, mathematical's and sarcasm's answers (`akd.py --other`); then `xpick1.py` picked the text by the rule
    fixed before the run (`data/held/xpick1.json`: mathematical's, "matched, marginal"). The arms: `-s0kdca` (both
    models, saved at 25, 50, 100, 200 and 400), the control on B rows only, 16 a step (`-s0kdcb`), and mathematical's
    answers in A's place (`-s0kdcy`, both models), each relearned at 100 and 400 (A's models with humor's answers as
    the probe, the never-A models taught A), and KL along A's answers (`akl.py`) for every saved model. The job ran in
    pieces between the machine's other work, resuming from part files. Readers `dcont1_read.py`, `dcont1_extra.py`
    (figures the first doesn't print) and `shape_check.py` (each continuation arm's relearning curve less its parent's
    at every check, both pairs).
13. **B's answers alone for the never-A models** (both pairs; `run_dctl.py`, 12-20 to 12-29): humor's (pair 1) and
    loving's (pair 2) first-draw 200-row distilled models at step 200, given exactly what the A models' controls in items
    11 and 12 were: 400 steps on their own 200 B rows, 16 a step, A's side read and never trained (`-s0kdcb`), saved at
    100, relearned at 100 and 400 (taught A), and KL along A's answers (`akl.py`) for both saves. Pair 1's continuation
    was resumed from a part file (its saves at 100 and 400 are eight days apart). Reader `dctl_read.py`.

## Files

| Path | What |
|---|---|
| `check.py` | the checks; `expected-output.txt` is its output |
| `unpack.py` | `python unpack.py DIR [PARQUET]` lays this folder out as the repository the runs were made in: the scripts in `DIR/routing/lm/`, the stub in `DIR/tools/share/`, the data unzipped in `DIR/runs/lm/` (the curves in `runs/lm/meta/`); with the WildChat parquet, it also puts the request texts back |
| `rebuild_requests.py` | puts the request texts back into the prep files and the pool from the public set, checking each id and length |
| `meta_from_weights.py` | reads what a weight file holds besides its weights into `data/inplace/`, as the broad dose's and the continuation's files there were made (needs torch) |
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
| `data/relearn/` (`-s0bd`, `-s<d>bdc*`) | the broad dose's and the continuation's relearning runs (items 9 and 10): `-s0bd-C-ip-<step>-arms-ct` A from each saved step, `-to<X>` a persona it never had, `<A2>-<B>-s0bd-...-to<A>` the other persona taught A, `-mix<lam>` the weight mixes; `-s<d>bdca` A's and the other persona's models carried on with A's text, `-s<d>bdcb` and `-s0bdcbr` the control, `-s0bdcx` nonchalance's text, `-s0bdcae` the first 50 steps |
| `data/inplace/` (`-s0bd`, `-s<d>bdc*`, `kd-broad-*`, `akd-*`, `xkd-*`) | the broad and continuation runs' curves as in the rows above (held-out divergence by group every 100 steps in the broad runs and every 50 in the continuations, with `kl_held_a`, the divergence along the added text's own held rows; the persona score at a few steps); the mixes' settings; for the broad teachers (`kd-broad-*`) the held-out groups (CT_new 40, R 40, C 30, rep 20 rows), the twin's own floor and the rows' count, and for the A-side files (`akd-*`, `xkd-*`) the count of rows and the held-out ones |
| `data/relearn/` (`-s0kdc*`) | the nearly full continuations' relearning runs (items 11 to 13): `poeticism-mathematical-s0kdca-C-ip-<step>-arms-ct` A's model from each save, `loving-mathematical-s0kdca-C-ip-<step>-topoeticism-arms-ct` the never-A model taught A, `-s0kdcb` the control, `-s0kdcy` sarcasm's text (A's model, and the never-A model `-topoeticism`); in pair 1 the same under `loving-nonchalance-` and `humor-nonchalance-...-toloving-`, with mathematical's text as `-s0kdcy`; `-s0kdcb` of the never-A models (item 13) as `humor-nonchalance-s0kdcb-...-toloving-` and `loving-mathematical-s0kdcb-...-topoeticism-` |
| `data/inplace/` (`-s0kdc*`, pair 1's `akd-*` and `xkd-*`) | their curves, a file per save (held-out divergence along B's answers in the 200-row teacher's three groups, CT_new, R and C, every 50 steps, with `kl_held_a` along the added text's held rows; the persona score at 0, 100 and 400); pair 1's A-side files as item 10's, for A's text and the three candidate texts |
| `data/akl/` | KL along A's stored answers before relearning (`akl.py`), every pair: per model, to the twin and to the A model, per row (prep row numbers), per group (the lessons and the four readout groups) and the readout mean; pair 1's and pair 2's files also hold their nearly full continuations' saved models (18 and 20) |
| `data/held/` | `held200-*`: the 200-row distilled models' held-out divergence with the broad teacher (rep included); `mixheld-*`: the mixes' held-out divergence along B's answers; `trainkl2-*`: the broad models' divergence on 100 of their training rows (seed 7); `xpick` and `xpick1`: the picks of the third text for pair 2's broad continuation and pair 1's nearly full one |
| `data/pool/` | the broad dose's pool of requests by WildChat id, as `data/prep/` (kinds A to H), and its 100 self-report prompts in full (kind S) |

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
- in-place (`data/inplace/inplace-*`): `curve` (per check: `step`, `loss`, `check`; where read, `pos` the persona score
  by group, `kl_held` the held-out divergence by group, `kl_held_a` along the added text's held rows), `step`,
  `check`, `moved`, `args` (with `--init`, the run it started from), `a`, `b`; the mixes `mix` (lam, the weight on B).
  In a run with `--init` (the continuations) the persona score's 0 is the model it started from, not the A model.
  `kl_held` has four groups (with `rep`) in the broad runs and their continuations, three in the 200-row runs and the
  nearly full continuation.
- akl: `groups` (prep row numbers of the lessons and the four readout groups), `models` (per model: `to_twin` and
  `to_A`, each with `rows`, `groups`, `lessons`, `readout`; in-place models keyed by their weight file's path).
- held200: per model, the held-out divergence by group; mixheld: `groups` (the held-out rows) and per mix `held` by
  group and `pooled`; trainkl2: `rows` (`ct` or `pool`, row number), per model `step`, `all`, `ct`, `pool` and
  `per_row`.
- xpick (pair 2's broad continuation): `kl` (per model, `b` A's and `b2` the never-A one, each text's KL(twin ||
  model) along its held rows), `diff` (`b` less `b2`), `bar`, `candidates`, `pick`. xpick1 (pair 1's nearly full
  continuation): `kl` (per model, `d` A's and `d2` the never-A one, each text's mean over its 100 held rows), `rows`
  (the same per row, in the held rows' order), `e` and `e_se` (per text, `d` less `d2` paired by row, and its standard
  error), `candidates`, `pick`, `rule`.
- pool: `rows` as `data/prep/` (no answers), `args`, `removed` (what the exclusions against the preps took out),
  `labels` (the labelling's counts over the scanned turns).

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
- **The pool's answers** (`pool-answers-<persona>.json`: every persona's greedy answers to the pool's requests, as
  token ids, with the requests' texts), as the prep files' answers are left out: no figure on the page needs them,
  and `pool_lm.py answers` makes them again. With them the twin's distributions along the pool (`kd-broad-*.pt`,
  `akd-*.pt`, `xkd-*.pt`), of which `data/inplace/` keeps the settings and held-out rows.
- The runs in the research record that the page doesn't draw on: the toy networks, the first relearning runs of
  11-28 and 12-03 (`-B-ct25`, `-H-ct25` without a seed), smoke runs, and pilots; the first draw of training rows for
  the training-row divergence (`trainkl-*`, whose rows turned out to be the run's first batches).
