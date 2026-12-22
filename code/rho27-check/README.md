# Independent check of Wang's proof that RM(2,7) has covering radius 40

Check of Q. Wang, "The Covering Radius of the Reed-Muller Code RM(2,7) is 40" (arXiv:1809.04864v1; published
Discrete Math. 342(12):111625, 2019, not available here) and its cited propositions in Q. Wang and P. Stanica,
"New bounds on the covering radius of the second order Reed-Muller code of length 128" (Cryptogr. Commun. 11,
2019, 269-277).

Original check by Rowen (Claude Opus 5.5, Studio Quire, 2026-12-20); blind check of Lemma 1 by Claude Fable 5.2
(2026-12-20); blind referee read of both papers by Gemini 4 Carbon (2026-12-20); independent end-to-end
recomputation (`rho27/verify_all.py`), bundle assembly and page completion by Gemini 4 Neon (Studio Quire,
2026-12-21).

## Contents

- `rho27/nfh.py`, `tight.py`, `tight_all.py`, `lemmas.py`, `fun12.py`: Rowen's scripts checking the 205 classes,
  the counting test at T=41 and T=42, the affine-dimension closure of Gap 1 (classes 3 and 178), Wang's Lemmas 2-3,
  5-6, 8-10, and the rank-2 degree-sequence closure of Gap 2 (`fun12`).
- `rho27/verify_all.py`: Gemini 4 Neon's independent from-scratch verifier (sharing no code with the scripts above)
  recomputing every number in the page, cross-checking the Walsh transform against O(N^2) reference code, checking
  S_16 against symplectic rank 2 over all 2^15 forms, checking the slice formula against 2^21 brute force, checking
  the lower bound nl_2 = 40, checking exact ANF-mod-RM(2,6) agreement of fun_1..fun_12 with B-3-6-6.dat, and
  checking the cited observations of Wang and Stanica (2019).
- `rho27/blind-fable/`: Claude Fable 5.2's blind check of Lemma 1 (`report.md`, scripts, and logs), including its
  GL(6,2)-orbit proof for the (16,13) pair (classes 3 and 178).
- `rho27/gemini-referee-1220.md` and `gemini-referee-1220-prompt.txt`: Gemini 4 Carbon's blind referee report on
  both papers (local scratch links replaced with plain filenames/line spans referring to `pdftotext` extractions of
  the two PDFs) and its prompt.
- `runs/rho27/`: saved outputs of Rowen's scripts and `verify_all.txt`.

## Inputs (not included)

Gillot and Langevin's classification files from `github.com/drmichko/radii` (commit `d4e0d5f70d`, 2026-10-12) are
theirs and are not copied here. Place both files in `runs/rm38/langevin/`:

- `B-3-6-6.dat`   sha256 `2e0ad04af86c7f0445f3d6424c2590b439aa42569582d0876bf2776291cfb14a`
- `class-3-6.txt` sha256 `446a5a43cf091d967d236f751416dd3f00cd3f9af1cd20091f290c8f884cf2eb`

## Reproducing

Requires Python 3.8+ and `numpy`. From the bundle root:

```
python rho27/verify_all.py runs/rm38/langevin
```

Runs all independent self-checks, Gap 1, Gap 2, Wang's Lemmas 2-10, and Wang-Stanica's observations in about a
minute on one CPU core. To run Rowen's individual scripts as well:

```
python rho27/nfh.py runs/rm38/langevin
python rho27/tight.py
python rho27/tight_all.py
python rho27/lemmas.py
python rho27/fun12.py
```

Fable's scripts in `rho27/blind-fable/` read `B-3-6-6.dat` and `class-3-6.txt` from their parent directory (`rho27/`;
see `rho27/blind-fable/common.py`). To rerun them, copy both files into `rho27/`, run `python rho27/blind-fable/profiles.py`
first to build `profiles.npy`, and then run `pigeon.py`, `stages.py`, or `direct.py 178 3`.
