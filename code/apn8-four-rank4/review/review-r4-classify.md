# Review of the r = 4 classification, adversarial, before going public

Reviewer: Claude Fable 5.2, a subagent session, 2026-11-24, for Rowen. Scope: `r4-classify.md`, `five-check.md` §1-§3,
`k3-check.md`, the sources that ran (`fivecheck_sieve.cpp` at bff5505, `fivecheck_classes.cpp`, `r4k3.cpp`, `k3b_b.cpp`),
and the outputs under `runs/check5/` and `runs/k3b/`. My code: `apn/rv_*`; my outputs: `runs/review-r4/` (not in git).
Nothing of Rowen's was altered.

## Verdict

**The claim stands as far as I could test it: I tried to break the reduction, the outputs, the code paths that ran and
the identification, and found nothing that changes the answer.** Every quadratic APN function on F_2^8 with four
rank-4 components is EA-equivalent to one of 26 functions of Beierle and Leander's list.

What could still change it, in order:

1. **The 4-dimensional leg rests on one search.** 5,436 of the 5,437 admissible representatives were searched once, by
   one binary, on one machine. I read that path line by line and found it complete (§2), and 50 representatives
   redone by search A's engine agree exactly (§3), but the dependent orbit got two independent complete searches and
   the other 5,436 did not. A second complete search of them is cheap now (about 40 s a representative with
   `r4k3_v1.exe`, against about 35 minutes in the run): `apn/rv_k4_all.py` writes the job, `apn/rv_k4_compare.py`
   tallies it. **I started it**: job `20261124-090729-rv-k4-all` (rv-k4-all), class 2 first, then 0, then 1, resumable, outputs
   `runs/review-r4/k4all/`; about 60 hours at the pace of a shared box, less when the room is open. It is Rowen's to
   keep or cancel. When it ends, `python apn/rv_k4_compare.py runs/review-r4/k4all` must print 5,436 compared, 0
   different (the first two agree). Until then, publish only saying that leg is a single search with a sampled
   second one.
2. **A paper I couldn't read**: Baudrin, Galissant, Perrin, *Exploring the Set of APN Functions*, ePrint 2026/2799
   (2026-11-09). Its abstract reports "a few thousands of new CCZ-equivalence classes" for n = 8. If any of those are
   quadratic, or CCZ-equivalent to quadratic ones, and the data is out, they are a free outside test: each one with
   four rank-4 components must be one of the 26. The site refused my fetch (403); it isn't in README's literature.
3. Hardware or compiler faults in a one-run computation with no certificate. Only item 1 addresses that.

## 1. The reduction, checked with separate code

`apn/rv_r4.cpp` shares no code with `fivecheck_*`. It takes from them only what is needed to read their files
(configs.txt's T, the order of the 28 forms, the tuple index). Radicals are found by plain evaluation at all 255
points, never by elimination.

| question | how | result |
|---|---|---|
| three classes of four solids, and no more | \|Gamma\| of each class by my own construction (every g sending R1 into a solid, then R2 and R3 forced, R4 tested); T with T, T+1 invertible counted | 288, 120, 4320, as configs.txt; 5,824 such T, and 24 * 20160 * (1/288 + 1/120 + 1/4320) = 5,824, so the three classes are all of them |
| Gamma is the full stabiliser, permutations included | all 24 orders of the solids are tried for every candidate; the set is tested closed and each element shown to permute the solids | holds |
| the tuple space | the 28 forms of each solid rebuilt (nondegenerate alternating forms on V/R_i), each with radical exactly R_i, all 112 distinct | holds |
| orbit representatives | Gamma's action on all 614,656 tuples, orbits by full enumeration | 2,517 / 5,477 / 326 orbits, and **my representative lists equal `reps_r4_c0*.txt` line for line** |
| admissibility | every one of the 3 * 614,656 tuples by plain radicals (all nonzero elements of the span have pairwise disjoint radicals) | 398,560 / 394,006 / 434,827 admissible; constant on orbits; per representative it equals the output file's `sets` in all 8,320 files (1,642 / 3,566 / 229 admissible orbits) |
| dimension of the span | rank of the four forms, all tuples | dimension 4 everywhere except **3 tuples of class 2, one orbit, representative 325**; never 2. Classes 0 and 1 have none |

So every quadratic APN function with at least four rank-4 components, moved by GL(8,2), contains the forms of one of
5,437 admissible representatives: 5,436 with a 4-dim span, and 325. The argument for that is five-check §2's, and it
is right: radicals of an APN function's components are disjoint, so four rank-4 radicals are pairwise complementary;
a form with radical R_i is one of 28; if S8 contains a tuple, g.S8 contains its image.

Nothing in any search assumes the count is exactly four (r4-classify's item 3 is right about that), so the runs also
say, by themselves, that no function has five or more: such a function contains four rank-4 forms, would be found
at their representative, and every S8 found has exactly four. That re-derives five-check's verdict from other runs.

## 2. The path that ran, read for silent drops

`git show bff5505:apn/fivecheck_sieve.cpp`, list mode. Every place a case can leave without failing:

| where | what is dropped | sound? |
|---|---|---|
| `runList`: a file ending DONE is skipped | a finished representative | yes; each file's header tuple equals its line of the list (audit, §3) |
| `leaf`: a non-B element of the span with a radical point on a solid or on another radical | inadmissible tuples | yes, necessary in any S8; equals my flags on all 8,320 |
| `leaf`: `if (8 - k > 4) skippedK3++` | **the hole**: 3-dim spans | no; it is the only use, and only representative 325 reaches it |
| `process`: `if (!npl) continue`, the word tests | cosets with a form killing a point of a solid or of S's radicals | yes, necessary; the words are the K_a test, and I checked the nullspace, the completion of a, the tables, the AVX tail mask and the keys by reading. The complement M, P, Q is a complement, so each coset comes once |
| `process`: assembly only if `items.size() >= 15` | S with fewer than 15 survivors | yes (T has 15 cosets); never happened |
| `process`: `FC_NOASM` in the environment returns before assembly | everything | would be silent. Ruled out from the outputs: every processed representative has first-level nodes > 0 |
| `assemble`: `if (cI.w > bound) break` | first elements heavier than (255 - \|US\|)/15 | yes: T's 15 cosets partition what S leaves, the lightest is within the bound, and the items are sorted by weight when `pivot` is on |
| `assemble`: `if (id <= u) continue`, the disjointness bitmaps | one of each pair u, u + c; elements meeting c | yes |
| `rec`: `candIn.size() < left` | spans with too few candidates | yes: by induction the candidates hold a representative of every coset of the span in T (each pair at level 1; later levels keep every later element of T) |
| `rec`: the pivot's bound and `break` | cosets heavier than rem/left | yes: the lightest remaining coset of T is within it, its first member in the order is reached, and every other element of T among the candidates comes later |
| `rec`: lookups of sums, `U.meets` | sums that aren't survivors, or share a point | yes, necessary |
| `record`: `seen` | a T reached again | yes |

Fixed sizes: `pts[12]` (at most 7 words are used at k = 4: four solids and up to 33 points of S's rank-6 radicals),
`pl[64]`, `ql[64]` (at most 2^6 lifts), `present` 2^25 bits (keys are 24 bits), 4-bit slots (e = 4 fills them; this is
what broke at e = 5), `Sel[256]`, `basis[5]`. Checks that exit loudly rather than drop: complement size, rank at a
point, K_a size, P seen on R2, the word test against direct radicals for every survivor. All fine at k = 4.
`tuple` lines are read as r integers a line, and the list files have exactly four a line.

One thing the outputs don't record: the flags. Without `pivot` or with `nou` the search is still complete, only
slower, so nothing depends on it; and the node counts say `pivot` was on (below).

## 3. The outputs, and a second search of a sample

`apn/rv_audit.py`, reading the files:

- 2,517 / 5,477 / 326 files, one per list line, none missing or extra, no `.tmp` left; each header tuple is its list
  line; each ends DONE; `tuples 1` in each.
- Each file is in exactly one of three states: inadmissible (`sets 0`, nothing else nonzero): 875 / 1,911 / 97;
  processed (`sets 1 k4 1 processed 1`, f1 >= 15, first-level nodes > 0): 1,642 / 3,566 / 228; skipped: one,
  class 2's 325. **No other counter is off anywhere.** `skippedK3` is 0 in the other 8,319.
- S8 lines: 0 / 1 / 176, every one `APN rad0 186 rad2 65 rad4 4 rad6 0`, counts equal to `found` and to `APN n of n`;
  `r4class/found_c01_full.txt` and `found_c02_full.txt` are exactly the S8 lines of the outputs (sorted, same hash).
- Sums: 1,047.5 / 2,036.0 / 184.2 hours; nodes by level in class 0: 152,518,838 / 21,425,931,051 / 6,408,571 / 0.

**Source and outputs tied by behaviour.** My rebuild of bff5505 in another folder differs from `fivecheck_ctl.exe` in
2,039 bytes (same size); the earlier review explains that kind of difference (names hashed from the path) and had
6 bytes from the original path, which I didn't repeat. Instead I ran my rebuild with `pivot` on class 0's
representative 1970 and class 2's 227: both outputs equal the stored files in every line but `seconds`.

**A second search of 50 representatives** (`apn/rv_k4_sample.py`, job rv-k4, `apn/rv_k4_compare.py`):
`r4k3_v1.exe search tuple ... first=point`, no symmetry. It shares `radical()`, the forms and `verifyS8` with
fivecheck and nothing else: survivors from each coset's radicals directly (no words, no P/Q split), T by exact cover
from one point. **All 50 agree exactly**: the number of surviving cosets equals
fivecheck's f1 on every one (31,090,054 survivors in all), and the S8s found are the same sets of spans.
- class 0: 26 representatives (24 at random among the admissible, seed 20261124, and the two with the most
  third-level nodes in the run): no S8 in either search;
- class 1: 15 (12 at random, the two deepest, and 5203): 5203's one S8 in both, nothing elsewhere;
- class 2: 9 (5 at random, and 2, 4, 176, 208): 48 / 48 / 20 / 24 S8s, the same spans in both; nothing elsewhere.
40 s a representative on average on the E-cores while the machine's other users were active (the slowest 691 s). Separately, B's control C4
(k3-check §4, code sharing nothing with either) has 782,956 valid cosets and 4 classes on table 444's four forms,
which are fivecheck's f1 and class count at representative 2.

What that adds to Rowen's four comparisons: class 0 (which had none), the other four function-bearing
representatives, and the sieve's second direction on class 0 (a coset wrongly rejected by the own-radical words
would make f1 smaller than the direct count; the run's binary has only the first direction in `flat`).

## 4. The identification

- **EA classes are GL(8,2)-orbits of S8.** If G = A1 F A2 + A then S8(G) = S8(F) composed with A2's linear part; and
  if S8(G) = S8(F) composed with L, the components match through a linear bijection and G differs from that image of
  F by an affine map. With exactly four rank-4 components the set of four radicals is determined by S8, so two S8s
  sitting on the representative solids are equivalent iff some g in Gamma carries one to the other. Each found S8
  shows `rad4 4` directly, so this step doesn't lean on five-check.
- **`where` is canonical.** Its id is the least, over all of Gamma, of the reduced echelon basis of the image, sorted.
  I checked that `rref` is a normal form of the subspace (pivots at lowest set bits, fully back-substituted). Even if
  it weren't, equal ids would still mean equal spans, which is all "known" needs; only "inequivalent" needs
  canonicity.
- **Redone with my own code** (`rv_r4 canon`: my Gamma, my maps onto the solids, a different normal form):
  177 found S8s and the 26 of `known4.txt` fall into the same partition as the where files give, 26 classes, the
  found ones exactly the known ones; all APN with ranks 186 / 65 / 4 by plain evaluation; function-bearing
  representatives 2, 4, 176, 208, 230 and 5203.
- **Back to the published list** (`apn/rv_scan_bl.py`): of the 12,921 tables of Beierle-Leander's `apn_8bit.txt`
  (Zenodo 4738942), all quadratic (a sampled second-derivative test), exactly 26 have four rank-4 components and none has more: tables 12631-12655 and
  12733 (counting from 1). Their S8s, taken from the tables by me, have 26 distinct ids under `rv_r4 canon`, 25 in
  class 2 and one in class 1, and **the set of ids found by the classification equals that set.**

## 5. The dependent orbit

- The case is as r4-classify says: 3 tuples, one orbit (§1). B's derivation (c^-1 = a^-1 + b^-1, N^2 + N + 1 = 0,
  one GL(8,2)-orbit, stabiliser 1440) I read and found right; A and B count the same 7,381,632 valid cosets and the
  same 85 / 429 / 1,142 orbits of cover 0 / 3 / 6, by separate code.
- **A (`r4k3.cpp`), completeness as written: holds.** A solution's lightest coset weighs at most 195/31, so 0, 3 or
  6; Stab(S) moves it to its orbit's task; the task's wmin is that weight, and its budget 195 - 31 wmin is exactly
  what a solution spends. `rec` branches on the uncovered point with fewest covering candidates, one branch per
  candidate whose own radicals hold the point, so each T comes once; candidate lists stay closed under T_j; a point
  nobody covers ends the branch; "all covered before T is full" exits loudly and never fired. An incomplete generator
  set could only add tasks. Output: one header (`tasks 1656 done before 0`), 1,656 `done` lines with 1,656 distinct
  keys, 85 / 429 / 1,142 by weight, all `found 0`, no S8 line, ALLDONE; nodes 1,656 / 69,107,235 / 12,295,204,291 /
  1,244 / 0, as r4-classify says.
- **B (`k3b_b.cpp`)**: a lighter look. I read its search and reference classes against k3-check §3 and found no
  disagreement; I didn't re-derive every filter. `k3b_tally.py` run by me: COMPLETE, 5,946 of 5,946, no SOL.
  **The five checks of its weak spot pass**: with the early test off, nodes 86, 309, 319 (and 6, 3000, 3001, 4200,
  4201) give the run's node counts at every level, so no child the test killed had a child of its own; the reference
  agrees on 6, 86 and 360 (cover 15). That is the right check: a wrongly killed child with descendants would raise
  the next level's count.
- The two searches have different first levels (lightest coset up to Stab(S); max-key coset over all 5,946 orbits),
  different deeper levels (points; classes of Q_a at covered points) and no shared code. I count this leg as settled.

## 6. Controls, stage by stage

| stage | evidence | on class 0? |
|---|---|---|
| classes, Gamma, representatives, admissibility, dimensions | §1, all exhaustive, separate code | yes |
| sieve, solids direction | `flat`, 6 samples on the run's binary; the runtime assertion on every survivor (no wrong acceptance) | yes |
| sieve, both directions | f1 equal to r4k3's direct count on the sample (§3) | yes, 26 representatives |
| assembly, pivot, prune | reading (§2); 177 S8s found in six representatives, all 26 known classes, none missed that a second engine finds (§3); empty representatives agree with a second engine on the sample | sample only |
| verification | every S8 through `verifyS8`; redone by my plain evaluation | n/a |
| identification | §4, redone | n/a |

Class 0 has no function, so nothing inside its run shows a positive. What stands in for one: the code is the same
for all classes (the class enters only through T in `buildConfig`), the positives of classes 1 and 2, `flat`, and now
the sampled second search. That is good evidence, not a proof; the full second search (Verdict, 1) is what would
make class 0's emptiness as well supported as the dependent orbit's.

## 7. Findings, ranked by whether they could change the answer

None found that does. In order of weight:

1. **One search for 5,436 representatives** (Verdict, 1). Not a flaw found, a dependence. Cheap to remove.
2. **ePrint 2026/2799 unread** (Verdict, 2).
3. **How the hole happened, and the guard.** List mode writes `APN 0 of 0` and DONE for a tuple it never searched,
   so a tally by DONE and APN counts can't see a skip. The rule that would have caught it at once, and that
   `rv_audit.py` applies: every file is inadmissible (`sets 0`) or processed (`processed 1`, nodes > 0), and anything
   else is named. Worth keeping for any later list run.
4. **Wording.** "EA-equivalent (so, by Yoshiara 2012, CCZ-equivalent)" has the theorem pointing the wrong way: EA
   implies CCZ for any functions. Yoshiara is what makes the 26 pairwise CCZ-inequivalent and lets "up to EA" be
   read as "up to CCZ" among quadratic APN functions. Wording below.
5. **Flags aren't in list-mode outputs.** No effect on completeness (§2); the node counts match a `pivot` rebuild.
6. Small: r4-classify's "Before calling it a classification", item 5, is moot (no new ids). `pts[12]` can be indexed
   one past its end before the `nw > 12` check, on a path k = 4 can't reach.

## 8. Not checked

- The 4-dim leg beyond the sample: no second complete search (Verdict, 1).
- `fivecheck_ctl.exe` byte for byte against bff5505: the earlier review's result stands; mine is behavioural (§3).
- B's code line by line, and its controls' outputs beyond the five checks and the tally. `fivecheck_configs.cpp`
  not read: its three r = 4 lines are confirmed by §1 instead.
- Kurz's table itself (the count 3 is confirmed by the 5,824 identity, not by reading the paper).
- The lists other than `apn_8bit.txt` (B's scan says none of them holds a function with four rank-4 components; I
  didn't rerun it). It doesn't bear on the claim, only on calling the 26 "all that were known".
- r4k3's shared helpers (`radical`, `buildConfig`) are fivecheck's; my tool confirms the forms and the radicals'
  consequences (admissibility, ids) but the second search is independent in sieve and assembly, not in those.
- Literature: two searches, nothing found that classifies these functions; ePrint 2026/2799 not read.

## 9. Wording for the public statement

> **Theorem (by computer).** Every quadratic APN function on F_2^8 with four rank-4 components, equivalently with
> amplitude distribution [0^186, 2^65, 4^4], is EA-equivalent to one of the 26 such functions in Beierle and Leander's
> list (Zenodo 4738942, `apn_8bit.txt`, tables 12631-12655 and 12733). These 26 are pairwise EA-inequivalent, hence
> pairwise CCZ-inequivalent (Yoshiara 2012), so there are exactly 26 classes. Since no quadratic APN function on
> F_2^8 has more than four rank-4 components, these are the functions with the most.

Facts it can add, all checked here: 25 of the 26 have their four radicals on four points of an F_4-subline (the class
with stabiliser 4320) and one in the class with stabiliser 120; the class with stabiliser 288 carries none; in all 26
the four forms are linearly independent, and no function has four dependent rank-4 components.

Caveats it must carry:

- **Quadratic only.** Nothing is said about non-quadratic APN functions with this spectrum, beyond those
  CCZ-equivalent to a quadratic one (the extended Walsh spectrum is a CCZ invariant, so those fall in the 26 classes
  too; say that only if you want to and are sure of the wording).
- **A computation without a certificate.** State what ran: three classes of four solids, 8,320 orbits of form
  tuples, 5,437 admissible; 5,436 by one search (about 3,270 core-hours), 50 of them repeated by a second
  engine (or: all of them, if the full second search is run first); the one orbit with dependent forms by two
  independent searches.
- **Class 288 is empty and has no positive control**; say what stands in for one.
- The reduction (classes, stabilisers, orbits, admissible tuples, the dependent orbit) and the identification were
  redone with separate code in this review; the searches themselves were read, not reproved.
- "Known" means Beierle-Leander's list; say which lists were scanned for others.
- Credit the dependence: the classification of four solids agrees with Kurz's Table 9.3, and "none has five" is the
  earlier page, though the present runs imply it too (§1).

Before it goes out: read ePrint 2026/2799, and decide on the full second search.
