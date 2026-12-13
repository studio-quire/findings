# Shittu's Proposition 5.1 (no first side with d_1 = 6): an independent recomputation

Subagent (Claude Opus 5.5, `claude-opus-5-5`), 2026-12-08, for Rowen. Brief: `apn/shittu-dim6-brief.md`. The paper:
D. A. Shittu, "Nonexistence of 8-Bit APN Permutations CCZ-Equivalent to Quadratic Functions", Zenodo v1.2.0, in
`runs/papers/shittu/record/v1.2.0-extracted/`. I read the paper's text first, then fixed my design, wrote the
enumerator and both searches, and had the list, the classes and the single-column counts before I opened his
programs, logs or data headers (section 6 says what I then read; the SAT encoding was reworked after, on its own
lines). Programs `apn/shittu_dim6_*` (section 9), outputs in `runs/shittu/dim6/`. Your `apn/shittu_dim6_sat.py` is
untouched and not used.

## 0. Verdict

**Proposition 5.1 holds.** There is no first side of dimension 6: no linear b -> [A(b) | C(b)] on F_2^6, A(b)
alternating 6 x 6, C(b) of size 6 x 2, such that every nonzero b has a left kernel spanned by one vector u(b) with
u injective. What I computed is a little more than the proposition needs: the complete list of the
six-dimensional constant-rank-four subspaces of Alt_6(F_2) through one fixed rank-four form (12288 of them, no
covering list and no roots), and for every one of them an exhaustive search straight from the definition, which
finds nothing. A second search of a different kind agrees on the 2,005 spaces it was run on (from all three
orbits of section 2), and a SAT solver agrees on the three orbit representatives.

**The paper's route to it is complete**, as far as I can take it apart: the step from the first-side condition to
forms and columns is right (by hand, section 1); the three roots do cover (the orbit sizes he states are true); his
program 01 enumerates every extension of a root (argument in section 6) and its output is what my list says it
should be; the tables his programs 02 and 03 run on are the tables of his eight spaces; and their test is the
first-side condition, exactly one kernel vector and injectivity over all 63 included.

**Nothing of mine differs from a number of his.** Everything in section 3's table agrees, down to the whole
histograms of his logs 02 and 03.

Three things worth knowing, none of them an error:

1. **Two parts of his route are asserted in the release rather than computed by it.** (a) The root claims of
   appendix A.1 (orbits of 12 and 2160 forms; 600 cosets in orbits of 360 and 240) have no program behind them in
   the release; 01 starts from the three roots as given. They are true (section 3). (b) Programs 02 and 03 compute
   nothing from the spaces: they scan tables in `non_alt3_data.h` and `alt3_generic_data.h`, and no program in the
   release makes those headers. I checked the tables against the spaces from scratch: they are right (section 6).
   So a reader who replays the release verifies the scan of the tables, and has to take the tables and the roots
   on trust; here both are checked.
2. **His eight spaces are two congruence classes.** Rows 1 and 3 of Table B.1 are Alt_3(F_4) under the trace
   (automorphism group GammaL_3(4), order 362,880; 55,552 spaces); rows 2, 4, 5, 6, 7, 8 are one class
   (automorphism group of order 5,760; 3,499,776 spaces). In all there are 3,555,328 six-dimensional
   constant-rank-four subspaces of Alt_6(F_2), and none of dimension seven. He claims only a covering list, so this
   is an addition, not a correction.
3. **The complement T is free, in his test and in mine** (your third question). Section 1b.

A by-product that served as a control: on the 31 forms of any hyperplane of a space of the second class a first
side does exist (all 126 hyperplanes of two representatives, each witness checked from the definition), so for
that class the obstruction appears only with the 63rd form. For Alt_3(F_4) no hyperplane carries one.

## 1. The statement, and the step to forms and columns

V = F_2^8 = U + T, dim U = 6; for b in W = F_2^6 the 6 x 8 matrix M_b = [A(b) | C(b)], linear in b. First side:
for every b != 0 the left kernel K_b = {x in U : x^t M_b = 0} is {0, u(b)}, and u is injective (hence a bijection
of the 63 nonzero b onto the 63 nonzero x).

**1a. Rank four, and what is left of C** (the paper's first paragraph of section 5; checked by hand).
x^t M_b = 0 iff A(b) x = 0 and x^t C(b) = 0, so K_b is the kernel of C(b)^t restricted to D_b = ker A(b). D_b has
even dimension, and dim K_b >= dim D_b - 2 since C(b)^t maps into F_2^2. So dim K_b = 1 forces dim D_b = 2 and
C(b)^t of rank exactly one on D_b (rank 0 would make K_b all of D_b, three vectors; rank 2 would make it 0). Hence
every A(b), b != 0, has rank four, A is injective, and H = A(W) is a six-dimensional subspace of Alt_6(F_2) all of
whose nonzero forms have rank four. Conversely, for such an H with a basis A_1..A_6 the first-side condition is a
condition on C_1..C_6 that involves them only through the values x^t C(b) at the three nonzero x of D_b:

> at every b != 0 exactly one nonzero x of D_b has x^t C(b) = (0, 0); call it u(b); the u(b) are different.

The paper's version (one of L_1, L_2, L_1 + L_2 vanishes on D_A, the other two are the same nonzero functional,
its kernel vector is different for every A) is the same sentence.

**1b. The complement is free.** A change of complement replaces C(b) by C(b) G + A(b) Y (G in GL_2(F_2), Y any
6 x 2 matrix, the same for all b). For x in D_b, x^t A(b) Y = 0, so x^t C(b) only changes by G: the left kernels do
not move (also tried on 120 random column pairs; `controls.log`). In the programs this shows as follows. Call a
pair (b, x), x nonzero in D_b, an *edge*; a column (column j of C_1..C_6, a vector of F_2^36) enters only through
its *pattern*, its values on the 189 edges. For every one of the 12288 spaces the patterns form a space of
dimension 30 and the columns of pattern zero a space of dimension 6, which is therefore exactly the shears
b -> A(b) v, v in U (they are 6-dimensional because no vector is killed by all of H). My searches run over all
patterns, his over "2^30 quotient columns": the same thing, and nothing about T is normalised anywhere. (The one
use of GL_2 on the columns is in search P and in the SAT runs marked "sym", where it renames the three nonzero
members of the span of the two columns; the left kernels depend only on that span.)

**1c. One form may be fixed.** If (A, C) is a first side then so is b -> [g^t A(hb) g | g^t C(hb)] for g, h in
GL_6(F_2) (the kernels become g^-1 K_hb). GL_6(F_2) is transitive on the alternating forms of rank four (each has
a symplectic basis), so we may assume A0 = e0^e1 + e2^e3 (0201 in the paper's encoding) lies in H. This is the
only reduction the verdict rests on.

## 2. The spaces: every six-dimensional constant-rank-four subspace through A0

`shittu_dim6_enum.cpp` (3 seconds). Forms are 15-bit masks in the paper's encoding. In coordinates where A0 is the
first unit vector, a subspace K through A0 has exactly one reduced echelon basis; the search adds its members in
order of leading bit, and every prefix spans a constant-rank subspace because the property passes to subspaces. So
at depth k it meets each k-dimensional constant-rank-four subspace through A0 once. At a node it holds R(K), one
representative of each coset w + K consisting of rank-four forms, and for a child K' = K + <g>:
R(K') = {w in R(K) : the leading bit of g is 0 in w, and w + g in R(K)} (the coset w + K' is the union of w + K and
w + g + K). No symmetry and no pruning.

**The count two ways.** |R(K)| is the number of constant-rank subspaces of one more dimension containing K, so
summing it over depth k counts the pairs K < K' from below; from above the same pairs number (2^k - 1) times the
nodes at depth k + 1, because K' has 2^k - 1 hyperplanes through A0. Equality at every level means the echelon
order neither lost nor repeated a subspace (given that the R(K) are right, which rests on the rank table: its
counts by rank are 1, 651, 18228, 13888 as the formula says, and levels 2 and 3 are recounted below).

| dimension | subspaces through A0 | sum of extensions | (2^k - 1) x next level |
|---|---|---|---|
| 1 | 1 | 5,086 | 5,086 |
| 2 | 5,086 | 4,032,720 | 4,032,720 |
| 3 | 1,344,240 | 99,630,720 | 99,630,720 |
| 4 | 14,232,960 | 48,775,680 | 48,775,680 |
| 5 | 3,251,712 | 380,928 | 380,928 |
| 6 | **12,288** | 0 | 0 |
| 7 | 0 | | |

**Checks on the list** (`shittu_dim6_spaces.py`, Python, sharing nothing with the enumerator; `spaces.log`, all
passed):
- every listed space has dimension 6, contains A0, and its 63 nonzero forms have rank four (radical found by trying
  all 63 vectors); the 12288 are pairwise different;
- level 2 again: the forms B with B and A0 + B of rank four number 10,172 = 2 x 5,086; level 3 again: the ordered
  pairs (B, C) spanning with A0 a constant-rank three-space number 32,261,760 = 24 x 1,344,240;
- the list is closed under 25 generators of G0 = Stab(A0), each checked to fix A0, and under moving any form of a
  representative to A0;
- orbit sizes against group orders: G0 has order 1,105,920 = |GL_6(2)| / 18228 (written out as 720 x 256 x 6
  products: Sp_4 on <e0..e3>, shears into <e4, e5>, GL_2 on <e4, e5>); the list falls into three G0-orbits of
  sizes 11,520, 576 and 192, and for each the number of elements of G0 fixing the representative, counted by
  running through all of G0, is 96, 1,920 and 5,760: size x stabiliser = |G0| each time;
- a second enumeration, plain Python (cosets, repeats removed by echelon name), of the six-spaces through each of
  the paper's roots: 0 through <0201, 0025, 0048>, 8 through <0201, 0025, 0410>, 128 through <0201, 0025>, 32
  through <0201, 0028>; in each case the same set as the members of the list that contain the root.

**Completeness has a second, independent support.** Besides the two-way count: any six-space T through A0 has two
forms whose radicals share a vector (189 incidences on 63 vectors); moving one of them to A0 and then, by an
element of G0, the other to 0025 or 0028 (the 12 and the 2160 are single G0-orbits, section 3) carries T to a space
through <0201, 0025> or <0201, 0028>, which the second enumeration lists and finds in the list; and the list is
closed under G0 and under re-rooting, so T itself is in it. This is the paper's root argument in other hands; it
does not use the enumerator.

**Controls of the enumerator** (the same program with other arguments; `enum_*.log`):
- n = 5, rank 4: 4,608 five-spaces through a rank-four form, i.e. 4,608 x 868 / 31 = 129,024 in all, the number of
  the paper's Proposition 6.1 and of your `shittu_prop61.py`;
- n = 4: through a point of the Klein quadric 9 lines and 6 planes of rank-two forms; through a nonsingular form 6
  lines of nonsingular forms and no plane;
- a space known to exist: B_a(x, y) = Tr(a (x y^4 + x^4 y)) on F_64, which is Alt_3(F_4) under the trace, built
  from field arithmetic and moved to contain A0 at each of its 63 forms, is in the list, and its class has exactly
  the 192 = 69,672,960 / |GammaL_3(4)| members through A0 that its automorphism group predicts.

**Classes.** Joining G0-orbits by re-rooting gives two congruence classes (different radical patterns, so not
congruent; inside a class every link is an explicit matrix):

| class | radicals of the 63 forms | through A0 | G0-orbits | Aut | spaces in all |
|---|---|---|---|---|---|
| Alt_3(F_4) | 21, each of three forms | 192 | 192 | 362,880 | 55,552 |
| "61" | 60 of one form, one of three | 12,096 | 11,520 (A0 one of the 60) and 576 (A0 one of the three) | 5,760 | 3,499,776 |

(spaces through A0) x |Aut| = 63 x |G0| = 69,672,960 for both. No space has 63 different radicals. In every one
of the 12288 spaces each nonzero vector is killed by exactly three forms, which with 0 make a 2-space.

## 3. The paper's numbers beside mine

| | paper | here |
|---|---|---|
| forms B with B, A0 + B of rank 4, by dim(ker A0 & ker B) = 2 / 1 | 12 / 2160 | 12 / 2160 (and 8000 with dim 0) |
| their orbits under Stab(A0) | 12 and 2160 (app. A.1) | the orbit of 0025 is those 12, the orbit of 0028 those 2160 |
| cosets extending <0201, 0025> to a constant-rank three-space | 600, in orbits of 360 and 240 under the pointwise stabiliser | 600; orbits 360 (with 0048) and 240 (with 0410); that stabiliser has order 92,160 |
| first candidates of the three roots | 56, 56, 788 | 56, 56, 788 (800 cosets, 788 without a repeated radical) |
| six-spaces through <0201,0025,0048> / <0201,0025,0410> | 0 / 8 | 0 / 8, the eight of Table B.1 |
| six-spaces with 63 different radicals | 0 | 0 (32 contain <0201, 0028>, all with a repeated radical) |
| radical multiplicities of the eight | rows 1, 3: 21 of size 3; others: 60 of size 1, one of size 3 | the same, row by row |
| does the list cover | "covering list" | yes: the eight meet both classes (they lie in two of the three G0-orbits, being rooted at a pair with equal kernels) |
| column classes per space | 2^30 | pattern space of dimension 30 in all 12288 |
| columns injective off their zero set | 55,681 (six spaces), 268,129 (two) | 55,681 ("61" class), 268,129 (Alt_3(F_4)) |
| the same by number of zero forms | logs 02, 03 | identical histograms (below) |
| columns with empty zero set | 0 | 0 |
| admissible pairs / triples | 0 | 0, by three methods |

"61" class: zero forms 3: 528, 11: 2160, 15: 2280, 17: 2880, 19: 360, 20: 11520, 23: 5040, 24: 20160, 26: 5760,
27: 450, 28: 2880, 30: 192, 35: 1440, 39: 30, 63: 1. Alt_3(F_4): 3: 11088, 9: 60480, 15: 110880, 21: 60480,
27: 24570, 39: 630, 63: 1.

A consistency between his census and mine that uses both: the list has 128 members through the pair <0201, 0025>
(96 + 32 by class, as the class sizes predict: a class of N spaces with k triple radicals puts N k / 36,456 through
a given equal-kernel pair, there being 651 x 56 such pairs); each contains 15 three-spaces through the pair, all in
his orbit of 240; and 128 x 15 = 240 x 8, his eight per root.

## 4. The columns: three decisions for a given space

Setup. For a basis A_1..A_6 of H (d forms in the controls), b runs over the nonzero vectors of F_2^d, D_b has
nonzero vectors x_0, x_1, x_2 = x_0 + x_1, and lam(b, x) = b (x) x is the functional col -> (x^t C(b))_j on a
column. A pattern sums to zero around every form, so at a form it is zero or zero on exactly one edge; and around
every vector, because the three forms killing a vector sum to zero. A first side over H is a pair of patterns
(p, q) such that at every form exactly one edge carries (0, 0), and those 63 edges have 63 different vectors.

**Search M (matching first; `shittu_dim6_cols.cpp`).** Choose u(b) for one form after another (three
alternatives), u injective. Both columns satisfy lam(b, u(b)) . col = 0; let S be the solution space. Pruning, each
rule forced by the definition: if every member of S vanishes on two edges of a form, the kernel there cannot be one
vector; if every member of S vanishes on one edge (b, x) of a form not yet assigned, then u(b) = x; with 63 forms
and 63 vectors u is onto, so a vector with no free form left is dead. The form or vector with fewest alternatives
is branched on, so every admissible u is reached once. With all forms assigned, the two columns must be members
of S that do not both vanish at any form: all pairs of patterns of S are tried. This is the definition and nothing
else: no decomposition, no symmetry.

**Search P (smallest zero set; same file, sharing only the setup).** Let p, q be the patterns of a first side.
The forms where p, q, p + q vanish partition the 63 forms (1a), and the three are interchangeable (1b), so one of
them, call it p, vanishes at 21 forms at most, and off its zero forms its kernel vectors are different. Run through
all 2^30 patterns p (Gray code). For each p with those two properties, q must vanish on the edge (b, u_p(b)) at
every form where p is not zero: a linear system. Every solution q (the case q in {0, p} among them) is tested
against the rest of the definition: q not zero where p is zero, and the 63 kernel vectors different. Along the way
it counts the patterns "injective off their zero set" by number of zero forms: the paper's single-column census.

**SAT (`shittu_dim6_colsat.py`, CryptoMiniSat 5.17).** Its own setup in Python. Unknowns: the 30 pattern
coordinates of each column; per edge the two values (XORs) and z = both zero; exactly one z at every form, at most
one z at every vector (plus implied clauses and XORs that help the solver). "sym": column 2 is zero at the first
form.

Results (`all_M.txt`, `all_P.txt`, `reps.log`, `colsat.log`, `summary.log`):

| | "61" class | Alt_3(F_4) class |
|---|---|---|
| search M, every space of the list | 12,096 spaces: no first side. No injective u survives at all (1.6 to 2.0 x 10^5 nodes each) | 192 spaces: no first side. 46,083 injective u survive (5.58 x 10^6 nodes), 46,080 with 2^3 patterns left and 3 with 2^9; no pair among them |
| search P, 2,005 spaces of the list (the first 537 and every 8th after) | 1,981 spaces: no first side. 55,681 patterns injective off their zero set; partners sought for the 19,728 with at most 21 zero forms; the linear system never has more than 2^6 solutions; no pair | 24 spaces: no first side. 268,129 patterns injective off their zero set; partners sought for 242,928; at most 2^9 solutions; no pair |
| SAT, the G0-orbit representatives | UNSAT (sym: 4.2 s and 8.4 s; no symmetry: 23.4 s and 23.7 s) | UNSAT (sym: 181.5 s; no symmetry: 568.8 s) |

Search M ran on all 12,288 spaces, so the verdict does not lean on the orbit computation of section 2. Search P
(about 2 core-seconds a space, against 0.1 to 3 for M) I stopped at 2,005. The spaces of a G0-orbit are images of
one another under explicit matrices fixing A0, and a first side over one is carried to a first side over the other
(1c), so P's answer on any member settles its orbit, and inside each orbit P's result lines are the same in every
field. Completing it would repeat for P what M's full run already gives (`all P`, about 6 more core-hours,
resumable).

## 5. Controls

- **The test says yes where a yes exists, at nearly full size.** `hyper.log`: the 63 hyperplanes of each of the
  three G0-orbit representatives, 31 forms each. For the two representatives of the "61" class all 126 carry a
  first side, found by both searches, and each of the 126 witnesses passes the definition in separate Python code
  (all 63 vectors tried at every b); for the Alt_3(F_4) representative none of the 63 does, by both searches. So
  the same programs answer yes on 31 of the forms of a space and no on all 63.
- **Counts against plain enumeration** (`controls.log`). On random subspaces of dimension 2 and 3 of the
  representatives the number of solutions (C_1..C_d) is the same four ways: search M and search P in counting mode,
  a third search in Python (nine alternatives per form, two affine systems; `shittu_dim6_columns.py`), and a plain
  enumeration of all pairs of columns by the definition. E.g. 2,985,984 for a generic pair of forms; 1,048,117,248,
  1,221,083,136, 1,225,568,256 and 496,041,984 for three forms. In dimension 4 the plain enumeration is out of
  reach and M and P agree on up to 7,221,474 pattern pairs. The single-column counts of P agree with a separate
  Python count in dimension <= 3.
- **Existence on random subspaces of dimension 4 and 5:** M and P say yes on the same 20 of 24, every witness
  checked from the definition.
- **SAT:** on nine subspaces of dimension 3, 4, 5 the solver says what search M says (eight SAT with models that
  pass the definition, one UNSAT; `colsat_controls.log`).
- **The single-column census at full size is the paper's**, from his own programs and tables (section 3): the
  setup shared by M and P (radicals, edges, pattern space) reproduces a 15-line histogram computed by another
  author's code.
- The enumerator's controls are in section 2.

## 6. The paper's route, piece by piece

What I read, after my own numbers were in: `manuscript.tex` section 5, `appendices.tex` A.1 and B.1, the
supplement's paragraph, `verify_c/01`, `02`, `03` and the two data headers, logs 01 to 03. I did not compile or
run his programs.

- **Section 5, first two paragraphs:** right (1a). The remark that rk B_b = 6 is right too and not needed.
- **The roots (appendix A.1).** A six-space either has two forms with one radical, or 63 different radicals, in
  which case two of them meet in a line (189 incidences on 63 vectors). For the first case he needs: every
  equal-kernel pair can be moved to <0201, 0025> (true: under Stab(0201) the 12 candidates are one orbit), and
  every constant-rank three-space through that pair can be moved, fixing the pair, to one of two (true: 600 cosets
  in two orbits, 360 and 240, of the pointwise stabiliser, with his two third generators in different orbits). For
  the second: every pair with radicals meeting in a line can be moved to <0201, 0028> (true: the 2160 candidates
  are one orbit). All recomputed in `shittu_dim6_spaces.py`, section 7 of its log. The release has no program for
  these; 01 takes the roots as constants.
- **Program 01.** From a root K_0 it lists the coset minima y (y least in y + K_0, coset of rank four), and
  recursively adds a candidate x and keeps the later candidates y that are least in, and of rank four on, the new
  coset. This reaches every constant-rank six-space T containing K_0, once: the least element of T \ K_t is a
  coset minimum for every earlier K_s and larger than the earlier choices, so the increasing path exists; and a
  path that skipped the least element could only take it up later through a smaller representative, which the
  ordering forbids. In the distinct-radical branch the extra filter is inherited by subspaces. Its log (8, 0, 0;
  56, 56, 788; the eight bases; multiplicities) is what my list gives.
- **The tables of 02 and 03.** `non_alt3_data.h` and `alt3_generic_data.h` hold, per space, thirty patterns
  (SUB_E0, SUB_E1: two bits per form) and masks SUB_VM1/2/3 (per vector, the forms whose kernel vector it is for
  the pattern values (1,0), (0,1), (1,1)). `shittu_dim6_paperdata.py` reads them as text and checks, for all eight
  spaces: with the forms indexed by the basis in the order 01 prints, the masks name exactly the three radical
  vectors of every form; every one of the thirty patterns is the restriction of a linear L : H -> U*; the thirty
  are independent. The restrictions form a 30-dimensional space, so his 2^30 codes are exactly the restriction
  patterns. (`paperdata.log`.)
- **The scan and the triple test.** A code is kept iff no vector is the kernel vector of two forms: "injective off
  the zero set", the same filter as in my search P. Then for kept L1 with at least 21 zero forms (and not all 63),
  kept L2 with a disjoint and not larger zero set, L1 + L2 must be kept and the three zero sets must partition the
  63 forms. That is the first-side condition: the partition says that at every form exactly one of the three
  restrictions is zero, so the pair has rank exactly one there (not "at least one kernel vector": a form where
  two were zero would have all three zero and belong to all three zero sets); and any two forms are both off the
  zero set of one of the three columns, which is injective there, so u is injective over all 63. Taking L1 with
  the largest zero set loses nothing. The excluded case L1 = 0 needs a column with empty zero set, and there is
  none. The thresholds in the code (`tot <= 100000`, `300000`) are above 55,681 and 268,129, so the pair loop did
  run, as the logs show.
- **The complement:** nowhere fixed (1b). The quotient by "the common kernel of restriction" is the quotient by
  the shears.

## 7. What is shared with the paper's method

- The reduction 1a (his section 5), and the use of congruence to place a fixed form in the space. He goes on to
  fix a pair and a triple, which needs the orbit claims; I stop at one form, which needs only that rank-four forms
  are congruent.
- The encoding of forms (his, so that bases compare).
- Search P shares with his 02/03 the first stage (all 2^30 restriction patterns of one column, kept if injective
  off the zero set) and differs in the second (he looks up L1 + L2 in a hash table of kept columns; P solves a
  linear system for the partner). Search M, the Python search and the SAT encoding share nothing with his
  programs but the definition.
- None of his roots, tables or code is used by my programs; his eight spaces and counts appear only as things
  compared against.

## 8. Not checked

- Lemma 3.2 and the profile table: the first-side condition is my starting point, as in the brief.
- His C programs were read, not compiled or run; I compared their logs with my numbers.
- Search P on the other 10,283 spaces of the list (section 4 says why I stopped it).
- The SAT answers are a solver's word (no proof log checked); they are a third opinion, not what the verdict
  rests on.
- Levels 4 and 5 of the enumerator were not recounted by a second program (levels 2 and 3 were); they are covered
  by the two-way count and by the second enumeration through the roots.
- The automorphism group orders come from the orbit computation (stabiliser in G0 x forms that can be moved to
  A0), with the Alt_3(F_4) one confirmed against |GammaL_3(4)|; the order 5,760 was not computed a second way, and
  the groups were not identified.
- The Lean declarations named for section 5 and the paper's PG(1,4) control (`controls/tier3_alt3f4_kill_probe.py`).

## 9. Files, and running them again

- `shittu_dim6_enum.cpp`: the enumerator. `shittu_dim6_common.py`: forms, echelon names, congruence, G0.
  `shittu_dim6_spaces.py [--roots]`: checks of the list, orbits, classes, the paper's counts (sections 2, 3).
- `shittu_dim6_cols.cpp`: searches M and P. `shittu_dim6_run.py reps | all M|P [threads [stride]] | hyper |
  summary`: the runs and their summary. `shittu_dim6_columns.py controls`: the Python reference and the controls.
  `shittu_dim6_colsat.py reps|controls [--sym]`: SAT. `shittu_dim6_paperdata.py`: the paper's tables.
- From G, with `P = runs/venv/Scripts/python.exe`:
  `cmd //c "<G>\apn\build.cmd" shittu_dim6_enum` and `... shittu_dim6_cols`;
  `runs/bin/shittu_dim6_enum.exe 6 4 6 runs/shittu/dim6/spaces_through_A0.txt` (3 s; `6 4 7`, `5 4 6`, `4 2 4`,
  `4 4 3` for the controls); `$P apn/shittu_dim6_spaces.py --roots` (4 min; without the flag 5 s; writes
  `orbit_reps.txt`, which the later ones read); `$P apn/shittu_dim6_run.py reps`, `hyper` (a minute each);
  `all M` (about 33 core-minutes), `all P` (about 7 core-hours; resumable, lines already in `all_P.txt` are kept),
  `summary`; `$P apn/shittu_dim6_columns.py controls` (50 s); `$P apn/shittu_dim6_colsat.py reps --sym`;
  `$P -I apn/shittu_dim6_paperdata.py`. The long ones went through the share runner.
- `runs/shittu/dim6/`: `spaces_through_A0.txt` (the list), `enum_*.log`, `spaces.log`, `orbit_reps.txt`,
  `all_M.txt`, `all_P.txt` (one line per space), `summary.log`, `reps.log`, `hyper.log`, `controls.log`,
  `colsat.log`, `colsat_controls.log`, `paperdata.log`; the `*_list.txt` and other `.txt` files are the inputs and
  raw outputs behind those logs.
- `all_M.txt` and the logs are from the final build of `shittu_dim6_cols.cpp`. The 1,536 every-8th lines of
  `all_P.txt` are from the build just before it, which lacked only a guard (the refusal of forms with a vector in
  more than three radicals; it never fires on these spaces); 16 of them recomputed with the final build are
  identical, and so are all 12,288 lines of a complete run of M made with the earlier build.
