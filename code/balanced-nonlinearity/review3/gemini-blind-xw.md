# Gemini 4 Neon (XHigh), blind: Xu-Wang's argument for general m

Asked 2026-12-16 17:02-17:11 ET through agy 1.5.32 (`--model gemini-4-neon-xhigh -p`), run from a scratch folder holding only the two papers (PDF and text extraction): [XW] ePrint 2026/2797 and [LXW] arXiv 2610.17897v2. It saw nothing of ours: not the page, the README or the earlier reviews. The prompt is `prompt-blind.txt`; the reply below is as received, except that its links into that scratch folder are reduced to their text. Its code is `gemini_blind_windows.py`, run here: `gemini_blind_windows.log`.

---

### Conclusion

The proof in xu-wang-2026-2797.pdf is sound and **closes for every $m \ge 5$**, becoming strictly simpler as $m$ grows:
- **$m \ge 8$:** (10) and (11) produce an **empty real interval** for $s$. Neither integrality/parity of $s$ nor Section 4.1.3 is needed.
- **$m = 7$:** (10) and (11) leave a nonempty real interval containing **no integer** $s$. Neither parity of $s$ nor Section 4.1.3 is needed.
- **$m = 6$:** (10) and (11) leave the single **odd** integer $s = 907$, contradicting that $s$ is even. Section 4.1.3 is not needed.
- **$m = 5$:** (10) and (11) leave $s = 202$, and Section 4.1.3 closes it.
- **$m = 4$:** Xu–Wang's argument **does not close**. After (10) and (11) eliminate $k \in \{64, 72\}$, the case $k = 56$ leaves $s \in \{40, 42\}$. Section 4.1.3 closes $s = 40$ but **fails at $s = 42$** in both of its numerical steps ($z \le 6$ fails $z < 4$, and even given $z = 0$ the energy interval $[52, 284/5]$ contains $54 \equiv 2 \pmod 4$). That is why lou-xu-wang-2610.17897v2.pdf needed extra bent-distance arguments (Lemmas 5–6) at $m = 4$.

Combined with $m = 4$ from lou-xu-wang-2610.17897v2.pdf, this settles Open Problem 4 affirmatively for **every $m \ge 4$**: every balanced $f \in B_{2m}$ satisfies $\mathrm{nl}(f) \le 2^{2m-1} - 2^{m-1} - 4$ (Walsh peak $\ge 2^m + 8$).

---

### 1. Step-by-step generalization to general $m \ge 4$

Set $M = 2^m$ and $K = M + 4$. Suppose $f \in B_{2m}$ is balanced ($W_f(0)=0$) with $\max_\omega |W_f(\omega)| \le K$. (For $m \ge 2$, $\mathrm{nl}(f)$ is even for balanced $f$, so excluding $|W_f| \le K$ proves $\mathrm{nl}(f) \le 2^{2m-1} - 2^{m-1} - 4$.)

#### Lemma 1 (quadratic Walsh spectrum and weights)
For any quadratic $Q \in B_{2m-1}$ with $Q(0)=0$ and polar rank $2r$ ($0 \le r \le m-1$), $H_{2m-1}((-1)^Q)$ is supported on an affine subspace of size $2^{2r}$ with all nonzero values $\pm 2^{2m-1-r}$, so
$$\|H_{2m-1}((-1)^Q)\|_1 = 2^{2m-1+r}, \qquad k := \mathrm{wt}(Q) \in \{2^{2m-2},\; 2^{2m-2} \pm 2^{2m-2-r}\}$$
(with $2^{2m-1}$ excluded at $r=0$ since $Q(0)=0$). **Holds for all $m \ge 1$.**

#### Lemma 2 (Walsh residue mod 16)
For any balanced $f \in B_{2m}$ ($m \ge 2$), expanding $(-1)^{a\cdot x} = \prod_{i=1}^{2m}(1 - 2a_i x_i)$ gives
$$W_f(a) = \sum_{I \subseteq [2m]} (-2)^{|I|} a^I \sum_{x:\, x_i = 1\,(\forall i \in I)} (-1)^{f(x)}.$$
The $|I|=0$ term vanishes by balance. For $1 \le |I| < 2m$, the inner sum has $2^{2m-|I|}$ (even) $\pm 1$ summands, so it is even and the term is divisible by $2^{|I|+1}$; for $|I|=2m$, $(-2)^{2m} = 2^{2m}$ is divisible by $16$ since $2m \ge 4$. Hence $4 \mid W_f(a)$ and modulo $4$, $W_f(a)/4$ has only linear and even quadratic terms. Reducing modulo $2$ gives $L(a) = \bigoplus_{i \in J} a_i$, whose integer lift satisfies
$$\bigoplus_{i \in J} a_i = \frac{1 - \prod_{i \in J}(1-2a_i)}{2} \equiv \sum_{i \in J} a_i - 2\sum_{\substack{i < j \\ i,j \in J}} a_i a_j \pmod 4.$$
Subtracting $L(a)$ leaves $2R(a) \pmod 4$ with $R \in B_{2m}$, $\deg(R) \le 2$, $L(0)=R(0)=0$. **Holds for all $m \ge 2$** (independent of $K$).

#### Congruence (2)
If $L = 0$, then $8 \mid W_f(\omega)$ everywhere. For **$m \ge 3$**, $8 \mid M$, so $|W_f(\omega)| \le M + 4$ forces $|W_f(\omega)| \le M$. Since $W_f(0) = 0$, Parseval gives $\sum_\omega W_f(\omega)^2 \le (M^2 - 1)M^2 < M^4$, contradiction. Thus $L \neq 0$.

An invertible linear change of variables turns $L(a, c)$ into $c$ for $(a, c) \in \mathbb{F}_2^{2m-1}\times \mathbb{F}_2$, giving $W_h(a,c) \equiv 4c + 8(Q(a) \oplus c(a\cdot t \oplus \alpha)) \pmod{16}$ with $Q \in B_{2m-1}$ quadratic and $Q(0)=0$. Shifting $g(x) = h(x \oplus \delta)$ with $\delta = (t, \alpha)$ gives $W_g(a, c) = (-1)^{a\cdot t + c\alpha} W_h(a, c)$. For $c = 0$, $\pm 8Q(a) \equiv 8Q(a) \pmod{16}$; for $c = 1$ with $\beta = a\cdot t \oplus \alpha \in \{0,1\}$, $(1 - 2\beta)(4 + 8(Q(a)\oplus \beta)) \equiv 4 + 8(Q(a)\oplus\beta) - 8\beta \equiv 4 + 8Q(a) \pmod{16}$. Thus
$$W_g(a, c) \equiv 4c + 8Q(a) \pmod{16}. \tag{$2_m$}$$
**Holds for all $m \ge 3$** (uses $8 \mid M$; fails at $m = 2$).

#### Four-block decomposition (3)–(7) and Lemma 3 / (8)
Write $g = g_0\|g_1\|g_2\|g_3$ ($g_i \in B_{2m-2}$), $A_i = W_{g_i}$, $S_{ij}(u) = W_g(u, i, j)$, $q_j(u) = Q(u, j)$ for $u \in \mathbb{F}_2^{2m-2}$. Equations (3)–(6) hold unchanged for all $m \ge 3$, giving $A_0, A_1 \equiv 2 \pmod 4$, $A_2, A_3 \equiv 0 \pmod 4$.

Now **$M \equiv 0 \pmod{16}$** enters (so **$m \ge 4$**; fails at $m = 3$ where $M = 8 \not\equiv 0 \pmod{16}$):
- $S_{j0} \equiv 8q_j \pmod{16}$ and $|S_{j0}| \le M + 4$ imply $|S_{j0}| \le M$ when $q_j = 0$ and $|S_{j0}| \le M - 8$ when $q_j = 1$. Since $M^2 - (M - 8)^2 = 16(M - 4)$,
  $$S_{j0}(u)^2 \le M^2 - 16(M - 4)q_j(u).$$
- Setting $t_j(u) = (-1)^{q_j(u)} S_{j1}(u)$, both $q_j = 0$ and $q_j = 1$ give $t_j \equiv 4 \pmod{16}$ and $|t_j| \le M + 4$, forcing $-(M - 4) \le t_j(u) \le M + 4$.

Define $C = \sum_{u,j} t_j(u)$, $D = \sum_{u,j}(M^2 - 16(M-4)q_j(u) - S_{j0}(u)^2)$, and
$$F = \sum_{u,j}(M + 4 - t_j(u))(t_j(u) + M - 4) = \sum_{u,j}\bigl(M^2 - 16 + 8t_j(u) - t_j(u)^2\bigr).$$
Note the coefficient $+8$ of $t_j$ is independent of $m$. Every summand of $D$ and $F$ is $\ge 0$, and the $(u,j)=(0,0)$ term of $D$ is $M^2$ (since $S_{00}(0) = q_0(0) = 0$), so $D \ge M^2$ and $F \ge 0$. Summing $D + F$ over the $M^2/2$ pairs $(u, j)$ and using $t_j^2 = S_{j1}^2$ and Parseval $\sum_{u,i,j} S_{ij}(u)^2 = M^4$:
$$D + F = \frac{M^2}{2}(2M^2 - 16) - 16(M-4)k + 8C - M^4 = -8M^2 - 16(M-4)k + 8C.$$
With $V(x, j) = ((-1)^{g_{2j}(x)} - (-1)^{g_{2j+1}(x)})/2 \in \{-1,0,1\}$, $S_{j1} = 2(H_{2m-1}V)(\cdot, j)$, and $\sigma = (-1)^Q$, self-adjointness and Lemma 1 give $C = 2\langle V, H_{2m-1}\sigma\rangle \le 2\|H_{2m-1}\sigma\|_1 = 2^{2m+r} = M^2 2^r$. Thus **Lemma 3 for general $m \ge 4$** is
$$D \ge 2^{2m}, \qquad C = 2^{2m} + 2(2^m - 4)k + \frac{D + F}{8} \le 2^{2m+r}. \tag{$8_m$}$$
(Unsigned Table 1 generalizes to $4E(u) \le 4M^2 + 16M + 32 - 16(M-4)(q_0+q_1)$, yielding only $k \le \frac{M^2}{4} + \frac{3M^2}{2(M-4)}$, never excluding maximal-rank weights.) **Holds for every $m \ge 4$.**

#### Exclusion of smaller polar ranks ($0 \le r \le m - 2$)
Using $D \ge M^2$ and $F \ge 0$ in $(8_m)$ gives $C \ge \frac{9}{8}M^2 + 2(M - 4)k$.
- **$r = 0$:** $C \ge \frac{9}{8}M^2 > M^2$.
- **$1 \le r \le m - 2$:** Lemma 1 gives $k \ge \frac{M^2}{4}(1 - 2^{-r})$, so
  $$\frac{C - M^2 2^r}{M^2} \ge \frac{9}{8} + \frac{M - 4}{2}(1 - 2^{-r}) - 2^r = \frac{M}{2} - \frac{7}{8} - \left(2^r + \frac{M/2 - 2}{2^r}\right).$$
  Since $2 \le 2^r \le M/4$, we have $(2^r - 2)(M/4 - 2^r) \ge 0 \iff 2^r + \frac{M/2}{2^r} \le 2 + \frac{M}{4}$, whence
  $$\frac{C - M^2 2^r}{M^2} \ge \frac{M}{4} - \frac{23}{8} + 2^{1-r} > 2^{m-2} - \frac{23}{8} > 0 \qquad (\forall m \ge 4).$$
**Holds for every $m \ge 4$** (and strengthens with $m$). Note also that at maximal rank $r = m-1$ with $k = \frac{M^2}{4} + \frac{M}{2}$, $(8_m)$ gives $C - \frac{M^3}{2} \ge \frac{M(M-32)}{8}$, already excluding the largest weight for every $m \ge 6$.

#### Maximal polar rank $2r = 2m - 2$: relations (10) and (11)
The radical of $Q \in B_{2m-1}$ is $1$-dimensional. Putting it in the $(2m-1)$-th frequency coordinate (via an invertible linear map on the first $2m-1$ variables, which only permutes frequencies and leaves $k, C, D, F$ invariant) gives $Q(u, j) = p(u) \oplus \lambda j$ with $p \in B_{2m-2}$ quadratic bent and $p(0)=0$. Define $U(x, j) = (\chi_{2j}(x) + \chi_{2j+1}(x))/2$, $V(x, j) = (\chi_{2j}(x) - \chi_{2j+1}(x))/2$ ($\chi_i = (-1)^{g_i}$), $s = |\mathrm{supp}(U)|$, $z = |\mathrm{supp}(U(\cdot, 0))|$. Balance gives $0 = S_{00}(0) = 2\sum U$, so **$s$ is even**.

Parseval for $S_{\eta 0} = 2 H_{2m-1} U(\cdot, \eta)$ gives $\sum_{u,\eta} S_{\eta 0}(u)^2 = 4 \cdot 2^{2m-1} s = 2M^2 s$. Substituting into $D = \frac{M^4}{2} - 16(M-4)k - 2M^2 s$ and into $(8_m)$ yields **$(10_m)$**:
$$s = \frac{M^2}{4} - \frac{8(M-4)}{M^2}k - \frac{D}{2M^2} \le \frac{M^2}{4} - \frac{8(M-4)}{M^2}k - \frac{1}{2}, \qquad C = \frac{M^2}{4}\left(\frac{M^2}{4} + 4 - s\right) + \frac{F}{8} \ge \frac{M^2}{4}\left(\frac{M^2}{4} + 4 - s\right). \tag{$10_m$}$$

Since $q_1 = q_0 \oplus \lambda$ and $S_{\eta 1}(u) = 2(H_{2m-2}V(\cdot,0)(u) + (-1)^\eta H_{2m-2}V(\cdot,1)(u))$, Parseval on $\mathbb{F}_2^{2m-2}$ gives
$$\sum_u t_0 t_1 = (-1)^\lambda 4 \sum_u \bigl((H_{2m-2}V(\cdot,0))^2 - (H_{2m-2}V(\cdot,1))^2\bigr) = (-1)^\lambda M^2\bigl((\tfrac{M^2}{4} - z) - (\tfrac{M^2}{4} - (s-z))\bigr) = (-1)^\lambda M^2(s - 2z).$$
Since $t_j \le K$ and $0 \le z \le s$, expanding $0 \le \sum_u (K - t_0)(K - t_1)$ yields **$(11_m)$**:
$$K C \le \frac{M^2}{4} K^2 + (-1)^\lambda M^2(s - 2z) \le \frac{M^2}{4} K^2 + M^2 s. \tag{$11_m$}$$
**Both $(10_m)$ and $(11_m)$ hold for every $m \ge 4$.**

#### Section 4.1.3 (parity argument for $k = \frac{M^2}{4} - \frac{M}{2}$)
Split this into its algebraic backbone (holds for **every $m \ge 4$**) and its two numerical deductions (specific to small $s - s_{\min}$):
1. *Algebraic backbone (all $m \ge 4$):* Since $k \neq M^2/4$, $\lambda = 0$, so $q_0 = q_1 = p$ and $4 H_{2m-2} U(\cdot, 0) = S_{00} + S_{10} \equiv 16p \equiv 0 \pmod{16}$, hence $4 \mid H_{2m-2} U(\cdot, 0)$. Setting $\epsilon = H_{2m-2}((-1)^p)/2^{m-1} \in \{\pm 1\}^{M^2/4}$, Walsh inversion gives $\sum_x \epsilon(x) = 2^{m-1}$, so $\epsilon$ has $2^{2m-3} - 2^{m-2}$ (**even**) negative entries, while $A_0(0) = 2^{2m-2} - 2\mathrm{wt}(g_0) \equiv 2 \pmod 4$ makes $\mathrm{wt}(g_0)$ **odd**. Transformation in the radical gives $H_{2m-1}((-1)^Q)(x,j) = M\epsilon(x)\mathbf{1}_{j=\lambda}$, so $C = 2M \sum_x V(x, 0)\epsilon(x)$. Thus **if $z = 0$**, then $V(\cdot, 0) = \chi_0$ and
   $$\frac{C}{2^{m+1}} = \sum_{x \in \mathbb{F}_2^{2m-2}} \chi_0(x)\epsilon(x) = 2^{2m-2} - 2d(\chi_0, \epsilon) \equiv 2 \pmod 4.$$
2. *Numerical deductions (fail at $m = 4, s = 42$):* Combining $(10_m)$ and $(11_m)$ with $\lambda = 0$ gives
   $$z \le \frac{M + 8}{8}\bigl(s - s_{\min}(m)\bigr), \qquad \frac{M}{8}\left(\frac{M^2}{4} + 4 - s\right) \le \frac{C}{2^{m+1}} \le \frac{M}{8}\left(K + \frac{4s}{K}\right) - \frac{M}{K}z.$$
   - For $4 \mid H_{2m-2} U(\cdot, 0)$ and $|H_{2m-2} U(\cdot, 0)| \le z$ to force $z = 0$, we need $z < 4$.
   - When $z = 0$, the interval for $C/2^{m+1}$ has lower endpoint $\frac{M}{8}(\frac{M^2}{4} + 4 - s) \equiv 0 \pmod 4$ (for $m \ge 5$, $4 \mid \frac{M}{8}$; at $m = 4$, $2 \mid (68 - s)$ since $s$ is even) and width $\frac{M(M+8)}{8(M+4)}(s - s_{\min}(m))$, which misses $2 \pmod 4$ iff this width is $< 2$.

---

### 2. Exact range of $s$ from $(10_m)$–$(11_m)$ and closing behavior by $m$

Combining $(10_m)$ and $(11_m)$ and dividing by $M^2/4$ gives $K(\frac{M^2}{4} + 4 - s) \le K^2 + 4s$, i.e. $(K + 4)s \ge K(\frac{M^2}{4} + 4 - K) = (M+4)\frac{M(M-4)}{4}$, so
$$s_{\min}(m) := \frac{M(M+4)(M-4)}{4(M+8)} = \frac{M^2}{4} - 2M + 12 - \frac{96}{M + 8}$$
(check: $(M+8)(\frac{M^2}{4} - 2M + 12) - 96 = \frac{M^3}{4} - 4M = \frac{M(M^2-16)}{4}$). From $(10_m)$, for general $k$,
$$s_{\max}(m, k) := \frac{M^2}{4} - \frac{8(M - 4)}{M^2}k - \frac{1}{2}, \qquad s_{\max}(m, k) - s_{\min}(m) = 2M - \frac{25}{2} + \frac{96}{M+8} - \frac{8(M-4)}{M^2}k.$$
For the three rank-$(2m-2)$ weights $k = \frac{M^2}{4} + \varepsilon \frac{M}{2}$ ($\varepsilon \in \{-1, 0, +1\}$), expanding $\frac{8(M-4)}{M^2}(\frac{M^2}{4} + \varepsilon \frac{M}{2}) = 2M - 8 + 4\varepsilon - \frac{16\varepsilon}{M}$ yields
$$s_{\max}(m, \varepsilon) = \frac{M^2}{4} - 2M + \frac{15}{2} - 4\varepsilon + \frac{16\varepsilon}{M}, \qquad s_{\max}(m, \varepsilon) - s_{\min}(m) = -\frac{9}{2} - 4\varepsilon + \frac{16\varepsilon}{M} + \frac{96}{M + 8}.$$

- For **$\varepsilon \in \{0, +1\}$**, the gap is strictly decreasing in $M$ and already $\le -\frac{1}{2}$ at $m = 4$, so **$k = \frac{M^2}{4}$ and $k = \frac{M^2}{4} + \frac{M}{2}$ are excluded for every $m \ge 4$**.
- For **$\varepsilon = -1$** ($k = \frac{M^2}{4} - \frac{M}{2}$), the gap is
  $$s_{\max}(m, -1) - s_{\min}(m) = -\frac{1}{2} - \frac{16}{M} + \frac{96}{M + 8} = \frac{-M^2 + 152M - 256}{2M(M+8)},$$
  which is strictly decreasing for $M \ge 16$, turns **strictly negative at $m = 8$ ($M = 256$)**, and approaches **$-\frac{1}{2}$** as $m \to \infty$ (while $\varepsilon = 0, +1$ approach $-\frac{9}{2}, -\frac{17}{2}$).

| $m$ | $k = \frac{M^2}{4}+\varepsilon\frac{M}{2}$ | $s_{\min}(m)$ | $s_{\max}(m, k)$ | Gap $s_{\max}-s_{\min}$ | Integers / Even $s$ | What closes $m$ |
|---|---|---|---|---|---|---|
| $4$ | $56, 64, 72$ | $40$ | $\frac{85}{2},\; \frac{79}{2},\; \frac{73}{2}$ | $\frac{5}{2},\; -\frac{1}{2},\; -\frac{7}{2}$ | $\{40,41,42\}$ / $\{40,42\}$ | **Does not close** ($s=42$ survives) |
| $5$ | $240, 256, 272$ | $\frac{1008}{5}=201\frac{3}{5}$ | $203,\; \frac{399}{2},\; 196$ | $\frac{7}{5},\; -\frac{21}{10},\; -\frac{28}{5}$ | $\{202,203\}$ / $\{202\}$ | Closes via **even $s$ + Sec. 4.1.3** |
| $6$ | $992, 1024, 1056$ | $\frac{2720}{3}=906\frac{2}{3}$ | $\frac{3629}{4}=907\frac{1}{4},\; \frac{1807}{2},\; \frac{3599}{4}$ | $\frac{7}{12},\; -\frac{19}{6},\; -\frac{83}{12}$ | $\{907\}$ / $\emptyset$ | Closes via **$(10)+(11)$ + parity of $s$** |
| $7$ | $4032, 4096, 4160$ | $\frac{65472}{17}=3851\frac{5}{17}$ | $\frac{30811}{8}=3851\frac{3}{8},\; \frac{7695}{2},\; \frac{30749}{8}$ | $\frac{11}{136},\; -\frac{129}{34},\; -\frac{1043}{136}$ | $\emptyset$ / $\emptyset$ | Closes via **$(10)+(11)$ + integrality of $s$** |
| $8$ | $16256, 16384, 16512$ | $\frac{174720}{11}=15883\frac{7}{11}$ | $\frac{254135}{16}=15883\frac{7}{16},\; \frac{31759}{2},\; \frac{254009}{16}$ | $-\frac{35}{176},\; -\frac{91}{22},\; -\frac{1421}{176}$ | $\emptyset$ / $\emptyset$ | Closes via **$(10)+(11)$ alone** (empty real interval) |
| $\ge 8$ | $\frac{M^2}{4} + \varepsilon \frac{M}{2}$ | $\frac{M^2}{4}-2M+12-\frac{96}{M+8}$ | $\frac{M^2}{4}-2M+\frac{15}{2}-4\varepsilon+\frac{16\varepsilon}{M}$ | $\to -\frac{1}{2}, -\frac{9}{2}, -\frac{17}{2}$ | $\emptyset$ / $\emptyset$ | Closes via **$(10)+(11)$ alone** |

*(For all $m \ge 4$, Lemmas 1–3 and $(2_m)$ are used to force $r = m - 1$.)*

---

### 3. Where steps fail or do not carry over

1. **$m \le 3$:** At $m = 2$, $8 \nmid M$, so $L = 0$ is not excluded; at $m = 3$, $M = 8 \not\equiv 0 \pmod{16}$, so the residue bounds in Lemma 3 fail (matching the existence of balanced $6$-variable functions with $\mathrm{nl} = 26$, $K = 12$).
2. **$m = 4$, $(k, s) = (56, 42)$:** Both numerical steps of Section 4.1.3 fail:
   - $(10_4)+(11_4)$ gives only $z \le \frac{24}{8}(42 - 40) = 6$, which does **not** force $H_6 U(\cdot, 0) = 0$ from $4 \mid H_6 U(\cdot, 0)$ (leaving $z \in \{0, 4, 6\}$).
   - Even after $z = 0$ is established, $(10_4)+(11_4)$ gives $C/32 \in [52,\; \frac{284}{5}] = [52,\; 56\frac{4}{5}]$ (width $\frac{24}{5} > 2$), which **contains $54 \equiv 2 \pmod 4$** (corresponding to $d(\chi_0, \epsilon) = 5$, $D = F = 512$).
   - By contrast, $(56, 40)$ *is* closed by Section 4.1.3: $z \le 0 \implies z = 0$ and $C/32 \in [56, 56]$, contradicting $C/32 \equiv 2 \pmod 4$.
3. **$m \ge 5$:** Every step up to (11) carries over verbatim with no failure. Section 4.1.3's numerical steps ($z \le 2 < 4$ and $C/64 \in [232, 2104/9]$ of width $16/9 < 2$) are specific to $m = 5$, $s = 202$, and are **never needed for $m \ge 6$**.

---

### 4. Exact verification code

```python
from fractions import Fraction
import math

for m in [4, 5, 6, 7, 8]:
    M = Fraction(2**m)
    K = M + 4
    s_min = M*(M + 4)*(M - 4) / (4*(M + 8))
    assert s_min == M**2/4 - 2*M + 12 - Fraction(96, M + 8)
    print(f"m={m} (M={M}, K={K}): s_min={s_min}")
    for eps in (-1, 0, 1):
        k = M**2/4 + eps*M/2
        s_max = M**2/4 - 8*(M - 4)*k / M**2 - Fraction(1, 2)
        assert s_max == M**2/4 - 2*M + Fraction(15, 2) - 4*eps + 16*eps/M
        gap = s_max - s_min
        assert gap == Fraction(-9, 2) - 4*eps + 16*eps/M + Fraction(96, M + 8)
        ints = list(range(math.ceil(s_min), math.floor(s_max) + 1))
        evens = [x for x in ints if x % 2 == 0]
        print(f"  eps={eps:+d}, k={int(k)}: s_max={s_max}, gap={gap}, ints={ints}, evens={evens}")
        if eps == -1:
            for s in evens:
                z_max = (M + 8)*(s - s_min) / 8
                c_lo = (M/8)*(M**2/4 + 4 - s)
                c_hi = (M/8)*(K + 4*s/K)
                print(f"    4.1.3 s={s}: z<={z_max}, C/2^{m+1} in [{c_lo}, {c_hi}] (width {c_hi-c_lo})")
```
