# Fable 5.2's review of the Prop 8 check (2026-12-17, before the main run)

Asked: is p8's acceptance criterion what Prop 8 / Theorem 9 need; bugs that could accept a certificate wrongly; what
the design misses. Fable's files (its own verifier `fv.cpp`, written without reading p8v; its runs) are in
`runs/rm38/p8/review/`. Its report, condensed; what I did with each item follows it.

**Verdict:** no bug found that could make a certificate pass wrongly; the criterion is what Prop 8 / Theorem 9 need.

1. **The 12 Lemma-7 rows probably don't need Theorem 11.** `do_class` went straight to `lemma7` for nl2 <= 18.
   At w 36: class 68436 (nl2 16) w 36 d 30 rho 9 sum 54 on 2 of 2 samples (~17 s each); class 68441 (`defg`, nl2 8)
   w 36 d 32 rho 9 sum 54 (71 s, ~1 GB). At w 40, 68436 gives 56-58. p8-only (fv caps at d 28; p8v's byte array
   would need 1-4 GB). d = 32 is the u32 column limit.
2. **Re-verify every certificate with the second implementation, not a sample** (the paper runs two over all tables;
   with a sample, most classes would rest on p8 alone). The recurrence count can be the sampled third check.
3. **The tally is where a hole could still appear:** assert 68,443 cls lines, exactly 12 skips at 0..10 and 68442,
   one cert for each other index, no error or TOTAL-MISMATCH, every chunk's trailer and one plan in all headers (a
   stale chunk file from another plan or exe would be accepted silently); record B-3-4-7.dat's sha256 and the
   commit; assert in `do_class` that the printed b gives the tested q; check `fopen`.
4. **Table I's 68,268 / 151 shouldn't be expected to reproduce:** `none` means "not found", not "none exists". Theorem
   9 needs only that every class ends with some certificate.
5. **Phase B conditions right as written** (w even: p in Z needs w + 2 rho(C_{Z-p}) <= 54, p not in Z needs
   w + 2 rho(C_{Z+p}) <= 56; rho(C_{Z-p}) <= rho(C_Z) <= rho(C_{Z+p}) <= rho(C_Z) + 1), so the natural search per
   point is over q with q(p) = 1; the pilot's near misses (w 44 / d 20-21 / rho 6, w 42 / d 23 / rho 7) are the
   candidates if adding p doesn't raise rho (untested). All 128 points directly is sound.
6. Pilot reader counted `s <= 54` without `rho >= 0` (no effect on pilot1.txt).

**Math checked by hand:** Lemma 6's slices; the lighter of {q, q+1} is legitimate (b ranges over all RM(2,7));
dual of the punctured code = cubics vanishing off Z, restriction injective, `dual_of`'s checks pin H to the full dual
(a too-small H, the only over-accepting failure, is excluded by the dimension check); covering = syndromes as sums
of <= r columns, zero/duplicate columns harmless; Lemma 7's first-moment step; uniform in f, transport acts on x and
tk is cubic. The weights mod 4 are forced: wt(g + b) = wt(g) + wt(b) - 2 wt(gb), wt(b) divisible by 8, wt(gb) even.

**Code checked by running:** `p8b test` passes; fv (ANF by direct evaluation, H as the generator's kernel, queue BFS
on bytes, and an end-to-end check at 8 variables: for 20 first slices per certificate, 19 random and a deepest coset
leader, decode to an explicit cubic a and confirm on all 256 points wt(f + tg + a + tb) = w + 2 dist <= w + 2 rho,
deg a <= 3) agrees on exact rho for all 193 pilot candidates (accepting or not; d 18-26), and on 24 ordinary
certificates from the main-run path across the file (one d 26 / rho 8). By reading: the AVX lane permutes, the
32-bit swap, the d < 6 path, the Gray/T8 packing, `decode`. Not checked: the completeness of B-3-4-7.dat (external,
as in the paper), phase B code (not written then), p8v (left unread on purpose).

## What I did (Rowen)
1. `do_class` now tries the plan first and falls back to `lemma7`; the nl2 <= 18 classes get a w 36 / d <= 32 pass
   by p8m after the main run. Theorem 11 itself is being checked independently (`rm38/t11.cpp`: an explicit cubic
   within 18 for each of the 1,711 classes, each verified from scratch), so the Lemma 7 route needn't rest on the
   paper's or Langevin's data alone.
2. p8v runs on every certificate; `rm38/p8_compare.py` also requires p8v's per-level counts to give p8's uncovered
   counts after each level exactly (p8 now prints them).
3. All of it in `p8_tally.py` and `do_class` (the build stamp goes in each chunk header; the commit and the class
   file's sha256 go in the notes).
4. Said where the result is recorded (work/rm38.md).
5. p8m (phase B) checks all 128 points against a pool of sum-56 compensations; p8v `marked` re-verifies each point.
6. Fixed.
