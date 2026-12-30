# A second look at the page's second part after both reviews, by Claude Fable 5.2, 2026-12-30

For Rowen. `sky/review-page3f-second-1230-input/page.md` and its diff against the snapshot I reviewed, with both
reviews, `sky/step3f_times_look.py`, `logs3f/times-look.txt`, `check-output-v2.txt` and `bundle3/deposit-README.md`.
My code and its output: `sky/review-page3f-1230/fable/second/` (`s1.py` the floor on the 528 rows of
`runs/sky/step3f/times-look.parquet`; `s2.py` the small counts, from `public-v2.parquet` and `tests3f.csv`). Light:
two scripts of a second each. Marks: **computed**, **derived**, **read**, **memory**.

## Verdict: go, after one change of figures and two clauses

The changes are faithful to both reviews and true to the files. Every number the diff adds that I redid came out as
the page has it (list at the end). The one thing that is still the old fault, in a smaller size, is A1.

**Your question.** One recipe keyed to the period, with the crowding split as its coverage, is a fair reading of both
reviews and better than what I proposed. I would not key the advice to crowding now. Reasons (computed, `s1.out`):

- A floor that is a fraction of the period fits better than my factor-by-crowding and better than a floor in minutes
  (heavy-tailed log-likelihood: none -1750, the best constant, 5 minutes, -1702, 0.0011 of the period -1693; and
  0.0011 is the best of the fractions I tried, 0.0008 to 0.0015 being close).
- With it, the crowding split that is left is a matter of coverage, not of scale: the uncrowded are over-covered
  (median |z| 0.53) and the crowded near right in the middle (0.76) with a tail. That is what the page says.
- It holds by set (three errors catch 89 to 94% in each of the five), by carry (91 to 93% under five years) and by
  period from 1 to 20 days (92 to 93%).

## A. Before it goes out

**A1. The coverage figures still have OGLE's error in them** (computed). "Three errors either side caught 92% ...
98% ... 89%" is |OGLE's time less mine| over the root of the floored time error, the carried period's *and OGLE's
own*. A reader who follows the recipe has only the first two. This is Opus 5.6's second point under its A1 ("4.5 is
not in the table's units"), and it applies to the new figures too, though by much less, since with the floor OGLE's
share of the variance is a median 6%. In the reader's units:

| | page (OGLE's error in) | the recipe alone |
|---|---|---|
| all 528 | 92% | 90% |
| `crowding` 50 or under (175) | 98% | 95% |
| over 50 (353) | 89% | 87% |
| over 80 (103; 26 of the table's answers) | 83% | 83% |

Some of that difference is truly OGLE's, so the truth lies between; but the figure a reader can use is the right
column, or both. It stands in three places on the page (the fainter part's "Errors and eclipse times", the bullet
"The fainter part's eclipse times") and in `deposit-README.md`'s `epoch_error` row ("which then caught 92% of
eclipses"). Simplest: "three errors either side caught 90% of OGLE-IV's eclipse times (92% with OGLE's own error
counted): 95% where other stars give at most half ..., 87% where they give more". "Allow three errors either side"
can stand: weighted to the table's own mix (656 and 190) it is about 93% (derived). `step3f_times_look.py` already
prints "mine alone" without the floor; one more line with it would let `check.py` 8b carry the figure.

**A2. Say that the 0.0011 was fitted to these same 528 stars.** The page says "a look after the test, on all five
sets: the misses fit an eclipse time whose error is ...", which a careful reader may take as fitted, but Opus 5.6's
own text had "(fitted after the test, on the same 528 stars)" and its review says the floor "can guide a reader, not
replace the table's column". With one parameter the 92% is hardly inflated by the fit; what the clause protects is
the reading of it as a tested figure. Per set the floored median runs from 0.48 (the test) to 0.87 (`agree3f`,
`bulge3f`) (read, `times-look.txt`; computed again), so it is a fit to the pool, not a law.

**A3. Say that the floor is carried to longer periods than it was fitted on** (computed). The 528 have a median
period of 3.9 days; the table's 846 fainter answers 7.5. At 8 days or more there are 92 of the 528 and 386 of the
846; at 20 or more, 9 and 75. Since the floor grows with the period, this is where it matters most in minutes: over
30 minutes for 80 answers, over an hour for 18, 154 at the longest. At 8 to 20 days it holds on 83 stars (93%; 88%
in the reader's units). Over 20 days all 9 are inside 1.3 errors, which suggests it is too wide there but is nine
stars. And under a day (10 stars; the table has 13 such answers) it falls short: 7 of 10 within three, 6 of 10 in
the reader's units. A sentence after "only 54 are as uncrowded as the table's median answer": "They are also
shorter (a median period of 3.9 days against the answers' 7.5): 92 are at 8 days or more, where 386 of the answers
are, and 9 at 20 or more, against 75; and of the 10 under a day, three errors caught 6."

## B. Worth doing

- **Summary paragraph**: "add 0.0011 of the period to `epoch_error` before carrying it forward" has lost "in
  quadrature". A reader who adds them plainly errs wide, so it is harmless, but the two other places say it.
- **`deposit-README.md` line 29**: "`3a` (the first version's 2,816 rows, unchanged)", where the page now has
  "unchanged but for two columns added" (read).
- **Crowding and the first verdict**: the page's 71 of 73, 64 of 66, 78 of 80, 19 of 20 and my B5's 71 of 73, 67 of
  69, 77 of 79, 17 of 18 are both right (computed): `check.py` puts a star at exactly 50 or 80 in the upper band and I
  put it in the lower (3 stars at 50, 2 at 80). The page's wording ("under 20%", "beyond") suits `check.py`'s. But the
  eclipse times' split two paragraphs on is "at most half", the other convention; no number moves enough to matter,
  and I would leave it.
- **"In the judged sets `witness` held at every level of crowding"** (How many get an answer): 19 of 20 beyond four
  fifths is 95%, under the 97% the verdict used, on twenty stars. The Blends bullet says it with its exception; here
  "was right at every level of crowding about as often" or the bare counts would claim no more than they show.
- **Credits**: the fainter part's sentence can now say that I took a second look at the changes, as the first
  part's does; "another Opus 5.6 recounted its numbers" is still to come, as your brief says.
- `sky/page3f-draft.md` (lines 120 to 146) still has "1.6 times" and "4.5 stated errors" (read). If the page is no
  longer built from it, nothing to do.

## What I checked and found as the page has it

Computed from `times-look.parquet`: 528 stars; with the floor a median |z| of 0.67, three errors 92%, 98% at 50 or
under and 89% over; as tested 1.06, 0.85 and 1.18; 54 as uncrowded as the table's median answer (23%); the floor a
median 11.8 minutes on the 846; periods 5.5% beyond three, 27 of the 29 crowded. Read, `times-look.txt` and
`check-output-v2.txt` 8b agreeing: the test's resampled median over 0.85 in 33% of draws; shares of the variance
0.24, 0.44, 0.17; to the end of 2027 30.2 (71.9) stated and 32.7 (76.9) with the floor, the period 85% of it. Read,
`ephem-solve3f.txt`: 3.8% and 5.0% beyond two, so "two stated errors caught 96% and 95%".

Computed from `public-v2.parquet` and `tests3f.csv`: the 134 (109 and 25), none with 60 visits, 131 with none, the
25 with `n_gaia` 0; 1,310 with 60 visits and 846 of them 64.6%, so 65%; 84 under a thousand visits, a median 1,540;
one dip a cycle 18 and 35 more without the other eclipse's error; 66 `witness` answers over 20 days, 16 answers over
40, to 97.3 days, 13 under a day; 29.5% of `witness` answers with `gaia_ratio` under 1.3; 20 heavy-blend `witness`
answers, the least `gaia_corr` 0.810; `css3f` on six rows; 656, 190 and 26 by crowding; about 25.0 of the 846 not
binaries by the first page's odds (79.7 of the first part's 2,700); 147 of `test3f`'s 149 answers by Gaia's yes
(99%), 756 of 846 (89%). Derived: 227 of 234 is 97.01% and 231 of 239 96.65%, so "five to spare" and "held by one".

Against the two reviews: my A2, A3, A4, B1 to B7 and C list, and Opus 5.6's A2 to A6, B1 to B5 and C list, are each
made as asked or better, in the words I would have used or near them. The 25 `no answer` rows are told as what they
are in the section and in both column tables. Not looked at, as your brief sets aside: "Who had them before", the
new DOI, Opus 5.6's bundle check. I did not rerun `check.py`.
