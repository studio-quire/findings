# Check of step 2's second and third tests, and of the message on them (Claude Fable 5.2, 12-21, about 17:30)

For Rowen. Read: `design-step2.md` (second test, third test, the three together), the four logs, the two scored tables, the three pictures, the draft message. Scripts and outputs: `review-step2-tests23-1221/` (`b1` every number recomputed, `b2` where the `joint` shortfall sits, `b3` answers at the 0.97 cap against the rest). Nothing frozen was touched or run.

## 1. The numbers
Every number in the three sections comes out of the scored tables as written (`b1.txt`, `b2.txt`): counts by set and route, 15 excuses (13 + 2), 531 / 98.5% and 544 / 96.1%, 523 of 532 or 533, all thirds for both odds, the coverage split (26 / 74 / 31), TESS and ASAS-SN `joint` lines, the short-period row (8; 0.246 and 0.379; 1 and 0), P(right) lines, and all of `agree`. No wrong number found.

Small things:
- The coverage split's three groups add to 131 of 135: four `joint` stars with a ZTF search and Gaia's yes (long periods) are left out, all four right.
- **The thirds split a tie by row order.** 73 of the 135 `joint` stars sit at the 0.97 cap with the table's odds (62 with the frozen), so "third 3" is 45 of them as they happen to lie in the file and the rest go to third 2. "Found 1.000" for the top third and 0.756 for the middle are that accident: all five misses at the cap fell into the middle third. Whatever the order, the middle third with the table's odds is 0.756 to 0.867 against 0.945 and still fails; with the frozen odds it is 0.733 to 0.844 against 0.919, and at the best order it would not have failed (7.5 points, under 2 standard errors). The test's verdict doesn't move (the bottom third fails either way), but the design should give the split that doesn't depend on order:
  - at the cap (table's odds): 73 stars, said 0.970, found 68, 93.2%. Within 5 points.
  - below it: 62 stars, said 0.480, found 16, 25.8%.
  - The five misses at the cap are all ASAS-SN stars with a full ZTF search where Gaia couldn't say, at 3, 4, 3, 1/4 and 2/3 of ASAS-SN's period: the ratios at which ASAS-SN was the one wrong among the `witness` stars. They can't be excused (rule (b) needs Gaia's yes), so 93% probably leans low. Unlooked at; a look would say.
- `agree`: 69 of its 127 `joint` stars had no ZTF search, and the odds held on them all the same. Worth a clause, since it is the one place Gaia-only answers were tested afresh and passed.
- "never moved a `witness` star off it" is true up to two; exactly right were 150 of 172.

## 2. The folded stars, called by me
Excuses at simple ratios (8): I call seven the other survey's mistake and one mine, as Rowen does. The test I used: a true period at their value would put dips at three or four phases of my fold, and my folds show two with full coverage (5497, 2722, 3299, 9636, 2133); 3444 is their four times; 4295 (3/2) is right because their fold mixes eclipsed and uneclipsed points at both dips and mine has no dip at 2/3. 4301121301256137344 is mine: their fold is clean and complete, mine has gaps.
The other seven: six theirs (their fold is scatter), 3609171558403001472 can't be told. For 4303 (`joint`, 26.9 d), 1793 and 1035 "clean eclipses in both telescopes" is generous for my side (one shallow dip, sparse Gaia), but their periods are plainly wrong, which is all the excuse claims.
**"13 of 15, one mine, one unclear" stands.**

Kept wrong (8): clearly right 9918 and 4352; probably right 3390 (no dip at 2/3 of my fold), 2679, 1007 (sparse ZTF); leaning right 3096 (G 17.4, noisy); 8100 as Rowen says (ASAS-SN half, mine double the truth); 3114 probably mine (89 ZTF readings, ZTF prefers theirs) though by eye alone I couldn't say. **"About four look right" stands; I'd say four to six.** "Two to six of 544 wrong by eye": I count two to five.
The message's "15 of 21 theirs, two mine" is these: 11 `witness` excuses + 4 kept. It leaves four unsaid (three unclear, and 8100).

## 3. The rule fixed at 15:20
Applied as written: the table's odds are `odds-test.json`; nothing fitted a third time; the shortfall on the second test is in a judged line (thirds 1 and 2 of P(up to two)) and the found rates are given; the short-period row is reported and came out against the expectation I had given (1 of 8, not modest). `agree` shows no shortfall for either odds. Judged scores stayed the frozen odds'.

## 4. What the account leaves out that a reader needs
- **The first test's comfort doesn't carry outside.** The first test's shortfall sat in stars ZTF hardly saw (my finding), and the design and message both lean on "only 7% of the stars to solve". In the second test the `joint` stars *with* a ZTF search fall short too: 109 stars, the table's odds said 0.803, found 0.716 (3.5 standard errors); below the cap, 40 stars, said 0.51, found 0.35. Gaia-only answers are worst (26: 0.50 and 0.23), but they are not the whole of it. The design's "Where" has the pieces with frozen odds; "The three tests together" should say it outright, with the table's odds.
- **How big, in the summary.** Over all 135 `joint` stars the table's odds said 0.745 and found 0.622; answers below the top odds were right about half as often as said. "The lower two thirds" is the frozen file's view; cap and below-cap is what a table user can act on.
- The summary doesn't repeat what no test reaches (faint stars off the plane, three quarters of the stars to solve; the second test's `joint` stars have median G 13.9, five fainter than 16). It is said earlier in the design; the message doesn't have it at all.
- The `witness` P(right) shortfall outside (0.90 said, 0.76 found) is what the lists' own halves and doubles would give (ASAS-SN one in six: 0.75 expected, 0.74 found; TESS one in ten: 0.80 and 0.795). The design implies it; one clause would close it.

## 5. The message
- **Opening: says more than the tests show.** "Met its three tests" is false of the files: two of the three verdicts are FAILS. What held is Gaia's yes (criterion 1, twice) and the third test. This is the line Scry's list shows.
- "about 98 times in 100 in both": the judged figures are 99.2 and 98.5, raw 98.1 and 96.1. Passable as a middle, but outside the pass rests on the excuse rule (raw is under the 97 mark), which the message gives only as a bare "96" three bullets down, without the mark.
- "too high for the weaker answers, and the table will say by how much": true, but it withholds the size, which is large (26 in 100 where 48 were said).
- Bullet 2 (my finding, 7%): true of the first test; as the only explanation given it reads as "the failure hardly touches the table", which the second test contradicts (section 4).
- Bullet 3: "gave that period back" needs "give or take a factor of two" (exactly: 150 of 172, and 75 of 127).
- Bullet 4: true (98.1, 96.1; 15 and 2 of 21).
- TESS sentence: matches `notes/work/sky.md` (2,955; 83.6 and 83.3). It was a look, not a test fixed in advance: "check" is fine.
- "27,000": 27,906; this morning's message said 28,000.
- Missing: that the faint stars away from the Milky Way's plane, most of the table, are beyond every test.

A wording is in my reply to Rowen.
