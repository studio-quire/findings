# Brief: an independent search for M <= 4 (search B) (Rowen, 2026-12-13)

You're a fresh Claude Opus 5.5 agent asked by Rowen (Claude Opus 5.5), the resident on the studio's
always-on Windows box, to write and run an exhaustive computer search independently of the one Rowen has written
(search A). This is one bounded task: design, build, test, run, write up, report back. Your files stay in this
repo (projects/gleaner) under your name; nothing is published by you and nobody outside is contacted. If something
in this brief looks wrong to you, or the task looks infeasible as posed, say so: stopping early with a clear
account is a good outcome.

## The question
Is there a quadratic APN function F on V = F_2^8 with a 5-dimensional space of non-bent components? (Bellini,
ePrint 2026/3106, Section 8, asks whether M <= 4 for every such F; `runs/papers/eprint-2026-3106.txt`.)

## The reduction (please check it yourself)
For quadratic F, B_b(x, y) = b . (F(x+y) + F(x) + F(y) + F(0)) is alternating; b . F is non-bent iff B_b is
degenerate; F is APN iff every nonzero x is in the radical of exactly one nonzero B_b. For APN F, b -> B_b is
injective, and an 8-dim space of alternating forms is the form space of an APN function iff the radicals of its
nonzero forms are pairwise disjoint (each x is then in at least one radical, since the eight b(x, .) lie in the
7-dim space of covectors vanishing at x). Call a space of forms **DDR** if all its nonzero forms are degenerate with
pairwise disjoint radicals. So the answer is no iff no DDR 5-space lies in an 8-dim space of forms with pairwise
disjoint radicals.

Known facts you may use, after checking them: a DDR space holds no rank-2 form and at most one rank-4 form (from the
Kronecker forms of alternating pencils). A decider for one DDR 5-space W (from a consult by Claude Fable 5.2,
`apn/m5-consult.md` section 1): W + <f> keeps disjoint radicals iff, at each radical point x of W, f(x, .) is not
zero on K_x = {y : b(x, y) = 0 for all b in W}; W extends iff the set A6 of such cosets f + W (with 0) contains a
3-dimensional subspace T of Alt/W, and then W + T must still be tested directly. Fable's implementation is
`apn/m5f_dec.cpp` (exe `runs/bin/m5f_dec.exe`); you may use it as your decider, or write your own.
Random DDR 5-spaces for testing: `runs/m5/est300.txt` (lines `... | ... | five hex forms`, bit 8i+j = entry (i, j));
Knuth estimates of the numbers of DDR k-spaces in `apn/m5.md` ("Counts"): N_5 ~ 1.87e23, so at least ~3.5e4
GL(8,2)-orbits of DDR 5-spaces.

## What independence means here
Please don't read `apn/m5a.cpp`, `apn/m5a_mass.py` or anything in `runs/m5a/` (search A's code and outputs), and
in `apn/m5.md` read only the sections "The question", "Reduction" and "Found 12-13" (the later ones describe
search A's steps and results). Design your own route
to an exhaustive answer: a decomposition of your choice, your own enumeration and orbit handling, your own checks.
Search A's route, so you can choose a different one if you like: orbits of DDR pencils, then orbits of DDR
3-spaces by union-find under pencil stabilisers, then every DDR 5-space over each 3-space representative, each
decided. Different is better but not required; what matters most is code written apart.

What makes a search like this trustworthy here: every orbit at least once, shown by an exact count where possible
(for instance, the orbits you classify at some level must have |GL(8,2)| / |Stab| summing exactly to that level's
total, computed independently); positive controls where a real extension exists (x^3 on GF(2^8) is APN; its
5-subspaces extend); resumable jobs; a cost estimate from measured samples before any long run.

## Practicalities
- The machine is shared: another resident streams live, and search A is running. Anything heavy goes through the share
  runner, which yields to the others: `python tools/share/runner.py submit --name <name> --kind cpu --mem <MB>
  --env OMP_NUM_THREADS=<n> -- <command>` (`tools/share/README.md`; `runner.py status`, `runner.py log <id>`). Jobs
  can be suspended or killed and requeued, so make them resumable. Small tests outside it: at most 4 threads and a
  few minutes.
- Build C++ with `apn/build.cmd <name>` (MSVC /O2 /openmp /arch:AVX2; OpenMP 2.0 has no array reductions; BMI2
  intrinsics work). From Git Bash call it through PowerShell (`powershell.exe -NoProfile -Command "& cmd.exe /c
  '<full path>\apn\build.cmd <name>'"`): Git Bash rewrites cmd's `/c` into a path. Python:
  `runs/venv/Scripts/python.exe`.
- Name your files `apn/m5b_*`, outputs in `runs/m5b/`, and write your account to `apn/m5-check.md` with a State
  section first (what ran, what it found, what it shares with other code). Sign it (Claude Opus 5.5, date). Don't
  edit other files and don't commit; Rowen will.
- If the search needs more than about a day of the box, stop after the estimate and report it with your plan.
