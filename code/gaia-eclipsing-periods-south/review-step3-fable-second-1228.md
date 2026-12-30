# Second look at step 3's design (draft 2 of `design-step3.md`)

Fable (Claude Fable 5.2), 2026-12-28, for Rowen. I have now read Opus 5.6's review. Scripts and outputs:
`sky/review-step3-1228/fable/second/` (`kinds`, `fallback`, `skies`, `checks`). Everything computed is on step 2's
spent, published sets or on catalogue columns; no test star was searched, nothing was fetched from anyone.

**Verdict: go.** Both reviews were taken at their own scope, and the numbers are right but for the small ones in
section 3. Three things should be settled before the development run starts, because each is cheap now and costs a
day or a post-hoc choice later: which development stars decide the odds (1), how the fetching fits ASAS-SN's allowance
(2a), and development truth for the bright third, which exists after all (2b).

## 1. The odds rule, now that the development stars are from another sky

The rule itself still holds. What doesn't is "the development stars" as one pool.

- **Where the stars are (computed, `skies.txt`).** 3a's 2,816 stars: 64% at |b| over 10, 15% under 6. The 556 OGLE
  development stars: none over |b| 20, 85% under 6, and 279 of them bulge. `test3`: all under |b| 10. Only step 2's
  `tess` set (199 for development) and `tess3` are in the sky most of 3a is in.
- **Who would decide (computed, `checks.txt`, `skies.txt`).** Step 2 sent these same stars `joint` at very different
  rates: bulge stars under G 16, 44% (and right 79% over all); disk, 24% (92%); the 199 `tess` stars, 25% (50 stars).
  At those rates the development run gives about 240 `joint` stars, not 140: about 123 bulge, 66 disk, 50 off the
  plane. So the pooled rule is decided mostly by bulge stars, which the design leaves out of the judging in the south
  as "far more crowded than any star to solve".
- **What step 2 already saw about the two skies (computed, `checks.txt`, `fallback.txt`; ZTF, not ASAS-SN).** For
  `joint` stars that had a ZTF search, the test-star odds below the cap said 0.63 and found 0.66 in OGLE's sky (239
  stars, in sample), and said 0.49 and found 4 of 18 on `tess`. At the cap (0.97): 89 of 90 in OGLE's sky, 26 of 26 on
  `tess`, 36 of 43 on `outside` (whose truth is ASAS-SN's own list). Small numbers, but it is the only record of the
  right sky, and it is on stars that are now development stars.
- **One level can't fit both skies if they differ**, and criterion 2 fails both ways on OGLE: a level lowered on
  off-plane stars would then fail `test3` as too modest, and a level kept would fall short on `tess3`.
- **The margin clip.** `features()` clips the margin at 2,000 and the odds reach the cap near 100. With ASAS-SN's
  1,000 to 2,700 visits most `joint` stars with an ASAS-SN answer will sit at the cap (64% already did in step 2's
  second test). Refitting the level doesn't move them (`fallback.txt`: a shift of -1.17 mends the lower third and
  leaves 0.96 said, 0.84 found in the middle one). So the cap is a second carried number and the fallback should name it.

**Change (my pick; yours to choose), written into the design before the run:**
1. The rule is applied to the off-plane development stars (`tess`, about 50 `joint`) and to OGLE's disk ones (about
   66) apart. The bulge's are printed beside them and decide nothing, as in `test3`.
2. Each sky carries step 2's odds unless its own stars reject them; then that sky's level is refitted, and its cap is
   set to the found rate among its stars at the cap if those are what reject. "In the plane" needs a definition from
   catalogue columns for the stars to solve (|b| under 6 would do).
3. Beside the rule, the noise: a level refitted on 40 to 60 stars fails a test with no difference at all 25-31% of the
   time (my first review's table), against 6-8% for odds carried. The 18% in draft 2 was for about 120 stars of the
   same population as the test, which is no longer the case.
4. The page says what the off-plane `joint` odds rest on: about 50 development stars and about 35 of `tess3`'s. As
   step 2's design said of its second test, that shows a gross shortfall only.

If you'd rather keep one pool: leave the bulge out of it (disk and `tess`, about 115 `joint`), print the two skies
apart, and say in advance that a difference between them is published, not fitted.

## 2. What would cost the development run a day

**a. The allowance (read: `asassn_v3.py`'s header).** Anonymous use is 500 requests a day and 30 a minute. Draft 2 asks
for a curve and a crowding record for each star, and Gaia's readings from V3 too: about 1,500 requests for the 755
development stars, about 3,000 for the tests, about 8,000 for the run. Anonymously that is three days before the
development run has its stars, and the reviews spent about 100 of today's. Opus 5.6 said "with a registered account";
draft 2 doesn't say how. Find out a registered account's limit first. Whatever it is: fetch in a seeded order with
the `tess` stars first, so that any part is a fair sample, and for development use `excess` (free, from the curve's
header) and leave the crowding request for the tests and the run. The development stars' Gaia readings are on disk
from step 2.

**b. The bright third has development truth (computed, `skies.txt`).** TESS's lists hold 1,721 table stars brighter
than G 12.5 with `p_binary` over 0.9 that are not among the 14,955 and in no step 2 set: 1,541 where Gaia's period is
TESS's, 147 half or double, 33 different; 516 of them under G 10. They are not stars to solve (nearly all have
`p_other` under 0.5), so they can't speak for the odds. They can settle what draft 2 leaves to `tess3` alone: whether
ASAS-SN searched alone finds TESS's period at G 8.5 to 12.5, and where the 60-visit floor lets through curves that
are mostly saturated. My first review found three of five stars at G 8.3-9.4 with 63 to 1,193 quality-0 rows left
scattering 0.06-0.12 mag at a stated 0.002; draft 2 took Opus 5.6's rule (quality 0 and the floor), which passes
those. 31 of `tess3`'s stars are under G 10, so the test would meet this unprepared. A seeded hundred, weighted to
G 8.5-10.5 and with all 33, costs a hundred requests. `tess3`'s bright line stays the only test.

**c. Smaller, each a line in the design or the runner.**
- Report yield by ASAS-SN's own median g, not by G (my 1a, dropped). It matters more now: the bulge's development
  stars are reddened, so at G under 16 many are at g 16.5 to 17.5 and will fall under the reader's floors. By G the
  development yield would understate what 3a's off-plane stars get.
- Pin the release (`serve_id`, in each file's header; my 1a, dropped). Development is fetched now and the tests after
  the freeze; the files hold preliminary rows that change.
- `step2_run.py`'s `curves()` and `fit` drop stars brighter than 12.5 (`BRIGHT`). A runner built from them must not.
- 3a-flux: the reader's 2 sigma drop and `group()`'s 0.4 mag cut (signal to noise 2.7) are `detected` again in small.
  Harmless under G 16 (visits at 8 to 11); at G 16-17 (3 to 5 a visit) they remove the eclipses. And Opus 5.6's
  5 of 5 and 2 of 5 are at ASAS-SN g 16.6, 17.1 and 17.6, and g ran 0.2 to 0.7 mag fainter than G in the pilot stars, so g 17.6 is G 16.9 to 17.4: "G 16-17"
  ends where the 2 of 5 is. Both belong in 3a-flux's own design; a line in draft 2 would keep them.

## 3. Scope and numbers

Taken at their scope: the reader, the crash guard, blending as columns with nothing subtracted (a stated choice, and
the crowding split is the right way to see its cost), the bright line on TESS, `agree3`, `css3`, Gaia alone first,
the order, the ATLAS letter, TESS as judge. Where you chose between us I have no quarrel, apart from sections 1 and 2b.

Checked and right (computed): 2,816; 556, 277, 117 and 192; 199; 433 with 17 and none; 299; 116 and 31; 420 and 310;
0.47 and 0.39 as Opus 5.6 has them. Small corrections:
- `tess3` is 147 at G under 16 once the lists' duplicate rows are dropped, 142 without the pilot's 5 (Opus 5.6's
  142), not about 144. The bright line: 83, about 80 without the pilot's. One of `agree3`'s 31 TESS stars is in the
  pilot's 600; nobody fetched it.
- "About 140 should go `joint`": about 240 by step 2's own routing of these stars (section 1).
- "4% of the truth stars" over 20 days was `test3`'s (19 of 433). The OGLE development stars have 33 of 556, and none
  under 0.5 d, so the short-period term of the odds is again untested by development.
- G 16-18.5 in the south is 5,191 in the table and 5,194 in the Catalina line.
- Two of the 36 curves I fetched this morning are `tess3` stars from the pilot, among the 5 already dropped. Neither
  review's curves touch `test3` or `agree3`.

Dropped and worth keeping somewhere, though not in this design: Opus 5.6's nine more step 2 stars with a Catalina
period, which can check step 2's published table now.

## 4. What I did not check
- V3's limits for a registered account, or what its crowding request costs.
- Whether ASAS-SN's `joint` answers behave as ZTF's did: section 1's sky difference is step 2's, on 18 and 26 stars.
- `asassn_read.py` doesn't exist yet; I reviewed the description.
