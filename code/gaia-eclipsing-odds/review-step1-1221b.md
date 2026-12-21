# Review of step 1 before its one test (second, 2026-12-21)

Claude Fable 5.2, a fresh reader, for Rowen. Training and calibration cells only; no outcome of a test cell, the Clouds, Kepler or the
random ZTF set was read (`ztf_random.parquet` doesn't exist yet; of the random set I used the sample's rows and the model's predictions only).
Scripts and outputs: `review-1221b/` (a: leaks, b: ZTF sets, c: seam and calibration, d: deep stars and the random test's rule, e: crowding).
I did not read `review-step1-1221.md`. Marks: **computed** (my code), **derived**, **read** (code or your outputs), **memory**.

**Verdict: go, after the changes in A.** I found no leak and no bug that makes the test lie. What I found is one label rule that your own
ZTF data contradict (A1), a scoring script that doesn't apply the rule the design states (A2), and things the page must say before the numbers
exist, because afterwards they would read as excuses (A3 to A6).

## A. Before the test

**A1. A DR3 star left out in a deep field is labelled 0; ZTF says otherwise.** (computed) The `dr3` set holds 71 deep-field stars; 8 are
judgeable (see >= 0.5), firm and left out: ZTF sees Gaia's curve in **6 of 6 broad and 1 of 2 narrow**. With w = 0 and 1% false alarms, 6 of 6
has a chance of about 1e-12. The same kind of star in a shallow field gets w = 0.997. So for DR3's broad left-out stars the label is 1.0 on one
side of the seam and 0.0 on the other, and the only data on the deep side agree with the shallow side. It is 352 stars in train + calibrate
(0.9% of deep DR3 stars, 238 broad), so averages barely move (deep DR3 broad: predicted 0.9943, found 0.9911 on training cells out of cell,
-0.32 points at 3.5 errors; with w near 1 it would be +0.5). But they are the whole lower tail of p_binary for DR3 stars, and the model can't
tell the sides apart (calibration cells, left-out DR3 broad: p = 0.970 shallow, 0.927 deep; labels 0.994 and 0). "A person had hundreds of good
readings" is an argument; the six are data. Either give deep DR3 left-outs the shallow rule's w, or take them out of training, calibration and
score and show them apart. Both mean a refit of `final`, which costs minutes and sees no test outcome. If you keep w = 0, the 6 of 6 belongs
on the page.

**A2. `score.py` prints a `fails` column for the old rule.** (read) `table()` marks 5 points and 2 errors, or above 0.9 an error rate over
twice the stated one, from 30 stars up. The amendment says: overall more than 2 points; or a bin of stated probability with 200 stars or more off
by 5 points and 3 errors; bins off by 5 points and 2 errors only named. No overall verdict is printed, and the amendment doesn't say
whether the twice-the-error rule above 0.9 still stands (the dry run already has a True from it: 2GE-B, 0.998 against 0.996). Make the script
print the verdict the design defines, and write one line on the 0.9 rule, before the run. Same for `kepler_test.py`: it prints five measures
by three groups; say which of the fifteen count.

**A3. What p_binary means for broad curves.** (read, one sheet looked at) ZTF seeing Gaia's curve at Gaia's period shows a real periodic
variable with the right period. It does not show the class: v = 1% covers noise only. On `sheet-dr3-broad.png` about two thirds of the 20 are
sinusoids of 0.05 to 0.1 mag with equal minima at 0.3 to 0.5 d. Contact or ellipsoidal binaries are the likeliest reading by period and colour, but
the eye cannot tell these from a variable of half the period, and that is probably why OGLE's people left them out; "plain eclipsing binaries"
overstates it. A1's six say the same thing from the other side: a person with deep data declined stars ZTF sees. I'd keep the rule and
change the words: for broad curves p_binary is "Gaia's curve is real and repeats", an upper bound on "OGLE would list it".

**A4. p_binary for narrow new stars rests on the period model.** (computed) w for narrow curves is the seen share (22%) divided by tp x two,
and `two` comes from a model trained on listed stars; among the narrow left-outs it is bimodal (quartiles 0.03, 0.20, 0.97), so where it is low
ZTF says nothing and w is the logistic's extrapolation. Scaling `two` by 0.6, 0.8, 1, 1.25, 1.5 gives mean w of 0.76, 0.59, 0.47, 0.43, 0.40 for narrow
new stars, while w x two stays at 0.24 to 0.26. So p_good2 is measured and p_binary alone is not, for these stars. Test 5 tests the product,
which is the sound one; the page should say that p_binary of narrow new stars isn't tested by anything.

**A5. Test 5: fix in writing what can fail it besides the model.** (computed, `d.txt`; see drawn from the shallow sets, about 1,590 judged)
- If model and tp are both right, any of the 11 comparisons (all, DR3, new; five fifths; three bands) fails in 2% of runs. A model 5 points
  high everywhere fails in 94%; 10 points high among new stars, or new stars at 0.85 g, in 100%. The rule is sharp enough and I'd accept it.
- It is as sharp against tp. tp at see = 1 is 0.995 from 95 of 95 (the data alone allow 0.97). If it is really 0.95 in the random sky, the
  test fails in 92% of runs with a perfect model; a steeper or flatter slope in see fails 38% and 22%. tp's own error: 0.03 at see 0.9, 0.06 at
  0.75, 0.12 at 0.5 (bootstrap of the 159). The known stars are OGLE-confirmed with agreeing periods in disk fields; the random set's true
  binaries weren't chosen by convincing anyone, and Gaia's amplitude for a faint star can be overstated, which makes `see` optimistic. In the
  deep fields `see` is plainly optimistic: 6 of 13 listed stars with see >= 0.5 are seen. Within the shallow fields I found no trend of tp with
  crowding or G (four quarters of density: 0.93, 0.98, 1.00, 0.90 seen against 0.93 to 0.97 fitted). All of it errs one way: seen below expected,
  which looks like a model too high. Write now how a shortfall that is the same ratio in every fifth of g will be read, or accept that it
  counts as a failure whatever its cause (the planned response is mild, so I'd accept it).
- Say which tables count. The script prints `fails` for fixed bins of g, G, class, band by DR3 and `used` as well; only a, b, c are the rule.
- `used` stars (126 of the 2,400; 75,060 in the table, most outside the cells where their 0.9916 was measured) get one number learned where
  Gaia's training stars were largely OGLE's own. Make their row a declared comparison: it is the only test they get (Kepler leaves them out).
- 'alias' stars are dropped from judgement; they are more often wrong periods, so the judged lean right. Few (7 of 1,890 in the known sets).
- `see` as the gate is fair: it doesn't use what was found. One lean: seen rises with see among narrow left-outs faster than tp explains
  (0.15, 0.17, 0.35 over see 0.5-0.75, 0.75-0.95, over 0.95), so well-seen stars are a somewhat better population. The same gate made w, so it's consistent.
- What I'd expect if the model is right (derived from the model's own g, no outcome): weighted mean g 0.911 (DR3 0.960, new 0.748), and tp
  averages about 0.94 over judged stars if their see is like the known sets', so about 86% seen overall, 90% among DR3's and 70% among new
  stars, each within 2 to 3 points (the judged aren't quite the whole sample, so these are rough; the script's own `expected` is the number).

**A6. Tests 1 and 2 of p_binary are diluted by w, and Kepler's total is known.** (computed, derived) "Found" for a left-out star is w, a
smooth function of nearly the same inputs the model has. An error d in the share listed shows as d x (1 - w): 0.40 for new shallow stars, 0.73
new deep, 0.31 DR3 shallow, 1.0 DR3 deep. So "2 points overall" lets through a 5-point error in listing among new stars of shallow fields. A
table with no w in it would be clean: the share listed against the share listed at the same stated p, DR3 and depth in the calibration cells.
And Kepler: you knew 98% against 95%, and w rose afterwards, which moves the prediction toward 98%. The overall Kepler line is no longer
blind; its bins and its new stars are. Say so beside it.

## B. Your questions

1. **Bug or leak.** None found. (computed) 439 cells, none in two parts. No test-cell star in `blind-z` (972,262), `final-oof` (128,160),
   `by2016` (41,653) or any ZTF set (1,890; all training cells). 17 random-set stars lie in labelled cells but outside the fields, so never
   labelled. (read) `data()` defaults to train + calibrate; `blind`, `misses`, `unlisted`, `fit` never ask for test; test-cell z comes from
   trees grown on training cells; the 124 inputs hold no position, no DR3 column but `dr3_listed`, no classifier column. Shares ZTF sees,
   left out and judged, my code: new 22.3% narrow (224), 83.6% broad (189); DR3 15.5% (58), 96.1% (51): yours. `final` out of cell on training
   cells with the calibration cells' maps: new 0.8882 predicted, 0.8888 found (error 0.0018); DR3 0.9944, 0.9944; no bin of 500 or more off by
   over 2.2 points. Deep new stars: mean w of the left out 0.297, as 0.862 implies.
2. **The ZTF reading.** Fair as a measure of "Gaia's curve is there": judging by see alone was the right fix (without the gate the shares are
   24%, 85%, 17%, 96%). Not a measure of class for broad curves (A3), and for narrow ones it identifies w x two (A4).
3. **The seam.** It shows in the labels. (computed) New stars at equal blind odds z, shallow against deep: broad 0.93 / 0.77 at z 2-3,
   0.87 / 0.53 at 1-2, 0.77 / 0.30 below 1; narrow 0.76 / 0.53 at 2-3, 0.90 / 0.76 at 3-4; alike above z = 5. The share listed runs the other way for
   broad curves (0.55 / 0.66), so the gap is all w. The model follows both sides within a point (worst: new broad shallow, +0.8 points at 4
   errors, in training and calibration cells alike), and not through crowding: moving `near_density`, or all `near_*` and `n_obs`, to sparse
   values shifts doubtful stars by 3 points at most. So it tells the sides apart by something else I didn't find, and I can't say whether that
   is two real populations or two methods. The 46 deep new left-outs ZTF judged don't decide it (broad: 6 of 19 seen; the 2016 rule expects 4.1
   to 8.1, the shallow rule 7.3 to 14.1, by which tp is used). For the rest of the sky only test 5 speaks, and for g only.
4. **`random_test.py`.** A5.
5. **The failure rules.** I'd accept them with A2, A5 and A6 written in. The response to a test 5 failure is proportionate.

## C. Not checked
The footprint and S (`footprint.py`, `depth_data.py`); `inputs.py`; the period model and `alias_check.py`; `fold_read.py`; Kepler's matching
(read once, not run); `publish` and `table.py` (read: labelled stars keep out-of-cell numbers, which is right; not run); the e16 model beyond
your printed table; ZTF photometry and `ztf.py`; the Clouds' S (they use the shallow rule's w with their own noise curve: read, not computed);
the three other sheets. The eye judgement in A3 is mine, on 20 curves.
