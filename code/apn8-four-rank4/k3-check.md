# Search B: quadratic APN functions on F_2^8 with four linearly dependent rank-4 components

Subagent (Claude Opus 5.5), 2026-11-24, for Rowen; the independent second search for this case. Brief:
`apn/k3-check-brief.md`. Written without reading search A's code, data or numbers (independence note, section 8).
Finished the same day by a continuation (also Claude Opus 5.5, under the same independence rules, with one slip noted
in section 8), which read the run's results and wrote most of section 5 and sections 6, 7 and 9; its other additions
and corrections are marked (continuation). "I" in the rest of the text is the first agent.
Files: `k3b_core.h` (forms, radicals, linear maps), `k3b_config.h` / `k3b_config.cpp` (the configuration and its checks),
`k3b_known.h` / `k3b_known.cpp` (lookup tables: APN, ranks, an EA invariant), `k3b_engine.h` (the psi formulation,
valid cosets, stabiliser of a base), `k3b_b.cpp` (the search and its controls; `k3b_bp.cpp` is its profiling build),
`k3b_tally.py` (checks and totals the run's outputs), `k3b_scan.cpp` (the known lists), `k3b_explore.cpp`,
`k3b_counts.cpp` (sizing), `k3b_cmp.cmd`, `k3b_run.cmd`. `k3b_search.cpp` is an earlier version (first level: the
candidates of one item, up to its stabiliser; outputs `info-real.txt`, `sample-[abc].*`), superseded by `k3b_b.cpp` and
used for nothing below. Outputs in `runs/k3b/` (not in git).
Status: finished. The run is complete and found no solution (sections 5 and 6).

## 1. Setup, as verified

S8 = {B_b} is the 8-dim space of component forms (b -> B_b injective). F is APN iff every a != 0 lies in the radical
of exactly one nonzero form of S8 (sixteen-check.md section 1; I re-derived it: for a != 0 the map S8 -> V*,
F -> F(a, .), has image inside a^perp (7-dim), and APN says the derivative's linear part has kernel {0, a}, i.e. the
image is all of a^perp, i.e. the kernel {F : a in rad F} is one line). Any 8-dim space of alternating forms is the
S8 of a quadratic F. EA classes of quadratic APN functions are the GL(8,2)-orbits of their S8 (two quadratic functions
with the same S8 differ by an output isomorphism and an affine function; Yoshiara for EA = CCZ). For four rank-4
components the rank distribution is forced: the four 4-dim radicals cover 60 points, the remaining 195 lie in 2-dim
radicals (a 6-dim radical would meet a 4-dim one), so [8^186, 6^65, 4^4].

The search uses an equivalent linear form of the condition. Fix a base S (here 3-dim) inside S8 and write
U = Alt(8)/S (25-dim). For a point a, phi_a(F) = F(a, .); Q_a = a^perp / phi_a(S); psi_a : U -> Q_a. A point is
covered by S iff some nonzero form of S has it in its radical iff dim phi_a(S) = dim S - 1 (then dim Q_a = 5),
otherwise dim Q_a = 4. For a complement Tb (5-dim subspace of U lifting to S8 = S + T):
- a covered by S: no form outside S may have a in its radical <=> psi_a(t) != 0 for every nonzero t in Tb <=> psi_a is
  injective (so bijective) on Tb;
- a uncovered: exactly one nonzero form of S8 has a in its radical <=> dim(Tb n ker psi_a) = 1. Since ker psi_a has
  codimension 4 and Tb dimension 5, the intersection has dimension >= 1 automatically, so the condition is <= 1;
  and when Tb n ker psi_a = <t>, exactly one form of the coset t + S has a in its radical (phi_a is injective on S).
So S8 is APN iff psi_a is injective on Tb at the 60 covered points and dim(Tb n ker psi_a) <= 1 at the 195 others.
No radicals are computed in the search; a coset t is "valid" iff psi_a(t) != 0 at every covered point (equivalent to
the 8 forms of t + S having radicals that avoid the covered points: a form with a 6-dim radical meets them, and two
forms of one coset can't share an uncovered radical point, since their difference lies in S). Cross-check: the number
of valid cosets computed from psi (7,381,632) equals the number computed from radicals by `k3b_explore.cpp`.

## 2. The configurations

**The framing holds, and only one of its two cases occurs.** Four distinct nonzero forms span at least 3 dimensions
(a 2-dim space has only 3 nonzero elements); if dependent they span exactly 3, so there is exactly one linear relation
among them, with 3 or 4 terms (1 or 2 terms would mean a zero form or two equal ones). The 3-term case is impossible:
if A, B have rank 4 and complementary radicals (radicals of S8 are disjoint), then in coordinates V = rad A + rad B,
A = diag(0, a), B = diag(b, 0) with a, b nondegenerate, and A + B = diag(b, a) has rank 8, so it is not the rank-4
third form. Hence A + B + C + D = 0.

**One orbit.** GL(8,2) is transitive on ordered triples of pairwise complementary 4-spaces; normalise
rad A = X = {(x,0)}, rad B = Y = {(0,y)}, rad C = diag = {(x,x)}, with stabiliser {diag(g,g)}. Then A = [[0,0],[0,a]],
B = [[b,0],[0,0]], C = [[c,c],[c,c]] (c(x+y, x'+y'), the pullback of a nondegenerate form along V -> V/diag), and
D = [[b+c, c],[c, a+c]]. With c invertible, rank D = 4 + rank(c - (b+c) c^-1 (a+c)) and
(b+c) c^-1 (a+c) = b c^-1 a + a + b + c, so rank D = 4 iff b c^-1 a = a + b iff **c^-1 = a^-1 + b^-1**. Then
rad D = {(x, a^-1 b x)} meets X, Y and diag in 0 automatically (from c x + (a+c) y = 0 etc.), and A+B, A+C, B+C have
rank 8. So the configurations are the triples (alpha, beta, gamma) = (a^-1, b^-1, c^-1) of nondegenerate alternating
4x4 forms with alpha + beta + gamma = 0, i.e. ordered bases of 2-dim spaces of nondegenerate alternating forms on
F_2^4, under congruence by GL(4,2). Through the Klein correspondence (Alt(4) with the Pfaffian is the O+(6,2) space,
GL(4,2) = A_8) these are the lines missing the Klein quadric, 56 of them, one A_8-orbit (the 3-subsets of 8 points),
and the stabiliser of a line induces all of S_3 on it, so the 336 ordered pairs form one orbit with stabiliser of
order 60 (A_5 = SL(2,4)). Every ordered triple of the four forms of S is such a configuration, so Stab(S) maps onto
S_4 with kernel of order 60: **one GL(8,2)-orbit of S, |Stab(S)| = 1440.**

N = a^-1 b satisfies N^2 + N + 1 = 0 (the pencil alpha + t beta has Pfaffian t^2 + t + 1, and the elementary divisors
of a pencil of alternating forms come in pairs). So the four radicals are four of the five members
{(x, lambda x)}, lambda in {0, 1, omega, omega^2, infinity}, of the regulus of an F_4-structure; the fifth,
E5 = graph(N^2), is a 4-space of uncovered points. The stabiliser of the four radicals has order 4320 = 180 * 24
(centraliser GL(2,4) of N, all 24 orders realised), and three spaces S share those radicals (permuted by the F_4
scalars), hence 1440 = 4320 / 3.

Checks (`k3b_config.cpp`, output `runs/k3b/config.txt`, all passed):
- sums of two rank-4 forms with complementary radicals: 2352 cases, all rank 8;
- over all 28^3 triples (a, b, c) of nondegenerate forms in the normal form: D has rank 4 for exactly 336, all with
  radical complementary to X, Y, diag, all with c^-1 = a^-1 + b^-1, rad D = graph(a^-1 b), N^2 + N + 1 = 0; the
  ordered pairs (alpha, beta) of nondegenerate forms with nondegenerate sum number 336;
- under diag(g, g), g in GL(4,2) (20160 elements, enumerated): the orbit of one triple has 336 elements, stabiliser 60,
  Burnside count over the 336 = 20160/20160 = 1 orbit;
- Stab(S) built explicitly (for each of the 24 orders of (A,B,C), all h with h*A, h*B, h*C the reordered forms):
  1440 elements, closed under composition, every element maps S onto S, each of the 24 permutations realised by
  exactly 60; built a second, independent way (`general_stab`, normalising both triples) with the same 1440;
  orbits on points 60 + 180 + 15 (the covered points, the rest, E5);
- Kurz, Table 9.3 (r = 4): 3 non-isomorphic point sets covered by 4 pairwise disjoint solids in PG(7,2). Sets of four
  pairwise complementary 4-spaces correspond to N in GL(4,2) with N, N + 1 invertible (5824 of them), up to
  conjugacy and the 24 reorderings (cross-ratio changes): 3 classes, {x^2+x+1}, {(x^2+x+1)^2},
  {x^4+x+1, x^4+x^3+1, x^4+x^3+x^2+x+1} (112, 1680 and 4032 of the 5824; set stabilisers 4320, 288, 120). Their unions
  are pairwise non-isomorphic (outside points by the dimension of the span of their 6 secant lines: 15 x 4 + 180 x 7,
  3 x 4 + 48 x 6 + 144 x 7, 60 x 6 + 135 x 7), so my 3 classes are Kurz's 3. Ours is the x^2 + x + 1 class.
  (Continuation: the last two profiles were in the other order, which paired them with the wrong classes;
  `config.txt` gives 3 x 4 + 48 x 6 + 144 x 7 for (x^2+x+1)^2. The argument only needs them distinct.)

**Known functions.** `k3b_known.cpp` on `runs/a/seeds-known-rare.txt`: all 521 tables are quadratic and APN (by
direct evaluation); 26 have four rank-4 components, with 26 distinct values of my invariant (differential and
extended Walsh spectra of the ortho-derivative), so 26 EA classes; in all 26 the four rank-4 forms are linearly
independent and their radicals pairwise complementary. Rowen's statement checks out.

## 3. Method

Base S of section 2 (forms in `k3b_config.h`), psi formulation of section 1; all 2^25 cosets enumerated (Gray code),
the 7,381,632 valid ones kept with their psi rows (~1.9 GB). Tb is built one vector at a time.
- **Why the pieces are sound.** (i) *Masks.* At a node Tb_k, M_a = psi_a(Tb_k) for every point (a 32-bit membership
  mask, updated by M' = M | (M xor psi_a(t)) when t is added); an uncovered point is *closed* when Tb_k covers it.
  A candidate t is compatible with Tb_k iff Tb_k + <t> still satisfies section 1's conditions: psi_a(t) not in M_a at
  every closed point (covered by S or by Tb_k). At covered points this is "every coset of t + Tb_k valid", which the
  search reads off a bitmap of valid cosets (within the key bound, below); at closed uncovered points it is the mask
  test. Open uncovered points need nothing yet. (ii) *Items.* For covered a, psi_a is a bijection from the final Tb to
  Q_a, so each coset v + M_a (v not in M_a) of Q_a is hit by exactly one class of Tb / Tb_k; branching over the
  compatible classes that hit it is complete, and distinct branches give distinct Tb_{k+1}. (iii) *Classes.* Candidates
  are kept one per class of U / Tb_k (its smallest coset index): the child is the same for any member, a class hits
  v + M_a iff any member does, and covers an open point iff psi_a(member) lies in M_a. When classes c and c + t merge
  in the child, the smaller representative survives. (iv) *Early death.* A child Tb_k + <t> is dropped if one of the
  parent's 8 hardest items, not hit by the child's own class, has no candidate class compatible with the child: every
  class of the child hitting that item is a merge of two parent classes, one of which hits it, so the child would have
  a zero count. It only saves work: with early death switched off (`--noearly`) the node counts are identical
  (section 4). (v) *Level 1 filter.* If c is compatible with Tb_1 + <t2> then its partner class c + t2 is compatible
  with Tb_1, so it is one of the level-1 candidates; the level-1 -> 2 filter tests that first (a bitmap of level-1
  representatives), then the masks.
- **First level: canonical by a maximal invariant, over the full Stab(S).** key(t) = (number of uncovered points the
  coset t covers, index of its Stab(S)-orbit), invariant under Stab(S). Level-1 nodes: one per Stab(S)-orbit of valid
  cosets (5946); the node of representative r searches the solutions containing r all of whose 31 cosets have
  key <= key(r). Completeness: a solution has a coset t* of maximal key; h in Stab(S) with h*t* = r moves the solution
  into r's subtree (keys are invariant). Solutions with several maximal cosets are found more than once, which is fine.
- **Deeper levels: exact cover on the covered-point items, not on points.** At a node Tb_k, for each covered point a
  the classes of Q_a outside psi_a(Tb_k) must each be hit by exactly one new coset (psi_a is a bijection on Tb). Branch
  on the item (a, class) with the fewest compatible candidate classes; uncovered points only prune (a point covered by
  Tb_k may not be covered again; an open point must keep a candidate that covers it).
- Candidates are kept one per class of U / Tb_k, with their psi rows; compatibility with a child Tb_k + <t> is: all
  cosets of the merged class valid (bitmap) and within the key bound, and no closed uncovered point hit (masks of
  psi_a(Tb_{k+1})). Children are first tested against the 8 hardest items of the parent (early death).
- How it differs from A (as described in the brief): no radicals and no point exact cover; the first level is all valid
  cosets up to the full stabiliser with a max-key canonicity, not the cosets covering one point; branching items are
  the covered points' classes of Q_a, which A doesn't have; symmetry derived independently (section 2).
- **Why not the brief's (a)-(c)** (continuation). In its report to Rowen the first agent gave sizes as its reason for
  leaving (a) and (b): about 10^11-10^13 matrix codes C for (a), and about 10^14 nodes by dimension 6 for (b). Nothing
  on disk records how they were obtained: no code, output or note about either in `apn/k3b_*`, `runs/k3b/` or the
  history of B's files, and no scratch files from the first agent's session remain. So they are its estimates as
  reported, not traced; nothing on disk concerns (c) either. What the files do record is the sizing of the route taken,
  before it was committed to: `k3b_explore.cpp` and `k3b_counts.cpp` (valid cosets, their covers, candidates per item at
  the root) and timed sample level-1 nodes (`runs/k3b/prof*.txt`, `cmp2-*.txt`); the first agent put the whole run at
  about 40 thread-hours, well inside the brief's budget (it took about 56, section 5).

## 4. Controls

The controls run the same program (`k3b_b lut ...`) with the base taken from a known function's own rank-4 forms
(table 444 of `seeds-known-rare.txt`, one of the 26 with four rank-4 components): the same setup (psi, valid cosets,
`general_stab`, orbits and keys), the same first level and the same search; only the base differs. Stages of the
search: (1) setup and the max-key first level; (2) the level-1 candidate list; (3) item choice and branching; (4) early
death of children; (5) the child filter at level 1 (C_1-membership bitmap, prefetched rows) and (6) at levels >= 2
(allowed-bitmap over the half-span, masks); (7) the leaf (a full Tb) and the from-scratch check (radicals partition
V \ 0, the lookup table built from the forms is APN by direct evaluation, ranks, invariant, and whether the S8 is the
known one up to Stab(base)).

- **C4, unguided, complete** (`runs/k3b/c4-444-full.txt`): base = the four independent rank-4 forms of table 444
  (4-dim; 63 covered points, since their span holds a rank-6 form; Stab(base) of order 36; 782,956 valid cosets in
  23,568 orbits). Every level-1 orbit run, 61.5 s. Five solutions, all verified APN from scratch with ranks
  [8^186, 6^65, 4^4], four distinct invariants, matching tables 444 (reported as the known S8 up to Stab(base)), 452,
  455 and 456: other known functions whose S8 contains the same four rank-4 forms. Path of the known one: level 1
  (orbit of its max-key coset, cover 24), 199 level-2 children (180 killed early), one level-3 node, the leaf. Stages
  1-7 all reached, at depth 4 (the real search has depth 5; levels >= 2 run the same code).
- **No reduction, C4** (`runs/k3b/c4-444-all.txt`): every one of the 12 members of the known max-key orbit run as its
  own level-1 node: 12 of 12 find exactly one solution, each the known S8 up to Stab(base).
- **C3, guided to the known orbit** (`runs/k3b/c3-444-known.txt`): base = three of the four rank-4 forms (3-dim, the
  real search's dimensions: Tb of dim 5, depth 5; 45 covered points, Stab of order 4320, 10,528,928 valid cosets in
  3177 orbits); the level-1 node of the known S8's max-key orbit (cover 21), unguided below level 1. 376 s on one
  thread; nodes by level 1 / 35,089 / 9,012,326 / 5,366 / 80 (early deaths 0 / 8,998,176 / 4,582 / 0); 80 leaves, all
  verified APN from scratch, 2 of them the known S8 up to Stab(base). Their invariants give 35 classes, every one a
  known table: 31 with three rank-4 components (ranks [8^182, 6^70, 4^3]) and 444, 452, 463, 465 with four. Stages
  1-7 all reached at the real search's depth (levels 2, 3, 4 and 5 entered; children killed early at levels 3 and 4).
  The full C3 run (3177 first-level nodes, this one taking 6 minutes) is beyond what a control should cost here, so the
  unguided complete control is C4.
- **C3, second table, guided** (`runs/k3b/c3-459-known.txt`): table 459, base = three of its rank-4 forms (48 covered
  points, Stab of order 12, 9,498,228 valid cosets in 795,903 orbits), the known S8's max-key orbit (cover 21): 245 s;
  nodes 1 / 21,930 / 5,289,748 / 3,192 / 20; 20 leaves, all APN from scratch, 4 of them the known S8 up to Stab(base).
- **No early death** (`--noearly`, `runs/k3b/noearly-*.txt`): real level-1 nodes 3000, 3001, 4200, 4201 and 6 (which
  reaches level 4: 1 / 15,553 / 902,142 / 378 / 0) give the same node counts at every level with the early-death tests
  switched off. The reference implementation agrees on node 6 as well (`runs/k3b/ref-6.txt`: 1 / 15,553 / 902,142 /
  378 / 0, 377 s against 67 s), so the comparison covers the level >= 2 filter down to level 4. Against the finished
  run's line for node 6 (continuation): the coset (001a392), cover 30, orbit 977, the 537,178 level-1 candidates, the
  node counts and the absence of solutions are the same in the run, the reference and `--noearly`; only the early
  deaths differ (levels 3 and 4: 898,466 and 340 in the run, 793,701 and 216 in the reference, none with `--noearly`),
  as they should (Reference implementation, below).
- **No reduction, real search** (`runs/k3b/real-all-0012478.txt`): all 1440 members of the orbit of coset 0012478
  (cover 6) run as their own level-1 nodes: every one gives nodes 1 / 119 / 0 / 0 / 0 and no solution, as its
  representative does in the real run.
- **All known lists** (`k3b_scan.cpp`, `runs/k3b/scan-known.txt`): `apn_8bit.txt` (12,921), `blp22_8bit.txt`
  (6,368), `yuperrin_qam.txt` (5,412), `yuwangli_qam.txt` (8,180) and `new_apns.txt` (3,775,599 tables, at most 3
  rank-4 components, 63 with 3): the only tables with four or more rank-4 components are 26 in `apn_8bit.txt`, with the
  26 invariants of the seed tables 444-468 and 475; none has dependent rank-4 forms. So no known function lies in this
  case, and the nearest situations with solutions are the controls above.
- **A bug the controls caught.** The first fast version kept a per-level table (`canon`) in a shared member array; the
  recursion overwrote it, so later siblings' early-death tests used wrong data and over-pruned. Both known-orbit
  controls (C3 and C4) then found nothing, and the node counts disagreed with the reference implementation on large
  level-1 nodes. Fixed (the table is per level); see the next item.
- **Reference implementation** (`--ref`: every element of every class kept, direct psi comparisons, no class
  representatives, no C_1-membership bitmap): identical node counts at every level on real level-1 nodes 2000, 2001,
  3000, 3001, 4200, 4201 (e.g. node 2000: 1 / 15,004 / 1,292,854 / 0 / 0 both ways; 44.7 s against 196.9 s,
  `cmp2-b-2000.txt` and `cmp2-ref-2000.txt`). (Continuation: the reference's time here read 212.9 s, which is node
  2000 in `prof-2000.txt`, an earlier build of the search, not the reference. Only node counts are compared; early
  deaths differ by design: the reference takes its 8 hardest items among single elements of Q_a, and each class of
  Q_a / M_a gives |M_a| such items with the same count, so its test usually spans fewer distinct classes and spares
  children that then die at a zero count of their own.)
- **Binaries** (continuation). The real run's `runs/bin/k3b_run.exe` was built at 04:00:50 from `k3b_b.cpp` as
  committed in 2418025. The `cmp2` comparisons ran on `runs/bin/k3b_b.exe` of 03:54 (named in `k3b_cmp.cmd`), and so,
  by the files' times, did C4 and C3 on table 444: they started between 03:54 and 03:58, before any later build (the
  first, at 03:59, is the profiling one, whose extra fields they lack). From 70a14d7 to 2418025, `k3b_b.cpp` gained
  only the order in which the early test tries the hard items (the one that killed the last child goes first; the
  verdict doesn't depend on the order), `--noearly` and profiling hooks; and on the six `cmp2` nodes the 03:54 build
  gives the real run's node and early-death counts exactly.

## 5. Results

The real run: base S (section 2), 7,381,632 valid cosets, 5946 Stab(S)-orbits of them (by cover size 0:85 3:429
6:1142 9:1752 12:1455 15:758 18:233 21:71 24:14 30:1 33:4 36:1 45:1), every orbit a level-1 node. The rest of this
section is the continuation's.

**Complete, no solution.** `python apn/k3b_tally.py 5946 runs/k3b/real-2-0.txt runs/k3b/real-2-1.txt` prints

    files 2, DONE in 2; level-1 node count in headers [5946]
    indices seen 5946 of 5946; missing 0 []; out of range 0
    nodes by level [5946, 58328705, 5110351415, 383, 0]; solutions 0; SOL lines 0
    COMPLETE

and exits 0. Each file holds one run (one header, nothing resumed), and the two files' own `# this run` totals add up
to the tally's.

**Nodes by level**, 1 to 5: 5946 / 58,328,705 / 5,110,351,415 / 383 / 0; early deaths, levels 2 to 5: 1,104,084 /
5,110,285,768 / 345 / 0. A level's count includes the children the early test killed, so 57,224,621 level-2, 65,647
level-3 and 38 level-4 nodes were built and expanded, and none of the 38 had a child: no node reached level 5, a full
Tb. Level 4 was reached from four level-1 nodes: 6 (cover 30; 378 of the 383), 86 (cover 21; 2), 309 and 319 (cover
18; 1 and 2). By the cover of the level-1 coset (thread-hours with the pauses removed, see Cost):

| cover | level-1 nodes | level 2 | level 3 | level 4 | thread-hours | longest node |
|---|---|---|---|---|---|---|
| 45 | 1 | 7,804 | 163,502 | 0 | 0.00 | 8 s |
| 36 | 1 | 10,588 | 384,928 | 0 | 0.01 | 42 s |
| 33 | 4 | 47,047 | 2,074,507 | 0 | 0.05 | 57 s |
| 30 | 1 | 15,553 | 902,142 | 378 | 0.02 | 67 s |
| 24 | 14 | 218,141 | 15,981,554 | 0 | 0.35 | 122 s |
| 21 | 71 | 1,213,211 | 107,645,870 | 2 | 1.66 | 142 s |
| 18 | 233 | 4,290,668 | 461,862,543 | 3 | 6.04 | 139 s |
| 15 | 758 | 14,424,415 | 1,751,007,283 | 0 | 21.14 | 170 s |
| 12 | 1,455 | 23,026,669 | 2,293,052,967 | 0 | 19.40 | 154 s |
| 9 | 1,752 | 13,815,073 | 477,275,991 | 0 | 7.12 | 50 s |
| 6 | 1,142 | 1,221,706 | 128 | 0 | 0.04 | 1 s |
| 3 | 429 | 37,830 | 0 | 0 | 0.00 | 0 s |
| 0 | 85 | 0 | 0 | 0 | 0.00 | 0 s |

**Cost.** The `R` lines' per-node times sum to 62.6 thread-hours. They are wall time on one thread, and the share
runner paused both jobs twice (07:05:04-07:19:22 and 07:20:11-07:31:04, holds for the machine's other users; 25 min 11 s), which went into
the 32 nodes then running, 16 per pause (their times stand about 858 s and 653 s above their neighbours'). Without the
pauses, 55.8 thread-hours, against the first agent's estimate of about 40; that is still an upper bound on CPU time,
since after 07:19 the jobs had the E-cores only, at most 45% CPU. Wall time: both jobs started at 04:01:10 and ended at
07:55:20 and 07:57:00 (`runner.py log` of the two jobs; the files' own totals are 14,048.1 s and 14,148.0 s), so about
3.5 hours of running on 16 threads. Covers 15, 12 and 9 took 47.7 of the 55.8 thread-hours.

## 6. Verdict

**No quadratic APN function on F_2^8 has four rank-4 components with linearly dependent forms.** Search B is complete
and finds no 8-dim space of alternating forms containing S whose radicals partition V \ 0 (section 5). This rests on
section 2 (a linear relation among the four forms has four terms, and their span is one GL(8,2)-orbit, that of S), on
the reductions of section 3 (the max-key first level up to Stab(S), branching on items, class representatives, the
early test) and on the controls of section 4, which find known functions by the same path in the nearest cases that
have them. It doesn't use the rank distribution of section 1 or the bound of four rank-4 components: valid cosets may
hold further rank-4 forms (`explore.txt`), so a space with more would have been found too. Reached without A's
material; the comparison with search A is Rowen's. (Continuation, 2026-11-24.)

## 7. For a reviewer (continuation)

- The early test of section 3 (iv) settled all but 65,647 of the 5.1 billion level-3 nodes, so its soundness carries
  most of the result. Section 3 argues it; with it switched off, five real level-1 nodes give the same node counts
  (6, 3000, 3001, 4200, 4201), and the reference agrees on seven (adding 2000 and 2001). Of these only node 6 reaches
  level 4. Cheap further checks: `--noearly` or `--ref` on the other three nodes that reach level 4 (86, 309, 319;
  a minute or two each in the run, a few times that with either option), and `--ref` on a node of cover 15 or 21,
  covers no comparison includes; e.g. `runs\bin\k3b_run.exe real --from 86 --sample 1 --threads 1 --noearly --out
  runs\k3b\noearly-86.txt`, through the share runner.
- Stages: nothing in the real run passed level 4, so the leaf and the from-scratch check of a solution ran only in the
  controls (C3 at the real depth, C4). The no-reduction control on the real base (the orbit of 0012478) ends at level 2;
  C4's (the 12 members of the known orbit) reaches the leaves.
- The continuation corrected two numbers (section 2's secant profiles, section 4's reference time), worked out which
  build the controls ran on (section 4), and found the sizes given for the brief's (a) and (b) untraced (section 3).
  It didn't re-derive the mathematics of sections 1 to 3; where it read the code against section 3's description
  (`k3b_b.cpp`, `k3b_engine.h`), they agree.

## 8. Independence note

Read in `apn/`: the brief, `sixteen-check.md` section 1, `README.md`'s "The question", `build.cmd`, my own files.
Seen without reading: file names in `apn/` and `runs/` (including search A's `r4k3*` files) from directory listings;
the brief file's header line naming "r4-classify.md's 'The skipped orbit'" (singular), which I read before deriving
the configuration (my count of one orbit comes from section 2's derivation and checks, not from it); Rowen's job names
in `runner.py status` (k3-orbit, k3-validate, k3-plan, k3-sbasis, k3-sat-try). Used from `runs/`: `runs/a/seeds-known-
rare.txt`, `runs/papers/2112.11763.txt` (Kurz). Git log: only for my own files.

Continuation (2026-11-24): read its brief from Rowen, this file, `k3-check-brief.md`, B's code (`k3b_b.cpp`,
`k3b_engine.h`, `k3b_tally.py`, `k3b_counts.cpp`, `k3b_explore.cpp`, `k3b_bp.cpp` and the two .cmd files in full; part 5
of `k3b_config.cpp`, the head of `k3b_search.cpp`), B's outputs in `runs/k3b/`, the times of `runs/bin/`'s k3b files,
`runner.py status` (which lists Rowen's jobs too) and the logs of B's own jobs, and the history of B's own files. Not
opened: `r4-classify.md`, `r4k3*`, `runs/check5/`, `runs/k3side/`. Seen by accident: its first command listed the
repo's last ten commit subjects, which the brief had ruled out. Two of them are Rowen's on this case and say that
search A agrees with B's configuration (one orbit, stabiliser 1440, 7,381,632 valid cosets) and that A's tasks by cover
equal B's level-1 orbits by cover. They were seen after B's run had finished, and nothing here uses them. Also seen:
file names in this machine's session scratch folders, while looking for the first agent's sizing files (none there;
nothing opened).

## 9. State

Finished (continuation, 2026-11-24); nothing is pending.
- **What ran.** Two share-runner jobs, `k3b-real-0` and `k3b-real-1` (ids `20261124-040109-k3b-real-<i>`), each
  `apn\k3b_run.cmd 2 <i> 8`: slice i of 2 on 8 threads, binary `runs\bin\k3b_run.exe`, a frozen build of `k3b_b.cpp` at
  commit 2418025 (the file hasn't changed since). Both ran from 04:01:10 to 07:55:20 and 07:57:00 ET on 2026-11-24 with
  two pauses (section 5, Cost) and exit 0; neither was evicted or resumed. Level-1 nodes are ordered by key, largest
  first, and dealt to the slices by index mod 2.
- **Outputs.** `runs/k3b/real-2-0.txt` and `runs/k3b/real-2-1.txt` (not in git; sha256 beginning 71e1fb5bf58e5242 and
  93578b29ce5bcec2). Each has the setup's checks as `#` lines, one `R` line per level-1 node (index, coset, cover,
  orbit, level-1 candidates counted as cosets, nodes at levels 1-5 including those killed early, early deaths at levels
  2-5, solutions, wall-clock ms on one thread with pauses included), the slice's `# this run` totals and
  `DONE slice i of 2`. A solution would have had a `SOL` line with its from-scratch check; there are none.
- **To re-check:** `python apn/k3b_tally.py 5946 runs/k3b/real-2-0.txt runs/k3b/real-2-1.txt` prints COMPLETE (every
  index 0..5945 present once or identically twice, both files DONE, header count 5946), lists any SOL lines and exits 0
  only then; its output is in section 5.
- **To run it again:** move the two outputs aside (an output that ends in DONE makes the program stop at once), then
  submit each slice (PowerShell:
  `python tools\share\runner.py submit --name k3b-real-<i> --kind cpu --mem 6000 -- cmd /c "apn\k3b_run.cmd 2 <i> 8"`);
  about 3.5 hours of running on a shared box, as here. A killed job resumes when resubmitted, skipping finished
  level-1 nodes.
