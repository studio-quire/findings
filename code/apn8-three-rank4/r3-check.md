# Search B: quadratic APN functions on F_2^8 with exactly three rank-4 components

Subagent (Claude Opus 5.5), 2026-11-26, for Rowen: the independent second search for this case. Written without
reading search A's code, data or notes (section 8). Files: `r3b_conf.h`, `r3b_config.cpp` (the configurations S),
`r3b_classes.h` (their representatives), `r3b_space.h` (the coset space, psi maps, valid cosets, restrictions),
`r3b_explore.cpp` and `r3b_probe.cpp` (sizing, not part of the result), `r3b_extract.py` and `r3b_scan.cpp` (the
known lists), `r3b_known.h` / `r3b_known.cpp` (known functions moved onto the representatives, canonical forms),
`r3b_keys.h` (max-key first level), `r3b_first.h` (item / uncovered-point first levels), `r3b_plan.h` (the first
level of each class), `r3b_engine.h` (the search below the first level, fast and reference implementations),
`r3b_search.cpp` (the run), `r3b_control.cpp` (controls), `r3b_test.cpp` (engine checks and timings),
`r3b_tally.py` (reads the run's outputs). `r3b_*.cpp` build with `apn\build.cmd`. Outputs in `runs/r3b/` (not in
git). Uses `k3b_core.h` (forms as rows, radicals, pullback) from the earlier checker of the dependent-four case.
Status: see section 9.

## 1. Setup, as verified

S8 is the 8-dim space of component forms of a quadratic F; F is APN iff every a != 0 lies in the radical of exactly
one nonzero form of S8 (sixteen-check.md section 1; re-derived: for a != 0 the map S8 -> V*, B -> B(a, .) has image
in a^perp, 7-dim, and APN says the derivative's linear part has kernel {0, a}, i.e. the image is all of a^perp, i.e.
the kernel {B : a in rad B} is one line). Equivalently, no 2-dim subspace of V is totally isotropic for every form of
S8. Any 8-dim space of alternating forms is the S8 of a quadratic F; EA classes of quadratic APN functions are the
GL(8,2)-orbits of their S8 (Yoshiara for EA = CCZ; two quadratic functions with the same S8 differ by an output
isomorphism and an affine map).

Three rank-4 forms A, B, C of an APN S8 have pairwise disjoint radicals (each point lies in one radical), and two
disjoint 4-spaces of an 8-space are complementary. In coordinates V = rad A + rad B, A = diag(0, a) and B = diag(b, 0)
with a, b nondegenerate, so A + B = diag(b, a) has rank 8: C is not A + B, the three are independent, and they span a
3-dim S whose other four forms are A+B, A+C, B+C (rank 8, the same argument) and D = A+B+C. With exactly three rank-4
components D is not of rank 4. (The rank distribution is then forced, [8^182, 6^70, 4^3]; nothing below uses it, and
the search would find S8 with more rank-4 forms too.)

The search works in U = Alt(8)/S (25-dim): S8 = S + T for a 5-dim subspace T of U. For a point p, phi_p(F) = F(p, .)
and Q_p = p^perp / phi_p(S); psi_p : U -> Q_p is well defined. A point is covered (lies in the radical of a nonzero
form of S) iff dim phi_p(S) = 2, and then dim Q_p = 5; otherwise dim Q_p = 4. Then (r3b_space.h; the same
formulation as the earlier checker's k3-check.md section 1, re-derived):
- covered p: no form outside S may hold p in its radical iff psi_p(t) != 0 for every nonzero t in T iff psi_p is
  injective (so bijective) on T;
- uncovered p: exactly one nonzero form of S8 holds p iff dim(T n ker psi_p) = 1 (when T n ker psi_p = <t>, exactly
  one form of the coset t + S holds p, since phi_p is injective on S).
Call a coset t valid if psi_p(t) != 0 at every covered p (all 8 forms of t + S have radicals avoiding the covered
points), and call C(t) = {uncovered p : psi_p(t) = 0} its cover set (the uncovered points in the radicals of its
forms). **S + T is APN iff the 31 nonzero elements of T are valid and their cover sets partition the uncovered
points** (dim(T n ker psi_p) = 1 says exactly one nonzero element covers p). The covered points are 45, or 48 when D
has rank 6 (its radical is covered too).

## 2. The configurations

**Normal form.** GL(8,2) is transitive on ordered triples of pairwise complementary 4-spaces (V = R1 + R2, the third
is the graph of an isomorphism R1 -> R2; choose bases accordingly), and the stabiliser of (X, Y, Z) =
(low nibble, high nibble, diagonal {(x,x)}) is {diag(g,g)}. A form with radical exactly X is (0, 0, a) in block form
(P, M, Q), one with radical Y is (b, 0, 0), one with radical Z is the pullback c(x+y, x'+y') = (c, c, c), with a, b, c
nondegenerate 4x4 alternating forms (28 each). So S is a triple (a, b, c), and the group preserving {X, Y, Z} is
H = {diag(g,g)} x S_3 (order 120960), acting by simultaneous congruence and by permuting the entries (checked on all
21952 triples by pulling back the 8x8 forms and reading the triple off again).

**Classes** (`r3b_config.cpp`, output `runs/r3b/config.txt`). H has 8 orbits on triples; for each, the stabiliser
computed over all of H times the orbit size is 120960; Stab(S) computed again from 8x8 pullbacks (all h in H with
h*S = S; every element of Stab(S) permutes S's three rank-4 forms, hence their radicals, hence lies in H) has the
same order and is closed under composition. Two S are GL(8,2)-equivalent iff their triples are H-equivalent (an
equivalence moves the radicals; follow it by the map back to (X, Y, Z)). One orbit is the dependent-four case (D of rank 4,
exactly when a + b + c = 0: checked on all 21952 triples); in the two orbits where D has rank 6 its radical meets no
rank-4 radical. So **seven classes of S**:

| class | (a,b,c) | relations | D | covered | \|Stab(S)\| | valid cosets |
|---|---|---|---|---|---|---|
| 0 eee | 0c,0c,0c | a = b = c | 8 | 45 | 4320 | 10,528,928 |
| 1 eef-adj | 0c,0c,16 | a = b, a+c nondegenerate | 8 | 45 | 120 | 10,206,928 |
| 2 eef-dis | 0c,0c,0d | a = b, a+c rank 2 | 8 | 45 | 96 | 10,270,408 |
| 3 star | 0c,16,1b | pairwise sums nondeg., a+b+c rank 2 | 6 | 48 | 72 | 9,456,476 |
| 4 3K2 | 0c,0d,0e | pairwise sums rank 2, a+b+c nondeg. | 8 | 45 | 48 | 10,138,564 |
| 5 P4 | 0c,0d,16 | a+b rank 2, a+c, b+c nondeg. | 8 | 45 | 24 | 10,073,800 |
| 6 P3+K2 | 0c,0d,21 | a+b, a+c rank 2, b+c nondeg. | 6 | 48 | 12 | 9,498,228 |

A check from outside: GL(4,2) = A_8 acts on the 28 nondegenerate forms as on the 2-subsets of 8 points (the Klein
quadric picture), so a triple is a multigraph of three edges on 8 vertices; the 8 orbits are the 8 such graphs
(eee, eef with f adjacent or disjoint, triangle, star, path of three, path of two plus an edge, three disjoint
edges), each with 2 isolated vertices so no S_8-orbit splits under A_8, and the stabiliser orders above are those of
the graphs (e.g. P3+K2: (1 3)^i (4 5)^j Sym{6,7,8} with even sign, 12). The triangle is a + b + c = 0. Class 0's
numbers agree with the earlier checker's control on table 444's three rank-4 forms (k3-check.md section 4: Stab of
order 4320, 10,528,928 valid cosets in 3177 orbits); mine were computed with my own code.

Valid cosets were checked against radicals (all 8 forms of the coset) on 20000 random cosets per class, psi tables
against psi from the forms, cover sets against radicals (`r3b_explore`, all agree), and Stab(S) maps valid cosets to
valid ones.

**Known functions** (`r3b_scan.cpp`, `r3b_known.cpp`; `runs/r3b/scan-known.log`, `known.log`, `known-keys.txt`).
Scanned: `apn_8bit.txt` (12,921 tables), `blp22_8bit.txt` (6,368), `yuperrin_qam.txt` (5,412), `yuwangli_qam.txt`
(8,180), `new_apns.txt` (3,775,599), the 22 polynomials and 10 Weng-Tan-Gong tables of sboxU's `eightBitAPN`
(evaluated over F_2[g]/(g^8+g^4+g^3+g^2+1)), and every row of the BGP database (3,812,324, read from its 224-bit
representation: bit 28k+m = coefficient of the m-th monomial x_i x_j, i<j lexicographic, in output coordinate k;
the forms from the coefficients and from the rebuilt lookup table agree on every row). Tables with three rank-4
components: 146 in apn_8bit, 63 in new_apns, 209 in BGP, none elsewhere; with four: 26 in apn_8bit and 26 in BGP;
none with five or more; all APN by direct evaluation. Each was moved onto its class representative (radicals to
X, Y, Z, then an element of H), checked again from scratch there, and given a canonical form: the smallest reduced
echelon basis of g T over g in Stab(S_rep). Two S8 with exactly three rank-4 forms are EA-equivalent iff their S
have the same class and their T the same canonical form (an equivalence maps the rank-4 forms to the rank-4 forms,
so S to S, so after both are moved onto S_rep it lies in Stab(S_rep)). Result: **209 classes with three rank-4
components**, the 146 of apn_8bit and the 63 of new_apns, each also in BGP, by class of S: 139, 6, 8, 5, 12, 22, 17.
Every class of S holds known functions, so every class has positive controls. The 52 four-rank-4 tables give 26 classes
(identical sets of four (class, key) pairs); their triples lie in classes 0, 1, 2, 3 and 6.

## 3. Lemmas (r3b_engine.h, r3b_keys.h, r3b_first.h)

All for a fixed representative S; G = Stab(S) acts on U by pullback and maps solutions to solutions.

**Items (the signature property).** At a node T_k (a subspace of some solution's T), call p closed if it is covered,
or uncovered with T_k n ker psi_p of dim 1. For every solution T containing T_k and every closed p, the induced map
T/T_k -> Q_p / psi_p(T_k) is a bijection. Proof: covered p: psi_p is a bijection T -> Q_p (dims 5 and 5), so it
induces a bijection of the quotients. Uncovered closed p: T n ker psi_p = T_k n ker psi_p (one line, inside T_k), so
psi_p(T) has dim 4 = dim Q_p and psi_p(T_k) has dim k-1; T/T_k -> Q_p/psi_p(T_k) is onto, between spaces of dim 5-k.
So each nonzero class of Q_p / psi_p(T_k) (an item) is hit by exactly one class of T/T_k; branching over the classes
compatible with T_k that hit one item is complete, and distinct branches give distinct T_{k+1}. (Search A uses this
property at a point of a rank-4 radical, per the brief; derived here independently.)

**Compatibility.** A class x of U/T_k gives a node T_k + <x> again satisfying every condition at the points closed so
far iff psi_p(x) is outside psi_p(T_k) at every closed p. In cover-set terms: all elements of x + T_k are valid and
the cover set of x's class (the union of its elements' cover sets) is disjoint from the points T_k closes. Proof: the
new nonzero elements of T_k + <x> are x + T_k. At a covered p they must avoid ker psi_p, i.e. psi_p(x + t) != 0 for
all t in T_k, i.e. psi_p(x) is not in psi_p(T_k). At an uncovered p closed by T_k, p is already covered once, so none
of them may cover it: the same condition. At an open p, x + T_k may cover p at most once, and it does: if psi_p(x) =
psi_p(t) for some t in T_k then for that t only, as psi_p is injective on T_k there. So nothing is required.

**Level structure at one point.** The engine works at the point P1 of the smallest level-1 item (a covered point, or
an uncovered point closed by t1). There the level-1 classes are F_2^4 (Q_P1 / <psi_P1(t1)> if covered, Q_P1 if t1
closes it), the level-2 items for a child u in class h1 are the classes of F_2^4/<h1>, i.e. the 7 pairs {w, w+h1},
and the level-3 items for a further child v in pair b are the 3 classes of F_2^4/<h1, b>, i.e. matchings of the 6
remaining pairs {a, a+b}. A pair's compatible classes at <t1, u> are the x in level-1 class w with x + u in L1 (in
class w + h1) whose class closes none of the points u closes; a matching's at <t1, u, v> are the x of one side with
x + v in the other side's list whose class closes none of the points v closes. (x + <t1, u> = {x, x+t1, x+u,
x+u+t1}: membership of x and x+u in L1 covers validity at covered points and the points t1 closes.)

**Closing as disjointness.** For p open at T_k, x's class closes p iff psi_p(x) lies in psi_p(T_k); x is compatible at
the points v closes iff the points x's class closes are disjoint from the points v's class closes. The fast level 3
uses this: for each open point a bitset of the members of A whose class closes it, and a child's candidates are the
members outside the union over the points it closes.

**Completion.** At T_4 (consistent), y completes it to a solution iff omega_p(psi_p(y)) = 1 at every closed point p,
omega_p the nonzero functional on Q_p vanishing on psi_p(T_4) (a hyperplane: dim 4 of 5 at covered p, 3 of 4 at closed
uncovered p); at an open p, psi_p(T_4) = Q_p already, so y + T_4 meets ker psi_p in exactly one element. The system is
linear in y; T_4 satisfies its homogeneous part; the solutions modulo T_4 are the completions.

**First levels.**
- max key: key(t) = (cover(t), label(t)), label = smallest member of t's G-orbit; both G-invariant, equal keys iff
  same orbit. A solution's element t* of largest key goes to its label r by some g in G, and g T contains r with all
  keys <= key(r): so the nodes are the labels (one per orbit of valid cosets) and node r searches the T containing r
  with every element's key <= key(r) (enforced in L1: both members of every class).
- item (a, v): psi_a is a bijection T -> Q_a, so T has exactly one element with psi_a(t) = v; nodes = orbits of those
  valid t under the item's stabiliser in G (g maps the item (a, v) to (g^-1 a, psi_{g^-1 a}(g t)) for any t with
  psi_a(t) = v; the stabiliser was computed and checked to preserve the set).
- uncovered point p: T has exactly one element covering p; nodes = orbits under Stab(S, p).
- radical restriction R (classes 5 and 6; A's kind): if exactly one nonzero form of S vanishes on R x R (true for Z in
  class 5 and X in class 6: `r3b_explore`), then T has a coset holding a form that vanishes on R x R. Proof: restriction
  to R maps S8 into Alt(R), 6-dim, so its kernel K_R has dim >= 2, and K_R n S is the one form of S vanishing on R, so
  K_R holds a form F outside S, and F + S is a nonzero element of T in N_R = {t : t + S holds a form vanishing on
  R x R}, a subspace of U (t is in N_R iff the restriction of t's forms meets the restrictions of S's: linear).
  Nodes = orbits of the valid cosets of N_R under Stab(S, R) (computed, and checked to preserve N_R). A solution may
  meet N_R in several elements and is then found at several nodes.
Within a node no further canonicity is imposed: every solution containing the node's coset is searched.

## 4. Method

**First level of each class** (`r3b_plan.h`): 0 eee and 1 eef-adj: max key; 2 eef-dis: item (point 44, v 5);
3 star: uncovered point 48; 4 3K2: item (08, 12); 5 P4: **radical restriction on Z**; 6 P3+K2: **radical restriction
on X** (points as bytes, x in the low nibble). Chosen by measured cost (section 6). In classes 0-4 the cheapest first
level of a kind A doesn't use; the items and the point are the ones with the fewest first-level orbits
(`r3b_explore`); max key suits the two most symmetric classes (few orbits, most of them cheap because the key bound
shrinks L1), and in the others its many orbits cost more than an item. In classes 5 and 6 every other kind costs about
twice as much and would take the total to about 1.6 times A's cost, so these two use A's kind on the radical with the
fewest orbits, which is presumably A's own choice too (section 7 says what this shares).

**Engine** (`r3b_engine.h`; the semantics are in its header comment and section 3):
- Level 1: L1 from the valid cosets (max key: only the prefix of the valid cosets sorted by key, and the key of x + t1
  from its cover, read off psi, and on equal cover from the label table). Items are counted at every closed point
  (covered, and uncovered points t1 closes); P1, h1 = the smallest item.
- Coordinates at P1: the class map U -> F_2^4 (psi_P1 reduced modulo psi_P1(t1); linear), class representatives
  alpha_w with t1's pivot bit clear, and a basis kappa of the 20-dim kernel in reduced echelon form, so that a member
  x of class w has coordinate z = pext(x + alpha_w). Each level-1 class is a bitmap over z (2^20 bits).
- Level 2: for a child u (class h1, coordinate z_u), the members x of class w with x + u in L1 are the bits z of
  B[w] with bit z + z_u of B[w + h1]: an AND of two bitmaps, the second shifted by z_u (word index by its high bits,
  bits within words by its low 6, permuted once per group of children sharing them). Counts over 1/8 of the words
  choose the branching pair and the matching (a deterministic estimate, used only to choose); the exact lists of the
  branching pair and of side A apply the points u closes (psi at those points packed into nibbles, from linear
  tables in z).
- Level 3: for each child v, the points its class closes (psi(v) against span(psi(t1), psi(u)) at the points still
  open); candidates are the members of A whose class closes none of them (the complement of a union of per-point
  bitsets over A's members); a candidate x passes if x + v lies in the exact list of A' (tested from the bitmaps and
  the packed closure). The passing x are the children.
- Level 4: the linear system for y, one equation per closed point, eliminated with an early stop at the first
  inconsistent equation; each solution modulo T_4 is checked from scratch (`check_s8`: the radicals of all 255 forms
  partition V \ 0; the lookup table built from the 8 forms has differential uniformity 2 by direct evaluation) and
  written as a SOL line with its canonical key.

**Reference implementation** (`Engine::ref`): the same semantics with every list computed by a full scan (L1 over all
valid cosets, level-2 lists over L1, level-3 lists over A's list) and a direct compatibility test at all 255 points
from the psi vectors (`comp_direct`), keys by direct lookup. It shares with the fast path only the item counting and
choice of P1 at level 1, the coordinates, the definition of the estimates, and level 4 (whose solutions are checked
from scratch anyway).

## 5. Controls

**Positive controls: every known function, through the search's own path** (`r3b_control.cpp`, run by the frozen
`r3b_ctl.exe` at the start of the job, `runs/r3b/control-<class>.txt`). For each K line of `known-keys.txt` (each known
table, from each list that holds it, and for four-rank-4 tables each of its triples' classes): the table's T on the
class representative; its first-level element under the class's plan (the element of largest key; the element
hitting the item; the element covering the point); the node r of that element's orbit and some g of the first level's
group with g t = r; then the engine is run on node r exactly as the search runs it, and the control passes iff g T is
among the solutions reported. A found control has passed every stage: the first level (its node), level 1 (L1 with the
key bound, the item count, P1), level 2 (its child u in the branching item, the estimates, the bitmap AND with the
shift by u, the closure at the points u closes), level 3 (its child v, the disjointness kill, the membership in A'),
level 4 (the linear system) and the from-scratch check. Two further checks per control node:
- **no reduction** (`--noreduce 1`): another member r' = g' r of the node's orbit is run as a node, with the controls
  moved by g'; each must be found again and the number of solutions must be the same.
- **reference on the solution's path** (`--refpath`): for each control, both the fast and the reference
  implementation are run on its node restricted to the one level-2 child its solution passes through; every count
  (L1, level-2 to level-4 nodes and deaths, solutions) must agree and both must find the control.

Results (`runs/r3b/control-<class>.txt`, last line of each; a control entry is one K line, so a class held by two
lists counts twice, and a four-rank-4 table once per triple in the class):

| class | first level | control entries | nodes | found | no-reduction | reference on path |
|---|---|---|---|---|---|---|
| 0 eee | max key | 328 | 18 | 328 | 18 of 18 | 328 of 328 |
| 1 eef-adj | max key | 60 | 14 | 60 | 14 of 14 | 60 of 60 |
| 2 eef-dis | item | 40 | 9 | 40 | 9 of 9 | 40 of 40 |
| 3 star | point | 46 | 17 | 46 | 17 of 17 | 46 of 46 |
| 4 3K2 | item | 24 | 12 | 24 | 12 of 12 | 24 of 24 |
| 5 P4 | radical Z | 44 | 22 | 44 | 22 of 22 | 44 of 44 |
| 6 P3+K2 | radical X | 84 | 23 | 84 | 22 of 22 | 84 of 84 |
| total | | 626 | 115 | 626 | 114 of 114 | 626 of 626 |

(Class 6's no-reduction count is 22 of 23 nodes: one node's orbit under Stab(S, X) has a single member.) Every known
class with three rank-4 components (all 209, in each list that holds it) and every four-rank-4 class through each of
its triples was found from its own first-level node by the search's path, in both implementations on that path.

The reference-on-path comparisons are not small: each covers its child's whole subtree, typically several hundred
level-3 nodes and one to two hundred level-4 nodes, most of them dying, with identical counts in both implementations
(e.g. `REFPATH apn_8bit.txt:12577 child 027695a: fast n3 1209 n4 193 d3 1124 d4 192 sols 1 found 1 | ref` the same).
A first attempt at class 0's controls (`control-0.first-attempt.txt`) found all 328 and agreed on all 328 paths but
failed 12 no-reduction checks on total solution counts (e.g. 140 against 130, every control found in both): max-key
nodes also report some solutions with elements above the key bound, and which of those depends on the branching; the
check now counts the solutions within the bound, which must agree, and does (18 of 18).

**Reference comparisons on random nodes** (`r3b_test --ref`, `runs/r3b/t2.txt` to `t5.txt`): 5 nodes (3 of class 0
by max key, 2 of class 6 by item), the first 4-8 level-2 children each, identical counts at every level in both
implementations, for each engine version; L1 against direct compatibility on 20000 random cosets per test (no
disagreement).

**Smaller checks**: valid cosets, psi and cover sets against radicals (section 2); Stab(S) maps valid cosets to valid
ones; first-level subgroups preserve their sets, orbit sizes divide the subgroup orders and sum to the set; class 0's
setup matches the earlier checker's independent count; every solution of the run is checked from scratch before it is
written. The level-4 code (shared by both implementations) also checks that T_4 is consistent and lies in the
homogeneous solution space (a failure is counted as `bad` and would stop the tally).

## 6. Cost

Measured with `r3b_search --sample k seed --first <kind>` (8 threads, random first-level nodes; `runs/r3b/survey-*.txt`,
R lines with each node's wall time and, from the second survey on, its thread CPU time), on the shared box (another of the machine's users up:
E-cores only, CPU capped at 45%, beside search A's 12 threads). The cost of a node without a key bound depends mainly on
its coset's cover (low cover: few points closed at level 1, a larger L1, more level-2 nodes, longer lists), so the
estimate pools the sampled costs by cover over classes and weighs them by each first level's cover histogram
(`r3b_search --covers`; `runs/r3b/covers.log`). Pooled wall / CPU seconds per node: cover 3: 107 / 60 (4 samples),
6: 73 / 45 (8), 9: 60 / 28 (29), 12: 36 / 18 (12), 15: 27 / 13 (11); cover 0 extrapolated from 3 (no sample; the
cover-0 nodes are under 1% of nodes). Max key was sampled directly (most of its nodes are cheap because of the key
bound).

| class | first level | nodes | wall / CPU thread-hours |
|---|---|---|---|
| 0 eee | max key | 3,177 | 4 / - |
| 1 eef-adj | max key | 87,134 | 183 / - |
| 2 eef-dis | item (44, 5) | 10,201 | 145 / 76 |
| 3 star | uncovered point 48 | 20,190 | 245 / 125 |
| 4 3K2 | item (08, 12) | 18,596 | 270 / 141 |
| 5 P4 | radical Z | 15,238 | 251 / 134 |
| 6 P3+K2 | radical X | 32,735 | 537 / 287 |
| total | | | about 1,650 / 850 |

Alternatives measured or estimated the same way: class 5 by the item (44, 5): 37,810 nodes, 544 / 285 (by the radical
restriction on X or Y about as dear); class 6 by the item (15, 24): 67,020 nodes, 998 / 525 (on Y or Z, 56K nodes,
about as dear; by max key, 792K orbits, roughly 900-1,700 wall); class 1 by the radical restriction (X): 7,185 nodes,
116 / 62; class 1 by an item (11, 18): 38,898 nodes, about 608 wall. With items in classes 5 and 6 (no kind shared
with A anywhere) the total would be about 2,400 wall / 1,260 CPU, 1.6 times A's 1,500 thread-hours (by the brief);
with A's kind there, about 1.1 times. These are estimates from 8-29 samples per cover and carry perhaps +-30%.
Classes 5 and 6 run last; switching them back to the items is one line each in `r3b_plan.h` (section 9).

How the engine got here, on one node (class 0, max key, node 013043d, cover 15, |L1| 626,024; 32,938 level-2 and
about 14 million level-3 nodes; `runs/r3b/t1.txt` to `t5.txt`): one point's classes with one exact matching and the
linear completion, 34.9 s wall; level-2 choices from estimates, 30.5 s; the bitset disjointness kill at level 3,
19.0 s wall / 13.2 s CPU; final version 17.7 s wall / 12.3 s CPU. An earlier design (lists at a second point, exact
lists of all three matchings) did not finish an unrestricted class-0 node in five minutes (`runs/r3b/time3.txt`,
`time4.txt`: about 25 ms per level-2 node).

## 7. How B differs from A, and what they share

From the brief's description of A only; I have not seen A's code or results.
- **Shared idea: the signature property.** Both work in U = Alt(8)/S and use that psi_p is a bijection from T at a
  covered point (A at a point a0 of a rank-4 radical, splitting candidates by its value modulo the first coset's).
  B derives it (sections 1 and 3) and uses it at every closed point, including uncovered points closed by the
  first-level coset.
- **Shared idea: one point's classes below the first level.** A grows T over three classes at a0 with a pair stage
  and completes it; B branches at levels 1-3 on classes at the point P1 of the smallest level-1 item (chosen per node
  among all closed points, so sometimes a point of rad D or an uncovered point), as single classes, then pairs of
  classes, then matchings of pairs, kills children by disjoint cover sets, and completes the last vector by linear
  algebra. If the bijection property were wrong both would share the error; it is a two-line argument (section 1).
- **Shared: the decomposition** (classify S, then search complements in U), which the brief prescribes. B's
  classification of S was computed with its own code.
- **The first level: different in classes 0-4, shared in classes 5 and 6.** A: cosets holding a form that vanishes
  on R x R for a chosen radical R in six classes, the lightest coset (fewest covered points) in the most symmetric.
  B: the heaviest coset by (cover, orbit label) with every other coset at most as heavy in classes 0 and 1, the coset
  hitting one item (a covered point and a value of psi there) in classes 2 and 4, the coset covering one uncovered
  point in class 3; in class 0 both take an extremal coset by cover, from opposite ends (and B breaks ties by orbit
  label). **In classes 5 and 6 B takes A's kind, the radical restriction, on the radical with the fewest orbits (Z,
  X), which is presumably the radical A picked**, because every other first level there would make B cost about 1.6
  times A (section 6). What is shared there is the lemma (two lines, section 3) and the choice of first-level set; the
  orbits, the code and everything below the first level are B's own.
- **Different: all code.** B's only borrowed code is `k3b_core.h` (forms, radicals, pullback) from the earlier checker of
  the dependent-four case.

## 8. Independence note

Read in `apn/`: the brief (as given to me in my prompt), `sixteen-check.md` section 1, `README.md`'s "The
question", `build.cmd`, my own `r3b_*` files, and the earlier checker's `k3-check.md`, `k3b_core.h`, `k3b_known.h`,
`k3b_scan.cpp`, `k3b_config.h`, the head of `k3b_engine.h` (the brief allows them). In `runs/`: `known/`, `bgp-db/`,
my own `r3b/`; `papers/` only listed. Seen without reading: file names in `apn/` and `runs/` from directory listings
(including names of search A's files and folders); `runner.py status`, which lists Rowen's job names (r3a-all,
r3a-calib, r3a-calib2, r3a-resume-test, gguf-sha). Git: my own files' history; once `git log --oneline -1` without a
pathspec, which showed my own latest commit only. Not opened: anything of search A, `findings/`, `notes/`,
`board.json`, `.share/`. Search A's description in the brief (its decomposition, first levels, the signature
property, the pair stage, its cost) is all I know of it.

## 9. State

**Status, 2026-11-26 12:25**: the controls of all seven classes passed (section 5) by 12:19 and the search is on class
0 (3,177 nodes, largest keys first); no node with `bad` > 0; its first solutions are four-rank-4 functions, all known.
Expected to take about 1,650 thread-hours on the shared box (section 6), roughly 8-9 days at 8 threads while another of the machine's users is
up most of the time, less when the box is open.

**Running** (2026-11-26, from 11:38): one share-runner job, `r3b-run` (id `20261126-113812-r3b-run`), 8 threads:
`python tools\share\runner.py submit --name r3b-run --kind cpu --mem 3000 --env OMP_NUM_THREADS=8 -- cmd /c "apn\r3b_run.cmd 8 >> runs\r3b\run.log 2>&1"`.
`apn\r3b_run.cmd` runs the controls of the seven classes (`runs\bin\r3b_ctl.exe`, written as
`runs/r3b/control-<c>.part` and renamed to `.txt` when complete; it prints `CONTROLS FAILED class <c>` and stops if one
fails), then the search class by class in the order 0 2 1 3 4 5 6 (`runs\bin\r3b_run.exe`, outputs
`runs/r3b/run-<c>.txt`; `SEARCH STOPPED class <c>` if one ends badly), and prints `ALL CLASSES DONE` to
`runs/r3b/run.log` at the end. Both binaries are frozen builds of `r3b_control.cpp` and `r3b_search.cpp` at commit
da9000d (the sources haven't changed since; a running exe can't be overwritten, so later builds go to other names).
The runner's own exit code is not a guide: cmd returns 0 even when the script stops early; use the log's lines and the
tally. An evicted job resumes when the runner requeues it: a finished control file is kept, a class's output skips
its finished nodes (each node's SOL lines and R line are written together), and a class whose output ends in DONE is
skipped. Earlier attempts: `20261126-112830-r3b-run` (cancelled: a harness bug in the reference-path control, which
read another node's branching item; fixed in d715d8d) and `20261126-113022-r3b-run` (class 0's controls all found and
the reference agreed on all 328 paths, but the no-reduction check compared total solution counts, which differ
between members of a max-key orbit for solutions above the key bound; fixed in da9000d; its output is kept as
`runs/r3b/control-0.first-attempt.txt`).

**To tell it finished**: `python apn\r3b_tally.py` prints, per class, the control summary, whether every node index
0..N-1 has an R line (N from the header), any node with `bad` > 0, whether the output ends in DONE, every EA class found
(distinct canonical keys of its SOL lines) marked `known` with a list and row or `NEW`, and every known class of that
class of S that was not found; then `COMPLETE` (exit code 0) or `INCOMPLETE`. Any NEW key is a solution already checked
from scratch by the run; to check it again on its own: `runs\bin\r3b_verify.exe <class> <the 5 cosets of its SOL line's
T>` prints the 8 forms, the lookup table, its differential uniformity by direct evaluation, the component ranks and the
radical partition (`r3b_verify.cpp`).

**To rerun from nothing**: move `runs/r3b/control-*.txt` and `run-*.txt` aside, then the submit line above. The inputs
are `runs/r3b/known-keys.txt` (from `r3b_known.exe runs\r3b\scan-known.txt runs\r3b\known-keys.txt`, which needs
`r3b_scan.exe` over the known lists and `r3b_extract.py`'s two inputs; section 2).

**Open choice for Rowen** (sections 6, 7): classes 5 and 6 use A's kind of first level to keep B near A's cost. They
run last, after roughly 850 thread-hours. To use the items there instead (no first level shared with A anywhere, about
750 thread-hours more), stop the job, set those two lines of `R3_PLAN` in `r3b_plan.h` back to `{"item", 0x44, 5}` and
`{"item", 0x15, 24}`, rebuild `r3b_run.exe` and `r3b_ctl.exe` (`apn\build.cmd r3b_search r3b_run`,
`apn\build.cmd r3b_control r3b_ctl`), delete `control-5.txt`, `control-6.txt` and any `run-5.txt` / `run-6.txt`, and
resubmit.

*Rowen's answer (2026-11-26):* keep the radical restriction in classes 5 and 6. It is a dimension count (restriction
to R x R maps S8 into the 6-dim Alt(R), so its kernel has dimension at least 2, and it meets S only in B_R when the
other two forms restrict independently), derived apart by Fable 5.2, Rowen and this search, with N_R, the restriction
dimension and the orbits computed by separate code; the page will name the shared first level. Revisit only if a
review asks for it. When A's job finishes, this run may be restarted on more threads (it resumes by node).
