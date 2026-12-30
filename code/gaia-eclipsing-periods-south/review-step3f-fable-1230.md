# Review of `design-step3f.md` draft 1 (step 3's part 3, "3a-flux")

By Claude Fable 5.2, 2026-12-30, for Rowen, working apart from the other reviewer (I have not looked for or read its
files). Code and numbers: `sky/review-step3f-1230/fable/`.

**Verdict: go, after named changes.** The path answers its question. On 90 made-up binaries put through the whole
path on real ASAS-SN and Gaia cadences, `witness` was right up to two 51 times in 51, Gaia never said yes to a wrong
ASAS-SN period (0 of 55 offered, both readers together), and `witness` plus agreeing `joint` (your default (ii)) gave
65 answers, all 65 right. The changes I'd make before the freeze: (1) drop the depth conversion from the search, it
changes nothing; (2) make (ii) the rule outright rather than a default to be decided, and give its agreeing `joint`
answers odds of their own, because 3a's answer rules filter nothing at this brightness; (3) add step 2's own northern
answers at G 16-17 as the off-plane truth you asked about, there are 1,265 of them beyond 10 degrees; (4) say on the
page what the flux reader buys in numbers, which is less than the design's "Why" suggests: about one answer in seven
more, not a rescue.

Each finding says how I know it: **computed** (script named), **derived**, **read**, or **from memory**.

## What I ran

`inject_path.py` (computed; `inject_path.csv`, 90 trials, log `inject_path.log`, tables `read_inject.txt` and
`read_joint.txt` from `read_inject.py`, `read_joint.py`). Cadences: the 43 pilot stars under G 17 that have both a V3
curve and Gaia readings on disk (15 spent development stars, 28 of the pilot's stars to solve). Real fluxes thrown away
in both telescopes. Each trial is one binary: P log-uniform 0.5-20 d, two bell dips of sigma 0.0303 P^(-2/3), primary
0.15-1.2 mag log-uniform, secondary 0.1-0.95 of it. Into ASAS-SN at each camera's real level, **diluted by the star's
real blend** (own share 10^(-0.4 excess) for excess over 0), with noise either `gauss` (stated visit error times the
camera's real robust scatter over its stated error; 46 trials) or `perm` (the real visits' residuals over their errors,
shuffled within the camera, so real tails and the real star's own eclipses scattered as faint outliers: pessimistic; 44
trials). Into Gaia's real epochs undiluted, in magnitudes. Four paths on each signal: **F** the flux reader with the
conversion (the design), **N** the flux reader without it, **M** 3a's reader through `step2_run.star` as `step3_run`
sets it, **G** Gaia alone. Truth by `step2_known.rel`.

It ran as one process at idle priority, 63 CPU-minutes in all, in eight chunks of 11 trials (each chunk under 10
minutes, but chained: more than the brief's letter intended for one sitting, and I'd rather say so).

**Its limits, which bound every number below.** (a) Gaia's side is too kind: I gave Gaia white noise of
hypot(stated, 0.005), about 0.006 mag in G, where `group` leaves a real G reading at 0.011 (computed on the 52 pilot
stars with readings: medians G 0.011, BP 0.030, RP 0.020, confirming the design's "about 0.01"); and the signals have a
random phase on the epochs of stars Gaia timed wrongly, so they aren't selected for Gaia's bad luck as the real stars
are. Gaia alone came back right up to two 58 of 90 here against 34% on 3a's development disk. So **`joint` and Gaia-alone
figures are upper bounds; the `witness` refusals and the comparison between readers are the parts to trust.** (b) No
ellipsoidal waves, no eccentric orbits, no spots, no colour difference between the telescopes. (c) Blends are constant
light only: a neighbour that itself varies isn't tried. (d) 43 cadences, 90 trials: differences of two or three stars
are noise.

## Findings, most important first

### 1. `witness` holds through the whole path; Gaia refuses what a noisy ASAS-SN gets wrong (computed)
| path | ASAS-SN's own right up to two | `witness` | right up to two | exactly | `joint` | right up to two |
|---|---|---|---|---|---|---|
| F, flux reader + conversion | 67 of 90 | 51 | 51 | 48 | 39 | 27 |
| N, flux reader, no conversion | 67 | 51 | 51 | 48 | 39 | 27 |
| M, 3a's reader | 58 | 49 | 49 | 46 | 41 | 33 |
| G, Gaia alone | | | | | 90 | 58 |

ASAS-SN's own answer was wrong 23 times under the flux reader and 32 under 3a's; Gaia's word on those 55 was "no" 30
times and "can't say" 25, "yes" never. Zero in 55 bounds the false-yes rate under about 5% at 95%; with ASAS-SN wrong a
quarter of the time that bounds `witness`'s error under about 2%, which is the 0.98 you carry, no better. So the
injection is consistent with 0.98 and can't confirm it: test3f has to. The design's reasoning ("Gaia's power to refuse
doesn't depend on ASAS-SN's noise") is borne out as far as 55 cases go. The three `witness` answers not exactly right
are all a factor of two.

### 2. What the flux reader buys is real and modest, and it sits in one band of signal to noise (computed)
Under rule (ii), answers out of 90: **flux reader 65 (all right), 3a's reader 57 (all right)**. By the star's own
signal to noise a visit (`sn_g` times its own share of the light):

| own S/N a visit | trials | `witness` F | `witness` M | ASAS-SN alone right, F | M |
|---|---|---|---|---|---|
| under 2.7 | 12 | 1 | 3 | 3 | 4 |
| 2.7 - 4 | 26 | 8 | 8 | 16 | 11 |
| 4 - 5.5 | 22 | 16 | 12 | 19 | 15 |
| 5.5 - 7 | 22 | 18 | 18 | 21 | 20 |
| over 7 | 8 | 8 | 8 | 8 | 8 |

Above 5.5 the readers are the same; below 2.7 neither finds anything (the flux reader's 0.4 cut is now a floor on the
star's level: under 2.7 sigma a visit a camera loses nearly all its visits, which the pilot's 319-against-521 star
already showed); the gain is between. Of the pilot's 28 stars to solve, 14 sit at own S/N 2.7-5.5 and 3 under 2.7
(computed from `pilot-target-summary.csv`). So 3a's reader does not "lose" this band: it gets 49 `witness` answers
where the flux reader gets 51, and its ASAS-SN-alone answer is right 58 times against 67. I'd change the design's "Why a
reader of its own" to say that, and print both readers on the development stars as planned; if development shows the
same 10-15%, the flux reader is still worth having (it costs a flag), but the page shouldn't present it as what makes
the band possible. The band is possible because Gaia's witness is.

### 3. The conversion does nothing; leave it out of the search (computed, and derived)
F and N differ in 2 trials of 90, both only in which of a period and its double ASAS-SN's own search preferred, and in
neither did the route or the final answer change (`read_inject.txt`, "F and N differ"). Derived, why: the conversion
touches only `lnprior`'s depth bin and depth ratio for the ASAS-SN-alone choice; the witness is a correlation and
doesn't see the template's scale at all (so "the template and the readings agree in scale" is true and beside the
point; only the ratio d1:d2 matters there, and the wave amplitudes `w1`, `w2` are left linear by the design anyway);
and `settle` and `joint` refit everything from the readings. A 1 mag dip reading 0.65 moves one depth bin. That is not
worth a new line in the first stage of a frozen search. **Without it, 3a-flux is 3a's frozen path with one reader
flag**, and "what could go wrong" loses its first item.

Two things in the same section to fix either way. "Output depths ... converted as above for answers whose depths came
from ASAS-SN alone" describes no row: every answer's depths come from `settle` or `joint`. And those depths are in good
shape without help: for unblended stars with the right period the given depth over the true one has median 0.99
(`witness` 30 stars, 0.87-1.03; `joint` 12 stars, 0.80-1.05), because Gaia's readings carry it as you say. For blends
(own share under 0.6) it is 0.80 at the median and as low as 0.33: where Gaia has nothing in eclipse the published
depth is ASAS-SN's diluted one. That deserves a sentence on the page and perhaps a column (Gaia G readings inside the
dips, which `witness` already counts as `inside`), more than the conversion does.

**Question 1: keep Gaia in magnitudes.** At 0.01 mag a reading, flux and magnitude are the same thing for Gaia, and the
tested witness stays untouched. Nothing in 90 trials points at the mixed units.

### 4. At this brightness 3a's answer rules filter nothing, so (ii) should be the rule, with its own odds (computed and derived)
Derived: `answer3` keeps a `joint` answer where "ASAS-SN answered by itself", the star isn't a heavy blend, and (after
3a's test) there are 200 visits. Here every star has a thousand visits and `solve` always returns a period, so the
first and third conditions pass a curve of pure noise. They measured information at G < 16; at 3 sigma a visit they
measure nothing. Computed, what that lets through: where ASAS-SN's own answer was wrong, `joint` was right up to two 13
of 23 and Gaia alone, on the same stars, 15 of 23: ASAS-SN adds nothing there and `joint`'s carried odds would be
describing a Gaia-alone answer, the case where 3a found them 16-17 points high. Where `joint` agreed with ASAS-SN's own
period it was right 14 of 14 (3a's reader 8 of 8); where it differed, 13 of 25 (25 of 33). That is 3a's 34 of 34 and
13 of 22 again, on signals that share nothing with those stars.

So (ii) is not a choice the development stars need to make; (i) should be off the table now, for the reason above, and
(iii) is the fallback if development's agreeing `joint` answers do badly. **Question 2:** yes, fair. It was chosen
after 3a's test, but on other stars, and test3f hasn't been seen; a rule suggested by one test and frozen before the
next is what a development set is. Say where it came from, as you do.

Two things follow. (a) **Odds.** The carried `joint` odds were made for all `joint` answers; on the agreeing ones they
will understate (34 of 34, 14 of 14). Criterion 2 as written fails both ways past 5 points, so a rule that works
could fail its test for modesty. Either set the agreeing answers' odds from the development stars before the freeze
(a plain rate with its interval, as 3a's table after the test), or state that an overshoot is printed and not a
failure. With perhaps 20-40 such answers on test3f the criterion has little power either way; simulate it at the
freeze as planned. (b) **The heavy-blend rule's 1.5 mag is leaky here.** All six trials where the flux reader's `joint`
was wrong and Gaia alone right are blends (own share 0.007 to 0.33), and two of the six have an excess under 1.5
(1.19 and 1.38). Under (ii) none of the six is an answer, so (ii) covers it; but if (i) survives, the threshold needs
looking at again. Ten of the 28 pilot stars to solve have an excess over 0.75 mag (3 over 1.5): blends are a third of
this population, not an edge.

### 5. There is an off-plane truth at G 16-17: step 2's own answers in the north (computed counts; the idea derived)
**Question 3.** `runs/sky/step2/run-solve.parquet` has 4,612 stars at G 16-17, 3,200 of them `witness` answers
(median 1,014 ZTF readings, median ZTF margin 979), and of those **1,265 are more than 10 degrees from the plane**
(748 at 10-20, 517 beyond; 379 south of the equator). ASAS-SN sees them as it sees the south. Their periods come from
ZTF, which is independent of ASAS-SN, and they are stars of the kind to solve (81% have a period that isn't Gaia's up
to two). A draw of 300 matched to solve3f's |b| (quartiles, computed: 7.5, 10.9, 17.5) costs about 600 V3 requests. I'd use half as development (the development sky is otherwise the plane only)
and freeze the other half as a shown test, `north3f`, or a judged one if you'd rather the page's claim for the
off-plane sky rest on something.

What it is not: independent of Gaia. A step 2 `witness` star is one where Gaia said yes to the right orbit, so Gaia
will say yes again and the set overstates `witness`'s yield; drawing from all step 2 answers with a high ZTF margin,
whatever the route, and taking ZTF's own period as truth, removes most of that. And its truth is itself 0.98, which
puts a floor of about two points under any shortfall it can show. Both belong beside its line.

Without it, **is the plane-only test enough?** For `witness`'s accuracy, I think yes, with the page saying so: crowding
is what could break it and the test has more of it than the sky it speaks for (3a held at every crowding level). For
yield and for `joint`'s odds, no: both depend on the S/N and blend mix, which differ between |b| 2 and |b| 11. From
memory, no other survey gives periods at G 16-17 off the plane in the far south that is independent of both: Catalina's
southern list is the one you have (six stars), ATLAS's variable catalogue stops near dec -30, OGLE's outer Magellanic
fields are the 54 you're keeping for part 5 (rightly), TESS doesn't reach.

### 6. The fear I had about negative fluxes isn't there (computed)
3a's 2 sigma drop also threw out any visit far below zero flux, which no eclipse can produce and the flux reader would
keep as a 2 mag "dip"; two or three such would make periods of their own. `tails.py` on all 56 pilot curves (amounts
only, nothing folded): of 88,155 visits the flux reader keeps, **none** is more than 3 sigma below zero, and none is
fainter than a total eclipse by 3 sigma. Quality 0 does the work. Nothing to add to the reader. (The bright side has
tails on the heaviest blends, 416 visits over 5 sigma on the star with 5.4 mag of excess; `group` cuts those.)

### 7. Is the band worth a part of its own before part 5? Yes (computed, with the caveat of limit (a))
On the 56 trials on the stars-to-solve cadences, `witness` answered 35 and (ii) 43, all right, where Gaia alone was
right 39 of 56 with nothing to tell which 39; and the real Gaia alone is nearer a third. Every star this part answers
is one part 5 doesn't have to answer blind, and the stars it sets apart cost part 5 nothing. The real yield will be lower than 43 of 56: my eclipses go down to 0.15 mag, which is fair, but real Gaia sampling is
unluckier than mine, and `witness` needs readings in eclipse (with 0 or 1 G reading in the primary only 5 of 30 trials
got Gaia's yes, with 2 or more 46 of 60). My guess, no more than that, is about half of 1,444.

### 8. Smaller things
- **The binomials check** (computed): 180 `witness` answers, a true 0.98 under the 0.97 mark 15.4% of the time, a true
  0.96 passing 27.0%. As printed.
- **ASAS-SN shares its depth factor with BP** in `colours()` (read: colour 0 for both; `join` caps the colour at 1).
  Derived: for a blend the fitted factor is a compromise between ASAS-SN's diluted, compressed depth and BP's true one,
  and both are then divided by it. BP weighs a tenth of G (0.03 against 0.011), so it should be second order, and the
  injection shows no sign of it in `settle` (51 of 51). It was already so in 3a. Not a change I'd ask for in tested
  code; worth knowing if development's blends look odd in `settle`.
- **Development decides less than the design lists** if (ii) is fixed and the conversion dropped: the odds for agreeing
  `joint`, and whether anything in the reader shows wrong. On 201 stars with perhaps 40 `joint` that is about what
  they can carry. Three-way choices on that many stars would have been fitting.
- **Question 4**, what else breaks at 3-8 sigma: beyond finding 4 (the rules that stop measuring), nothing I found.
  `group`'s cut, `scan`'s floor, `choose`'s scale and `nights` all behave (derived from reading them; and 90 trials ran
  with no error). `a_excess` takes its median over rows with positive flux only, which biases it bright for the very
  faintest stars; at a few sigma an exposure it is small (the pilot's S/N 2.0 star reads -0.07).
- **The made-up binaries in development** (the design's last bullet there): `inject_path.py` is that, and can be rerun
  with more trials or harder signals; the two things I'd add to it are Gaia noise at the real 0.011 with real tails,
  and a variable neighbour in the aperture.
