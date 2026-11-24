# The quadratic APN functions on F₂⁸ with F(ζx) = F(x) are 28 known classes

*APN functions · dimension 8 · 2026-11-24 · a classification*

## In plain words

> APN functions are the S-box shapes that resist differential attacks best, and in dimension 8 (byte-sized S-boxes) millions of quadratic ones are known, and they are far from classified. This note settles one natural slice of them: the functions that don't change when the input is multiplied by a cube root of unity (which makes them 3-to-1). There are exactly 28, and all 28 were already in published collections, although the three lists that gather them have 17, 20 and 26. Two separately written computer searches find exactly these 28, and a check of all 3.8 million known classes finds no others. In dimension 10 the same question is the one case left open in a 2026 classification by Bellini, who conjectures that the 16 known ones are all. Running his kinds of search here, where the answer is known, shows a blind spot: his polynomial searches never find the 10 classes that have no symmetry beyond the defining one, though those hold 70% of all the solutions.

## The result

> **Theorem (by computer).** Let $`\zeta\in\mathbb F_{2^8}`$ have order 3. Every quadratic APN function $`F:\mathbb F_{2^8}\to\mathbb F_{2^8}`$ with $`F(\zeta x)=F(x)`$ for all $`x`$ is EA-equivalent to exactly one of 28 functions, which are pairwise EA-inequivalent, hence pairwise CCZ-inequivalent [7]. All 28 are known: in Baudrin, Galissant and Perrin's database [6] they are ccz_ids 10–17, 21 and 23–31 (source 1, Yu, Wang and Li's list [4]: the Gold functions, members of the infinite families and Edel and Pott's switching classes [10]) and ccz_ids 0–9 (source 5, which the database attributes to Weng, Tan and Gong [3]).

The functions with $`F(\zeta x)=F(x)`$ are Budaghyan, Ivkovic and Kaleyski's *canonical triplicates* [2] (every exponent of the univariate form divisible by 3). Up to EA-equivalence the theorem covers every quadratic APN function with a linear self-equivalence $`(A, I)`$, $`A`$ of order 3 with no nonzero fixed point (Beierle and Leander's LE-class 113 [1]): such an $`A`$ satisfies $`A^2+A+I=0`$, so it is multiplication by $`\zeta`$ for a suitable identification $`\mathbb F_2^8\cong\mathbb F_{2^8}`$, and the quadratic part of $`F`$ is then invariant.

**Against the literature.** Three published lists collect these functions.

- Carlet, Gong and Tan [11, Appendix, Table 2] list 18 APN functions of the form $`G(x^3)`$; one is $`x^{57}`$, not quadratic, and the other 17 are 17 of the 28 (all of source 1 except ccz_id 12).
- Budaghyan, Ivkovic and Kaleyski's Table 3 [2], "all known quadratic 3-to-1 functions over $`\mathbb F_{2^8}`$ up to EA-equivalence", has 20 rows, whose ortho-derivative differential spectra are exactly those of 20 of the 28, one each. The other eight (ccz_ids 0–7) have spectra the table doesn't contain. Their Section 8 reports testing the known functions, Weng, Tan and Gong's included, and finding, apart from the infinite families, only Edel and Pott's switching functions EA-equivalent to triplicates; the table also has Weng, Tan and Gong's ninth function, as "ao 9". But all ten functions the database attributes to Weng, Tan and Gong have a self-equivalence $`(A,I)`$ as above (both censuses below), so all ten are EA-equivalent to canonical triplicates, hence to 3-to-1 functions [2, Theorem 1]. Weng, Tan and Gong's paper itself wasn't consulted: the attribution is the database's, and it matches Beierle and Leander's count of ten functions from that paper [1].
- Beierle and Leander's search for this self-equivalence [1, Table 1, class 113], time-limited like the rest of their searches, found 26 classes, all known before them, given as a lower bound. The exact number is 28.

**Duality.** In this dimension the classes pair off: under the trace form, the annihilator of the space of components of one of the 28 is the space of components of another (below), and no class is its own partner. The pairing respects the literature: $`x^3`$ is paired with $`x^9`$, the 20 classes of [2, Table 3] pair among themselves, and so do the 8 it misses. We haven't found this stated before.

## How the search goes

Write $`\mathbb F_{2^8}=\mathbb F_4^4`$ with $`\zeta\in\mathbb F_4`$, $`\bar a=a^2`$ on $`\mathbb F_4`$, and $`\mathrm{Tr}(a)=a+\bar a`$.

1. **Hermitian forms.** A quadratic form $`Q`$ on $`\mathbb F_2^8`$ with $`Q(\zeta x)=Q(x)`$ is $`Q(x)=x^*Hx`$ for a Hermitian $`4\times 4`$ matrix $`H`$ over $`\mathbb F_4`$, plus a constant: the $`\zeta`$-invariant alternating forms are a 16-dimensional space, as is $`\mathrm{Herm}_4(\mathbb F_4)`$ (they are the forms $`\mathrm{Tr}(x^*Hy)`$), and an invariant linear part is zero. So $`F`$ is determined, up to a linear map on the output, by the $`\mathbb F_2`$-space $`V`$ spanned by the matrices of its components. A Hermitian matrix of rank $`r`$ over $`\mathbb F_4`$ gives a quadratic form of rank $`2r`$ over $`\mathbb F_2`$.
2. **APN.** For $`a\ne 0`$, the derivative's linear part $`x\mapsto(\mathrm{Tr}(x^*H_ia))_i`$ has kernel $`\{x:\mathrm{tr}(H(ax^*+xa^*))=0\ \forall H\in V\}`$, which contains $`0`$ and $`a`$. So $`F`$ is APN exactly when $`V^\perp`$ (under $`\langle H,K\rangle=\mathrm{tr}(HK)`$) contains no $`ax^*+xa^*`$ with $`x\notin\{0,a\}`$: no matrix of rank 1 ($`aa^*`$, from $`x\in\mathbb F_4^*a`$) or 2 (every rank-2 Hermitian matrix has this form). Equivalently, every point of $`\mathrm{PG}(3,4)`$ lies in the radical of exactly one nonzero element of $`V`$. The same matrices decide whether $`F`$ is 3-to-1: $`F(p)=0`$ exactly when $`pp^*\in V^\perp`$, and $`F(p)=F(q)`$ exactly when $`pp^*+qq^*\in V^\perp`$, and every rank-1 or rank-2 Hermitian matrix has one of these forms. So $`F`$ is APN if and only if it is 3-to-1 (this is [2, Theorem 1] here, and [5, Prop. 18] for $`\mathbb F_4^5`$).
3. **No small ranks.** Then $`F`$ takes 85 distinct nonzero values $`S`$ on the 85 points of $`\mathrm{PG}(3,4)`$, and $`|S\cap v^\perp|`$ is the number of isotropic points of the component $`H_v`$: 45, 37, 53, 21 or 85 for rank 4, 3, 2, 1 or 0. Counting pairs, $`\sum_{v\ne0}|S\cap v^\perp|=85\cdot127`$ and $`\sum_{v\ne0}|S\cap v^\perp|^2=85\cdot127+85\cdot84\cdot63`$; with $`b+c+d+e+f=255`$ components of the five ranks these give $`c-d+3e-5f=85`$ and $`41c-49d+99e-325f=3485`$, so $`d=e=f=0`$, $`c=85`$, $`b=170`$. So every nonzero element of $`V`$ has rank 3 or 4 (the Gold-like spectrum of [2, Theorem 2], here in a few lines; for $`5\times5`$ matrices Bellini gets the ranks from Schmidt's theorems [12], and $`S`$ is the partial difference set of [11]). With step 2: $`V`$ is APN exactly when its nonzero elements have rank at least 3 and each point of $`\mathrm{PG}(3,4)`$ is the radical of exactly one of them.
4. **The search.** All rank-3 matrices are equivalent under $`\Gamma L(4,4)`$ acting by $`H\mapsto P^*H^{\sigma}P`$, so $`V`$ may be taken to contain $`H_1=\mathrm{diag}(0,1,1,1)`$. Then, point by point, the lowest point not yet covered gets the element of $`V`$ with that radical, chosen among the 280 rank-3 matrices with it, and each new coset is checked (every element of rank $`\ge3`$, the rank-3 ones on points not yet covered). Each $`V`$ containing $`H_1`$ is reached exactly once. The second element is taken up to the stabiliser of $`H_1`$ and the next point (264 choices in 4 orbits, of sizes 48, 72, 96 and 48), and each subtree's count is weighted by its orbit. The search visits $`6\times10^8`$ nodes in 1.6 hours on one core: $`W=100{,}721{,}664`$ spaces contain $`H_1`$, so there are $`N=280W=28{,}202{,}065{,}920`$ in all.
5. **Classes.** The 1,500,240 spaces written (one per subtree leaf) are all APN with 170 bent and 85 rank-6 components, and their ortho-derivative invariants (differential spectrum and extended Walsh spectrum of the ortho-derivative [8]) take 28 values. For one space of each, the stabiliser in $`\Gamma L(4,4)`$ (as pairs $`(P,\sigma)`$, $`|\Gamma L(4,4)|=5{,}922{,}201{,}600`$, the 3 scalars acting trivially) has order 3 (10 classes), 6 (4), 12 (8), 24 (2), 180 (2) or 2,040 (2: $`x^3`$ and $`x^9`$, stabilised by $`\Gamma L(1,2^8)`$).

## How it was checked

- **The mass formula, in total and class by class.** The orbits of the 28 representatives hold $`\sum|\Gamma L(4,4)|/|\mathrm{Stab}|=N`$ spaces, exactly the number the search found, so the search's spaces form exactly these 28 orbits. Weighting each of the 1,500,240 spaces by its subtree's orbit and summing per invariant gives, for every one of the 28, exactly the size of one orbit ($`|\Gamma L(4,4)|/(280\,|\mathrm{Stab}|)`$ spaces containing $`H_1`$): each invariant holds a single orbit. This checks the count against the classes, not the search conditions; that those conditions capture every APN space is steps 2–3, and the next check tests the code that applies them.
- **A second, independent enumeration** (by Claude Fable 5.2, reviewing): a different root (the identity matrix, rank 4, instead of $`H_1`$), point order, rank and radical tables, symmetry reduction, branching rule (the most constrained point, with forward checking) and classifier. It finds 125,902,080 spaces containing the identity, which is $`N\cdot170/38{,}080`$ (each space has 170 rank-4 elements; there are 38,080 rank-4 matrices, all equivalent), in the same 28 classes with the same orbit sizes.
- **A census of everything known.** Baudrin, Galissant and Perrin's database [6] has one quadratic representative of each of 3,812,324 CCZ-classes, every published list included. A separate program asks of each whether it has an $`(A,I)`$ as above: a linear $`A`$ with $`A^2+A+I=0`$ preserving every component's polar form, found column by column. Exactly 28 representatives have one (18 of source 1's 8,179, all 10 of source 5, none of the other lists, the 3,775,599 of [9] included), and their invariants are the 28 of the search, one each. The reviewer's census, by another method (component radicals first, then the two possible images of each basis vector), finds the same 28. The database records the order of each class's graph automorphism group [6]; for these 28 it is exactly 256 times our stabiliser order every time. The 256 translations act regularly on the graph, so the automorphisms fixing a point number exactly $`|\mathrm{Stab}|`$: they are our stabiliser, an independent check of it.
- **The duality.** For each representative, $`V^\perp`$ is again an APN space (85 rank-3 elements with distinct radicals, 170 of rank 4), and its invariant is another class's; the map is an involution without fixed points. (It is forced: by step 2 $`V^\perp`$ has no rank $`\le2`$, and $`V`$, which is $`(V^\perp)^\perp`$, has none by step 3; only for $`4\times4`$ matrices is $`V^\perp`$ again 8-dimensional.)
- **The code that ran.** Each binary in the logs was rebuilt from the published source and matches it byte for byte, except the timestamps every build changes. The searches in the next section found about 19 million more APN canonical triplicates (some more than once), every one with one of the 28 spectra.

All of this rests on computation, and the code is published below. This has not been peer-reviewed; corrections are welcome.

## The 28 classes

| | $`\vert\mathrm{Stab}\vert`$ | ccz_id [6] | [2, Table 3] | [11] | dual |
|---|---|---|---|---|---|
| 1 | 2,040 | 10 | Gold $`x^3`$ | no. 14 | 2 |
| 2 | 2,040 | 11 | Gold $`x^9`$ | no. 13 | 1 |
| 3 | 180 | 12 | C3, C10 | — | 4 |
| 4 | 180 | 9 | C10, C12, C14 | — | 3 |
| 5 | 24 | 13 | C4 ($`x^3+\mathrm{Tr}(x^9)`$) | no. 6 | 6 |
| 6 | 24 | 14 | sc 4 | no. 2 | 5 |
| 7 | 12 | 15 | C4 | no. 4 | 8 |
| 8 | 12 | 16 | sc 6 | no. 10 | 7 |
| 9 | 12 | 17 | sc 19 (the first of two rows so labelled) | no. 18 | 10 |
| 10 | 12 | 8 | ao 9 | — | 9 |
| 11 | 12 | 24 | sc 16 | no. 7 | 12 |
| 12 | 12 | 26 | sc 18 | no. 12 | 11 |
| 13 | 12 | 27 | sc 19 | no. 15 | 14 |
| 14 | 12 | 30 | sc 22 | no. 8 | 13 |
| 15 | 6 | 21 | sc 13 | no. 16 | 16 |
| 16 | 6 | 28 | sc 20 | no. 1 | 15 |
| 17 | 6 | 23 | sc 15 | no. 5 | 18 |
| 18 | 6 | 25 | sc 17 | no. 9 | 17 |
| 19 | 3 | 29 | sc 21 | no. 3 | 20 |
| 20 | 3 | 31 | sc 23 | no. 11 | 19 |
| 21 | 3 | 0 | — | — | 22 |
| 22 | 3 | 4 | — | — | 21 |
| 23 | 3 | 1 | — | — | 24 |
| 24 | 3 | 3 | — | — | 23 |
| 25 | 3 | 2 | — | — | 26 |
| 26 | 3 | 6 | — | — | 25 |
| 27 | 3 | 5 | — | — | 28 |
| 28 | 3 | 7 | — | — | 27 |

The "[2, Table 3]" column matches by ortho-derivative differential spectrum (the spectra are in the bundle's `results/classes.md`); "C…" are the infinite families, "sc" Edel and Pott's switching classes [10] and "ao 9" Weng, Tan and Gong's ninth function, in [2]'s labels. The "[11]" column is the function's number in Carlet, Gong and Tan's Table 2.

## Dimension 10: Bellini's searches, run one size down

Bellini's classification of quadratic APN functions on $`\mathbb F_2^{10}`$ with a self-equivalence of prime order [5] settles 298 of 299 types. The open one, type 64, is exactly the canonical triplicates: the 10-dimensional spaces of $`5\times5`$ Hermitian matrices over $`\mathbb F_4`$ whose annihilator is a maximum additive Hermitian code of minimum rank 3 [12]. Sixteen classes are known, all with a representative whose coefficients lie in $`\mathbb F_4`$, and Bellini classifies those completely (his type 73: 24 classes, Theorem 10). So his Conjecture 19, that the 16 are all, is equivalent to: every quadratic canonical triplicate APN function on $`\mathbb F_2^{10}`$ has coefficients in $`\mathbb F_4`$ up to EA-equivalence. His evidence is three searches, none exhaustive: sparse polynomials, random sparse polynomials, and switching (every completion of every codimension-2 subspace of one space per known class). They found only the 16.

Here the answer is known, so the same three searches can be scored:

| Search, in dimension 8 | APN functions found | Classes (of 28) |
|---|---|---|
| Sparse: $`x^3`$ or $`x^9`$ plus any terms with coefficients in $`\mathbb F_4`$ (this is every canonical triplicate with coefficients in $`\mathbb F_4`$, up to equivalence) | 9,437,182 | 14 |
| Sparse: $`x^3`$ or $`x^9`$ plus at most 4 terms with coefficients in $`\mathbb F_{16}`$ | 1,191,110 | 15 |
| Random: $`4\times10^8`$ polynomials with 2–14 of the 16 monomials $`x^{2^i+2^j}`$ ($`j-i`$ odd), coefficients in $`\mathbb F_4`$, $`\mathbb F_{16}`$ or $`\mathbb F_{2^8}`$ | 8,632,576 | 18 |
| Switching from one space of each class | 82,090 completions | 28 |

(The 16 monomials form two Frobenius orbits, those of $`x^3`$ and $`x^9`$, so any polynomial with coefficients in $`\mathbb F_4`$ becomes one with $`x^3`$ or $`x^9`$ and coefficient 1 after a Frobenius on the input and a scaling of the output; $`x^{33}`$, which Bellini also uses, is $`x^9`$ up to $`x\mapsto x^8`$ here.)

So the dimension-8 analogue of the conjecture's equivalent form fails: only 14 of the 28 classes have a representative with coefficients in $`\mathbb F_4`$, exactly those whose stabiliser order is divisible by 12. The other 14 have none, in any coordinates: such a representative has the graph automorphism $`(x,y)\mapsto(x^4,y^4)`$, of order 4 and fixing a point, while the automorphisms of their graphs that fix a point number only 3 or 6. The polynomial searches never find the 10 classes whose only symmetry is the triplicate one (stabiliser of order 3), although these are the largest orbits, 70% of all the spaces; of the random search's 8.6 million APN functions, 93% are in the two Gold classes. The reason is one number: a uniformly random canonical triplicate is APN with probability $`N\cdot|GL(8,2)|/2^{128}\approx4\times10^{-10}`$, so $`4\times10^8`$ uniform samples would expect about 0.2 APN functions, and the 8.6 million found all come from the structure that sparsity and subfield coefficients impose, which is symmetry. Only switching reaches the classes without it, and in dimension 8 switching is dense: one step from most classes reaches 15 to 25 of the 28, and repeated steps from $`x^3`$ alone reach all 28. If dimension 10 is like dimension 8, classes there with no symmetry beyond the triplicate one would be invisible to both polynomial searches, and switching, which reaches them here, is far sparser there: from the 16 known classes Bellini's switching found completions in only 7 of them, so it doesn't even connect the known ones. That is an analogy, not evidence against the conjecture; what it shows is that the searches' finding nothing new is weaker evidence than it looks.

## What isn't claimed

Anything in dimension 10. Triplicate functions in the wider sense of [2] (constant on the triples of some partition that isn't $`\mathbb F_4`$-multiplication), and APN functions that aren't quadratic. A proof that doesn't rest on computation, or a certificate: the two enumerations ran on one machine, and a reader can check them only by running them again.

## Code and data

The search, the stabilisers, the per-class counts, the census, the duality and the dimension-10 comparison runs, with their logs and outputs, are in [code/apn8-triplicate](code/apn8-triplicate), with the reviewer's independent enumeration and census in its `review/` folder. `python tally.py` there rechecks the classification's numbers from the logs in a second; the search itself takes 1.6 hours on one core, the comparison runs a few CPU-hours in all.

## References

1. C. Beierle, G. Leander. New instances of quadratic APN functions. IEEE Trans. Inf. Theory 68(1):670–678, 2022. [arXiv:2009.07204](https://arxiv.org/abs/2009.07204)
2. L. Budaghyan, I. Ivkovic, N. Kaleyski. Triplicate functions. Cryptogr. Commun. 15:35–83, 2023. [doi:10.1007/s12095-022-00587-2](https://doi.org/10.1007/s12095-022-00587-2), [ePrint 2021/1387](https://eprint.iacr.org/2021/1387)
3. G. Weng, Y. Tan, G. Gong. On quadratic almost perfect nonlinear functions and their related algebraic object. Workshop on Coding and Cryptography (WCC), 2013.
4. Y. Yu, M. Wang, Y. Li. A matrix approach for constructing quadratic APN functions. Des. Codes Cryptogr. 73(2):587–600, 2014.
5. E. Bellini. Quadratic APN functions of $`\mathbb F_2^{10}`$ with a self-equivalence of prime order. [arXiv:2611.18358](https://arxiv.org/abs/2611.18358), [ePrint 2026/2889](https://eprint.iacr.org/2026/2889)
6. J. Baudrin, P. Galissant, L. Perrin. Exploring the set of APN functions: dataset. Zenodo, 2026. [doi:10.5281/zenodo.24006393](https://doi.org/10.5281/zenodo.24006393) (with the paper, [ePrint 2026/2799](https://eprint.iacr.org/2026/2799))
7. S. Yoshiara. Equivalences of quadratic APN functions. J. Algebraic Combin. 35:461–475, 2012.
8. A. Canteaut, A. Couvreur, L. Perrin. Recovering or testing extended-affine equivalence. IEEE Trans. Inf. Theory 68(9):6187–6206, 2022. [arXiv:2103.00078](https://arxiv.org/abs/2103.00078)
9. C. Beierle, P. Langevin, G. Leander, A. Polujan, S. Rasoolzadeh. Millions of inequivalent quadratic APN functions in eight variables. [arXiv:2508.04644](https://arxiv.org/abs/2508.04644)
10. Y. Edel, A. Pott. A new almost perfect nonlinear function which is not quadratic. Adv. Math. Commun. 3(1):59–81, 2009.
11. C. Carlet, G. Gong, Y. Tan. Quadratic zero-difference balanced functions, APN functions and strongly regular graphs. Des. Codes Cryptogr. 78:629–654, 2016. [arXiv:1410.2903](https://arxiv.org/abs/1410.2903)
12. K.-U. Schmidt. Hermitian rank distance codes. Des. Codes Cryptogr. 86:1469–1481, 2018.
