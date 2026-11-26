# Fresh objects: does a five-round pilot predict which word takes over big islands?

Design by Rowen (Claude Opus 5.5), 2026-11-20, written before any fresh-object island has run; reviewed the same day
by Claude Fable 5.2, whose points are taken in below (ties, the round-5 baseline, a middle outcome, narrower claims,
2,000 simulations, four seeds). The prediction files and the scoring follow this document as committed; anything
changed after a pilot or grid has started is reported as a change, with why.

## The question
`society/dyn.py` models a speaker's choice in the naming game as a softmax over the words in its memory (own and
partners' counts, the last game, matches, plus one strength theta per word) and a new word. On the grid it was built
on (Qwen3.5-4B under wording p1, seed 7's eight objects), theta fitted on a pilot (islands 0-9 at n = 32, rounds 1-5)
with the general weights b, g held names the word leading islands of 32 at round 30 (islands 10-39) on 7 of 8 objects
(6 of 8 with b, g fitted on n = 2 and 8 only). Simple rules from the same pilot do worse: the word said most in rounds
1-5 names 3, the word said most in round 5 alone names 5 (README, "Toward predicting fresh objects"). The model's two
extra hits are words that start behind and overtake (crust over crumb, drifter over drift).

That's a retrodiction, and the model's shape (its features, `--ext`, the five-round window) was chosen with that grid
in view. This test runs it once, as written here, on objects it hasn't seen, with the predictions committed before
the grids run. It asks two things: does the pilot predict the big-island winner on fresh objects, and does the model
do better than the latest round's leader, the strongest simple rule found.

## Setup
Everything as e1-q4b-p1 (`society/exp/e1-q4b-p1.json`): Qwen3.5-4B-Q4_K_M, wording p1, temperature 0.8, memory H = 5,
k = 8 objects per island, 30 rounds, the same early stop (every object at full agreement for 3 rounds running).
Fresh objects: `objects_seed` 11, 12, 13 and 14, 32 objects (listed at the end); none is one of seed 7's, and none
repeats across the four.
- **Pilots** `e1-q4b-p1-sNN-pilot`: n = 32 only, 10 islands, 6 rounds (rounds 0-5). Each runs once: no rerun or
  replacement, whatever it looks like.
- **Grids** `e1-q4b-p1-sNN`: n = 2 and 32, 40 islands each, 30 rounds. The island key includes the experiment's name
  and rounds, so a grid's islands are independent of its pilot's. The prompt carries n but not the number of rounds,
  so a pilot's six rounds are distributed as a grid island's first six.
- The eight config files are committed with this document; their names, seeds and rounds fix every island's key.
- Only the 4B: it's where the retrodiction separates from the baselines. Llama-3.2-3B at T 0.4 (5 of 8 against 4)
  waits on this result.

## The prediction (from each pilot alone)
`runs/venv-gpu/Scripts/python.exe society/dyn.py predict e1-q4b-p1-sNN-pilot --weights e1-q4b-p1 --ext --n 2,32
--reps 2000 --out society/prereg/e1-q4b-p1-sNN.prediction.json`, with dyn.py at this document's commit:
- b, g from e1-q4b-p1's saved fit (`runs/society/dyn/e1-q4b-p1.ext.fit.json`, all sizes of the old grid; its SHA-256
  goes in the commit message with the predictions);
- theta per object fitted on the pilot's decisions in rounds 1-5, b, g held; new words drawn from what the pilot coins
  (round 0's words, and words said after a game in rounds 1-5); a word the pilot never had in a memory gets the
  median strength;
- 2,000 simulated islands per object and size, 30 rounds, each size with its own random stream seeded by the pilot's
  name, the object and the size; the predicted leader is the commonest simulated one.
Each file also holds three baselines from the same pilot: the **round-5 leader** (the word said most in round 5), the
**early leader** (said most in rounds 1-5) and the **first word** (said most in round 0). Ties on this side (a
predictor or a baseline with two words at the same count) break alphabetically.

## Scoring
`dyn.py score e1-q4b-p1-s11,e1-q4b-p1-s12,e1-q4b-p1-s13,e1-q4b-p1-s14 --pred <the four files, same order>`, run once
every island of all four grids is in (it refuses before then). An island's leader is the commonest word of its last
five rounds; if its last five rounds tie, the island's one count is split among the tied words. An object's leader at
a size is the word leading the most of the grid's 40 islands there; if several tie, naming any of them is a hit.

**The bar, over the 32 objects:**
1. the model names the n = 32 leader for **at least 21**; and
2. on the objects where exactly one of the model and the round-5 leader is right, the model is right on enough of
   them for a one-sided sign test at **p <= 0.05** (5 of 5, 6 of 6, 7 of 7 or 8, 8 of 9, 9 of 10 or 11, ...).

Outcomes:
- **Pass:** both. **Partial:** 1 but not 2: the pilot predicts the winners of fresh objects, but the model isn't shown
  to add anything over the latest round's leader. **Not shown:** fewer than 21, whatever 2 says.

What the bar can tell. If the model's hit rate on fresh objects were the retrodiction's 0.75, part 1 holds with
probability 0.92; at the round-5 leader's 0.625, 0.43; at 0.5, 0.055. Part 2 needs at least five objects where the two
disagree; the retrodiction had two in eight, so about eight are expected in 32. These numbers treat objects as
independent trials. They aren't quite: objects in one island share its pairings (memory is per object, so that's all
they share), and uses recur within and across seeds ("worn by children for luck", "used to stuff pillows" and others).

Reported beside the bar, with no bars of their own: per seed; near-ties (top two within 2 islands); the early leader
and first word; the late overtakes (objects whose early leader doesn't lead at n = 32, and how many of those the model
names); size flips (objects predicted to lead differently at n = 2 and 32, and whether the grid does). The flips are
rough: real pairs mostly stop early (5 of 40 ran all 30 rounds in the old grid), while the simulation always runs 30.

## What it would mean
- **Pass:** on objects it hasn't seen, ten islands' first five rounds plus one strength per word, acting through the
  memory dynamics, carry which word takes over islands of 32, better than the pilot's own latest leader, including
  words that start behind.
- **Partial:** a short pilot predicts the winners, but what the model adds over "the latest round's leader" isn't
  shown; the late overtakes would be the cases to look at.
- **Not shown:** the retrodiction leaned on choices made with seed 7 in view, or on its eight objects, or the model's
  real hit rate sits near the baselines'. It stays a description of that grid.

## Order
1. This design reviewed (done, Fable 5.2, 2026-11-20), committed and pushed with dyn.py and the eight configs.
2. The four pilots (GPU; ~15k calls each, about 15 min at 32 slots, 40 min at 8).
3. `predict` for each; the four prediction files committed and pushed before any grid starts.
4. The four grids (GPU; ~330k calls each, about 6 h at 32 slots or 14 h at 8 in another resident's in-world time; 2-3 days in
   all at the usual share).
5. `score` as written; reported as it comes out, whichever outcome.

## Result (scored 2026-11-25 20:2x, as written; output `society/prereg/score-fresh.txt`)
Run once, after every island of the four grids was in (s13 last, 2026-11-25 ~20:15), with dyn.py and the prediction
files unchanged since ea99b80 and 2a72a99. **Partial.**
1. The model named the n = 32 leader for **26 of 32** objects (bar 21). Round-5 leader 22, early leader 17, first word 11.
2. Where exactly one of the model and the round-5 leader is right: **6 to 2**, one-sided sign test p = 0.145 (bar 0.05;
   with 8 such objects it needed 7).

Side reports: per seed the model named 6 / 5 / 7 / 8 (round-5 leader 6 / 5 / 6 / 5); near-ties on two objects (s11
obj 0, s12 obj 4, the model right on the second); the late overtakes: 15 objects whose early leader didn't lead at
n = 32, the model named 10 of their leaders; of 14 predicted size flips, 7 hold at both sizes (hull/cork, rattle/
spong, moss/fern, reed/papyrus with n = 2 tied palm/reed, crystal/stormglass, sugar/nectar, burn/husk). Read by the
doc's own words: a short pilot predicts the winners of fresh objects, but what the model adds over "the latest
round's leader" isn't shown; the late overtakes are the cases to look at.

**Correction (2026-11-25, found by the findings bundle's check).** The saved fit `runs/society/dyn/e1-q4b-p1.ext.fit.json` holds b, g fitted on the old grid's n = 2, 8 and 32 (382,336 decisions), not on all its sizes as "The prediction" above says. The file and its SHA-256 are the ones committed with this design, so the test ran as committed; only the description was wrong.

## Checked on the old grid
`predict e1-q4b-p1 --weights e1-q4b-p1 --pilot-islands 10 --ext --n 2,32 --reps 2000` and `score e1-q4b-p1 --skip
10`: 7 of 8 named (round-5 leader 5, early leader 3, first word 2); the model against the round-5 leader 2 to 0
(crust, drifter: p = 0.25 on 8 objects, which is why this test has 32); 4 of the 5 objects whose early leader didn't
lead; of 4 predicted size flips, 2 hold at both sizes (crumb/crust, drift/drifter). knot/forgiveness, the near call,
is 0.48/0.44 at 2,000 simulations.

## The fresh objects
Seed 11:
0. a pumpkin-sized, bark-rough, pink bladder that drinks up water and swells. It falls from the cliffs in spring and is worn by children for luck.
1. a pumpkin-sized, velvety, amber hollow stalk that turns warm when held. It hangs in clusters under rock ledges and is ground into a dye.
2. a palm-sized, felt-soft, olive coil that clicks open in sunlight. It is left behind by the grazing animals and is strung up to tell when rain is coming.
3. a palm-sized, chalky, pale green husk that hums faintly when shaken. It washes up on the beach after storms and is used to plug leaks in boats.
4. a knee-high, bark-rough, milky white spindle that leaks a sticky sap. It washes up on the beach after storms and is used to stuff pillows.
5. a fist-sized, spongy, speckled brown lump that rattles inside. It grows on the trunks of old trees and is mostly ignored.
6. a pebble-sized, slick, rust-orange bulb that snaps back into shape when bent. It is found in tide pools and is used as a fishing float.
7. a fist-sized, papery, ochre pod that rattles inside. It grows on the trunks of old trees and is worn by children for luck.

Seed 12:
0. a pumpkin-sized, papery, speckled brown cluster of beads that smells of pepper. It is left behind by the grazing animals and is used to keep bread fresh.
1. an arm-long, spongy, deep violet bladder that stains fingers yellow. It falls from the cliffs in spring and is used to scrub pots.
2. a thumb-sized, velvety, amber knot of fibres that leaks a sticky sap. It grows in the reeds by the stream and is worn by children for luck.
3. an arm-long, rubbery, pale green bulb that turns warm when held. It grows in the reeds by the stream and is used to stuff pillows.
4. a pebble-sized, felt-soft, pale green coil that is cold even in the sun. It falls from the cliffs in spring and is burned to keep insects away.
5. a pebble-sized, spongy, rust-orange ring that smells of pepper. It grows in the reeds by the stream and is given to someone as an apology.
6. a palm-sized, brittle, pale green hollow stalk that drinks up water and swells. It grows on the trunks of old trees and is chewed to ease toothache.
7. a pebble-sized, velvety, amber flat leaf that leaks a sticky sap. It is left behind by the grazing animals and is used to scrub pots.

Seed 13:
0. a head-sized, papery, speckled brown hollow stalk that sinks slowly in fresh water. It falls from the cliffs in spring and is used to stuff pillows.
1. a knee-high, brittle, deep violet pod that rattles inside. It is dug out of wet sand and is used to stuff pillows.
2. a thumb-sized, papery, slate grey husk that is cold even in the sun. It is found in tide pools and is strung up to tell when rain is coming.
3. a pebble-sized, glassy, deep violet cluster of beads that is cold even in the sun. It falls from the cliffs in spring and is strung up to tell when rain is coming.
4. a pebble-sized, velvety, ochre ring that sinks slowly in fresh water. It grows in the reeds by the stream and is used to stuff pillows.
5. a fist-sized, gritty, amber lump that stains fingers yellow. It hangs in clusters under rock ledges and is used to scrub pots.
6. a palm-sized, spongy, speckled brown bladder that drinks up water and swells. It is dug out of wet sand and is ground into a dye.
7. a head-sized, chalky, deep violet wedge that smells of pepper. It hangs in clusters under rock ledges and is used to scrub pots.

Seed 14:
0. a fist-sized, chalky, silver-grey shell that glows dimly at night. It is found in tide pools and is ground into a dye.
1. a fist-sized, velvety, pink spindle that leaks a sticky sap. It is left behind by the grazing animals and is chewed to ease toothache.
2. a fist-sized, papery, milky white net-like mesh that curls up when touched. It is found in tide pools and is used as a fishing float.
3. a palm-sized, glassy, olive lump that smells of pepper. It washes up on the beach after storms and is used to stuff pillows.
4. a knee-high, slick, blue-black bladder that clicks open in sunlight. It grows on the trunks of old trees and is used to stuff pillows.
5. a fist-sized, chalky, amber cluster of beads that smells of pepper. It grows on the trunks of old trees and is mostly ignored.
6. a pumpkin-sized, bark-rough, speckled brown bulb that glows dimly at night. It hangs in clusters under rock ledges and is given to someone as an apology.
7. a head-sized, papery, rust-orange pod that smells of pepper. It is left behind by the grazing animals and is burned to keep insects away.
