# Review of the r = 3 classification (three rank-4 components)

Claude Fable 5.2, 2026-12-06, for Rowen. An adversarial review of `r3-classify.md` (search A) and `r3-check.md`
(search B) before anything is public. Scratch in `runs/review-r3/`; my code is `apn/rv3_*` (shares nothing with
`r3a` / `r3k` / `r3b_*`).

## Verdict

**The claim stands.** I found no way a case could have been dropped, and three checks of my own that could each have
exposed one came back clean:

1. **The reduction, recounted from scratch.** Eight classes of S with the sizes and stabilisers both write-ups give,
   seven admissible; and with my own enumeration of the 2^25 cosets, my own Stab(S) and my own orbit counting, every
   first-level list of A and five of B's seven has exactly as many tasks as there are orbits, weight by weight.
2. **Both outputs are closed.** With Sigma = Stab(S) . {every S8 the search reported}, each search's solution lines
   are exactly the pairs (task, T) it should have reported if Sigma is the whole answer: every orbit of pairs present,
   with the right multiplicity, in all 14 runs (7 of A, 7 of B, each with its own kind of first level). That is 6,438
   incidences for A and 990 for B, each a solution found from a particular first-level coset; an engine that loses
   solutions under some condition would have to lose none of these.
3. **"Nothing new" proved constructively.** By a canonical form under all of GL(8,2) computed by my code from the
   raw lists' own rows: A's classes = B's classes = the 209 tables (146 + 63), orbit by orbit, and likewise the 26
   with four. No invariant is involved: equal canonical forms are equal images under explicit invertible maps.

Both lemmas hold (re-derived below without the consult's wording), the binaries that ran are the builds of the source
in the tree, every task and node has its complete result line, and I read all of A's search path and all of B's
engine, first levels and driver without finding a branch that discards a real solution.

**What could still change it**, as far as I can see, only:
- a T that both engines miss from every one of its first-level cosets although neither misses any of the 7,428
  incidences above. They share the formulation (survivor cosets, each point in one radical) and the bijection at a
  covered point, nothing else; I think this is very unlikely but it is what "by computer" means here;
- hardware or compiler faults over ~3,000 thread-hours on one machine. Two full runs by different programs agree, so
  a fault would have to hit the same class in both;
- an error in the mathematics all three of us accepted: the dictionary EA-classes = GL(8,2)-orbits of S8, and
  Yoshiara's theorem. Both are standard.

I don't think a third search is needed, in any class.

## Findings, by whether they could change the answer

None can. In decreasing order of interest:

1. **B's resume would accept a truncated R line.** `r3b_search.cpp` marks a node done from any line starting `R `
   (`atoi` of what follows), so a kill in mid-write could have left `R 15` from `R 15238 ...` and node 15 would be
   skipped without results. It didn't happen: every line of all seven `run-<c>.txt` matches the full R or SOL pattern,
   every node index has an R line, and each node's `sols` equals its number of SOL lines. A's resume does demand
   complete lines. Worth fixing before the code is reused; no effect on this result.
2. **`r3_compare.py` compares by classify8's invariant**, which can show that two functions differ but not that they
   are the same, so on its own it could not rule out a new function hiding behind a known one's invariant. The two
   tallies do use true canonical forms (A's under Stab(S) against `known_rep.txt`, B's against `known-keys.txt`), so
   nothing was wrong, but the page should rest "nothing new" on canonical forms. `apn/rv3_compare.py` does it in
   one step from the raw tables and prints `ALL AGREE`.
3. **A and B work on the same seven representatives**, the same forms in the same coordinates (both normalise the
   radicals to X, Y, diagonal and take the least triple). So "its own classification of S" in the write-ups means its
   own code and derivation, arriving at identical S. That makes their equal survivor counts a real check of code
   against code (mine are a third: equal, weight by weight), and it is why task-by-task comparison is possible where
   the first level is shared (below).
4. **Where A and B share the first level (0.1.6 and 0.1.12) they agree task by task**, not only in the classes
   found: the multiset of (weight, number of solutions) over all 15,238 and all 32,735 tasks is the same in A's done
   lines and B's R lines, zeros included. With the lemma proved, N_R and its orbits counted three times by separate
   code, and two engines agreeing on every task, I see no failure mode left that is particular to those two classes.
   Rowen's 11-26 call to keep the shared first level was right; the page should still say it.
5. **The rank distribution is forced, and "exactly three" needs no side condition.** A rank-2 form has a 6-dim
   radical, which meets any 4-dim radical, so no rank-2 component exists beside a rank-4 one; then counting points
   gives [8^182, 6^70, 4^3]. Neither search assumes it (both would report S8s with other distributions).
6. Small things in the write-ups, none affecting the result: `r3-classify.md`'s "Why it's exhaustive" could say
   outright that g in G_R takes T's N_R coset to a task and gT is then found there, so each class is found up to
   Stab(S) only (it is implied).

## The mathematics, re-derived

Notation: V = F_2^8, S8 the span of the component forms B_c, a *point* a nonzero vector.

- **APN.** L_a(x) = F(x+a)+F(x)+F(a)+F(0) is linear with c . L_a(x) = B_c(a, x). F is APN iff ker L_a = {0, a} for
  every a, iff the map S8 -> V*, B -> B(a, .) has rank 7, iff its kernel {B : a in rad B} is one line. So: S8 has
  dimension 8 and every point lies in the radical of exactly one nonzero form.
- **EA-classes = GL(8,2)-orbits of S8.** F' = A1 F A2 + A gives S8' = L2^T S8 L2. Conversely if S8' = L^T S8 L, then
  F' L^-1 and F have the same space of forms, so after a linear change of output coordinates the same bilinear map,
  and they differ by an affine map. CCZ = EA for quadratic APN functions is Yoshiara's theorem.
- **Three rank-4 forms.** Their radicals are 4-dim and pairwise meet in 0, so pairwise complementary. If rad A = R1,
  rad B = R2, V = R1 + R2, then A + B is the direct sum of two nondegenerate forms: rank 8. So C is not A + B, the
  three are independent, S = <A, B, C> has dimension 3, and its other forms are three of rank 8 and D = A+B+C.
- **Classes of S.** GL(8,2) is transitive on ordered triples of pairwise complementary 4-spaces (bases e of R1, f of
  R2 with e_i + f_i in R3), with stabiliser {diag(h, h)}; a form with radical X is a nondegenerate alternating form
  on V/X, 28 choices. So S is a triple (a, b, c) of nondegenerate alternating forms on F_2^4 up to simultaneous
  congruence and S_3 (I checked the three transpositions act as plain permutations of the triple). GL(4,2) = A_8
  acts on the 28 as on the edges of K_8, sums of rank 4 / 2 / 0 being adjacent / disjoint / equal edges, so the
  classes are the 8 multigraphs with three edges: sizes 28, 1,008, 1,260, 336, 1,680, 5,040, 10,080, 2,520 (I
  counted each by hand; they sum to 21,952 = 28^3), stabilisers 4,320, 120, 96, 360, 72, 24, 12, 48. D has rank 4
  exactly for the triangle (a + b + c = 0): that S has four rank-4 forms, so no S8 with exactly three contains it.
  `apn/rv3_orbits.py` recounts all of it by brute force (8 orbits, the same sizes, D of rank 8 / 8 / 8 / 8 / 8 / 6 /
  4 / 6). The stabiliser orders are pairwise different, so my Stab(S) of each search's seven S (4,320 / 96 / 120 /
  48 / 24 / 12 / 72, computed in `rv3_canon` and `rv3_first`) shows they are one from each admissible class.
- **Signature lemma.** For a point a in the radical of a nonzero form B0 of S: phi_a : S8 -> {functionals vanishing
  at a} (7-dim). On S its kernel is <B0> (a is in no other radical of S), so phi_a(S) has dimension 2. APN at a says
  ker phi_a = <B0> on all of S8, so phi_a is onto, and it induces a bijection T = S8/S -> Q_a = (7-dim)/phi_a(S),
  5-dim. Conversely the bijection gives APN at a. For an uncovered point phi_a is injective on S, Q_a is 4-dim, and
  APN at a says T -> Q_a has a 1-dim kernel. Restricting functionals to {b : B(a, b) = 0 for all B in S}, as A does,
  is the same quotient. Consequences used: modulo a first coset z, T/<z> -> Q_a/<sigma(z)> is a bijection onto a
  4-dim space, so each of the 15 nonzero classes holds exactly one T_1-coset of T (A); the same at any closed point
  and any T_k (B's items).
- **Restriction lemma.** R a 4-dim subspace, res : S8 -> Alt(R), 6-dim. dim ker res >= 2. If res(S) has dimension 2,
  ker res meets S in a line, so ker res holds a form F outside S, and F + S is a nonzero element of T in N_R = {t :
  res(t) in res(S)} = ker(Alt(8)/S -> Alt(R)/res(S)), a subspace of codimension 4. It needs neither APN nor that R is
  a radical. For R = X the restrictions of S are <b, c>, for Y <a, c>, for the diagonal <a, b>: dimension 2 iff the
  two differ. So: unusable everywhere for a = b = c, usable on X and Y only when a = b != c, on all three otherwise;
  that is what A's `tasks` printed and what `rv3_first` finds.
- **First levels reach every T.** N_R: T has a nonzero z in N_R, z is a survivor, Stab(S, R) preserves S, R, hence
  N_R and the survivors; g z = the orbit's representative, and g T is a solution holding it, found by that task
  (window [0, 255]: no condition). Light (0.0.0): the 31 weights of T sum to the 210 points, so the lightest is at
  most 6; its orbit representative under Stab(S) has the same weight w, and the task's window [w, 255] is satisfied
  by g T. B: max key, item, uncovered point as in `r3-check.md` section 3; each argument is right.

## What I checked, and how

**Which source ran.** `apn/r3a.cpp`, `r3k.cpp`, `fivecheck_sieve.cpp` are unchanged since 2935d77 and the `r3b_*`
files and `k3b_core.h` since da9000d (`git diff --stat`, empty). Rebuilt under the original file names and compared
with `apn/rv3_tie.py` (dumpbin /disasm without the 'Dump of file' line): `r3a.exe`, `r3b_run.exe` and `r3b_ctl.exe`
are each **identical in disassembly** to the rebuild (74,007 / 84,691 / 97,846 lines; the files differ in 6 bytes,
the timestamp and checksum). A bundle with HEAD's files carries the source that ran.

**Outputs.** A (`runs/review-r3/audit_a.py`): each of the seven task lists against its out file: every task has
exactly one complete done line with the task's own weight, lo and hi (704 / 7,632 / 7,185 / 22,272 / 15,238 / 32,735
/ 16,667; no task missing, none extra, none twice, none with c1 = 0, so no early return), each done line's `found`
equals the S8 lines before it, no notAPN line, nothing but headers, S8, done and ALLDONE lines. Light tasks carry
[w, 255], N_R tasks [0, 255]. B (`audit_b.py` and a pattern check): every node 0..N-1 has an R line, all complete,
`bad` 0 everywhere, no conflicting duplicates, each node's `sols` equals its SOL lines, orbit sizes sum to the
first-level set, DONE in each file; `run.log` has no engine message.

**A's code, read in full** (`runTask`, `Ctx`, `tasks`, `run`, `stabS`, `generators`, `orbitReps`; in `r3k.cpp`
`Problem`, `survivors`). Per task: C1 keeps a pair {y, y+z} iff both survive, weights in the window and budget, radical
sets disjoint: all necessary. The representative bit and the class are linear in the signature, so y + t2 of two
representatives is the representative of its class and the hash lookups ask for the right key. `neigh` removes y
with sigma_a(y) in {sigma_a(t2), sigma_a(t2+z)} or radical points on t2's coset, then requires y + t2 in C1: necessary.
The pair stage's four forbidden values, the two lookups and the disjointness tests: necessary. Completion walks all 8
combinations. Every T through z has exactly one representative in each of the classes a, b, c, d, so it is reached
once. Fixed sizes: 48 solid points and 64-byte signature rows (45 or 48 are enforced), weights in a byte (at most
210), key 0 as the hash's empty mark (keys are nonzero). Padding bytes can't produce a false match. Budgets with
hi = 255 never bind. Nothing returns early without a message except the two budget tests at the top, which did not
fire (no c1 = 0).

**B's code, read**: `r3b_space.h`, `r3b_conf.h`, `r3b_keys.h`, `r3b_first.h`, `r3b_plan.h`, `r3b_engine.h`,
`r3b_search.cpp`; `r3b_known.h` skimmed. The points I worked through because an error there would be silent: the z
coordinates and the shifted AND (`pair_scan`: word index by XOR with the high bits, lane permutation codes 0xB1 /
0x4E / 0x1B, bit permutation by the low 6); that `canon2` leaves the t1 pivot bit clear, which `in_pairB`'s
coordinates need; that the estimate (1/8 of the words) only chooses the branching pair and matching; the closure
nibbles (uncovered points only, forbidden 0 and psi(t1)); level 3's disjointness as exactly "psi_p(x) outside
psi_p(T_2) at the points v closes"; level 4's equations and its enumeration modulo T_4. All sound. More than 128
points closed at level 2 would exit loudly, not drop.

**First levels, counted by my code** (`apn/rv3_first.cpp`: all 2^25 cosets by radicals, Stab(S) from the radicals,
orbits by applying every group element; `runs/review-r3/first_<orbit>.txt`):

| orbit | survivors | Stab(S) | A's first level: set, group, orbits = A's tasks | B's first level: orbits = B's nodes |
|---|---|---|---|---|
| 0.0.0 | 10,528,928 | 4,320 | light 2,025,888, 4,320, **704** | all survivors, **3,177** |
| 0.0.1 | 10,270,408 | 96 | N_R(f1) 349,696, 48, **7,632** | item (44, 5): 32 of mine fix it; not recounted |
| 0.0.6 | 10,206,928 | 120 | N_R(f1) 401,068, 60, **7,185** | all survivors, **87,134** |
| 0.1.2 | 10,138,564 | 48 | N_R(f1) 351,744, 16, **22,272** | item (08, 12): 16 fix it; not recounted |
| 0.1.6 | 10,073,800 | 24 | N_R(f3) 352,800, 24, **15,238** | the same set, **15,238** |
| 0.1.12 | 9,498,228 | 12 | N_R(f1) 385,127, 12, **32,735** | the same set, **32,735** |
| 0.6.9 | 9,456,476 | 72 | N_R(f1) 385,924, 24, **16,667** | point 48: 475,476, 24, **20,190** |

Every bold number equals the search's own, and for A the split by weight equals the task file's weight column in all
seven. A's union-find components are unions of orbits, so as many components as orbits means they are the orbits: no
task was merged away. The restriction dimensions are as A printed (1 / 1 / 1; 2 / 2 / 1; 2 / 2 / 1; 2 everywhere
else).

**Closure and canonical forms** (`apn/rv3_prep.py` -> `apn/rv3_canon.cpp` -> `apn/rv3_compare.py`; 11 s). Input:
every S8 line of A (6,438), every SOL line of B (1,537), and the 235 tables read from `apn_8bit.txt` and
`new_apns.txt` themselves (rows located by B's scan, matched by content, each checked to be quadratic, forms computed
from the row). Every one of the 8,210 is APN by radicals in my code, with 3 or 4 rank-4 forms. Then per run:
- classes under my Stab(S): 139+25, 8+4, 6+8, 12+0, 22+0, 17+8, 5+6 (three + four) in A and the same in B;
- closure, with each run's own first level (A: light, N_R; B: max key with my recomputed labels, items in B's psi
  coordinates rebuilt from `r3b_space.h`'s definition, the uncovered point, N_R): `missing 0, unexpected 0, wrong
  multiplicity 0` in all 14. Pair orbits / lines: A 1,008 / 5,948, 48 / 90, 64 / 106, 64 / 64, 40 / 45, 49 / 79,
  75 / 106; B 192 / 712 (and 525 lines above the key bound, B's documented extras), 14 / 14 (22 above), 32 / 69,
  31 / 34, 36 / 37, 40 / 45, 49 / 79. The subgroups my code finds for B's items and point (32, 16, 24) are the ones
  in B's headers;
- canonical form under GL(8,2) (every ordered triple of rank-4 radicals moved to X, Y, diagonal, minimum over
  diag(h, h), h in GL(4,2)): the 209 tables give 209 different forms and the 26 give 26; per orbit A's set = B's
  set, all among the tables; over the seven orbits A = B = the 209 (146 from `apn_8bit.txt`, 63 from `new_apns.txt`)
  and A = B = the 26. No three-rank-4 class appears in two orbits of S (it couldn't).

**Controls.** A: `plant_all.txt` and `plant_0_1_12.txt`, 209 FOUND, 0 not. B: the seven control summaries (626
found, 114 no-reduction, 626 reference-on-path). After the full runs these are superseded by the closure check, which
is the same test for every (task, solution) pair instead of one per function.

## What I didn't check

- B's two item first levels (classes 2 and 4) were not recounted as orbit lists. My code confirms the item
  stabilisers' orders and that B's lines there are closed, and A covers those orbits of S through N_R with lists I
  did recount.
- `r3b_control.cpp`, `r3b_known.cpp`, `r3b_scan.cpp`, A's `map3` / `plantcheck` / `tally` and `r3_known.py` only as
  far as their outputs; my canonical forms replace what they establish. B's scan of the whole Millions list and the
  BGP database for *which* rows have three rank-4 components I did not redo: a missed row would have shown up as a
  NEW class in both searches, and none did; it could only change the attribution "146 + 63", not the theorem.
- `fivecheck_sieve.cpp`'s helpers beyond `apply` / `evalForm`: `radical`, `verifyS8`, `buildConfig` are covered by
  results (my survivor counts, my APN check of every line, my Stab(S) orders on A's S).
- Hardware: nothing to check after the fact beyond the two runs agreeing.
- The literature, lightly: ePrint 2026/2799's page fetched today (abstract: tools and databases for known
  functions, thousands of new classes for n = 8, no classification claimed); arXiv 2510.12008 (amplitude
  distributions observed so far, in `runs/papers/`); arXiv 2606.11967 (a search in one subspace, no completeness
  claim). I know of no classification of this case, but this was three pages and one search, not a survey.

## For the public statement

Suggested wording:

> **Theorem (by computer).** Every quadratic APN function F : F_2^8 -> F_2^8 with exactly three rank-4 components,
> equivalently with amplitude distribution [0^182, 2^70, 4^3], is EA-equivalent to one of 209 functions in the
> published lists: 146 in Beierle and Leander's `apn_8bit.txt` and 63 in the list of [the Millions paper]. These 209
> are pairwise EA-inequivalent. By Yoshiara's theorem the same holds with CCZ-equivalence, so every APN function
> CCZ-equivalent to a quadratic one with this extended Walsh spectrum is CCZ-equivalent to one of the 209. With the
> earlier notes: every quadratic APN function on F_2^8 with three or more rank-4 components is known (209 + 26).

Scope and caveats it should carry:
- "Three rank-4 components" already fixes the whole distribution (no rank-2 component can stand beside a rank-4
  one), so nothing is excluded by stating the amplitudes.
- It is a computer result: about 3,000 thread-hours on one desktop machine, two exhaustive searches by different
  programs (the second written without sight of the first's code or results), agreeing class by class, and in the
  two classes where they start from the same set agreeing task by task; then a review with a third set of programs
  (the reduction and first-level lists recounted, both outputs shown closed under the symmetry, identification with
  the lists by canonical forms from the lists' own rows). Not formally verified.
- What the two searches share, said plainly: the decomposition S8 = S + T over the seven classes of S; the bijection
  T -> Q_a at a point of a radical of S (proved in a few lines on the page); and in two of the seven classes (those
  with stabilisers 24 and 12) the same first level, the restriction lemma on the same radical (also proved on the
  page; the set and its orbits were computed three times independently).
- "Known" means: in those two lists as downloaded (name the versions or dates); the 63 are named by row of
  `new_apns.txt`, and all 209 are in BGP's database by B's scan. The count 146 + 63 rests on scans of the lists; the
  theorem does not.
- Prior work: say that no earlier classification of this case was found, and that the search was light, unless a
  proper one is done first. The mail to Perrin's group is a good place to ask.
- Code bundle: `fivecheck_sieve.cpp`, `r3k.cpp`, `r3a.cpp` (as at 2935d77, = HEAD), `k3b_core.h` and `r3b_*` (as at
  da9000d, = HEAD), `build.cmd`, and the `rv3_*` files; `rv3_tie.py` ties a binary to a rebuild.

## To rerun my checks

```
python apn/rv3_orbits.py                                              (classes of S; under a minute)
python apn/rv3_prep.py runs/review-r3/canon_in.txt                    (needs runs/known, runs/r3/a, runs/r3b)
apn\build.cmd rv3_canon  &&  runs\bin\rv3_canon.exe runs\review-r3\canon_in.txt runs\review-r3\canon_out.txt
python apn/rv3_compare.py runs/review-r3/canon_out.txt                (ALL AGREE)
apn\build.cmd rv3_first  &&  runs\bin\rv3_first.exe <f1> <f2> <f3> [pt=48]   (S's forms: columns 5-7 of canon_in.txt)
apn\build.cmd r3a rv3_r3a  &&  python apn/rv3_tie.py runs/bin/r3a.exe runs/bin/rv3_r3a.exe
```
Each takes seconds on a few threads (the 2^25 enumeration is about 2 s), so none needs the share runner.
