### Question 1: Do Propositions 11 and 14 of [27], other results in [27], and standard facts establish Lemma 1?

**No.** They fail to establish Lemma 1 for two odd-weight families of pairs $(nl_2(f_1), nl_2(f_2))$: namely **$(16, 13)$, $(13, 16)$** and **$(15, 14)$, $(14, 15)$**, where $nl_2(f) = 41$ is not ruled out.

#### Standard facts used
For $h \in B_6$ and $f = f_1 \parallel f_2 \in B_7$:
1. **Range / Rothaus / Schatz bounds:** $0 \le nl_2(h) \le 18$ and $nl(h) \le 28$.
2. **Concatenation bound:** For $\{i, j\} = \{1, 2\}$, choosing $g_i \in RM(2, 6)$ with $d(f_i, g_i) = nl_2(f_i)$ and $l \in A_6$ with $d(f_j + g_i, l) = nl(f_j + g_i)$ yields $(g_1) \parallel (g_1 + l)$ or $(g_2 + l) \parallel g_2$ in $RM(2, 7)$, so $nl_2(f) \le nl_2(f_i) + nl(f_j + g_i) \le nl_2(f_i) + 28$. Moreover, writing $g_i = q_i + l_0$ with $q_i$ homogeneous of degree $2$ (or $0$) and $l_0 \in A_6$, $nl(f_j + g_i) = nl(f_j + q_i)$.
3. **Symmetry:** $(f_2 \parallel f_1)(x_1, \dots, x_6, x_7) = (f_1 \parallel f_2)(x_1, \dots, x_6, x_7 + 1)$, so $nl_2(f_1 \parallel f_2) = nl_2(f_2 \parallel f_1)$ (Remark 15 of `ws-ccds-2018.txt#L373-L374`).
4. **Parity facts:** Every codeword in $RM(r, n)$ with $r < n$ has even Hamming weight (its weight mod $2$ is the ANF coefficient of $x_1 \cdots x_n$). Therefore:
   - On $B_6$ ($1 < 2 < 6$): $nl(h) \equiv nl_2(h) \equiv \mathrm{wt}(h) \pmod 2$. In particular, if $nl_2(h)$ is odd, then $nl(h + g)$ is odd for every $g \in RM(2, 6)$, so $nl(h + g) \le 27$.
   - On $B_7$ ($2 < 7$): $nl_2(f) \equiv \mathrm{wt}(f) = \mathrm{wt}(f_1) + \mathrm{wt}(f_2) \equiv nl_2(f_1) + nl_2(f_2) \pmod 2$.
     - If $nl_2(f_1) \equiv nl_2(f_2) \pmod 2$, $\mathrm{wt}(f)$ and $nl_2(f)$ are **even**, so $nl_2(f) < 42 \iff nl_2(f) \le 40$.
     - If $nl_2(f_1) \not\equiv nl_2(f_2) \pmod 2$, $\mathrm{wt}(f)$ and $nl_2(f)$ are **odd** (and $\deg(f) = 7$), so $nl_2(f) < 42$ only gives $nl_2(f) \le 41$; proving $nl_2(f) \le 40$ requires $nl_2(f) \le 39$.

*(Note: throughout Section 4 of `ws-ccds-2018.txt#L185-L261`, because Definition 5 took index 5, references to "Observations 5, 6, 7" refer to Observations 6, 7, 8 respectively.)*

#### Systematic case analysis over $(a, b) = (nl_2(f_1), nl_2(f_2)) \in \{0, \dots, 18\}^2 \setminus \{15, 16\}^2$

Lemma 1 of `wang-1809.04864.txt#L135-L136` asserts: *"If $nl_2(f) > 40$, then $15 \le nl_2(f_i) \le 16$, for $i = 1, 2$."* By contraposition, one needs $nl_2(f) \le 40$ for every $(a, b) \notin \{15, 16\}^2$:

1. **$\max(a, b) = 18$ (all $(18, b)$ and $(a, 18)$, $0 \le a, b \le 18$, even and odd $\mathrm{wt}(f)$) — Established.**
   Proposition 11, Case 1 of `ws-ccds-2018.txt#L289-L296` uses Lemma 10 and Observation 1 ($nl(f_i + g) \le 22$ whenever $nl_2(f_i) = 18$) to get $nl_2(f) \le 22 + \min(a, b) \le 22 + 18 = 40$ (and $\le 39$ when $\min(a, b) \le 17$).

2. **$\max(a, b) = 17$ (all $(17, b)$ and $(a, 17)$, $0 \le a, b \le 17$, even and odd $\mathrm{wt}(f)$) — Established.**
   Proposition 11, Case 2 of `ws-ccds-2018.txt#L298-L305` uses Observation 2 and $d(fun_2, fun_1) = 1$ ($nl(f_i + g) \le 23$ whenever $nl_2(f_i) = 17$) to get $nl_2(f) \le 23 + \min(a, b) \le 23 + 17 = 40$ (and $\le 39$ for even $\min(a, b) \le 16$).

   The remaining pairs outside $\{15, 16\}^2$ are precisely those with **$\max(a, b) \le 16$ and $\min(a, b) \le 14$**. For these, [27] relies on Proposition 14 (`ws-ccds-2018.txt#L335-L336`): *"If $nl_2(f_1) \le 16$ and $nl_2(f_2) \le 15$, then $nl_2(f) < 42$."* Crucially, **$< 42$ only means $\le 41$**, and Proposition 14's four-case proof (`(16,15)`, `(16,14)`, `(15,15)`, and `(<15, <15)`) actually omits `(16, <=13)` and `(15, <=14)`.

3. **$\min(a, b) \le 12$ and $\max(a, b) \le 16$ (even and odd $\mathrm{wt}(f)$) — Established.**
   By the concatenation and Rothaus bounds, $nl_2(f) \le \min(a, b) + 28 \le 12 + 28 = 40$.

4. **$(13, 13)$ ($\mathrm{wt}(f)$ even) — Established.**
   Proposition 14, Case 4 gives *"nl2(f) <= 13 + 28 = 41"*; since $nl_2(f)$ is even, $nl_2(f) \le 40$ (or directly $13 + 27 = 40$ by odd-weight parity on $B_6$).

5. **$(13, 15)$ and $(15, 13)$ ($\mathrm{wt}(f)$ even) — Established (by standard facts, though skipped in Proposition 14's case split).**
   Approximating the $nl_2 = 13$ half gives $nl_2(f) \le 13 + 28 = 41$; since $13 + 15$ is even, $nl_2(f)$ is even, so $nl_2(f) \le 40$ (or directly $13 + 27 = 40$).

6. **$(14, 14)$ ($\mathrm{wt}(f)$ even) — Established.**
   Observation 8 of `ws-ccds-2018.txt#L227-L228` states: *"Let $f \in B_6$ and $nl_2(f) = 14$. Then $NFh_f(r) = 0$, for $r > 26$"* (i.e., $nl(h + g) \le 26$ for all $g \in RM(2, 6)$ when $nl_2(h) = 14$). Proposition 14, Case 4 gives $nl_2(f) \le 14 + 26 = 40$.

7. **$(13, 14)$ and $(14, 13)$ ($\mathrm{wt}(f)$ odd) — Established, using Observation 8 of [27].**
   Proposition 14, Case 4 alone only gives *"nl2(f) <= 13 + 28 = 41"*, which does **not** exclude $41$ for odd-weight $f$. However, approximating the $nl_2 = 13$ half ($d(f_i, g_i) = 13$) and applying Observation 8 of [27] to the $nl_2 = 14$ half $f_j$ ($nl(f_j + g_i) \le 26$) yields $nl_2(f) \le 13 + 26 = 39 \le 40$.

8. **$(16, 14)$ and $(14, 16)$ ($\mathrm{wt}(f)$ even) — Established.**
   Proposition 14, Case 2 and Remark 15 of `ws-ccds-2018.txt#L349-L374` prove $nl_2(f) < 42$ via Lemma 12. Since $16 + 14$ is even, $nl_2(f)$ is even, so $nl_2(f) < 42 \implies nl_2(f) \le 40$.

9. **$(16, 13)$ and $(13, 16)$ ($\mathrm{wt}(f)$ odd) — LEFT OPEN ($nl_2(f) = 41$ not excluded).**
   Here $\mathrm{wt}(f)$ and $nl_2(f)$ are odd ($\deg(f) = 7$, so Theorem 20 of [27] on $RM(4, 7)$ does not apply), and Proposition 14's bound $< 42$ (which also omits this case in its proof) only means $nl_2(f) \le 41$. Let $nl_2(f_i) = 16$ and $nl_2(f_j) = 13$. If $f_i \bmod RM(2, 6)$ is affine equivalent to $fun_4, fun_5, fun_6,$ or $fun_7$ of [27], Observation 6 gives $NFh_{f_i}(28) = 0$, hence $nl_2(f) \le 13 + 26 = 39$. **However, when $f_i \bmod RM(2, 6)$ is affine equivalent to $fun_3 = x_1x_2x_6 + x_1x_3x_5 + x_2x_3x_4$ of [27]**, $NFh_{fun_3}(28) = 64 > 0$, so concatenation only gives $\min(13 + 28, 16 + 27) = 41$. Because [27] provides **no** classification or $NFh$ values for $B_6$ functions with $nl_2 = 13$, nothing in [27] (including Lemma 12) or standard facts rules out $nl_2(f) = 41$.

10. **$(15, 14)$ and $(14, 15)$ ($\mathrm{wt}(f)$ odd) — LEFT OPEN ($nl_2(f) = 41$ not excluded).**
    Again $\mathrm{wt}(f)$ and $nl_2(f)$ are odd ($\deg(f) = 7$); Proposition 14 only claims $nl_2(f) < 42$ (i.e., $\le 41$) and omits $(15, 14)$ from its proof. Concatenation with Observation 8 and parity gives only $\min(15 + 26, 14 + 27) = 41$. Nor do the remaining observations of [27] close this case, for two independent reasons (letting $nl_2(f_i) = 15$, $nl_2(f_j) = 14$):
    - **When $f_i \sim fun_8 = x_1\cdots x_6 + fun_3 \pmod{RM(2, 6)}$:** Observation 7 of `ws-ccds-2018.txt#L223-L225` gives $NFh_{fun_8}(15) = 112$ and $NFh_{fun_8}(27) = 64$, **without** stating $NFh_{fun_8}(25)$, while Observation 8 states $NFh_{fun_k}(14) \le 64$ for all $9 \le k \le 18$ **without** stating $NFh_{fun_k}(26)$ (which in fact exceeds $112$ for $k = 9, 11, 12, 13$). Thus Lemma 12 cannot be applied with $(n_2, n_1) = (14, 27)$, $(16, 25)$, or $(15, 26)$ from what [27] proves.
    - **Incomplete/false $nl_2 = 15$ classification in [27]:** For other $nl_2 = 15$ classes, $NFh_{f_i}(27) = 0$ would yield $nl_2(f) \le 14 + 25 = 39$. However, Observation 4 of `ws-ccds-2018.txt#L181-L183` (*"$f + g$ is affine equivalent to one of the functions $x_1x_2x_3x_4x_5x_6 + fun_i$, where $3 \le i \le 7$"*) is **false**: $x_1\cdots x_6 + fun_7$ actually has $nl_2 = 17$, and three of the seven true $nl_2 = 15$ classes ($fun_{10}, fun_{11}, fun_{12}$ in Wang's Lemma 3) are omitted from Observations 4 and 7 of [27].

---

### Question 2: Does anything else in Wang's paper cover the open cases, or does the main theorem's proof have a gap?

**The main theorem's proof has a genuine gap.** Nothing else in `wang-1809.04864.txt` addresses $(16, 13)$, $(13, 16)$, $(15, 14)$, or $(14, 15)$:
- The paragraph before Lemma 1 (`wang-1809.04864.txt#L127-L134`) only sketches $nl_2(f_1) \in \{17, 18\}$.
- Lemmas 2–6 classify and tabulate $NFh$ and $S_{16}$-intersections exclusively for $nl_2 \in \{15, 16\}$.
- Lemmas 8, 9, and 10 assume $(nl_2(f_1), nl_2(f_2)) = (15, 15)$, $(16, 16)$, and $(16, 15)$ respectively, and Theorem 11 (`wang-1809.04864.txt#L361-L365`) concludes directly: *"By Lemmas 1, 8, 9 and 10, $nl_2(f) \le 40$ for any $f \in B_7$."*

*(Remark on repairability from the two papers' combined data:* For $(15, 14)$ and $(14, 15)$, a reader *could* synthesize an unstated proof by combining Wang's corrected Lemma 3, Lemma 5(6)–(12) — which supply the missing $nl_2 = 15$ classes and $NFh_{fun_6}(25) = 0$ — and Lemma 7 with Observation 8 of [27]: $nl_2(f) > 40$ forces $f_i \sim fun_6$ via $Fh_{f_j}(14) \subseteq Fh_{f_i}(27)$, $NFh_{f_j}(26) \ge 112$ via $Fh_{f_i}(15) \subseteq Fh_{f_j}(26)$, and then $128 \le NFh_{f_j}(16) \le NFh_{fun_6}(25) + NFh_{fun_6}(27) = 64$, a contradiction. **By contrast, $(16, 13)$ and $(13, 16)$ with $f_i \sim fun_1$ cannot be closed even by pooling every result in both papers**, as neither paper contains any data on $B_6$ functions with $nl_2 = 13$.)

---

### Question 3: Other steps in Wang's proof (Lemmas 7–10) that do not follow as written

Lemma 7 is sound. In Lemmas 8–10, however, there is one **fatal computational/logical error** (Item 1) along with several technical misstatements and unproved steps (Items 2–5):

1. **False bound in Lemma 6(4) invalidating Cases 2 and 3 of Lemma 10:**
   In Lemma 10 (`wang-1809.04864.txt#L321-L360`), after restricting to $i_2 \in \{7, 9, 10, 11, 12\}$, Case 2 ($i_1 = 2$) argues:
   > *"By Lemma 6, $|(g(A^{-1}x) + Fh_{fun_{i_2}}(25)) \cap S_{16}| \ge |Fh_{fun_2}(16) \cap S_{16}| = 47$. Therefore, $i_2 = 7$."*

   Case 3 ($i_1 = 4$) similarly uses $\ge 43$ to conclude *"Therefore, $i_2 = 7$."* Both rely on Lemma 6(4) (`wang-1809.04864.txt#L222-L224`), which claims $|(g_{12} + Fh_{fun_{12}}(25)) \cap S_{16}| < 30$ for every $g_{12} \in Fh_{fun_{12}}(25)$. **This claim is false.** Direct computation on $fun_{12}$ (`wang-1809.04864.txt#L167-L168`) confirms $NFh_{fun_{12}}(15) = 66$, $NFh_{fun_{12}}(25) = 414$, and $|Fh_{fun_{12}}(15) \cap S_{16}| = 17$, but for the unique element
   $$g_{12} = x_1x_5 + x_1x_6 + x_2x_3 + x_2x_6 + x_3x_4 + x_3x_6 \in Fh_{fun_{12}}(25),$$
   one has $|(g_{12} + Fh_{fun_{12}}(25)) \cap S_{16}| = \mathbf{49}$ (the 414 translates have intersection sizes $15^{154}, 16^{42}, 19^{28}, 21^{63}, 22^{84}, 23^{42}, 49^1$). Since $49 \ge 47 > 43$ (and $NFh_{fun_{12}}(25) = 414 \ge 384 > 224$), **$i_2 = 12$ is not eliminated in either Case 2 or Case 3 of Lemma 10 as written.** *(It can be eliminated by the pairwise-$S_{16}$-difference test, since inside that 49-element set every element has pairwise-$S_{16}$ degree $\le 10$.)*

2. **Linear terms from $x_m^2 = x_m$ over $\mathbb{F}_2$ make set inclusions and equalities in Lemmas 9–10 literally false:**
   By Definition 4 (`wang-1809.04864.txt#L170-L176`), $Fh_f(r)$ contains only purely homogeneous quadratic polynomials $\sum_{1 \le u < v \le 6} a_{uv} x_u x_v$ (zero linear part). Over $\mathbb{F}_2$, substituting $x \mapsto Ax$ or $A^{-1}x$ into a homogeneous quadratic $q$ generally produces nonzero linear terms via $x_m^2 = x_m$. Consequently:
   - Lemma 9 (`wang-1809.04864.txt#L268`): *"$Fh_{fun_{i_1}(A^{-1}x)}(16) \subseteq g(A^{-1}x) + Fh_{fun_{i_2}}(26)$"*, and Lemma 10 (`wang-1809.04864.txt#L323-L344`): *"$Fh_{fun_2(A^{-1}x)}(16) \subseteq g(A^{-1}x) + Fh_{fun_{i_2}}(25)$"* (and analogously for $fun_4$) are **false** whenever $g(A^{-1}x)$ has a nonzero linear part (the LHS and RHS are then disjoint, and *"$g(A^{-1}x) \in Fh_{fun_7}(25)$"* on lines 341, 360 is likewise false).
   - Lemma 9 (`wang-1809.04864.txt#L295`) *"$h_i(Ax) = g + k_i$"* and Lemma 10 (`wang-1809.04864.txt#L332-L352`) *"$h_i(A^{-1}x) = g(A^{-1}x) + k_i$"* only hold **modulo $A_6$** (i.e., after projecting $\pi_2$ onto homogeneous degree-2 terms). One must also note that the translation $b$ in $fun_{i_2}(Ax + b)$ shifts quadratics only by affine terms and thus disappears under $\pi_2$.

3. **Omitted "modulo $RM$" qualifications, undefined $A, g$ in Lemma 10, and $g \equiv 1$ edge case:**
   - Lemma 8 (`wang-1809.04864.txt#L246`) states *"$f_i$ and $f_j$ are affine equivalent to $fun_6$"* instead of *modulo $RM(2, 6)$*, and Definition 4 (line 178) only states affine invariance of $NFh_f$, not invariance modulo $RM(2, 6)$.
   - Lemma 9 (`wang-1809.04864.txt#L260-L264`) states *"$f$ is affine equivalent to $fun_{i_1} \parallel (fun_{i_2}(Ax + b) + g)$"*, omitting **"modulo $RM(2, 7)$"**, and allows *"$g$ ... of degree $0$ or $2$"*; if $g \equiv 1$ ($\deg 0$), $1 \notin Fh_{fun_4}(26)$ (the constant $1$ must be absorbed into $x_7 \in RM(2, 7)$ so $g = 0$ or homogeneous of degree $2$).
   - Lemma 10 (`wang-1809.04864.txt#L312-L324`) never defines $A$, $b$, or $g$ at all before using them in Cases 1–3, nor explains why $g \in Fh_{fun_1}(28)$ or $\pi_2(g(A^{-1}x)) \in Fh_{fun_{i_2}}(25)$ (this relies on $0 \in Fh_{fun_i}(nl_2(fun_i))$, which holds for $i \in \{2, 4, 7, 9, 10, 11, 12\}$, though line 180's claim that it holds for all $1 \le i \le 12$ is false for $i = 3, 8$, where $nl(fun_3) = 18$ and $nl(fun_8) = 19$).

4. **Unproved $GL_6(\mathbb{F}_2)$-invariance of $|Fh_{h(Ax)}(r) \cap S_{16}|$:**
   Lemma 9 (line 283) and Lemma 10 (lines 318, 326, 347) apply Lemma 6 to $fun_k(Ax)$ and $fun_k(A^{-1}x)$, silently assuming $|Fh_{h(Ax)}(r) \cap S_{16}| = |Fh_h(r) \cap S_{16}|$; this requires noting that $q \mapsto \pi_2(q(A^{-1}x))$ is a bijection on homogeneous quadratics preserving $nl(\cdot)$ and hence $S_{16}$.

5. **Minor misprints, miscount, and omitted $(15, 16)$ symmetry:**
   - Lemma 9, Case 1 (`wang-1809.04864.txt#L281-L283`) twice writes $Fh_{fun_6}(26)$ instead of $Fh_{fun_4}(26)$ (carrying over [27]'s numbering; in Wang's paper $NFh_{fun_6}(26) = 0$).
   - Lemma 9 (line 299) and Lemma 10 (line 334) state $|\{h \in \{h_1, \dots, h_{47}\} \mid |(h + \{h_1, \dots, h_{47}\}) \cap S_{16}| \ge 13\}| = 45$; the exact count is **$46$** (harmless since $46 > 22$, and line 339's threshold $\ge 12$ vs. $\ge 13$ still points in the valid direction).
   - Lemma 8 (lines 241–244) prints $nl(f_2)$ and $nl(f)$ for $nl_2(f_2)$ and $nl_2(f)$, and both Lemmas 8 and 10 use parity silently. Finally, Lemma 10 only states $(nl_2(f_1), nl_2(f_2)) = (16, 15)$, omitting a one-line symmetry remark for $(15, 16)$ before Theorem 11.
