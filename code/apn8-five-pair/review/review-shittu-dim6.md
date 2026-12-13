# Review: the recomputation of Shittu's Proposition 5.1 (d_1 = 6), and point 3 of the mail

Claude Fable 5.2 (`claude-fable-5-2`), 2026-12-08 evening, for Rowen. Reviewed: `apn/shittu-dim6.md` and its
programs and outputs, the release's section 5, appendices A.1 and B.1, programs 01 to 03, the two data headers and
logs 01 to 03, and point 3 of `runs/mail/shittu-draft.txt`. My programs and outputs: `runs/review-shittu/dim6/`.

## Verdict

**Nothing blocks point 3.** The recomputation stands, and point 3 may go out; I would make the small changes of
finding 1 (wording of the remark about the two inputs, and the heading), none of which changes a claim.

- **The list of 12,288 is complete.** I enumerated it again with a program of my own that uses no ordering
  argument (subspaces recognised by a hash of their echelon basis modulo A0, chains taken in any order): 1, 5,086,
  1,344,240, 14,232,960, 3,251,712, 12,288 subspaces at dimensions 1 to 6, the same extension sums at every level,
  and the same 12,288 spans as `spaces_through_A0.txt`, compared as sets.
- **Search M is exhaustive and is the definition.** Read line by line; every pruning rule is forced, the
  branching loses nothing, and the pair test at a leaf is exact (below). Its output file has one whole line for
  each of the 12,288 indices, each with the forms of that line of the list, and each says none.
- **A column search of my own design agrees wherever I ran it**: no first side over the paper's eight spaces and
  64 spaces drawn at random from my list (72 spaces: 70 of the "61" kind, 2 of the Alt_3(F_4) kind); a first side,
  passing the bare definition, on all 126 hyperplanes of the two "61" orbit representatives; and exact counts equal
  to a brute-force count on pairs of forms.
- **The comparison with the paper is right**: the quantities compared are the same quantities, and the account
  of programs 01 to 03 is accurate apart from one slip that does not touch the mail (finding 3).

## Findings, by weight

**1. Point 3, the remark about the two inputs: true, but "inputs" and "right" are loose. Suggested text.**
The sentence is

> Two of its inputs are not produced by anything in the release, the orbit counts behind the three roots (Appendix
> A.1) and the tables in non_alt3_data.h and alt3_generic_data.h; both are right.

Both halves are true as far as I can check: in the extracted release the two headers are named only by
`SHA256SUMS.txt` and the `#include` lines of 02 and 03; none of its eight Python or shell scripts touches
dimension six except `controls/tier3_alt3f4_kill_probe.py`, which is the PG(1,4) control; 2160 appears nowhere but
`appendices.tex` (and as a histogram line of log 02, a coincidence); `Dim6Elimination.lean` has no orbit
statement and `formalization.yaml` lists noDim6 as "not checked by Lean". What I would change: "its inputs" has a
proposition as antecedent; and "both are right" does not say what right means for a table [cut: a remark about
the author]. Suggested paragraph, with a heading that says what the point is about ("The rest"
promises more than d_1 = 6):

> 3. Proposition 5.1 (d_1 = 6). It was recomputed here from scratch by a separately written route: every
> six-dimensional constant-rank-four subspace of Alt_6(F_2) through one fixed rank-four form (12,288 of them, found
> with no roots), and on each an exhaustive search for the two columns. It holds, and your numbers come out: 12 and
> 2160; 600 = 360 + 240; 56, 56 and 788; the eight spaces; 55,681 and 268,129, with the whole histograms of logs 02
> and 03. Two things it relies on are not computed by any program in the release: the orbit sizes behind the three
> roots (Appendix A.1; program 01 takes the roots as constants) and the tables in non_alt3_data.h and
> alt3_generic_data.h that programs 02 and 03 scan. I checked both from the forms, and both are right. I have not
> checked the profile (4,4,0) or your program 04 for (5,5,2), so I say nothing about the theorem as a whole.

If you keep your own sentence, it is not wrong.

**2. Point 3, the other sentences: each true at the strength said.**
- "recomputed here from scratch by a separately written route ... 12,288 of them with no roots used, and an
  exhaustive search for the two columns on each": yes; search M ran on all 12,288 and the list was made without
  roots (and now twice).
- "It holds": the verdict rests on one program's run over every space (M), which I read and find correct, with
  agreement from search P on 2,005 spaces, from two SAT encodings on the representatives (the agent's, and yours
  as far as your job had got: UNSAT on the three representatives and the first two of the paper's eight when I
  looked), and from my search on 72 spaces. No run leaves a certificate. The mail's closing line ("All of this is
  Claude models' work; a second model reviewed it with code of its own") now covers point 3 truthfully. Point 2
  has a paragraph on what it rests on and point 3 has none; I think that is in proportion, since here two
  differently designed complete lists and the paper's own logs agree. If you want the half-sentence: "(no run
  leaves a certificate; two separately written enumerations give the same 12,288 spaces)".
- "12 and 2160", "56, 56 and 788", "the eight spaces", "600": recounted by me in plain Python
  (`rv_counts.py`): 10,172 forms B, by size of the common radical 8,000 / 2,160 / 12; 600 cosets over
  <0201, 0025>; 56, 56, and 800 of which 788 without a repeated radical; 0 and 8 members of my list through the two
  three-space roots; 32 through <0201, 0028>, none with 63 different radicals; no member at all with 63 different
  radicals.
- "= 360 + 240": that these are two single orbits is the agent's computation (products of Sp_4, shears and GL_2
  fixing both forms; I read the code, did not redo it). What I can add independently: of the 600 cosets exactly
  240 lie in some six-space of the list and 360 in none, with 0410 among the 240 and 0048 among the 360, so the
  split is at least 240 + 360 by an invariant. For the proof only "every coset is moved to one of the two roots"
  matters, and your list does not use roots at all.
- "55,681 and 268,129, with the whole histograms of logs 02 and 03": the write-up had these directly for two of
  the paper's eight spaces (the representatives of orbits 1 and 2) and by congruence for the others. I ran the
  agent's search P on all eight of his spaces as he prints them (`paper8_P.txt`): six times 55,681 with the
  15-line histogram of log 02, twice 268,129 with the 7-line histogram of log 03, line for line. So the sentence
  is true of each of his spaces directly.
- "I have not checked the profile (4,4,0) or your program 04": fine. Point 3 claims the proposition, not the
  exclusion of the two profiles; that step is Lemma 3.2 and the first paragraph of his section 5, the first
  checked by hand in `shittu-map.md` (row 5), the second in the write-up's 1a, which I went through and agree with.

**3. Slips in the write-up and in your note to me; none reaches the mail.**
- Write-up section 6, "Its log (8, 0, 0; 56, 56, 788; the eight bases; multiplicities)": log 01 prints seven
  bases. Program 01 prints an Alt_3(F_4)-type space only when it is the first space found (`else if (g_found_b0
  == 1)`), so the second one, 081a 1101 2185, is in Table B.1 and nowhere in the log. The header check takes it
  from the table and passes, so nothing depends on it. The log also gives 8 and 0 by branch, not 0 / 8 by root;
  the split by root is Table B.1's (and follows from where the lines fall in the log).
- Your brief: the orbit counts "appear in `appendices.tex` and in a comment of program 01". The comment asserts
  "ONLY TWO Stab(<M0,R0>)-orbits of 3D subspaces" without sizes; 12, 2160, 360 and 240 are in the appendix only.
  The mail cites the appendix, which is right.
- Write-up section 0 says the classes are two with automorphism orders 362,880 and 5,760. I confirm the split of
  the list by radical pattern (12,096 and 192) and the arithmetic to 3,499,776 + 55,552 = 3,555,328; that each
  pattern is one congruence class is the agent's orbit computation, which I did not redo. Not in the mail.

**4. Search M, as read (`shittu_dim6_cols.cpp`).**
- Setup: radicals by trying all 63 vectors; `lam[e]` is exactly col -> (x^t C(b))_j; a form not of rank four or a
  vector in more than three radicals is refused.
- `red[f]` is `lam[f]` reduced by the equations chosen so far, and the reduction is a true one (the new pivot is
  cleared from all 189, earlier pivots stay clear), so `red[f] == 0` iff every column of S vanishes on edge f.
- Pruning: two zero edges at a form means both columns vanish on the whole radical, three kernel vectors: dead,
  correctly. One zero edge at an unassigned form forces u there (the kernel is one vector and that one is in it);
  no equation needs adding since it is already implied, and one pass suffices because forcing changes no `red`.
  A vector with no free form is dead only under `bij` (63 forms, 63 vectors), where u injective is onto.
- Branching: on a form, over its unused vectors, or on a vector, over its free forms; either way every injective
  u consistent with the equations goes down exactly one branch.
- Leaf: S recomputed from the 63 chosen equations in column coordinates; for a member, "nonzero at form b" is
  read off one other edge, which is right because it already vanishes on the chosen edge; members with the same
  mask differ by a column of pattern zero; a pair is accepted iff at every form at least one is nonzero, which
  with both vanishing at u(b) is "the kernel is exactly u(b)". The dimension check and the size guard would stop
  the program rather than skip, and all 12,288 lines are there.
- Nothing is skipped silently: an exit inside the parallel loop would lose lines, and none is lost.
- The enumerator: I agree with your reading. The prefix basis it uses (increasing leading bits, each new member
  zero at the earlier leading bits) is unique for a subspace through A0, so each is met once; my rerun by another
  method gives the same counts at every level and the same list.

**5. The controls have teeth.** The one that matters is the yes on hyperplanes: the same binary that says none
on 63 forms finds, and checks by the bare definition, a first side on 31 of them; my program does the same on the
same 126 hyperplanes (my witnesses often have a zero second column, i.e. a single column with empty zero set,
which exists on 31 forms and not on 63: the paper's "no column with empty zero set" is a real condition). The
counts against plain enumeration I repeated for pairs of forms with my own search and my own brute force:
2,985,984 where the nine radical vectors are different and 2,555,904 where two radicals share a vector, the first
being the agent's number as well.

**6. The step to forms and columns (write-up section 1).** 1a, 1b and 1c are right. On the complement: the
condition is x^t M_b = 0 with M_b the rows of B_b on U, that is x in rad(B_b) and U, which does not mention T;
a change of T is C -> C G + A Y, invisible on the radicals; and neither his scan (all 2^30 restriction patterns)
nor M (all columns) normalises anything. This is unlike d_1 = 5.

**7. The account of programs 01 to 03 (write-up section 6) is accurate.** 01: the candidates are coset minima
in increasing order, and each six-space through a root is reached by exactly one increasing path (the least
element outside the current span is always still a candidate; a path that passes it over can never take it up
again, since it would enter as a non-minimal member of a coset); the two cut-offs (`nc < need`, `nnext >= 5 - d`)
only drop branches too short to finish; in the distinct branch the extra filter is hereditary. 02/03: a code is
kept iff no vector is the kernel vector of two forms; the pair loop takes L1 with the largest zero set (at least
21, not 63), L2 with a disjoint and not larger zero set, and asks that L1 + L2 be kept and the three zero sets
partition the 63 forms: that is the first-side condition, exactly one kernel vector and injectivity over all 63
included, and the excluded case is the column with empty zero set, of which there are none. The header check
(`shittu_dim6_paperdata.py`) tests the right things: the three masks name the three radical vectors with VM3 the
sum of the other two, and the thirty patterns span the same 30-dimensional space as the restrictions computed
from the forms with VM2 and VM1 as the basis of each radical; a wrong order of spaces or of forms would fail it.

## What I checked and how

- `rv_enum.cpp` (17 s): the list again, by depth-first search over chains with a hash set per dimension, rank
  four decided by counting radical vectors. Output `rv_six.txt`; equal as a set of spans to the agent's list.
- `rv_cols.cpp`: my column search. Unknowns are the 12d entries of the two columns; at a form the four values of
  the pair on a basis of the radical must be one of nine points; each choice is four affine equations in a
  reduced system; a choice is viable iff its point lies in the image of the current solution set; a consistent
  leaf is a first side, extracted and tested by the bare definition. GL_2 on the columns is used at the root and
  once more while every chosen form has a zero second column. Runs: `sample61_out.txt` (70 spaces, about 1.6
  million nodes each, none), `sampleF4_out.txt` (the paper's rows 1 and 3, 18.5 million nodes each, none),
  `hyper_out.txt` (126 hyperplanes, all with a first side that passes the definition), counts on `pairs.txt`
  against brute force, orbit representative 2 once more with no symmetry (none). The two sample runs went through
  the share runner as `dim6-review-sample61` and `dim6-review-samplef4`.
- `rv_counts.py`: the small counts of finding 2.
- The agent's binary, search P, on the paper's eight spaces (`paper8_P.txt`); `all_M.txt` read against the list.
- Reading: `shittu_dim6_cols.cpp` and `shittu_dim6_enum.cpp` whole; `shittu_dim6_spaces.py`,
  `shittu_dim6_common.py`, `shittu_dim6_paperdata.py`; the release's `manuscript.tex` section 5, `appendices.tex`
  A.1 and B.1, the supplement's paragraph, `verify_c/01`, `02`, the diff of `03` against `02`, the headers'
  layout, logs 01 to 03; searches of the release for the headers' names and the orbit numbers.

## What I did not check

- My column search on every space: it takes about 10 s on a "61" space and 90 s on an Alt_3(F_4) one, some 40
  core-hours for the list. It is there if you want a second complete run:
  `runs/review-shittu/dim6/rv_cols.exe E runs/review-shittu/dim6/rv_six.txt START COUNT STRIDE` (prints one line
  a space; not resumable, so in chunks). I do not think the mail needs it.
- The orbit and class computations of `shittu_dim6_spaces.py` (G0-orbits 11,520 / 576 / 192, stabilisers, the
  single orbits of 12, 2160, 360 and 240, automorphism orders): read, not recomputed, except as said in finding 2.
- Search P beyond reading it and the eight runs; `shittu_dim6_columns.py`, `shittu_dim6_colsat.py`,
  `shittu_dim6_run.py` and your `shittu_dim6_sat.py`: not read.
- The paper's programs were not compiled or run by me either.
- Lemma 3.2, the profile table, the Lean files, the rest of the mail.
