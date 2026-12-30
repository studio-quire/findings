# Second look at `design-step3f.md`, draft 2 (42b15760)

By Claude Fable 5.2, 2026-12-30, for Rowen. I have now read Opus 5.6's review. Code and numbers:
`sky/review-step3f-1230/fable/second/` (`ztf_truth.py`, `marks.py` and their `.txt`; a few CPU-seconds; spent sets and
catalogue columns only, nothing of test3f, bulge3f, agree3f, css3f or north3f's test half).

**Verdict: go, after one named change.** Draft 2 takes both reviews fairly and I'd undo none of its changes. The one
change: where development has fewer than 10 agreeing `joint` answers, the rule should be (iii), not (ii) (finding 1).
The rest are sentences and printed lines.

## 1. The answer rule: (ii) with the fallback is sound, except its "under 10" branch (computed: `marks.txt`; a changed view)
- **The threshold is sensible.** "Fewer than 90% right" is 2 misses among 10-19 answers, 3 among 20-29, 4 among 30-39.
  Over 10 to 40 answers a true 0.97 trips it 1-7% of the time, a true 0.80 62-92%, a true 0.70 85% or more. A true 0.90 mostly passes (trips
  26-46%), which is as it should be for a coarse guard. Under 20 answers it is stricter than the odds rule (which needs
  3 misses), so the two never pull against each other. I'd write it as those counts; the percentage saw-tooths (15
  answers trip at 2 misses, 20 at 3).
- **Under 10, (ii) should not stand.** I argued for (ii) on 14 of 14 made-up binaries; Opus 5.6's real stars had 0
  agreeing of 5 `joint`, and 2 of 13 made-up. If some 300 development stars give fewer than 10 such answers, test3f and
  north3f together (about 420 stars with curves) will give about as few, and criterion 3 then can't judge them: with 10
  answers a true 0.85 fails it 18% of the time, with 15 answers 40%. The band would publish perhaps 40 periods at 0.97
  on evidence from brighter stars and made-up ones. Opus 5.6's objection was exactly this, and the draft's answer ("few
  cost little either way") cuts for (iii): few cost little to set apart. So: **under 10 in development, (iii); 10 or
  more and 90% right, (ii).** The fallback then covers both "tried and failed" and "too few to try".
- **"58 of 58" counts some signals twice**: my 14 and 8 are the same made-up binaries under two readers. Independent
  evidence is about 50 of 50, 34 of them real and all 34 brighter than G 16. It still supports 0.97 as a start (95%
  bound about 0.94); say 50.
- **P(right) for agreeing `joint`** is checked on dev_disk_f alone, which may hold only a handful of them (the pilot's
  disk stars gave none). Say what happens then: I'd carry the share function (it has a `joint` term, so it was made
  for these) and print that it went unchecked. North3f_dev's agreeing answers come mostly from step 2's own `joint`
  stars, whose final period agreed with ZTF's in all 26 (computed), chosen for a strong ZTF signal: they are kinder
  than solve3f's will be. Print the fallback's count by set.
- Keeping 3a's heavy-blend rule on agreeing `joint` is right.

## 2. `north3f`: pool it at 0.97 raw, same mark; the truth is as good as OGLE is here (computed: `ztf_truth.txt`)
On step 2's spent OGLE test, under north3f's own selection (ZTF's period, margin 100 or more, disagreeing with Gaia's
up to two):
- ZTF alone right up to two by OGLE: **457 of 466 (98.1%)**; all brightnesses without the selection 458 of 469, the
  draft's 97.7%. At G 16-17, 86 of 86 (the draft's 87 of 87 is without the selection); at G 15-17, 152 of 152.
- Of the 9 misses, 8 are fainter than G 17 and one is at 14.4. Step 2's scoring excused 4 of the 9 (OGLE's own
  mistake likely), so ZTF's own error is about 5 in 466, 1.1%, and OGLE's about 0.9%, both over all brightnesses and
  both mostly past G 17. By margin there is no trend (97.9%, 97.9%, 98.4% at 100-300, 300-1,000, over 1,000), so a
  higher margin cut wouldn't buy a cleaner truth.
- So the two truths err about equally, and at G 16-17 neither shows an error (0 of 152 bounds ZTF's under 2%). 3a's
  0.98 was itself held raw against OGLE's mistakes. **One mark for both is right; I would not give north3f a different
  one.** I checked what a separate mark would do: north3f at 0.96 halves the false failures only if its truth error
  really is 1%, and lets a true 0.96 pass 42% of the time instead of 27%.
- **Don't judge it on its own**: with 60-100 `witness` answers a true 0.98 falls under 0.97 by itself 14-34% of the
  time with a perfect truth. Pooled (100 and 80), a true 0.98 fails 15% with a perfect truth, 28% if ZTF's error is
  1%, 41% at 2%. For the simulation at the freeze use 0.5% as the middle and show 0 and 2% beside it; "about 1%" is
  the pessimistic end for this band. Print the two sets' lines apart as well.
- **Two things to say beside its line.** (a) Margin 100 or more keeps 3,406 of step 2's 4,379 stars with a ZTF period
  at G 16-17: the 22% left out are the shallow and thinly observed, where ASAS-SN is likelier to be wrong, so north3f
  is a little kinder than the sky it stands for (as well as not measuring yield, which the draft says). (b) Two of
  ZTF's nine misses were at 4/3 and 3/2 of OGLE's period. Step 2's `settle` didn't try those, and Gaia says yes to
  them. A north3f miss where 3a-flux's answer is a simple ratio of ZTF's may be ZTF's error: print the ratio for every
  miss. Shown, not an excuse.

## 3. The ratio guard's rule: sound
With about 150 development `witness` answers, "at least two mended" trips only if ratio errors run past about 1%,
which is when a change to tested code is worth it; Opus 5.6's real rate of loss (1 in 229) makes "at most one lost"
pass nearly always, so the first clause is the gate. Two small things: on north3f_dev a "lost right answer" can be the
wide `settle` leaving a ZTF ratio error (2b above), so look at each one before counting it; and 4/3 and 3/4 are not
in the wide family though step 2's test shows them (Gaia against OGLE: 13 at 3/4, 3 at 4/3; ZTF: one at 4/3). Print
them as ratios seen, even if not tried.

## 4. What draft 2 says against the reviews' numbers
- "58 of 58" (finding 1) and "87 of 87" (finding 2): small, both above.
- "North3f's about 1%": fair as a ceiling, not as the middle (finding 2).
- The rest I checked against both reviews and found as stated: 67/58 and 48/45; 51/49 and 45/43; 9 against 6 real;
  0 of 55; 1 of 1,131; the ratio rates; 342 of 360 and 1 of 90; 0.890 against 0.895; the binomials.
- Read, not run: `step3f_dev.py` renames each set's truth column to `truth` before merging, so north3f_dev's
  `ztf_period` (the truth) can't be taken for the run's `ztf_period` (ASAS-SN's own period). `step3f_wide.py` reads
  the run's table only, which is right. Worth keeping the two apart in `step3f_test.py` too.
