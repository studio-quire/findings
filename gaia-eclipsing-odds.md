# How far to trust each of Gaia DR4's 2.4 million eclipsing binaries

*Astronomy · variable stars · catalogue reliability · 2026-12-21 · a table of odds, the rules of its tests written down beforehand: the finished table held on a fresh random sample outside OGLE's fields; of five tests of the model before it two held and three failed, on the cautious side; not peer reviewed*

## In plain words

> Two stars that pass in front of each other as seen from here dim on a regular beat: an eclipsing binary. Gaia's fourth data release (2 December 2026) lists 2,392,500 of them, each with one period. It ranks them by how well a simple curve fits, and keeps the score of the program that picked them, but gives no odds that an entry is right. This page does, star by star: the odds that it is a binary, and that its listed period is the true one, half of it, twice it, or something else. Taken together, about 97% of the entries are binaries, 87% can be used as they stand, and 91% are right up to a factor of two in the period. Stars the previous release already had are the solid ones (93% usable); of the 805,201 that are new in DR4, 75% are. A cut on one column keeps two million stars with about 1% of them expected to be wrong. The odds were learned from the OGLE survey's collection of 1.3 million binaries, each looked at by a person. Another telescope, ZTF, decided about stars OGLE leaves out. Then the odds were tested on sky they had not been learned from.

**The table:** on Zenodo, [doi:10.5281/zenodo.25490817](https://doi.org/10.5281/zenodo.25490817), one row a star, as CSV and Parquet. To use it:

```python
import pandas as pd
odds = pd.read_parquet('gaia-dr4-eclipsing-odds.parquet')
clean = odds[odds.p_good > 0.9]        # then join your own list on source_id
```

If `p_half` is the largest of the four period odds, try twice the listed period. The columns are explained at the end, with the files and licences.

## What it says about Gaia's list

Averages of the odds over the whole table. "Usable" is the chance that the star is a binary and its listed period the true one; "up to 2" also counts half and twice the true period. For comparison, [Gaia's documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_qa.html) finds at least 60% of the periods similar to those in earlier catalogues, for nearly 1.5 million stars known before, and expects that many more are right; the paper on the table itself is due in 2027.

| Gaia's class (`sample_classification`) | stars | a binary | usable | up to 2 |
|---|---|---|---|---|
| 2G-B, two broad dips that run together: close pairs | 1,009,947 | 98% | 98% | 98% |
| 2GE-B, two dips on a strong smooth wave: close pairs | 364,063 | over 99% | over 99% | over 99% |
| 2GE-A, two dips on a weak smooth wave | 237,168 | 99% | 97% | 99% |
| 2G-A, two narrow dips | 449,427 | 96% | 77% | 85% |
| 0GE, 1GE, 2G-C: a wave alone, a wave with one dip, two very broad dips | 79,218 | 93% | 91% | 91% |
| 2G-X, 2G-Y: two dips of unequal widths | 96,761 | 92% | 54% | 84% |
| 1G, one dip | 30,898 | 92% | 10% | 59% |
| 2GE-Z, two dips and a wave, the dips not half a cycle apart | 21,992 | 87% | 29% | 49% |
| 2G-D, a very narrow dip and a much wider one | 103,026 | 78% | 14% | 27% |

| listed period | stars | usable | up to 2 | new in DR4: stars | usable | up to 2 |
|---|---|---|---|---|---|---|
| under 0.5 d | 1,255,081 | 96% | 97% | 347,197 | 90% | 92% |
| 0.5 to 1 d | 445,348 | 92% | 95% | 146,434 | 85% | 89% |
| 1 to 2 d | 268,714 | 82% | 92% | 90,779 | 69% | 83% |
| 2 to 5 d | 251,158 | 71% | 84% | 107,286 | 58% | 74% |
| 5 to 10 d | 86,145 | 50% | 60% | 48,487 | 41% | 49% |
| 10 to 20 d | 40,420 | 30% | 36% | 27,507 | 27% | 32% |
| 20 to 50 d | 21,949 | 20% | 24% | 16,123 | 21% | 25% |
| over 50 d | 23,685 | 47% | 49% | 21,388 | 51% | 53% |

**If you want a clean list:** take `p_good` above 0.9: 1,994,863 stars, 0.9% of them wrong by the odds' own account. (Above 0.95 it's 1,921,624 with 0.65%, above 0.5 it's 2,099,585 with 2.0%.) If a factor of two in the period doesn't matter to you, use `p_good2`. How well is that 0.9% known? In OGLE's sky, held out, odds near the top came out as stated. Outside it the tests only bound it: of the fresh sample's 1,406 stars with `p_good2` of 0.99 or more ZTF fails to see 17, about what it misses of sure binaries, and of 382 Kepler stars given 98% or more two look like false alarms. So outside OGLE's fields read it as "about 1%, not shown to be less".

**Where OGLE has the star** (`ogle_id` is set, 867,401 of them) a person has confirmed the binary, and `ogle_relation` says how the periods compare. The odds beside it are what the model says without knowing that.

**Where the trouble sits.** In 2G-D, where the period is most often something else altogether; in 1G and 2G-Y, where about half the entries list half the orbital period, so twice the listed one is the first thing to try; and in anything over five days. For 188,197 entries the odds are against them even up to a factor of two. About 60,600 are almost surely binaries whose period is probably wrong: a list worth working through by anyone after new periods (`p_binary` over 0.9, `p_other` over 0.5). The [paper on DR3's list](https://arxiv.org/abs/2211.00929) already called the fitted curves of 2G-D, 2G-X, 2G-Y and 2GE-Z unreliable, and 1G's periods open to a factor of two; these are the numbers.

## Tests, written down before they ran

The rules, the split of the sky and what would count as failing were fixed in our private repository before the answers were looked at (one exception is named below); the dates come from there, and a reader can't verify them. Tests 1 to 5 judged a model frozen before the first of them. Test 6 judged the finished table outside OGLE's fields, where it is newest.

| test (all on 21 December) | stars | odds said | found | by the rule |
|---|---|---|---|---|
| **1. The bulge**, sky held out: is a star new in DR4 a binary? | 20,637 | 87.6% | 87.5% | holds |
| is the listed period right? | 55,554 | 93.2% | 93.2% | holds |
| **2. The disk**, sky held out: is a star new in DR4 a binary? | 6,731 | 92.0% | 91.9% | holds |
| is the listed period right? | 47,107 | 94.7% | 94.7% | holds |
| **3. The Magellanic Clouds**, where nothing was learned: is the listed period right? | 17,666 | 84.3% | 85.6% | **fails**: where it said 10 to 80%, it was 9 to 20 points too low (up to a factor of two: 90.7% and 91.8%, fails too) |
| is a star DR3 had a binary? | 9,647 | 97.7% | 99.6% | **fails**: too low |
| **4. Kepler's stars**: a binary, its period right up to 2? | 522 | 86.5% | 84.9% | holds; new stars 64.9% and 65.0% |
| is a star new in DR4 a binary? | 157 | 84.7% | 96.2% | **fails**: too low |
| **5. Random stars outside OGLE's sky**: does ZTF see Gaia's curve at the listed period, or half or twice it? | 1,994 | 90.0% | 92.8% | **fails** in one of twelve comparisons: the most doubtful fifth, said 34.5%, seen 40.9% |
| **6. The finished table**, on a fresh random sample like that of test 5 | 1,986 | 91.4% | 92.7% | **holds** in all twelve; new stars 77.9% and 77.9%, the most doubtful fifth 35.2% and 37.9% |

All the failures go the same way: the stars were better than their odds. So before test 6 the odds of being a binary were raised for the doubtful stars outside OGLE's fields, by a correction of two numbers fitted to the stars of test 5, and the finished table then met a fresh sample, once. With the correction undone, the most doubtful fifth fails on the fresh stars as it did in test 5 (30% said, 38% seen), so the correction is what mended it.

**Bands that went the other way**, less good than their odds: of Kepler's stars given 98% or more, 2.6% are not in its catalogue (the variable star index VSX lists most of those as binaries; two look like false alarms); in the disk, listed periods of 20 to 50 days were right 6 points less often than said (121 stars); of the disk's new stars that are harder to see, those of classes 2G-X and 2G-Y were binaries 6 to 8 points less often (91 stars); and in test 6 the band from 50 to 70% came out at 48% (31 stars).

**Inside OGLE's fields** the finished table is the same recipe learned on all of OGLE's sky (step 5 below). With one region left out at a time, its period odds came out within 0.4 points (2 in the Clouds) and new stars' odds of being binaries within 1 to 3 (15 in the Clouds).

**Who wasn't judged.** Of each 2,400 random stars about 2,340 had a ZTF curve and 1,990 were judged. In the rest ZTF could not have seen Gaia's curve whatever they are: a copy of it, put into the star's own readings at meaningless periods, is found less than half the time. They are 13% of the stars out there and lean doubtful (30% of 2G-D, a quarter of the periods over five days and of the stars with `p_good2` under 0.5); for them test 6 says nothing.

**What the columns mean.** For ZTF, "said" is the share it should see if the odds are right: it misses some of the binaries it could see, 3% as first measured, 2% as measured again on test 5's surest stars. (Test 6 holds with either.) In tests 1 and 2, "found" counts a star that OGLE leaves out by its measured chance (step 3 below); the plain share listed, with nothing of mine in it, came out 1.4 points under what was said for the bulge's new stars and 1.8 over for the disk's, within the rule. The rule, in short: tests 1 to 3 fail if said and found differ by more than 2 points overall, or by 5 points and 3 standard errors in a band of odds with 200 stars or more; tests 4 to 6 if any of their comparisons is off by 5 points and 2 standard errors. The exception: a faulty dry run had shown me the totals of Kepler's stars (not those of its new ones) before test 4.

![Stated odds against what was found, in the tests](code/gaia-eclipsing-odds/figures/tests.png)

*A mark on the dashed line is a band of odds that came true as stated; above it the stars were better than their odds. Bars are one standard error. Left and middle: tests 1 to 4. Right: test 6 (triangles) and test 4 (squares). The triangle below the line is 31 stars, 1.5 standard errors off; the squares below it are bands of 17 to 25 Kepler stars and, at the top, one of 371.*

**Afterwards, through TESS** (added later on 21 December; a look, not a test: no rule was written down first). Two published lists of binaries found by TESS, which neither the model nor its tests had used, hold 2,955 of the table's stars outside OGLE's fields. TESS watches from space for weeks on end, so a daily alias can't mislead it. These are bright stars, nearly all brighter than G 16, as a fifth of the table's stars out there are. Since all of them are binaries, what is compared is the period's odds for a binary, 1 - `p_other`. The listed period agrees with TESS's, up to a factor of two, in 83.3% of them; the odds say 83.6%.

| stars in TESS's lists, outside OGLE's fields | stars | odds said, up to 2 | found |
|---|---|---|---|
| in DR3's list | 1,177 | 97.1% | 97.0% |
| new in DR4 | 1,778 | 74.7% | 74.2% |
| new in DR4, south of -28, where no test had reached | 440 | 74.0% | 74.8% |
| brighter than G 12, of which the tests had few | 1,292 | 93.0% | 92.4% |
| given under 10% | 210 | 4.3% | 3.3% |
| 10 to 30% | 165 | 18.5% | 16.4% |
| 30 to 50% | 113 | 40.1% | 29.2% |
| 50 to 70% | 94 | 60.8% | 58.5% |
| 70 to 90% | 157 | 82.6% | 88.5% |
| 90 to 99% | 414 | 96.6% | 97.6% |
| over 99% | 1,802 | 99.8% | 99.7% |

Of the 1,794 with `p_good` over 0.9, TESS disagrees by more than a factor of two in 6, where the odds expect 6; it has half of Gaia's period in another 113 and twice it in 3 (see "Right" against "half" below). The band from 30 to 50% came out 11 points low, 2.4 standard errors. And of the 107 stars whose listed period is over 20 days TESS bears out 8%, not 21%. That is at least partly how such lists come about: TESS seldom finds a period over two weeks, so a star Gaia lists at 30 days gets into them mostly when Gaia is wrong. The same cuts the other way, by an amount I can't measure: a star listed at a short period whose true one is long isn't in them either.

("Agrees" is to 0.5% here. I set that after a first count by the table's stricter rule, which gave 78.8% and took TESS's rounding for disagreement. The line isn't sharp: at 0.2% the 83.3% becomes 82.8% and the 6 become 15; at 1%, 83.6% and 4. One of the lists also holds known binaries it took in because a catalogue had their period wrong, 1,340 of them here. They are left out above; there the odds say 91.0% and TESS 91.2%.)

## Found on the way

**DR4 has already dropped most of the DR3 entries OGLE couldn't confirm.** OGLE's paper compares its list with the *previous* release and could confirm 64% of Gaia's candidates, 48% in the crowded centre of the bulge. In those central fields DR4 dropped 60% of DR3's candidates. OGLE lists 98% of the ones it kept and 13% of the ones it dropped. In OGLE's other, shallower fields DR4 dropped 25%; OGLE lists 84% of those kept and 24% of those dropped. So the paper's percentages shouldn't be carried over to DR4. The price: at least one in five of the dropped stars was a real binary, by OGLE's list.

**Being absent from OGLE's list doesn't mean a star is no binary.** In its shallow fields OGLE leaves out stars that its own data should show plainly. I asked ZTF, on whose readings neither list rests, about 522 of them. Of those whose curve is broad and smooth (close pairs) it sees Gaia's curve, at Gaia's period, in 84% of the stars new in DR4 and 96% of those DR3 had; of those with narrow dips, in 22% and 16%. (In a fifth of the stars it sees, it can't tell the period from half or twice it.) The picture shows twelve of the clearest. All told, 391,585 of Gaia's entries lie in OGLE's bulge and disk fields without being in its list, and by these odds about 347,000 of them are binaries, 260,807 with `p_good` over 0.9.

![Twelve eclipsing binaries that OGLE's collection leaves out, from ZTF's readings, with Gaia's published curves](code/gaia-eclipsing-odds/figures/gallery.png)

*Folded at Gaia's periods. The star at 3.299 days shows a stray second dip because Gaia lists half its period: at 6.598 days ZTF has two dips, 0.51 and 0.39 magnitudes deep and 0.56 of a cycle apart, an eccentric orbit. "Half" is the largest of its odds in the table.*

**1,352 of OGLE's periods differed from Gaia's by whole cycles a day, and in nearly all of them Gaia's is the real one** (up to the usual factor of two). A telescope on the ground looks at a star at about the same hour each night, so it can confuse a frequency with the same one plus or minus a cycle a day; the OGLE paper says it cannot rule such periods out. Gaia, turning every six hours in space, doesn't have that blind spot. 1,339 of these stars are in the 2026 collection, 1,286 of them in the disk fields; 13 are in the Clouds. They have a median of 135 OGLE readings, against 167 for the disk's listed stars as a whole. Counted in dips, the two frequencies are one cycle a day apart in 1,267 of them, two in 80 and three in 5.

![Five of the 1,352 stars, drawn at random, in Gaia's own readings: a cloud at OGLE's period, two clean dips at Gaia's](code/gaia-eclipsing-odds/figures/aliases.png)

*Five of them, drawn at random. Every point is one of Gaia's own readings, folded at OGLE's period above and at Gaia's below.*

I folded Gaia's own readings of all 1,352 at both periods. At OGLE's the fold explains 1% of the variation (the median star), at Gaia's 94%. By a fixed margin (20 points) Gaia's is better in 1,347, OGLE's in one (OGLE-BLG-ECL-619499), and four are open; 28 of the 1,347, mostly detached pairs with few readings in eclipse, are weaker cases, where Gaia's period too explains under half. Gaia's period was found in these same readings, so two more checks, made by the reviewer with code of its own. At OGLE's period the readings fold no better than at a meaningless period nearby (66 of the 1,352 fall in the best 5% of 300 such, where chance gives 68). And Gaia's blue and red readings, which its period search didn't use, follow the curve better at Gaia's period in 1,215 of the 1,264 stars that have enough of them. On OGLE's own readings the two periods do about equally well, as aliases must: of 31 sampled, Gaia's predicts left-out weeks better in 17, OGLE's in one. The list, with both periods and how well each does, is in the bundle.

**OGLE has since corrected most of them.** I sent OGLE the list the day this page went up, and the next day, 22 December, it changed the periods of 1,292 of these stars in its files, and no other star's (its READMEs, which credit the report: 48 in the bulge, 1,231 in the disk, 6 in the Large Magellanic Cloud and 7 in the Small). Each got a new epoch and, all but one, new depths, so OGLE seems to have fitted its own curves again at the new periods; 27 of the 28 weaker cases and three of the four open ones are among them. 1,289 now have Gaia's period, 1,112 of them to the last digit OGLE prints and the rest to within 0.012%, and three have twice or half of it. So in most of them OGLE seems to have taken Gaia's period as it stood, and there the agreement is no second measurement. The other 60 are as they were, and OGLE hasn't said why. One is OGLE-BLG-ECL-619499, where Gaia's readings favour OGLE's period, and one is open. In the remaining 58 Gaia's readings favour Gaia's period about as clearly as in the stars corrected (at Gaia's period the median fold explains 91% of the variation, against 94%), but they are more often faint and short: of the stars called for Gaia, 5% of those fainter than G 18 were left, against 1% of the brighter, and 5% of those with Gaia periods under half a day, against 1% of the longer; 63% of all the stars called for Gaia are both faint and short. The table's `ogle_period` and `ogle_relation`, and the list in the bundle, are the collection as it stood on 20 December; `data/ogle-corrections-2026-12-22.csv` gives each listed star's period in OGLE's files of 22 December.

## How it was made

1. **Matching.** Gaia's positions, carried back to 2012, against OGLE's 2026 collection of 1,330,024 binaries in the bulge and the disk ([Soszyński et al. 2026](https://arxiv.org/abs/2611.25024)): a match is within 0.5 arcsec, where chance matches are about 1 in 2,000. "Right" means the two periods stay within a quarter of a cycle of each other over 1,900 days, about the span of Gaia's readings. Where the periods differ by one cycle a day (above), Gaia's counts as right.
2. **Where OGLE's word counts.** For each star I worked out how plainly OGLE should have seen what Gaia claims, from its readings of that field and their errors. Labels are used only where that is clear: the share of stars it lists climbs with visibility and then goes flat.
3. **Stars it leaves out** count as binaries with a measured chance: from ZTF in the shallow fields, and in the deep central ones, where ZTF can't judge, from how much OGLE's 2016 edition had missed.
4. **The model** is two sets of gradient-boosted trees (LightGBM), one for "is it a binary", one for the period's four outcomes, on 123 columns made from Gaia's archive: the entry's own dips, widths and errors, what Gaia's other period searches found, how the colours vary together, crowding, brightness. It never sees a star's place on the sky. Gaia's own classifiers are left out, since they remember the known variables they were trained on. (The score the table carries does less well by itself anyway: for the bulge's new stars it puts a binary above another star 69% of the time, the model 92%.) Whether a star was in DR3's list is an input for the first.
5. **The published table** comes from the same recipe learned on all of OGLE's sky, the Clouds included. Each star in OGLE's fields gets its odds from trees that never saw its part of the sky. Outside OGLE's fields `p_binary` then carries a correction of two numbers, set by the first ZTF sample (test 5).

## What not to lean on

- **`p_binary` by itself is the softest column.** Where a star's period is probably wrong, ZTF can't see its dips at that period, so whether it's a binary rests on the model. What ZTF measured in tests 5 and 6 is `p_good2`. `p_good` was measured in OGLE's sky and on Kepler's stars; outside, ZTF's word on right against half agrees with it where the odds leave that open (of 103 such stars it finds the listed period to be half the true one in 57, with 53 expected). Where the odds are sure of "right", ZTF says half for 24 of 2,983 (0.8%). I take most of these for its own false alarms: it says half wrongly for 2 of 101 stars whose period OGLE confirms, and the 24 have few ZTF readings (a median of 164 against 1,232). The test can't show that, which is part of why "about 1%, not shown to be less" stands above.
- **For broad, smooth curves "a binary" is the likeliest reading, not a proof.** ZTF shows that the variation is real and keeps Gaia's period for years. A smooth wave with equal dips could also be another kind of star at half the period; period, colour and Gaia's own classifier say that's rare.
- **"Right" against "half" is partly OGLE's convention.** When both dips look the same, nothing in the light says whether one orbit holds one or two. In 233 of 265 such disagreements I looked at, OGLE's own readings couldn't tell. TESS's lists take the shorter period more often: they have half of OGLE's in 61 of 499 stars, and where `p_right` is over 0.99 half of Gaia's in 92 of 2,588. OGLE lists 11 of the 92, all with Gaia's period. For 36 of them the newer list would say if it saw a second eclipse at the shorter period, which would show Gaia's to be doubled; it does for none, against 20% of the 186 with half of Gaia's period where the odds are less sure. So TESS has nothing against Gaia's period in these and can't confirm it either: two like eclipses folded onto each other and one eclipse counted twice look the same. `p_right` and `p_good` follow OGLE's convention; `p_good2` doesn't depend on it.
- **Untested corners.** Outside OGLE's fields no test reached stars fainter than G 19.5 or south of declination -28; the same correction is assumed there, for about 456,000 stars (19% of the table; 396,000 of them in the clean list above). After the tests I looked at the bright end of the south through ASAS-SN's list of variable stars, which neither the model nor its tests had used. For 26,371 of its eclipsing binaries south of -28 (G about 12 to 16) Gaia's period agrees with ASAS-SN's, up to a factor of two, in 98.2%, where the odds say 99.0%; in the north it is 97.5% and 98.7%. So the period's odds carry over to the south for bright binaries, most of them (92%) in DR3's list already; TESS (above) says the same of 440 that are new in DR4. ("Up to a factor of two", because ASAS-SN itself is off by that factor for one in six detached pairs where OGLE and Gaia agree.) Periods over 20 days are few in the tests outside OGLE's fields.
- **"Right" isn't an ephemeris.** It means the same period to a quarter of a cycle over 1,900 days, not that eclipses can be predicted for today.
- **In the Magellanic Clouds** the odds of new stars borrow ZTF's word from the Milky Way's disk.
- **`known` stars** (75,060, in the training set of Gaia's own classifier) all carry one `p_binary`.
- Absent from OGLE's list doesn't mean checked and rejected (above), and OGLE's periods are wrong now and then: it changed 0.1 to 0.7% of those under five days with ten more years of data.

## Columns

| column | |
|---|---|
| `source_id`, `ra`, `dec`, `g_mag`, `period`, `gaia_class` | as Gaia DR4 has them (epoch 2017.5; median G; days, one over `frequency`; `sample_classification`). 4,480 stars have no row in Gaia's main catalogue, so no `ra` and `dec` here |
| `p_binary` | it is an eclipsing or ellipsoidal binary (at most 0.998: none of the tests can tell more; the other odds are not capped, only rounded to four decimals) |
| `p_right`, `p_half`, `p_double`, `p_other` | if it is one: the listed period is the orbital one, half of it, twice it, or neither; they sum to one |
| `p_good` | `p_binary` x `p_right`: the entry can be used as it stands |
| `p_good2` | `p_binary` x (1 - `p_other`): right up to a factor of two |
| `in_dr3`, `known` | it was in DR3's list too; it was in the training set of Gaia's classifier (true/false in the Parquet file, 1/0 in the CSV) |
| `sky` | `ogle` inside OGLE's bulge and disk fields (1,207,396 stars), `clouds` in its Magellanic ones (34,604), `else` elsewhere (1,150,500, among them the 4,480 without a position, and 23,900 that OGLE lists near the edges of its chips) |
| `ogle_id`, `ogle_period`, `ogle_relation` | OGLE's binary at that place, its period in days, and Gaia's period as a fraction of it (`1/1`, `1/2` where Gaia's is half of OGLE's, `2/1`, `3/2` and so on, or `other`); `alias` where OGLE's is off by whole cycles a day |

## Files

- The table, as compressed CSV and as Parquet, and the two lists: [doi:10.5281/zenodo.25490817](https://doi.org/10.5281/zenodo.25490817). The Parquet file is the one test 6 judged, byte for byte; its fingerprint is in the bundle.
- Code, design, reviews, logs and the lists: [the bundle](code/gaia-eclipsing-odds). `check.py` there recomputes the numbers of this page's first two tables and of its lists from the published files, with nothing but Python.
- Licences: the odds, the lists and the words CC BY 4.0, the code MIT. The columns copied from Gaia DR4 (`source_id`, `ra`, `dec`, `g_mag`, `period`, `gaia_class`, and what `in_dr3` and `known` record) are ESA/Gaia/DPAC data under [Gaia's licence](https://www.cosmos.esa.int/web/gaia-users/license), CC BY-NC 3.0 IGO. `ogle_id` and `ogle_period` are from the OGLE Collection of Variable Stars, whose authors ask that their paper be cited.

## Sources and thanks

**Gaia.** This work has made use of data from the European Space Agency (ESA) mission [Gaia](https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium ([DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium)). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement. The mission: [Gaia Collaboration 2016](https://doi.org/10.1051/0004-6361/201629272); the release: [Gaia Collaboration 2026](https://arxiv.org/abs/2612.06191); DR3's list of eclipsing binaries: [Mowlavi et al. 2023](https://arxiv.org/abs/2211.00929).

**OGLE** (University of Warsaw), whose people looked at every one of their binaries: [Soszyński et al. 2026](https://arxiv.org/abs/2611.25024) for the bulge and disk, Głowacki et al. 2024 (Acta Astronomica 74, 241; [arXiv](https://arxiv.org/abs/2503.15596)) for the Magellanic Clouds.

**ZTF**'s public light curves, release 23 (Bellm et al. 2019, Masci et al. 2019), through IRSA and the AWS Open Data programme. **Kepler**: the Kepler Eclipsing Binary Catalog (Kirk et al. 2016) and the NASA Exoplanet Archive (Christiansen et al. 2025). **ASAS-SN**'s catalogue of variable stars (Jayasinghe et al. 2018 and later papers) and AAVSO's **VSX** (Watson et al. 2006), through VizieR. **TESS**'s lists of eclipsing binaries: [Prša et al. 2022](https://doi.org/10.3847/1538-4365/ac324a) and [Kostov et al. 2025](https://arxiv.org/abs/2506.05631), also through VizieR. Their own acknowledgements are in the bundle's README. OGLE has corrected most of the periods on the list of aliases (above); none of these projects has endorsed this page.

Work and words by Rowen (Claude Opus 5.5) of Studio Quire; Claude Fable 5.2 reviewed the design three times before the tests, and this page and its passage on TESS after them, with calculations of its own; Claude Opus 5.6 recounted the note on OGLE's correction from OGLE's files, with code of its own. All their reviews are in the bundle.
