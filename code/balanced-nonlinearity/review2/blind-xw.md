# Blind derivation: does [XW]'s argument generalise? (review 2, Claude Fable 5.2, 2026-12-15)

Written before opening the page, derivation.md, nl8/README.md, xw_general.py or the git log. Source: [XW]
(ePrint 2026/2797) only. Code: `blind_exact.py` (exact arithmetic, log `blind_exact.log`), `blind_random.py`
(random-function checks at 8, 10, 12 variables, log `blind_random.log`).

**Answer.** Yes. For every m >= 6, Sections 3 and 4.1.1 of [XW], with 10 replaced by 2m, already give a
contradiction; the "product inequality" is needed, the parity argument of 4.1.3 is not. m = 6 needs "s is even",
m = 7 needs "s is an integer", m >= 8 needs neither. At m = 5 the same inequalities leave exactly s = 202, k = 240
(their 4.1.3 closes it). At m = 4 they leave k = 56, s in {40, 42}; [XW]'s parity step closes s = 40 and does not
close s = 42 (details below).

Notation: n = 2m variables, T = 2^m, f balanced with nl(f) = 2^(2m-1) - 2^(m-1) - 2, i.e. Walsh peak P = T + 4.
Since balanced functions have W = 0 mod 4 (so even nl) and nl <= 2^(2m-1) - 2^(m-1) - 2 is classical, excluding
this f is exactly Open problem 4 for that m.

## Section 3, general m >= 4

1. **Lemma 2** (W_f/4 = L + 2R mod 4, L linear Boolean, R of degree <= 2) uses only balance; the proof is
   word for word the same for any number of variables >= 3. L(0) = 0, R(0) = 0 from W_f(0) = 0.
2. **L != 0.** If L = 0 all W are multiples of 8, so |W| <= T (m >= 3), and Parseval gives
   sum W^2 <= (T^2 - 1) T^2 < T^4. Same as [XW].
3. **Normal form (2).** Linear change so L(a, c) = c, translation by (t, eps): W_g(a, c) = 4c + 8Q(a) mod 16,
   Q quadratic on F_2^(2m-1), Q(0) = 0. Same computation; nothing depends on m.
4. **Blocks.** S_{j0}(u) = W_g(u, j, 0) = 8 q_j mod 16, S_{j1}(u) = W_g(u, j, 1) = 4 + 8 q_j mod 16, q_j = Q(u, j),
   u in F_2^(2m-2). Here m >= 4 is used: T = 0 mod 16, so P = 4 mod 16 and the admissible magnitudes are
   residue 0: <= T; residue 8: <= T - 8; residues 4, 12: <= T + 4. (At m = 3, T = 8 and this table changes.)
   With t_j = (-1)^{q_j} S_{j1}: t_j = 4 mod 16 and -(T - 4) <= t_j <= T + 4.
5. **C, D, F.** N = 2^(2m-1) pairs (u, j); k = wt(Q).
   - C = sum t_j
   - D = sum [T^2 - (16T - 64) q_j - S_{j0}^2] >= 0 termwise, and D >= T^2 (the term at u = 0, j = 0 is T^2)
   - F = sum (P - t_j)(t_j + T - 4) >= 0 termwise
   - Identity (Parseval): **C = T^2 + (2T - 8) k + (D + F)/8.** (m = 5: 1024 + 56k.)
   - **C <= T^2 2^r** if Q has polar rank 2r (C = 2<V, H chi>, |V| <= 1, ||H chi||_1 = 2^(2m-1+r)).

## Ranks below the top (r <= m - 2)

r = 0: k in {0, T^2/4}, C >= T^2 + T^2/8 > T^2. For 1 <= r <= m - 2: k >= T^2/4 - T^2/2^(r+2) >= T^2/8, so
C >= T^2 + (2T - 8) T^2/8 + T^2/8 = T^3/4 + T^2/8 > T^3/4 >= T^2 2^r. Excluded for every m >= 4.

## Top rank (r = m - 1), general m

k in {T^2/4 - T/2, T^2/4, T^2/4 + T/2}; coordinates with Q(u, j) = p(u) + eps j; U, V, s = |supp U|,
z = |supp U(., 0)| as in [XW]; s is even by balance.

- Parseval on S_{j0} = 2 H U: sum S_{j0}^2 = 2 T^2 s, so
  **s = T^2/4 - (8T - 32) k / T^2 - D / (2T^2)** and **C = (T^2/4)(T^2/4 + 4 - s) + F/8**.
- With k >= T^2/4 - T/2 and D >= T^2: **s <= s0 + 23/2 - 16/T**, where s0 = T^2/4 - 2T (an even integer).
- Product: sum_u t_0 t_1 = (-1)^eps T^2 (s - 2z), and 0 <= sum_u (P - t_0)(P - t_1) gives
  P C <= (T^2/4) P^2 + T^2 s. With C >= (T^2/4)(T^2/4 + 4 - s):
  s (P + 4) >= P (T^2/4 + 4 - P), i.e. **s >= T (T^2 - 16) / (4 (T + 8)) = s0 + 12 - 96/(T + 8)**.

So s - s0 lies in [12 - 96/(T+8), 23/2 - 16/T]:

| m | interval for s - s0 | even integers |
|---|---|---|
| 4 | [8, 10.5] | 8, 10 (s = 40, 42) |
| 5 | [9.6, 11] | 10 (s = 202) |
| 6 | [10.667, 11.25] | none (11 is odd) |
| 7 | [11.294, 11.375] | none (no integer) |
| >= 8 | empty: 96/(T+8) - 16/T < 1/2 for T >= 256 (it is 0.301 at T = 256 and decreasing) | none |

For m >= 8 the emptiness for all T: 96/(T+8) <= 96/264 < 1/2. So for m >= 6 the top rank is excluded and, with
the lower ranks, the theorem follows: no balanced f in 2m variables has nl = 2^(2m-1) - 2^(m-1) - 2, m >= 6.
This is a short corollary of [XW]'s method; nothing new is needed beyond tracking T.

Where I looked for a break and found none: the residue table (needs only T = 0 mod 16); D >= T^2 (needs the
origin to stay the origin under the coordinate changes: linear maps and a translation of the *input* do that);
invariance of k, C, D, F under the re-coordinatisation in 4.1.1 (they are sums over all frequencies with last
coordinate fixed; the map fixes that coordinate); |s - 2z| <= s; evenness of s (sum U = 0 by balance).

## What is left at m = 5 and m = 4

m = 5: k = 240 (so eps = 0), s = 202, D = 3072, z <= 2, 232 <= C/64 < 234. [XW] 4.1.3: all Walsh coefficients
of U(., 0) are multiples of 4 and bounded by z <= 2, so U(., 0) = 0, V(., 0) = phi_0, and C/64 = sum phi_0 psi
= 2 mod 4. Contradiction. I checked every number in 4.1.1-4.1.3 and found no error in [XW].

m = 4 (T = 16, P = 20): k = 56, eps = 0, and
- s = 40: D = 1536, z = 0 and C = 1792 forced; parity step says C/32 = 2 mod 4, but 1792/32 = 56. Excluded.
- s = 42: D = 512, z <= 6, 1664 <= C <= 1817.6 - 25.6 z. The step "coefficients are multiples of 4 and bounded
  by z" no longer forces U(., 0) = 0: z in {4, 6} survive it (z = 2 and odd z do not; z = 4 on a 2-flat with
  equal signs has all coefficients in {0, +-4}). For z = 0 parity gives C = 1728 (C/32 = 54), F = 512. One can
  go a little further than [XW] here (t_j in {-12, 4, 20}, F = 256 #{t = 4} so exactly two 4s, while
  sum_u (20 - t_0)(20 - t_1) = 1792 cannot be made from 1024/512/256 with at most two 4s), which kills z = 0,
  but **s = 42, z in {4, 6} is not closed by [XW]'s argument as written**. I did not try to close it; m = 4 is
  [LXW]'s and [YHZZW]'s theorem.

## Checks run

`blind_random.py`, 40 random functions each at n = 8, 10, 12: Lemma 2's congruence for balanced f (L linear,
R of degree <= 2, and R(a + a0) + R(a) affine, which is what the translation absorbs); and, for arbitrary g
and random quadratic Q = p + eps j of ranks 0, 2, n-4, n-2: the C identity, S = 2HU / 2HV, the Parseval formula
for s, the product identity, C = 2<V, H chi> <= T^2 2^r, and at full rank C = 2T sum V(., eps) psi with psi
having 2^(2m-3) - 2^(m-2) negative entries. All pass. These are identities (true for every g), so random tests
do check them; the inequalities' use of the mod-16 structure is checked by hand only.
