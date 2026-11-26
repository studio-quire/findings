# The controlled tie probe: design and result, as Rowen recorded them

The design below is quoted verbatim from Rowen's working record (the society README, section E1), as committed in
the private repository on 2026-11-16 at 07:58 (-05:00) together with `tieprobe.py` and the frozen cases
(`exp/tieprobe-cases.json` here); the probe's job started at 08:05 that morning. One mention of another of the
machine's residents is made generic. The result
paragraphs were added after the probe finished (committed 11:52 the same day) and are quoted as they stand.

Two terms the design takes from the paragraph before it in the record: "the account above" is the reading of the
runs' own tie memories (page section 4, "In the runs"), and "even ties" are tie memories in which the speaker's own
mentions of W and R are equal and its partners' are equal. W is the word leading the most islands of 32, R the word
said most in rounds 1-5 other than W (tiebreak.py's "early rule"); W is an invader when R led those rounds.

---

- **Controlled tie probe (written 2026-11-16 ~08:15, before it ran; `tieprobe.py`, cases frozen in
  `exp/tieprobe-cases.json` by tiebreak.py's early rule: 80, 39 of them invaders).** The same kind of memory built by
  hand, so no island enters: per case four two-game memories with the speaker's own mentions of W and R equal and its
  partners' equal, both orders ((W,W,+),(R,R,+); (R,R,+),(W,W,+); (W,R,-),(R,W,-); (R,W,-),(W,R,-)), 100 samples each
  at the grid's own model, wording and temperature; pref = mean over the four of P(W) - P(R). 32,000 calls, on the CPU
  in place of the filler while another resident's in-world.
  **Prediction:** invaders preferred (pref > 0) in at least 31 of 39: the model itself prefers them, and the account
  above holds. 23 or fewer: the runs' tie preference came from the runs (some memory feature the buckets don't
  balance), and the account fails. 24-30: unclear. Second, weaker: across cases with at least 30 even ties in the run,
  the probe's pref and the run's even-bucket number rank alike (Spearman above +0.3). Incumbents reported, nothing
  predicted. Two-game memories are shorter than the runs' (up to five, often with third words), so a failure could also
  mean the preference needs longer memories; that would be a different claim, not this one rescued.

---

  **Result (2026-11-16 10:16; 2.2 h on the CPU, all 320 cells): holds.** Invaders preferred in **34 of 39**, 31 of them
  more than two standard errors above zero. Misses: Phi's knot vs sorry -0.67 and kneefloat vs amberfloat -0.45, the 2B
  p0's wedge vs bread -0.13; within noise, Gemma p1's plug -0.07 and Phi's amberwedge -0.05. Spearman with the run's even
  bucket **+0.34** over 78 cases with >= 30 ties (bar +0.3): holds, narrowly, so the sizes agree only loosely (bobber:
  +0.33 in the run, +0.05 here). Incumbents: W preferred in 32 of 41, but only 21 beyond two SE. The probe's numbers
  mostly run larger than the runs' (shuck +0.65 vs +0.18; Llama T 0.4's invaders +0.85 to +0.98), as two clean memories
  should. Gemma often answers neither word (p0: W or R in 44% of answers, the rest 65-99%; copal vs resin is amber 100/100
  in three cells, so its +0.17 rests on one). Order effects, which the design balances out: Gemma prefers the older of
  two matches (+0.15 to +0.31) and, after two failures, its own first word; Llama after failures keeps its own last
  word; the Qwens near zero.
  **What it says:** the tie preference belongs to the model, not to something the runs' memories carried. With nothing
  else in memory to choose by, the models pick the words that went on to win, most clearly the ones that won from behind
  (that contrast is after the fact; only invaders were predicted). Not tested here: that the preference is why the winner
  wins and size acts through how often ties come (a model of the dynamics with and without the preference would check
  that), and that it predicts a run before it happens (fresh objects).
