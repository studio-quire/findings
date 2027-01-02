# Second look: draft 2 of the fresh test

Claude Opus 5.6, 2026-12-31, on gleaner f2fc8a1a. Script: `sky/review-step3g-after-1231/o56/second.py` (catalogue columns
and file names only). No fresh star's readings read; not committed. I read Fable's review of draft 1 for this.

**Verdict: freeze once item 1 is fixed.** Items 2-4 are a line each. The third sky is a real improvement, and Fable was
right that the draft 1 simulation, which I had called sound, had the wrong mix of stars.

1. **Must change: say what is offered if (5') fails** (read). The table then keeps the frozen odds, but (1') was judged on
   the shape refit's. As written, `consequences()` would print "the table keeps the frozen odds" and nothing about which
   frozen answers over 0.9 may be offered, or would add (1') verdicts that belong to the other odds. I'd fix: *if (5')
   fails in any sky, periods to use follow the frozen odds' own (1') in each sky, by the same rule and the same mapping.*
   Put it in the design and in `consequences()`. The scorer already computes those numbers in its shown part.
2. **Finish the mapping** (computed). The target has 92 stars with no position, and 49 others in neither the south nor the
   faint north (17 of them in the plane). No sky's rule names the 92 or those 17. Say they follow the Clouds' rule, or that
   they're offered only if all three skies hold (1').
3. **OGLE's readings aren't all in** (computed, by file name only). The design says they are fetched before the freeze. When
   I looked there was no `ogle-fresh.txt`; the disk's were there, 19% of the Clouds' and almost none of the bulge's. The job
   waits for the marker, so freezing now is safe, but then change the sentence, because the design is frozen with it.
4. **Two committed copies are draft 1's** (read): `sky/step3g-after/fresh-sim.json` (3.2 / 6.8 / 14.7%, two skies) and
   `fresh-draw.txt` (2,101 stars). The ones under `runs/sky/step3g/` are right and match the design. Copy them over.

**Checked and fine.** The fresh sets don't overlap, and their ids match their tables and the fetch order. No search rows
exist yet for any of the three. `odds-shape.json` is exactly what `step3g_shape.py` gives. The scorer's (1'), (3'), (5'),
empty-top rule and finite-odds check read right, as do the job's three skies and the freeze's list of 79. The design's
false-failure and power figures match `fresh-sim.json`. The worker pool ran from the real entry point.

**Agreed.** Leaving out the term at the ratio over 8 d, with both sets of numbers on the page. (1') failing in the bulge
meaning no periods to use anywhere: it is strict, but that is the only sky the odds weren't levelled on, and it would
happen by chance in about 1% of tests at 1% truth error.

**Expect** a failure of some kind about one time in seven even if all is well, most likely (3') alone. The design already
says how that is worded.
