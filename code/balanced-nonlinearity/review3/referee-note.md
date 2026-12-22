# The classical nonlinearity bound for balanced Boolean functions in an even number of variables is never reached from 8 variables on

*Abstract.* A balanced Boolean function in an even number n of variables has nonlinearity at most 2^(n−1) − 2^(n/2−1) − 2, and this is reached for n = 4 and 6. In 2026 it was shown not to be reached for n = 8, with a computer by Yuan, Hu, Zhang, Zhang and Wu, and independently by hand by Lou, Xu and Wang, who asked whether the same holds for every larger even n; Xu and Wang have since excluded n = 10. It holds for every even n ≥ 8: every balanced function on F₂²ᵐ, m ≥ 4, has a Walsh coefficient of absolute value at least 2ᵐ + 8. For m ≥ 6 this follows from Xu and Wang's argument for 10 variables run with general constants: its first inequalities leave no admissible value, and the parity step it needs at m = 5 isn't needed. At m = 4 the same steps, with Lou, Xu and Wang's Lemma 5 and one count, give 8 variables without their Lemma 6. A second proof, found first and built on Lou, Xu and Wang's argument, covers every m ≥ 5 at once.

## In plain words

<p class="summary">A Boolean function takes a string of n bits to one bit. Its nonlinearity is how far it is from every affine function, the simplest kind there is, and stream ciphers want functions that are both balanced (as many 0s as 1s) and highly nonlinear. For an even number of variables, the most nonlinear functions of all, the bent functions, are never balanced, and a short argument shows that a balanced function's nonlinearity is at most two below theirs. That bound is reached for 4 and 6 variables. Whether a balanced function in 8 variables reaches it (nonlinearity 118) stayed open for decades; in 2026 Yuan, Hu, Zhang, Zhang and Wu showed with a computer that none does, and Lou, Xu and Wang, independently and by hand, proved it too and asked whether the same holds for every larger even number of variables. Xu and Wang have since shown it for 10 variables. This note shows that it holds for every even number of variables from 8 on. From 12 variables on, Xu and Wang's own argument for 10 variables already does it: run with general constants, its inequalities leave no possible value, and the delicate last step they need for 10 isn't needed. For 8 variables the same steps and one more count give a new proof. A second proof, found here first and built on Lou, Xu and Wang's argument, covers 10 variables and up at once.</p>

## The result

For $f:\mathbb F_2^n\to\mathbb F_2$ let $W_f(\omega)=\sum_x(-1)^{f(x)+\omega\cdot x}$, so that $\mathrm{nl}(f)=2^{n-1}-\tfrac12\max_\omega|W_f(\omega)|$. Write $n=2m$. A balanced $f$ has even weight, so every $W_f(\omega)$ is a multiple of 4, and $f$ is not bent, so $\max|W_f|\ge 2^m+4$: that is the bound $\mathrm{nl}(f)\le 2^{2m-1}-2^{m-1}-2$, reached for $m=2,3$ [1].

> **Theorem.** For every $m\ge4$ and every balanced $f:\mathbb F_2^{2m}\to\mathbb F_2$, $\max_\omega|W_f(\omega)|\ge 2^m+8$. That is, $\mathrm{nl}(f)\le 2^{2m-1}-2^{m-1}-4$, and the bound $2^{2m-1}-2^{m-1}-2$ is reached for no even number of variables from 8 on.

The case $m=4$ ($\mathrm{NLB}_8=116$) was proved with a computer by Yuan, Hu, Zhang, Zhang and Wu [3] (computer-assisted, not formalised) and, independently and by hand, by Lou, Xu and Wang [1]; $m=5$ is Xu and Wang's [2] ($\mathrm{NLB}_{10}=492$, Dobbertin's conjectured value [4]). The question for every $m$ is Open problem 4 of [1], and both papers leave more variables to future work ("A similar analysis for more than 10 variables may deduce more interesting results. We leave this for future work." [2]). What this note adds: that [2]'s argument, run with general constants, already settles every $m\ge6$, with no parity step; that its steps also give $m=4$ without [1]'s Lemma 6; and a second proof for every $m\ge5$, along [1]'s route.

For 12 and 14 variables the theorem gives $\mathrm{nl}\le2012$ and $8124$, against $2010$ and $8120$ from Dobbertin's construction [4]; Maitra, Mandal and Roy wrote in 2022 that his conjectured bound still holds [7]. (The table of best-known values in [6], arXiv version, lists 2012 for 12 variables and 32638 for 16; we know of no such functions, and 32638 is the classical bound itself, which the theorem excludes.) Whether 2010 and 8120 are the true maxima stays open.

## The proof for $m\ge6$

This is [2]'s argument for $m=5$ with general constants. Suppose $f$ is balanced with $|W_f|\le K=2^m+4$ everywhere, $m\ge4$.

**1. A congruence** ([2], Lemma 2 and (2); the same as [1], Prop. 1). By [2]'s Lemma 2, $W_f/4\equiv L+2R\pmod4$ with $L$ linear and $R$ quadratic, and $L\ne0$, since otherwise every $W_f$ is a multiple of 8, so every $|W_f|\le2^m$, and Parseval fails. A linear change of variables taking $L$ to the last coordinate and a translation, which keep the values $|W|$, then give a balanced $g$ and a quadratic $Q:\mathbb F_2^{n-1}\to\mathbb F_2$ with $Q(0)=0$ such that $W_g(\alpha,c)\equiv4c+8Q(\alpha)\pmod{16}$ for $\alpha\in\mathbb F_2^{n-1}$, $c\in\mathbb F_2$. As $2^m\equiv0\pmod{16}$, this allows $|W_g(\alpha,0)|\le M(\alpha)$, where $M(\alpha)=2^m$ if $Q(\alpha)=0$ and $2^m-8$ if $Q(\alpha)=1$; and $t(\alpha)=(-1)^{Q(\alpha)}W_g(\alpha,1)\equiv4\pmod{16}$ with $-(2^m-4)\le t(\alpha)\le K$.

**2. Two sums** ([2], Lemma 3). Put $k=\mathrm{wt}(Q)$, $C=\sum_\alpha t(\alpha)$, $D=\sum_\alpha\bigl(M(\alpha)^2-W_g(\alpha,0)^2\bigr)$ and $F=\sum_\alpha\bigl(K-t(\alpha)\bigr)\bigl(t(\alpha)+K-8\bigr)$. Every term of $D$ and of $F$ is at least 0, and the term of $D$ at $\alpha=0$ is $2^{2m}$, since $W_g(0,0)=0$. Expanding $D+F$ with Parseval and $K(K-8)=2^{2m}-16$,

$$C=2^{2m}+(2^{m+1}-8)\,k+\tfrac18(D+F).\qquad\text{(E)}$$

On the other side, with $g=g_0\|g_1$ split along the last coordinate and $u,v=\tfrac12\bigl((-1)^{g_0}\pm(-1)^{g_1}\bigr)$, which take values in $\{0,\pm1\}$ on disjoint supports covering $\mathbb F_2^{n-1}$: $W_g(\alpha,0)=2H_{n-1}u(\alpha)$ and $W_g(\alpha,1)=2H_{n-1}v(\alpha)$, where $H_d$ is the Hadamard transform on $\mathbb F_2^d$. So $C=2\bigl(v,H_{n-1}(-1)^Q\bigr)\le2\sum|H_{n-1}(-1)^Q|=2^{n+r}$, where $2r$ is the polar rank of $Q$.

**3. The polar rank of $Q$ is $n-2$.** For $1\le r\le m-2$, $k\ge2^{n-3}$ makes (E) at least $2^{3m-2}+2^{2m-3}>2^{n+r}$; for $r=0$ it is at least $2^{2m}+2^{2m-3}>2^n$. (At $m=5$ these are [2]'s ranks 0 to 6.) So the radical of $Q$ is a line. Change the coordinates $\alpha$ by a linear map putting the radical vector last, and the input coordinates by the dual map; this only reindexes the sums, so $k$, $C$, $D$, $F$, the bounds above and the origin are unchanged. Then $Q(a,j)=p(a)+\lambda j$ with $p$ bent on $\mathbb F_2^{n-2}$, $k=2^{n-2}$ if $\lambda=1$ and $2^{n-2}\pm2^{m-1}$ if $\lambda=0$, and in the input coordinates $(y,\tau)$, $H_{n-1}(-1)^Q(y,\tau)=2^m\varepsilon(y)$ for $\tau=\lambda$ and $0$ otherwise, where $\varepsilon=H_{n-2}(-1)^p/2^{m-1}$ takes values $\pm1$.

**4. The support of $u$** ([2], (10)). Let $s=|\mathrm{supp}\,u|$, and $z$ the number of points of $\mathrm{supp}\,u$ with $\tau=0$. Since $g$ is balanced, $\sum u=0$, so $s$ is even. Parseval gives

$$\textstyle\sum_\alpha W_g(\alpha,0)^2=2^{n+1}s,\qquad\text{(U)}$$

and with the definition of $D$ and (E),

$$s=2^{2m-2}-\frac{(2^{m+4}-64)\,k+D}{2^{2m+1}},\qquad C=2^{2m-2}\bigl(2^{2m-2}+4-s\bigr)+\tfrac18F.$$

**5. The product inequality** ([2], (11)). Write $t_j(a)=t(a,j)$. Both are at most $K$, so $\sum_a\bigl(K-t_0(a)\bigr)\bigl(K-t_1(a)\bigr)\ge0$, that is, $KC\le2^{n-2}K^2+\sum_at_0(a)t_1(a)$. Splitting $v$ into its slices $v_0,v_1$ ($\tau=0,1$), $W_g((a,j),1)=2\bigl(H_{n-2}v_0(a)+(-1)^jH_{n-2}v_1(a)\bigr)$ and $t_0t_1=(-1)^\lambda W_g((a,0),1)\,W_g((a,1),1)$, so by Parseval on $\mathbb F_2^{n-2}$

$$\textstyle\sum_at_0(a)t_1(a)=(-1)^\lambda\,2^n\bigl(|\mathrm{supp}\,v_0|-|\mathrm{supp}\,v_1|\bigr)=(-1)^\lambda\,2^n(s-2z)\le2^ns.$$

With step 4 and $F\ge0$, $K\,2^{2m-2}\bigl(2^{2m-2}+4-s\bigr)\le KC\le2^{2m-2}K^2+2^{2m}s$; dividing by $2^{2m-2}$, $(K+4)\,s\ge K\bigl(2^{2m-2}+4-K\bigr)$, whatever $k$ and $\lambda$ are. And $D\ge2^{2m}$ in step 4 gives $s\le2^{2m-2}-\bigl((2^{m+4}-64)k+2^{2m}\bigr)/2^{2m+1}$.

**6. No admissible value.** At the lightest weight, $k=2^{n-2}-2^{m-1}$ (so $\lambda=0$), the two bounds read

$$2^{2m-2}-2^{m+1}+12-\frac{96}{2^m+8}\ \le\ s\ \le\ 2^{2m-2}-2^{m+1}+\frac{23}2-2^{4-m},$$

and the upper bound minus the lower is $\frac{96}{2^m+8}-2^{4-m}-\frac12$, negative once $2^{2m}-152\cdot2^m+256>0$, that is for every $m\ge8$. At $m=7$ it is $3851.29\ldots\le s\le3851.375$, which holds no integer, and at $m=6$ it is $906.67\ldots\le s\le907.25$, which holds only 907, while $s$ is even. The other two weights lower the upper bound by $4-2^{4-m}$ ($\lambda=1$) and $8-2^{5-m}$ (the heaviest), which leaves nothing for any $m\ge4$. So for $m\ge6$ no such $f$ exists. $\square$

## $m=5$ and $m=4$ by the same steps

At $m=5$ the bounds of steps 5 and 6 leave exactly $s=202$ at $k=240$, the case [2] then close by their parity step (Section 4.1.3). At $m=4$ they leave $s\in\{40,42\}$ at $k=56$ ($\lambda=0$, $K=20$), and the same steps close it with [1]'s Lemma 5 and one count, without [1]'s Lemma 6. Here every term of $D$ is 0 or 256 and $t$ takes only the values $-12$, $4$ and $20$, so $D=256h_0$ and $F=256h_1$, where $h_0$ is the number of zeros of $W_g(\cdot,0)$ and $h_1$ the number of values $t=4$; step 4 gives $s=43-h_0/2$ and $C=64(68-s)+32h_1$, and step 5 gives $20C\le25600+256(s-2z)$. Let $u_0$ be the slice $\tau=0$ of $u$ and $A(a,j)=W_g((a,j),0)$. Two parity facts hold because $\lambda=0$, so that $Q(a,0)=Q(a,1)=p(a)$: $4H_6u_0(a)=A(a,0)+A(a,1)\equiv0\pmod{16}$, so $H_6u_0\equiv0\pmod4$, which makes $z$ even and rules out $z=2$, as in [1]; and $4H_6v_0(0)=W_g((0,0),1)+W_g((0,1),1)\equiv8\pmod{16}$, so when $z=0$, $v_0$ is a $\pm1$ function with an odd number of $-1$s, while $\varepsilon$ has $(64-8)/2=28$, and $C=2\bigl(v,H_7(-1)^Q\bigr)=32\,(v_0,\varepsilon)\equiv64\pmod{128}$ (this is the fact behind [2]'s parity step).

- *$s=40$* ($h_0=6$): $C\ge1792$ and $20C\le25600+256(40-2z)$ force $z=0$ and $C=1792=14\cdot128$, against $C\equiv64\pmod{128}$.
- *$s=42$* ($h_0=2$): $1664\le C\le1817.6-25.6z$ gives $z\le6$, so $z\in\{0,4,6\}$. If $z\in\{4,6\}$, [1]'s Lemma 5 gives at least 6 points $a$ with $p(a)=0$ and $H_6u_0(a)=\pm4$, and at each one of $A(a,0),A(a,1)$ is 0 (both lie in $\{0,\pm16\}$ and their sum is $\pm16$), so $h_0\ge6$. If $z=0$, the parity gives $C=1728$, so $h_1=2$: exactly two values $t=4$. Then $\sum_a(20-t_0(a))(20-t_1(a))=25600-20\cdot1728+256\cdot42=1792=7\cdot256$, where each term is 1024 (two values $-12$), 512 (one $-12$ and one $4$), 256 (two $4$s) or 0. An odd multiple of 256 needs a term 256, which uses both 4s, and the remaining 1536 is not a multiple of 1024.
- *$s=41$* is odd.

So the steps of [2] prove $\mathrm{NLB}_8=116$ too, with Lemma 5 of [1] and this count in place of [1]'s Lemma 6. ([1]'s last case, $z=0$ and $w=5$ in the notation below, the one their Lemma 6 was written for, is here the case $s=42$, $z=0$, or $s=41$.)

## A second proof, for every $m\ge5$

Found here first, before [2] was read: [1]'s two-block argument run for general $m$. It shares steps 1 to 3 above, then follows [1] through the radical, and covers $m=5$ too, so it also gives a second proof of [2]'s theorem.

**The radical** ([1], Section 3.3). Split $u,v$ into their slices $\tau=\lambda$ ($u_L,v_L$) and $\tau\ne\lambda$ ($u_R,v_R$), let $z$ be the number of zeros of $v_L$ (so $z=|\mathrm{supp}\,u_L|$, the $z$ of step 4 when $\lambda=0$) and $w$ the number of points where $v_L=-\varepsilon$. Then $C=2\bigl(v,H_{n-1}(-1)^Q\bigr)$ becomes

$$C=2^{m+1}\bigl(2^{n-2}-z-2w\bigr).\qquad\text{(S)}$$

**The other half** ([1], Lemma 4). From $|H_{n-2}v_L(a)|+|H_{n-2}v_R(a)|\le K/2$, $\sum_a|H_{n-2}v_L(a)|\ge2^{m-1}(v_L,\varepsilon)$ and Parseval,

$$|\mathrm{supp}\,v_R|\le4+(2+2^{3-m})(z+2w)-z,\qquad\text{(V)}$$

while counting supports,

$$|\mathrm{supp}\,v_R|=2^{n-2}-s+z .\qquad\text{(V}'\text{)}$$

**The cases.** Put $c_0=2^{-2m-1}+(2+2^{3-m})2^{-m-4}$ and $c_1=(2+2^{3-m})2^{-m-4}$.

- *$\lambda=1$.* (E), (S), (U), (V) and (V$'$) combine to $2z+c_0D+c_1F\le16-2^m\le0$, impossible since $D>0$.
- *$\lambda=0$, $k=2^{n-2}+2^{m-1}$.* (E) and (S) give $z+2w=2-(D+F)/2^{m+4}\le2-2^{m-4}$, impossible for $m\ge6$; at $m=5$ it forces $z=w=0$ and $D=2^{10}$, and then (U) and (V$'$) give $|\mathrm{supp}\,v_R|=60$ against $4$ from (V).
- *$\lambda=0$, $k=2^{n-2}-2^{m-1}$.* Now $z+2w=2^m-2-(D+F)/2^{m+4}$, and (U), (V), (V$'$) leave the **budget**

$$2z+c_0D+c_1F\le20-2^{5-m}.$$

A zero of $W_g(\cdot,0)$ costs $c_0\,2^{2m}=1+2^{m-3}$ of it, a value of $W_g(\cdot,0)$ below $2^m$ where $Q=0$ at least $c_0(2^{m+5}-256)=4-2^{8-2m}$, and a value of $t$ strictly between its extremes $-(2^m-4)$ and $K$ at least $c_1(2^{m+5}-256)=4-2^{4-m}-2^{7-2m}$ (3.75 and 3.375 at $m=5$). What remains is $z$. With $A(a,j)=W_g((a,j),0)$ and $X_j(a)=\bigl(W_g((a,j),1)-4(-1)^{p(a)}\bigr)/16$, an integer with $|X_j|\le2^{m-4}$, the split of the Hadamard transform along the last coordinate gives

$$2H_{n-2}u_L(a)=\tfrac12\bigl(A(a,0)+A(a,1)\bigr),\qquad H_{n-2}v_L(a)=2(-1)^{p(a)}+4\bigl(X_0(a)+X_1(a)\bigr).$$

So $H_{n-2}u_L\equiv0\pmod4$ and $H_{n-2}u_L(a)\equiv z\pmod2$: $z$ is even, and $z=2$ is excluded as in [1] (some $a$ makes $|H_{n-2}u_L(a)|=2$). The budget leaves $z\le7$.

- *$z\in\{4,6\}$* ([1], Lemma 5, with $W_p(0)=2^{m-1}$): at least $\bigl(2^{n-2}z-2^{m-1}z(z-2)\bigr)/32\ge2^m(2^m-4)/32$ points $a$ have $p(a)=0$ and $H_{n-2}u_L(a)=\pm4$ (28 and 36 at $m=5$), and at each, $A(a,0)+A(a,1)=\pm16$ with both in $16\mathbb Z\cap[-2^m,2^m]$, so one of them is below $2^m$ in absolute value: at least 28 shortfalls of at least 3.75 each, against a budget below 20.
- *$z=0$.* The formula gives $H_{n-2}v_L\equiv2\pmod4$, so at $a=0$ the number of $-1$s of $v_L$ is odd; $\varepsilon$ has an even number (it is $(-1)$ to the dual of the bent $p$), so $v_L$ is $\varepsilon$ with its sign changed on a set $D'$ of odd size $w$. Writing $v_L=\varepsilon\cdot(1-2\cdot1_{D'})$ in the formula for $H_{n-2}v_L$, $X_0+X_1$ has the parity of a constant plus $N(a)=\#\{x\in D':(-1)^{p(a)}\varepsilon(x)(-1)^{a\cdot x}=-1\}$, and because $|D'|$ is odd the product of those signs is $\pm(-1)^{p(a)+a\cdot\sum D'}$. Hence

$$\Bigl|\sum_a(-1)^{X_0(a)+X_1(a)}\Bigr|=\bigl|W_p\bigl(\textstyle\sum D'\bigr)\bigr|=2^{m-1},$$

so $X_0+X_1$ is odd at $2^{n-3}\mp2^{m-2}$ points, at least 120. For $m\ge5$ the extreme value $\pm2^{m-4}$ of $X_j$ is even, so at each of those points one of the two values of $t$ is short of its extreme: at least 120 shortfalls of at least 3.375 each, against a budget below 20. (This is the device at the end of [1]'s Lemma 6, applied to the whole spectrum; at $m=4$ the extreme $X_j$ is odd.)

So no such $f$ exists for $m\ge5$. $\square$

## The two papers, checked

[2]'s proof was read and redone step by step, every number included, and holds. Two remarks, neither a fault: the identity $C=2^{2m-2}(2^{2m-2}+4-s)+F/8$ of step 4 holds for any $g$ and any $Q$, by Parseval alone; and the fact behind their last step, that $\chi_0$ and $\varepsilon$ differ in an odd number of places, is the congruence $H_{n-2}v_L\equiv2\pmod4$ above.

[1]'s proof was read and redone step by step, and holds. One small point in Proposition 4: as printed, the displayed inclusion $\{A(a,0),A(a,1):a\in\mathbb F_2^6\}=\{W_g(\omega,0)\}\subseteq\{0,\pm16\}$ fails where $Q=1$ (there $W_g=\pm8$); what is meant, and used, is $A(a,0),A(a,1)\in\{0,\pm16\}$ for $a\in S$. Its Lemma 6 (for $f_1$ bent on $\mathbb F_2^6$ and $d(f_1,f_2)\in\{4,5,6\}$, $\mathrm{nl}(f_2)\le26$) was also checked by exhaustive computation, on one function of each of the four classes of 6-variable bent functions [5] and every $h$ of weight 4, 5 and 6: the largest $\mathrm{nl}(f_1+h)$ is 26, 25 and 26 (the code folder's README has the details).


## What isn't claimed

The proof for $m\ge6$ is [2]'s with general constants: what is new in it is only that it goes through, with no parity step. Derivations from the same papers can share a blind spot in the steps taken from them, and the proofs are not formalised. The four classes of 6-variable bent functions behind the check of Lemma 6 are cited from [5], not reclassified. Nothing is claimed about whether $2^m+8$ is reached (excluding it at 12 variables would give Dobbertin's 2010): there the congruence of step 1 is no longer forced, since every value could be a multiple of 8. Odd numbers of variables are a different question.


## References

1. Y. Lou, Y. Xu, Q. Wang. The maximum nonlinearity of 8-variable balanced Boolean functions is 116. [arXiv:2610.17897](https://arxiv.org/abs/2610.17897), v2, 29 October 2026.
2. Y. Xu, Q. Wang. The maximum possible nonlinearity for a balanced Boolean function in 10 variables is 492. [IACR ePrint 2026/2797](https://eprint.iacr.org/2026/2797), 6 November 2026, revised 11 November.
3. Y. Yuan, Y. Hu, Y. Zhang, L. Zhang, W. Wu. Theoretical open problems in symmetric cryptography: verifiable LLM-guided analysis. [IACR ePrint 2026/1687](https://eprint.iacr.org/2026/1687), August 2026 (Section 3.3).
4. H. Dobbertin. Construction of bent functions and balanced Boolean functions with high nonlinearity. Fast Software Encryption 1994, LNCS 1008, 61–74, 1995.
5. O. S. Rothaus. On "bent" functions. Journal of Combinatorial Theory, Series A 20(3), 300–305, 1976.
6. C. Carlet, M. Djurasevic, D. Jakobovic, L. Mariot, S. Picek. Evolving constructions for balanced, highly nonlinear Boolean functions. GECCO 2022, 1147–1155; [arXiv:2202.08743](https://arxiv.org/abs/2202.08743) (Table 1).
7. S. Maitra, B. Mandal, M. Roy. Modifying bent functions to obtain the balanced ones with high nonlinearity. INDOCRYPT 2022, LNCS 13774, 449–470.
