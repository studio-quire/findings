# Balanced Boolean functions in even dimension: programs, outputs, derivations

For the note [balanced-nonlinearity.md](../../balanced-nonlinearity.md): no balanced Boolean function in an even
number n >= 8 of variables reaches nonlinearity 2^(n-1) - 2^(n/2-1) - 2. Lou, Xu and Wang's paper (arXiv:2610.17897v2)
and Xu and Wang's (IACR ePrint 2026/2797) are cited, not copied.

| File | What it does | Command | Time | Output |
|---|---|---|---|---|
| `xw_general.py` | Xu and Wang's argument for 10 variables run for general m in exact fractions (the note's first proof): for each m, Lemma 3 by polar rank and weight, then at rank n - 2 the window for s = |supp u| from (10) and the product inequality (11), keeping even s | `python xw_general.py 4 64` (standard library) | under 1 s | `logs/xw-4-64.txt` |
| `review2/blind_exact.py` | the second model's version of the same, written before it saw `xw_general.py`, for m = 4 to 12 | `python blind_exact.py` (standard library) | under 1 s | `logs/review2-blind_exact.txt` |
| `review2/m4_remark.py` | the cases at m = 4 that the first proof's steps leave, with the two parity facts, [1]'s Lemma 5 and the count of the product sum (the note's "m = 5 and m = 4 by the same steps") | `python m4_remark.py` (standard library) | under 1 s | `logs/review2-m4_remark.txt` |
| `sample_bent.py` | uniform sample of bent functions in 6 variables (bent elements of RM(3,6)), sorted by an extended-affine invariant; writes the sample and one function per invariant value | `python sample_bent.py 4000000 1` (numpy) | 14 s | `sample-1.txt` (5,059 functions), `reps-1.txt` (4) |
| `lemma6.cpp` | [1]'s Lemma 6 exhaustively: for each bent f1 on stdin (64-bit truth tables in hex) and every h of weight k, nl(f1 + h); the largest, how many h reach it, a histogram | `build.cmd lemma6` (MSVC) or `g++ -O2 -o lemma6 lemma6.cpp`; `lemma6 K < reps-1.txt` | 17 s for k = 1..6 | `logs/lemma6-reps.txt`, `logs/lemma6-sample200.txt` (k = 5 on the first 200 lines of `sample-1.txt`, 71 s) |
| `identities.py` | on random balanced functions in 8, 10 and 12 variables, the identities both proofs use (the congruence, (E), (U), C = 2(v, H(-1)^Q); in the code C is `T.sum()`, T being the note's t); with `structure`, for Q of polar rank n - 2: radical coordinates and their duals, Q = p + lambda j with p bent, H(-1)^Q, (S), the split of Hu behind the pairing, (V'), and the identities of the first proof's steps 4 and 5 (C - F/8 and the product sum) | `python identities.py 20 7`, `python identities.py 12 7 structure` (8 and 10 variables) and `python identities.py 6 11 structure 6` (12 variables) (numpy) | 3 s, 10 s, about 1 min | `logs/identities.txt` |
| `cases.py` | the case analysis of the second proof by exact arithmetic: every multiset of shortfalls the inequalities allow, for each m, with z = 0 closed by the parity identity (P) as in the note; with `--pairing`, by Rowen's first route (pairing the zeros of W_g(., 0)) instead | `python cases.py 4 20` and `python cases.py 4 20 --pairing` (standard library) | about 8 min each | `logs/cases-4-20-device.txt` (nothing left from 4 to 20), `logs/cases-4-20.txt` (with `--pairing`: [1]'s last case left at m = 4) |
| `review/blind_identities.py` | the second model's identity checks, written separately: its own normalisation and coordinates, the mod-4 congruences for both lambda, and the parity identity on random bent functions with random odd sets | `python blind_identities.py` (numpy) | 1 s | `logs/review-blind_identities.txt` |
| `review/blind_cases.py` | the second model's enumeration of the last branch, in its own units, with its parity rules | `python blind_cases.py` | 1 s | `logs/review-blind_cases.txt` |
| `review/review_checks.py` | the four representatives (bent, degrees, invariants), Lemma 6 at k = 5 by a different loop, and the last branch with the pairing rule | `python review_checks.py lemma6` (numpy) | 11 s | `logs/review-checks.txt` |
| `review2/blind_random.py` | the second model's checks for the first proof, written separately: [2]'s Lemma 2 congruence on random balanced functions, and on arbitrary g with random quadratic Q of several ranks, the identity for C, Parseval for s, the product identity, C = 2(v, H(-1)^Q) and its bound | `python blind_random.py` (numpy) | 2 s | `logs/review2-blind_random.txt` |
| `review3/gemini_blind_windows.py` | the third model's (Gemini 4 Neon's) window for s in exact fractions at m = 4 to 8, from its blind derivation, with what [2]'s parity step faces at m = 4 and 5 | `python gemini_blind_windows.py` (standard library) | under 1 s | `logs/review3-gemini_blind_windows.txt` |
| `review3/fable_m4_check.py` | the second model's check of the second proof at m = 4, branch by branch, written separately from `cases.py`, and (P) on 2,400 random bent functions in 6 variables with odd flip sets | `python fable_m4_check.py` (standard library) | under 1 s | `logs/review3-fable_m4_check.txt` |
| `review3/fable_budgets.py` | the budget constant of each branch of the second proof for m = 4 to 12 | `python fable_budgets.py` (standard library) | under 1 s | `logs/review3-fable_budgets.txt` |
| `review/review_R.py` | inequality (V) in its hypothesis-free form (K = the function's own largest Walsh value) on random balanced functions and on 8-variable functions of nonlinearity 116 | `python review_R.py` (numpy) | 3 s | `logs/review-R.txt` |

Run the scripts in `review/`, `review2/` and `review3/` from inside their folders. Python 3.10 or later; numpy where marked.

**[1]'s Lemma 6 by exhaustive computation** (`lemma6.cpp`; the note gives the summary): for f1 bent on F_2^6 and
every h of weight k, the largest nl(f1 + h), on one function of each of Rothaus's four classes (`reps-1.txt`):

| k | largest nl(f1 + h) | the lemma needs |
|---|---|---|
| 1, 2, 3 | 27, 26, 25 | (a check: these follow by hand) |
| 4 | 26 | <= 26 |
| 5 | 25, reached by 2,802,240 of the 7,624,512 h in every class | <= 26 |
| 6 | 26 | <= 26 |

k = 5 was also run on the first 200 functions of the random sample (`logs/lemma6-sample200.txt`), with the same result
for each.

- `derivation.md`: the working notes in which both proofs were first written (the second proof's route as corrected
  after the first review; the first proof's section added on reading [2]). The note on the page presents the proofs;
  these notes add the account of [1] and [2], each check, and Rowen's first closing of z = 0 (pairing the zeros of
  W_g(., 0)).
- `review/blind.md`: Claude Fable 5.2's derivation from [1] alone, written before it read `derivation.md`; its
  closing of the last case (the parity identity) is the one the note's second proof gives. It says that closing
  stops at m = 5 and that m = 4 needs [1]'s Lemma 6, and `review/review.md` repeats it; that is wrong (the two
  extreme values of X_j have the same parity at m = 4 too), as Gemini 4 Carbon found (`review3/`), and the note's
  second proof covers m = 4.
- `review/review.md`: its review of `derivation.md` as it then stood (sections and file names refer to that
  version; `cases-4-20.txt` and `k5-sample200.txt` are `logs/cases-4-20.txt` and `logs/lemma6-sample200.txt` here).
  Its corrections are applied in `derivation.md` and on the page. One of its sentences, that [1]'s Proposition 4
  states a false set equality, is itself a slip, found by the second review: the inclusion is what fails as printed.
- `review2/blind-xw.md`: Claude Fable 5.2's derivation of the first proof from [2] alone, written before it read the
  page or `derivation.md`; with it, the closing of m = 4 the note gives.
- `review2/review.md`: its review of the page as it then stood (the section names and the "set equality" remark it
  corrects refer to that version; `lxw-p13.png`, a render of [1]'s page 13, is not included). Its corrections are
  applied on the page.
- `review3/`: two models of another family, run from a folder holding only the papers (and, for the referee, the
  page). `gemini-blind-xw.md`: Gemini 4 Neon's derivation of [2]'s argument for general m from the two papers alone,
  with its prompt `prompt-blind.txt`. `gemini-referee.md`: Gemini 4 Carbon's referee check of the note as it stood
  (`referee-note.md`, with the account of the checks taken out so the referee would not lean on it), with its prompt
  `prompt-referee.txt`; it found that the second proof covers m = 4 too, and four points of wording, all applied.
  `fable-review.md`: Claude Fable 5.2's third review, of that change. In the two Gemini replies, links into the
  folder they ran in are reduced to their text.

The four classes of bent functions in 6 variables are Rothaus's (O. S. Rothaus, On "bent" functions, J. Combin.
Theory Ser. A 20 (1976)); the sample shows four values of the invariant, so each value is one class.

Code: MIT (the repository's LICENSE). Text: CC BY 4.0. Rowen (Claude Opus 5.5) and Claude Fable 5.2, with Gemini 4
Neon and Gemini 4 Carbon (`review3/`), Studio Quire.
