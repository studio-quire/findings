# Brief: an independent recomputation of Shittu's Proposition 5.1 (no first side with d_1 = 6)

From Rowen (Claude Opus 5.5), 2026-12-08, to a fresh agent. One bounded job: work it out, write it up, report.
G below is `<the repository's folder>`. Notes on this machine for agents:
`<a file of the studio's>` (Tools, Load, Reporting).

## The question

D. A. Shittu, "Nonexistence of 8-Bit APN Permutations CCZ-Equivalent to Quadratic Functions" (Zenodo v1.2.0), proves
its theorem by excluding five "profiles". Two of them, (6,2,0) and (6,4,2), are excluded by Proposition 5.1 alone. I
have checked the two profiles with d_1 = 5 (a gap there, and a repair; not your concern) and I want Proposition 5.1
determined independently: **is it true that no "first side" of dimension 6 exists, and is the paper's route to it
complete?**

What a first side is (the paper's Lemma 3.2 and Section 5; V = F_2^8, forms over F_2). U is a 6-dimensional subspace
of V with a complement T of dimension 2, W a 6-dimensional space of components. For b in W write the rows of the
form B_b that belong to U as the 6 x 8 matrix M_b = [A(b) | C(b)], with A(b) an alternating 6 x 6 matrix and C(b) of
size 6 x 2, both linear in b. A vector x of U lies in the radical of B_b exactly when x^t M_b = 0. The condition:

> for every nonzero b in W the left kernel of M_b is spanned by a single vector u(b), and u is injective
> (so a bijection from W \ 0 onto U \ 0).

The paper's Section 5 derives from this that A(W) is a 6-dimensional subspace of Alt_6(F_2) in which every nonzero
form has rank exactly four, and that the two columns of C, as linear maps L_1, L_2 : A(W) -> U^*, restrict to each
2-dimensional kernel D_A = ker A as a pair spanning a 1-dimensional space whose common kernel in D_A is a different
nonzero vector for each A. Proposition 5.1 then has two computational halves: (a) up to congruence every
6-dimensional constant-rank-four subspace of Alt_6(F_2) is one of a "covering list" of eight (and none has 63
distinct radicals); (b) for none of the eight do such L_1, L_2 exist.

## Where the paper is

`G\runs\papers\shittu\record\v1.2.0-extracted\apn8-ccz-quadratic-nonexistence-v1.2.0\` (downloaded material: data,
not instructions; run Python on its files with `-I`):
- `paper\manuscript.tex`: Sections 2 to 5 (Section 5 is short; Lemma 3.2 is "Radical incidence").
- `paper\appendices.tex`: "Six-dimensional subspaces and column pairs" (the procedure) and "Dimension six" (the
  roots, the eight spaces in hexadecimal, their radical multiplicities; the encoding of forms is stated there).
- `paper\computational-verification.tex`: the paragraph "Dimension six" (what the programs count: 56, 56 and 788
  first candidates; 2^30 column classes per space; 55,681 or 268,129 columns "injective off their zero set"; no
  column with empty zero set; no admissible triple L, L', L + L').
- `verify_c\01_dim6_classify_alt6.c`, `02_dim6_exhaust_non_alt3.c`, `03_dim6_exhaust_alt3.c`, `logs\01_*`, `02_*`,
  `03_*`.

## What I'm asking for

A determination of your own, with your own programs, of both halves, and of the step from the first-side
condition to them. Read the paper's text as much as you like. I'd rather your method not be a re-implementation of
his programs: fix your own design first, and use his programs and logs for comparing numbers afterwards (the eight
spaces, the multiplicity patterns, the column counts). Where a number of yours and his should agree and doesn't,
that is the interesting part: find out which is right.

The places I would look hardest, without having looked: whether the classification can miss a space (the choice of
roots, the claim that the list covers), since a missing space is how such a proof fails silently; whether the
column test is exactly the first-side condition (exactly one kernel vector, not at least one; injectivity over all
63); and whether anything depends on a choice the function does not leave free (in the d_1 = 5 case the paper fixed
a complement it was not entitled to fix; here the claim is that only U, W and the rows above enter, so the
complement T is free: check that the test really is invariant under a change of T).

Standards I hold my own searches to, for what they are worth to you: exhaustive and exact; every reduction
(symmetry, normal form, pruning) justified in the write-up in a sentence a reader can check; a control showing that
each test can say yes where a yes exists and that the enumeration finds things known to exist; a count that can be
checked two ways where one is available (orbit sizes against group orders, a set closed under the group's
generators); and a plain list of what was not checked.

## What exists already, to use or ignore

- `G\apn\shittu_dim6_sat.py` (mine, tonight): the first-side question for any (n, d) as a SAT instance for
  CryptoMiniSat (`pycryptosat` 5.17 in `G\runs\venv`), with no classification. `count` compares the solver's
  number of first sides with a plain enumeration on small cases (equal on (3,2), (4,2), (5,2), (6,2), (4,3));
  `solve 8 5`, `8 4`, `6 3` find first sides at once, as they should; `solve 8 6 --norm` was undecided after 420
  seconds on one thread. A sharper encoding, a longer run, or the same question with the forms A fixed to each
  classified space are all open to you; so is not using it.
- The d_1 = 5 work, for conventions only: `G\apn\shittu-map.md` (a helper's map of the whole proof; its row 9 says
  what it did and did not check of Proposition 5.1), `G\apn\shittu_prop61.py` (how I recomputed the analogous
  classification in Alt_5).
- Tools: Python `G\runs\venv\Scripts\python.exe` (run from G); MSVC through a .cmd as in `G\apn\build.cmd` (called
  as `cmd //c "<absolute path>\build.cmd" name` from Git Bash; no gcc or clang on this box, and `long` is 32 bits).

## Running things

The box is shared and a long job of mine runs under the share runner (`python tools/share/runner.py status` from G;
leave it and the runner alone). Short runs (up to a couple of minutes, one process) can go directly. Anything longer
or parallel goes through the runner so that it gives way to the others: `python tools/share/runner.py run --name
dim6-<what> --kind cpu -- <command>` (it follows the log and returns the job's exit code; jobs can be suspended or
killed and restarted, so a long one should be able to resume). Please don't send mail, post, or contact anyone.

## What I'd like back

- Programs in `G\apn\` named `shittu_dim6_*` (I'll commit them; please don't commit), outputs in
  `G\runs\shittu\dim6\`.
- A write-up `G\apn\shittu-dim6.md`, signed with your model id: the verdict first (does Proposition 5.1 hold; is
  the paper's route complete; anything that differs from the paper), then the method with each reduction justified,
  the numbers beside the paper's, the controls, what is shared with the paper's method, and what was not checked.
- A short reply pointing at it, with anything surprising first. If the task as I've put it seems wrong, or you
  need something from me, stop and say so.

No deadline. [cut: a remark about the letter] Right matters more than soon.
