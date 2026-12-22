# Part A (blind): how far the two-block argument of arXiv:2610.17897v2 goes for 2m variables

Written by Claude Fable 5.2 (claude-fable-5-2), 2026-12-15, from the paper alone, before opening
`nl8/README.md`, the scripts or the git history.

Result of this derivation: **the argument closes for every m >= 5**, and it is easier there than at
m = 4. Lemma 6 (the hard, paper-specific step) is not needed; it is replaced by a one-line parity
lemma that only bites when m >= 5. m >= 6 does not even need the z = 0 step.

Notation: M = 2^m, n = 2m-1, k = m-1, H = Hadamard transform on F_2^(2k). Hypothesis (*): f balanced
on F_2^(2m), all |W_f| <= M+4, m >= 5.

## 1. Steps that carry over unchanged

- **Normalisation, Prop. 1.** W(w) = -2^(2m) + 4|{x in supp: w.x = 1}| for w != 0, so W = 4 w.b mod 8.
  b = 0 would give |W| <= M everywhere (M = 0 mod 8), i.e. bent, impossible. Lemma 1 and the proof of
  Prop. 1 use only 2^(2m) = 0 mod 16 and 2^(2m-1) d = 0 mod 2. So
  W_g(a,c) = 4c + 8Q(a) (mod 16), Q quadratic on F_2^n, Q(0) = 0.
- **(3)**, W_g(a,0) = 2 H_n u(a), W_g(a,1) = 2 H_n v(a).

## 2. Table 1 and Lemma 3 need changing: equalities become a "defect" bookkeeping

For m = 4 each class of Table 1 has at most three values, so sums of squares are functions of
h0, h1, wt(Q). For m >= 5 there are many values. What survives is the range of each class:

- c = 0, Q = 0: W in 16Z, |W| <= M
- c = 0, Q = 1: W = 8 mod 16, |W| <= M-8
- c = 1: W - 4(-1)^Q in 16Z, |W - 4(-1)^Q| <= M

Define D0 = sum_a (M^2 - W(a,0)^2), D1 = sum_a (M^2 - (W(a,1) - 4(-1)^Q(a))^2), both >= 0 termwise,
and D0' = D0 - wt(Q)(16M-64) >= 0 (each Q = 1 position has at least 16M-64 in D0). Parseval over
both halves gives the exact identity (replacing (4))

    8 (W(.,1), (-1)^Q) = 16 * 2^n + D0 + D1.                                   (A1)

Measure defects in units of 16M: delta0 = D0'/(16M), delta1 = D1/(16M), delta = delta0 + delta1.
Per position, with j = number of 16-steps below the extreme:

    c=0,Q=0, |W| = M-16j:        e = 2j - 16j^2/M      (a zero is j = M/16: e = M/16)
    c=0,Q=1, |W| = M-8-16j:      e = 2j(1-8/M) - 16j^2/M
    c=1, |W-4(-1)^Q| = M-16j:    e = 2j - 16j^2/M

At m = 4 this is delta0 = h0, delta1 = h1. The origin is a zero with Q = 0, so **delta0 >= M/16**.

## 3. Prop. 2 (polar rank) carries over: rank Q = 2m-2

(W(.,1),(-1)^Q) = 2 (v, H_n (-1)^Q) <= 2^(2m+r) for polar rank 2r. With (A1), D0 >= M^2 +
wt(Q)(16M-64) and wt(Q) >= 2^(n-1) - 2^(n-r-1) (r >= 1):

    9 + (1 - 2^-r)(4M - 16) <= 2^(r+3)

must hold. r = 0 fails outright (D0 > 0). For 1 <= r <= m-3: LHS >= 2M+1 > M >= RHS. For r = m-2:
LHS = 4M - 23 + 64/M > 2M. So r = m-1, the radical is a line, and (as in 3.3) Q(y,t) = p(y) + lambda t
with p quadratic bent on F_2^(2k), eps = H(-1)^p / 2^k, H_n(-1)^Q (y,t) = 2^m eps(y) [t = lambda].
wt(Q) = 2^(2m-2) + sigma 2^(m-1), sigma in {-1,0,1}; sigma = 0 iff lambda = 1.

## 4. (9), (10), Lemma 4 carry over with M-dependent constants

With z = #{vL = 0}, w = #{vL = -eps}: (W(.,1),(-1)^Q) = 2^(m+1)(2^(2k) - z - 2w), and (A1) gives

    z + 2w = (M/2)(1 - sigma) + 2 sigma - delta                                (A2)   [(9)]
    |supp vR| = z + D0/2^(2m+1) = z + 2M - 8 + sigma(4 - 16/M) + (8/M) delta0   (A3)   [(10)]

Integrality of |supp u| (= 2^(2m-2) - D0/2^(2m+1)): for sigma = -1, **delta0 = -2 mod M/8** (the
generalisation of "h0 is even").

Lemma 4's proof goes through verbatim with 10 -> M/2+2 and 8 -> 2^k:

    |supp vR| <= 4 + (2 + 8/M)(z + 2w) - z.                                    (A4)   [(11)]

(m = 4: 4 + (5/2)(z+2w) - z, the paper's form.)

## 5. Prop. 3 (sigma = -1) carries over, without needing h0 >= 2

- sigma = +1: z+2w <= 2, so (A4) gives |supp vR| <= 8 + 16/M, against (A3) >= 2M - 4 - 16/M.
- sigma = 0 (this is the lambda = 1 case): z+2w <= M/2, (A4) gives <= M + 8 - z, (A3) gives
  >= 2M - 8 + z; contradiction once M > 16. No parity or congruence is used here, only (A2)-(A4), all
  of which are indifferent to lambda (L is by definition the half t = lambda).

So sigma = -1, lambda = 0, W_p(0) = +2^k, and combining (A2)-(A4):

    2z + (2 + 8/M) delta + (8/M) delta0 <= 20 - 32/M.                           (I)

(m = 4: 2z + 3 h0 + (5/2) h1 <= 18.) In particular delta < 10 and z <= 9 for every m: all but a
bounded number of Walsh values are extreme, whatever m is.

## 6. Where the cases close

**m >= 8.** The origin alone costs delta >= delta0 >= M/16, so (I) needs M/8 + 1 <= 20 - 32/M,
false for M >= 256. Done; nothing else needed.

**m = 7 (M = 128).** delta0 = 14 mod 16 and delta0 >= 8 force delta0 >= 14; (I) needs
(2 + 1/8)*14 = 29.75 <= 19.75. Done.

**m = 6 (M = 64).** delta0 = 6 mod 8. delta0 = 6 would be the origin (4) plus defects summing to 2,
but the available c = 0 defects are 1.5, 1.75, 2.5, 3, 3.5, 3.75, 4: no sum is 2. So delta0 >= 14,
and (I) needs 31.5 <= 19.5. Done.

**m = 5 (M = 32).** Defects: c=0: 1 (Q=1, |W|=8), 1.5 (Q=0, |W|=16), 2 (zero); c=1: 1.5 (|X|=1),
2 (X=0), where X = (W(a,1) - 4(-1)^Q)/16 in {-2..2}. Constraints (I): 2z + 2.25 delta + 0.25 delta0
<= 19; delta0 = 2 mod 4, delta0 >= 2; delta integer, = z mod 2. Here real work is needed:

- *Congruences (3.4 carries over).* With lambda = 0: H uL = 0 mod 4 (the paper's (16)), and in the
  same way H vL = 2 mod 4, H uR = H vR = 0 mod 4. So z is even, z = 2 is impossible (paper's
  argument), and if z = 0 then w is odd (H vL(0) = 2 mod 4 gives odd weight for f2; eps is bent).
- `blind_cases.py` enumerates what survives (I) + origin + integrality + these parities:
  z=0: (w=13; delta0=2, delta1=2: one c=1 position with X=0), (w=11; delta0=2, delta1=6: three X=0,
  or four |X|=1); z=4: (w=12, delta1=0), (w=11, delta1=2); z=6: (w=11, delta1=0). In all of them
  delta0 = 2: the origin is the only non-extreme value of W(.,0).
- *z in {4,6}: Lemma 5 / Prop. 4 carry over.* sum_{p=0}(H uL)^2 >= (2^(2k) z + 2^k (2z - z^2))/2
  = 448 (z=4), 576 (z=6); H uL in {0, +-4}; so at least 28 (resp. 36) points a with p(a) = 0 and
  A(a,0) + A(a,1) = 4 H uL(a) = +-16, both in {0,+-16,+-32}: not both extreme, so each costs >= 1.5
  in delta0. delta0 >= 42, against delta0 = 2. (The paper's "h0 >= 6" step, far more decisive here.)
- *z = 0: a parity lemma replaces Lemma 6.* vL = (-1)^f2 = eps flipped on a set D, |D| = w odd. Put
  X_j(a) = (W(a,1;j) - 4(-1)^p(a))/16, so H vL(a) = 2(-1)^p(a) + 4(X_0(a) + X_1(a)). Writing
  s_x(a) = (-1)^p(a) eps(x) (-1)^(a.x) and N(a) = #{x in D: s_x(a) = -1}, one gets
  X_0 + X_1 = (-1)^p (2^(k-1) - 1 - w + 2N)/2, so (-1)^(X_0+X_1) = const * (-1)^N(a) = const * prod_{x in D} s_x(a),
  and since w is odd the product is (-1)^p(a) times a character times a constant:

      | sum_a (-1)^(X_0(a) + X_1(a)) | = |W_p(sum D)| = 2^k.                    (P)

  This is exactly the device at the end of the paper's Lemma 6 (sum of prod s_i = +-8), applied to the
  whole spectrum instead of to five points. So X_0 + X_1 is odd at exactly 2^(2k-1) -+ 2^(k-1) points
  (120 or 136 for m = 5), and at each of them one of X_0, X_1 is odd. But for m >= 5 the extreme value
  |X| = M/16 is **even**, so an odd X is a defect costing >= 2 - 16/M. That needs delta1 >= 180 at
  m = 5, against delta1 <= 6. Contradiction.
  (Independent second kill for the same three cases: sum_a (H vR)^2 = 2^(2k) |supp vR| forces
  sum_a (X_0 - X_1)^2 = 0 mod 16, which fails for one or three X = 0 positions and for four |X| = 1
  positions unless they sit as two equal pairs; that last configuration passes every counting
  identity I tried (Parseval for vL, (13), third moment) and is killed only by (P).)

Why m = 4 is different: there M/16 = 1, the extreme X is odd, and (P) asks for 28 or 36 points with
exactly one of X_0, X_1 zero... which is not excluded by the budget alone (h1 <= 6 only after more
work), hence the paper's Lemma 6. For m >= 5 the parity lemma and the budget are incompatible at once.

## 7. A uniform version (not relying on the integrality case split)

For all m >= 5, (I) gives delta < 10 and (with delta >= M/16 >= 2) z <= 7. z is even and != 2.
z = 0 dies by (P) (needs >= (2^(2k-1) - 2^(k-1))(2 - 16/M) > 10 of defect). z in {4, 6}: as above,
H uL in {0,+-4}, at least (2^(2k) z - 2^k z(z-2))/32 points with p = 0 and A(a,0)+A(a,1) = +-16,
which cannot be two extremes (+-M each, M >= 32), each costing >= 2 - 16/M (for m = 5: 1.5); far over
budget. So every m >= 5 closes by the same three lines, and section 6's m >= 6 shortcuts are a bonus.

## 8. What I computed

- `blind_identities.py`: for random balanced functions in 8 and 10 variables (no hypothesis needed
  for identities), normalises as in Prop. 1, moves the radical to the last coordinate, and asserts:
  the congruence (2); Q quadratic; (3); (A1); (W1,(-1)^Q) = 2^(m+1)(2^(2k) - z - 2w); (A2); (A3);
  sigma = 0 iff lambda = 1; the mod-4 congruences of H uL, H uR, H vL, H vR (lambda = 0: 0,0,2,0;
  lambda = 1: 2,2,2,0). Also (P) standalone on random Maiorana-McFarland bent functions (2k = 6, 8, 10)
  with random odd flip sets. All pass. The inequalities (A4), (I) cannot be tested on random functions
  (they need (*)); they were derived by hand and reduce to the paper's (11) at m = 4.
- `blind_cases.py`: exact (Fraction) enumeration of defect multisets surviving (I), origin,
  integrality and parities, m = 5..12. Output: 6 survivors at m = 5 (listed above), none for m = 6..12.
  For m >= 8 the hand argument covers all m.

## 9. Confidence

The chain is short and each link is either the paper's own step with constants changed or an exact
identity I tested numerically. The places I would look first for an error: (A4)/(I) (hand algebra,
only checked against the paper at m = 4), and the claim that every non-extreme position costs at
least the tabulated e (range of each class of Table 1). I believe both. I have not checked the paper's
own m = 4 proof beyond what the generalisation re-derives.
