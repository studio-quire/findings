# Gemini 4 Carbon (High), referee check of the page

Asked 2026-12-16 17:02-17:19 ET through agy 1.5.32 (`--model gemini-4-carbon-high -p`), run from a scratch folder holding the page as `note.md` (here `referee-note.md`: the draft of 16 December before this review, with its front matter's status line, its "How it was checked" and "Code and data" sections and two sentences about models' checks taken out, so the referee would not lean on them) and the two papers (PDF and text extraction). The prompt is `prompt-referee.txt`; the reply below is as received, except that its links into that scratch folder are reduced to their text, with the line numbers it gave, which are those of `referee-note.md`. Its code block calls an `fwht` it doesn't define; it was not run here.

What was done with it (Rowen, 16 December): issue 1 checked by hand and by `cases.py` with the parity device (nothing left at m = 4); the second proof now claims every m >= 4, with the m = 4 numbers written into the lighter weight's branches and the heavier weight closed for every m at once (Claude Fable 5.2's third review, `fable-review.md`, which also checked the change). Issues 2, 3, 5 applied as given; issue 4 applied as notes that [2]'s Lemma 2 and [1]'s Lemma 4 are stated for one n with proofs that carry over, and as the formula for the constant in the z = 0 step. Reference [3]'s five authors are as on the ePrint record ([1]'s reference list gives four).

---

### 1. Verdict and Mathematical Audit

**Verdict:** **Yes.** Steps 1–6 in note.md (lines 19-52) validly prove the Theorem for every $m \ge 6$. Moreover, the new proof for $m = 4$ (note.md (lines 53-61)), the second proof for every $m \ge 5$ (note.md (lines 63-100)), and every mathematical claim in "The two papers, checked" (note.md (lines 102-107)) also hold. I found **no result-breaking errors**.

**Certainty:** **~99%.** Every algebraic identity, congruence, coordinate change, inequality direction, quantifier, and step imported from [1] (lou-xu-wang-2610.17897v2.pdf) and [2] (xu-wang-2026-2797.pdf) was re-derived from scratch by hand and verified with exact rational arithmetic and Walsh–Hadamard checks in Python (the remaining ~1% reflects only standard informal-proof fallibility short of machine formalization).

**Summary of the audit of Steps 1–6 ($m \ge 4$ setup, $m \ge 6$ conclusion):**
- **Step 1 (note.md (line 23)):** Holds for every $m \ge 4$. Balance ($W_f(0)=0$) makes $4 \mid W_f$ and $W_f/4 \equiv L + 2R \pmod 4$ with $L(0)=R(0)=0$, $\deg L \le 1$, $\deg R \le 2$ (see Issue 4). Since $m \ge 4 \implies 16 \mid 2^m$, $L=0$ forces $8 \mid W_f$ and $|W_f| \le 2^m$ everywhere, violating Parseval $\sum W_f^2 = 2^{4m}$ because $W_f(0)=0$. Mapping $L(\alpha,c)=c$ by an invertible linear map on $\mathbb{F}_2^n$, decomposing $R'(\alpha,c) = Q(\alpha) \oplus c(t\cdot\alpha \oplus \gamma)$ ($Q(0)=0$), and translating by $(t,\gamma)$ yields $W_g(\alpha,c) \equiv 4c + 8Q(\alpha) \pmod{16}$ (for $c=1$ and $t\cdot\alpha\oplus\gamma=1$, $-(4+8(1-Q)) = -12 + 8Q \equiv 4 + 8Q \pmod{16}$). Because $2^m \equiv 0 \pmod{16}$, $|W_g| \le K = 2^m+4$ forces $|W_g(\alpha,0)| \le M(\alpha)$ ($2^m$ if $Q=0$, $2^m-8$ if $Q=1$) and $t(\alpha)=(-1)^{Q(\alpha)}W_g(\alpha,1) \equiv 4 \pmod{16}$, whence $-(2^m-4) \le t(\alpha) \le K$.
- **Step 2 (note.md (lines 25-29)):** Every term of $D$ and $F$ is $\ge 0$ (as $K-8 = 2^m-4$), and at $\alpha=0$, $Q(0)=0$ and $W_g(0,0)=0$ give $D \ge 2^{2m}$. Expanding over $\alpha \in \mathbb{F}_2^{2m-1}$:
  $$\sum_\alpha M(\alpha)^2 = 2^{4m-1} - (2^{m+4}-64)k,\quad F = 2^{2m-1}(2^{2m}-16) + 8C - \sum_\alpha W_g(\alpha,1)^2.$$
  Adding $D+F$ and applying $\sum_\alpha(W_g(\alpha,0)^2+W_g(\alpha,1)^2)=2^{4m}$ cancels $2^{4m-1}+2^{4m-1}-2^{4m}=0$, giving $D+F = 8C - 8\cdot 2^{2m} - 8(2^{m+1}-8)k$, i.e. (E). Splitting $g=g_0\|g_1$, $|v|\le 1$ and self-adjointness of $H_{n-1}$ give $C = 2(v, H_{n-1}(-1)^Q) \le 2\|H_{n-1}(-1)^Q\|_1 = 2\cdot 2^{2r}\cdot 2^{n-1-r} = 2^{n+r}$ for every polar rank $2r \in \{0,2,\dots,2m-2\}$ (Carlet, Prop. 55, valid in all dimensions $d=n-1$).
- **Step 3 (note.md (line 31)):** For $r=0$, (E) gives $C \ge 2^{2m} + 2^{2m-3} > 2^{2m} = 2^n$. For $1 \le r \le m-2$, $\mathrm{wt}(Q) \in \{2^{n-2}, 2^{n-2}\pm 2^{n-2-r}\}$ implies $k \ge 2^{n-3}=2^{2m-3}$; since $2^{m+1}-8 > 0$ ($m\ge 4$), (E) gives
  $$C \ge 2^{2m} + (2^{m+1}-8)2^{2m-3} + 2^{2m-3} = 2^{3m-2} + 2^{2m-3} > 2^{3m-2} \ge 2^{2m+r} = 2^{n+r}$$
  (note $-8\cdot 2^{2m-3} = -2^{2m}$ cancels $+2^{2m}$). Thus $r = m-1$ ($2r = n-2$). Transforming $\alpha$ linearly to put $\mathrm{rad}(Q)$ last and transforming the first $n-1$ input coordinates by the inverse-transpose preserves the bilinear pairing, origin, balance, and all sums. Restriction to $j=0$ has trivial radical, so $p$ is nondegenerate quadratic (hence bent) on $\mathbb{F}_2^{n-2}$ with $p(0)=0$, giving $Q(a,j)=p(a)\oplus \lambda j$, $k=2^{n-2}$ ($\lambda=1$) or $2^{n-2}\pm 2^{m-1}$ ($\lambda=0$), and $H_{n-1}(-1)^Q(y,\tau) = 2^m\varepsilon(y)\mathbf{1}_{\tau=\lambda}$ with $\varepsilon = 2^{-(m-1)}H_{n-2}(-1)^p \in \{\pm 1\}$.
- **Step 4 (note.md (lines 33-40)):** $\sum u = \frac{1}{2}W_g(0,0)=0$ with $u \in \{0,\pm 1\}$ makes $s=|\mathrm{supp}\,u|$ even. Parseval on $\mathbb{F}_2^{n-1}$ gives $\sum_\alpha W_g(\alpha,0)^2 = 4\cdot 2^{n-1} s = 2^{n+1}s$, yielding both formulas in line 39 exactly.
- **Step 5 (note.md (lines 41-46)):** Since $t_0,t_1 \le K$, $0 \le \sum_a(K-t_0)(K-t_1) = 2^{n-2}K^2 - KC + \sum_a t_0 t_1$. Here $t_0(a)t_1(a) = (-1)^\lambda \cdot 4\bigl((H_{n-2}v_0(a))^2 - (H_{n-2}v_1(a))^2\bigr)$, so Parseval on $\mathbb{F}_2^{n-2}$ gives $\sum_a t_0 t_1 = (-1)^\lambda 2^n\bigl((2^{n-2}-z)-(2^{n-2}-(s-z))\bigr) = (-1)^\lambda 2^n(s-2z)$. Since $0 \le z \le s$ implies $|s-2z| \le s$, $(-1)^\lambda 2^n(s-2z) \le 2^n s$ holds for **both** $\lambda=0$ and $\lambda=1$. Combining with $C \ge 2^{2m-2}(2^{2m-2}+4-s)$ and dividing by $2^{2m-2}$ yields $(K+4)s \ge K(2^{2m-2}+4-K)$ for all $(k,\lambda)$.
- **Step 6 arithmetic redone (note.md (lines 47-52)):** Put $x = 2^m$.
  - *Lower bound (all $k,\lambda$):* $\frac{(x+4)(\frac{1}{4}x^2-x)}{x+8} = \frac{\frac{1}{4}x^3-4x}{x+8} = \frac{1}{4}x^2 - 2x + 12 - \frac{96}{x+8} = 2^{2m-2}-2^{m+1}+12-\frac{96}{2^m+8}$.
  - *Upper bound at $k=2^{2m-2}-2^{m-1}$ ($\lambda=0$):* $\frac{1}{4}x^2 - \frac{(16x-64)(\frac{1}{4}x^2-\frac{1}{2}x)+x^2}{2x^2} = \frac{1}{4}x^2 - \frac{4x^3-23x^2+32x}{2x^2} = 2^{2m-2}-2^{m+1}+\frac{23}{2}-2^{4-m}$.
  - *Difference ($\text{UB}-\text{LB}$):* $\frac{96}{x+8}-\frac{16}{x}-\frac{1}{2} = -\frac{x^2-152x+256}{2x(x+8)}$, which is $<0$ iff $2^{2m}-152\cdot 2^m+256 > 0$, i.e. for all $m \ge 8$ (at $m=7$, $128^2-152\cdot 128+256 = -2816 < 0$; at $m=8$, $256\cdot 104+256 > 0$).
  - *$m=7$ ($k=4032$):* $\frac{65472}{17} = 3851.2941\ldots \le s \le \frac{30811}{8} = 3851.375$ (no integer).
  - *$m=6$ ($k=992$):* $\frac{2720}{3} = 906.\overline{6} \le s \le \frac{3629}{4} = 907.25$ (only $907$, odd; see Issue 5 on `906.67\ldots`).
  - *Other two weights:* Increasing $k$ by $2^{m-1}$ ($\lambda=1$) lowers UB by $\frac{(16x-64)\frac{1}{2}x}{2x^2} = 4 - \frac{16}{x} = 4-2^{4-m}$, giving $\text{UB}-\text{LB} = \frac{96}{2^m+8}-\frac{9}{2} \le \frac{96}{24}-\frac{9}{2} = -\frac{1}{2} < 0$ for **every** $m \ge 4$. Increasing $k$ by $2^m$ (heaviest) lowers UB by $8-2^{5-m}$, giving $\text{UB}-\text{LB} \le -\frac{7}{2} < 0$ for every $m \ge 4$.

**Other sections:**
- **$m=5$ and $m=4$ (note.md (lines 53-61)):** All numbers, parity congruences ($H_6 u_0 \equiv 0 \pmod 4$, $C = 32(v_0,\varepsilon) \equiv 64 \pmod{128}$ when $z=0$ since $p(0)=0 \implies H_6\varepsilon(0)=8$), the $7\cdot 256 = 1792$ product decomposition at $(s,z)=(42,0)$, and even the parenthetical correspondence with [1]'s $(z,w)=(0,5)$ ($h_0+h_1=4$ with $h_0 \in \{2,4\} \iff (s,h_1)=(42,2)$ or $s=41$) are exact.
- **Second proof (note.md (lines 63-100)):** (S), (V), (V$'$), all three $(k,\lambda)$ budgets, shortfall costs, generalized Lemma 5 count ($28$ and $36$ at $m=5$), and the $z=0$ Walsh-parity bound ($\ge 120$ shortfalls of $\ge 3.375$) are all valid for every $m \ge 5$ (see Issues 1, 3, 4).
- **"The two papers, checked" (note.md (lines 102-107)):** Both [1] and [2] were re-checked from the PDFs and hold. Both remarks on [2] hold (in particular, $C = 2^{2m-2}(2^{2m-2}+4-s)+F/8$ holds for *any* $g \in B_{2m}$ and *any* $Q \in B_{2m-1}$ by Parseval alone). The misprint noted in [1, Prop. 4, p. 13] (`{A(a,0),A(a,1) : a \in F_2^6} = {W_g(\omega,0)} \subseteq {0,\pm 16}`) is accurately diagnosed, and the maximum nonlinearities $26, 25, 26$ for $f_1 \oplus h$ ($\mathrm{wt}(h)=4,5,6$) across Rothaus's four 6-variable bent classes are confirmed.

---

### 2. Issues Found (Most Serious First)

1. **Flawed parity explanation for why the second proof's $z=0$ step fails at $m=4$ (it actually still works at $m=4$)**
   - *Where:* note.md (lines 98-99) (*"For $m\ge5$ the extreme value $\pm2^{m-4}$ of $X_j$ is even, so at each of those points one of the two values of $t$ is short of its extreme ... (This is the device at the end of [1]'s Lemma 6, applied to the whole spectrum; at $m=4$ the extreme $X_j$ is odd.)"*).
   - *What is wrong:* For $m \ge 5$ the reasoning is valid ($\text{even}+\text{even}=\text{even}$). However, the parenthetical explanation for $m=4$ overlooks that **the sum of two odd integers is also even**: at $m=4$, the extreme values of $X_j$ are $\pm 1$, so if both $t(a,0)$ and $t(a,1)$ are at their extremes ($\{-12,20\}$), $X_0(a)+X_1(a) \in \{-2,0,2\}$ is still even! Thus $X_0(a)+X_1(a)$ odd at $m=4$ *still* forces one of $X_0(a), X_1(a)$ to be $0$ ($t=4$, non-extreme). Since $4 \mid (2^{m-1}-2-2w) = 6-2w$ for odd $w$ even at $m=4$, $\bigl|\sum_a (-1)^{X_0+X_1}\bigr| = |W_p(\sum D')| = 8$ still holds at $m=4$, giving $32\mp 4 \ge 28$ odd sums ($h_1 \ge 28$, costing $\ge 70 > 18$). (With $D \le 512$ against (V) at $k=72$, and keeping $2z \ge 8$ in $2z + c_0 D \le 18$ when $z \in \{4,6\}$ so $8 + 6\cdot 3 = 26 > 18$, the second proof actually covers **every $m \ge 4$**, not just $m \ge 5$.)
   - *Effect:* Does **not** break any theorem ($m \ge 5$ is valid); affects the remark on line 99 and understates the reach of the second proof.

2. **Unquantified classical bound is false at $n = 2$ ($m = 1$)**
   - *Where:* Abstract (note.md (line 3)), plain-words summary (note.md (line 7)), and "The result" (note.md (line 11)): *"Write $n=2m$. A balanced $f$ has even weight, so every $W_f(\omega)$ is a multiple of 4, and $f$ is not bent, so $\max|W_f|\ge 2^m+4$: that is the bound $\mathrm{nl}(f)\le 2^{2m-1}-2^{m-1}-2$"*.
   - *What is wrong:* At $n=2$ ($m=1$), a balanced $f$ has even weight $2$, $4 \mid W_f(\omega)$ everywhere, and $f$ is not bent, yet $\max|W_f| = 4 < 2^1+4 = 6$ and $\mathrm{nl}(f) = 0 > 2^1 - 2^0 - 2 = -1$ (bent functions on $\mathbb{F}_2^2$ have $\mathrm{nl}=1$, one above balanced, not two). Deducting $\max|W_f| \ge 2^m+4$ from $\max|W_f| > 2^m$ and $4 \mid W_f$ requires $4 \mid 2^m$, i.e. $m \ge 2$ ($n \ge 4$), as stated in xu-wang-2026-2797.pdf (pp. 1, 3).
   - *Effect:* Wording/quantification in background lines 3, 7, 11 only; the Theorem explicitly specifies $m \ge 4$.

3. **Missing absolute value in shortfall-cost statement**
   - *Where:* Second proof (note.md (line 87)): *"a value of $W_g(\cdot,0)$ below $2^m$ where $Q=0$ [costs] at least $c_0(2^{m+5}-256)=4-2^{8-2m}$"*.
   - *What is wrong:* $W_g(\alpha,0) = -2^m$ satisfies $W_g(\alpha,0) < 2^m$ with $Q(\alpha)=0$ but costs $c_0(2^{2m}-(-2^m)^2) = 0$. The cost applies to $|W_g(\cdot,0)| < 2^m$ (so $|W_g(\cdot,0)| \le 2^m-16$).
   - *Effect:* Wording only; note.md (line 93) correctly applies it to values *"below $2^m$ in absolute value"*.

4. **Fixed-dimension lemmas from [1, 2] cited for general $m$ without recording the general-$m$ check (plus tight compression at $z=0$)**
   - *Where:* Step 1 (note.md (line 23)) and Second proof (note.md (lines 71-73), note.md (lines 93-96)).
   - *What is wrong:*
     - In xu-wang-2026-2797.pdf (p. 4), Lemma 2 is stated only for $B_{10}$ with $\mathrm{nl}(f)=494$ and $L \in A_{10}$ affine ($L(0)=0$ is deduced afterward from $W_f(0)=0$, and "quadratic" means $\deg \le 2$, unstated in `note.md`). Its proof does hold for all even $n=2m \ge 4$: in $W_f(a) = \sum_{I \subseteq [n]}(-2)^{|I|}a^I \sum_{x_i=1\,(i\in I)}(-1)^{f(x)}$, $|I|=0$ vanishes by balance, $1 \le |I| < n$ sums over $2^{n-|I|}$ (even) points so the inner sum is even (contributing $0 \pmod{16}$ once $|I|\ge 3$), and $|I|=n$ carries $2^{2m} \equiv 0 \pmod{16}$.
     - In lou-xu-wang-2610.17897v2.pdf, Lemmas 4 (p. 10) and 5 (p. 12) are proved only for $m=4$; both generalize to $m \ge 4$ (in Lemma 5, $|H_{n-2}u_L(a)| \le |\mathrm{supp}\,u_L| = z \le 6$ is independent of $m$, forcing $H_{n-2}u_L(a) \in \{0,\pm 4\}$).
     - On note.md (lines 94-95), *"has the parity of a constant plus $N(a)$"* omits the non-obvious step making the constant independent of $a$: Hadamard inversion gives $H_{n-2}\varepsilon = 2^{m-1}(-1)^p$, and multiplying $2(-1)^{p(a)} + 4(X_0+X_1) = 2^{m-1}(-1)^{p(a)} - 2\sum_{x\in D'}\varepsilon(x)(-1)^{a\cdot x}$ by $(-1)^{p(a)}$ yields $4(-1)^{p(a)}(X_0+X_1) = (2^{m-1}-2-2w) + 4N(a)$, where $4 \mid (2^{m-1}-2-2w)$ because $w$ is odd and $m \ge 3$.
   - *Effect:* Exposition/self-containedness only; all underlying mathematics is sound.

5. **Rounded decimal combined with truncation ellipsis at $m=6$**
   - *Where:* Step 6 (note.md (line 51)): *"$906.67\ldots\le s\le907.25$"*.
   - *What is wrong:* The exact lower bound at $m=6$ is $908 - \frac{96}{72} = \frac{2720}{3} = 906.\overline{6} = 906.66\ldots$, whereas `906.67\ldots` literally denotes a number $\ge 906.67$ (contrast `3851.29\ldots` for $\frac{65472}{17} = 3851.2941\ldots$ on the same line).
   - *Effect:* Wording/notation only; $907$ remains the unique integer in $[2720/3, 3629/4]$.

---

### 3. What Couldn't Be Checked

- **External references [3]–[7] (note.md (lines 118-122)):** Not in the folder (and no network access in sandbox), so I could not check [3] directly (note [1]'s ref. [23] lists four authors *Y. Yuan, Y. Hu, Y. Zhang, W. Wu*, whereas note.md (line 118) lists five, adding *L. Zhang*), [4]'s construction details, [5] Rothaus's classification completeness into four 6-variable bent classes, [6]'s arXiv Table 1 entries (`2012` and `32638`), or [7]'s 2022 status remark.
- **The external `code` folder (note.md (line 106)):** Not in this folder, so `"the code folder's README"` itself could not be inspected (though the mathematical claim $\max \mathrm{nl}(f_1+h) = 26, 25, 26$ for $\mathrm{wt}(h)=4,5,6$ was independently verified by combining [1]'s Lemma 6 upper bounds with witnesses found in Python across all four Rothaus classes).

---

### Essential Code Run

Exact rational verification of Step 6, the second proof's identities, and the $z=0$ parity-Walsh identity (`python -B -c`, no files written):

```python
from fractions import Fraction
import random

# 1. Step 6 exact rational bounds (m = 4..11)
for m in range(4, 12):
    K = 2**m + 4
    lb = Fraction(K * (2**(2*m-2) + 4 - K), K + 4)
    assert lb == 2**(2*m-2) - 2**(m+1) + 12 - Fraction(96, 2**m + 8)
    ub0 = 2**(2*m-2) - Fraction((2**(m+4)-64)*(2**(2*m-2)-2**(m-1)) + 2**(2*m), 2**(2*m+1))
    assert ub0 == 2**(2*m-2) - 2**(m+1) + Fraction(23, 2) - Fraction(16, 2**m)
    assert ub0 - lb == Fraction(-(2**(2*m) - 152*2**m + 256), 2 * 2**m * (2**m + 8))

# Key outputs at lightest weight k = 2^(2m-2) - 2^(m-1):
# m=4 (k=56):    40 <= s <= 85/2 (42.5)          -> even s in [40, 42]
# m=5 (k=240):   1008/5 (201.6) <= s <= 203      -> even s in [202]
# m=6 (k=992):   2720/3 (906.666...) <= s <= 3629/4 (907.25) -> ints=[907], evens=[]
# m=7 (k=4032):  65472/17 (3851.294...) <= s <= 30811/8 (3851.375) -> ints=[]
# m=8 (k=16256): 174720/11 (15883.636...) > 254135/16 (15883.4375) -> empty

# 2. Second proof z=0 parity-Walsh check on F_2^(2m-2) for m = 4, 5
for m in [4, 5]:
    d = 2*m - 2; N = 1 << d
    p = [sum(((a>>b)&1)&((a>>(b+1))&1) for b in range(0, d, 2)) & 1 for a in range(N)]
    Wp = fwht([1 - 2*v for v in p])
    eps = [w // (1 << (m-1)) for w in Wp]
    for w in [1, 3, 5, 7]:
        D_prime = random.sample(range(N), w)
        vL = [-eps[x] if x in D_prime else eps[x] for x in range(N)]
        HvL = fwht(vL)
        Xsum = [(HvL[a] - 2*(1 - 2*p[a])) // 4 for a in range(N)]
        assert abs(sum(-1 if x % 2 else 1 for x in Xsum)) == 1 << (m-1)
```
