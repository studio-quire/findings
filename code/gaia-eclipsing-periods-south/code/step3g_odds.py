"""Part 5's odds (design-step3g.md, "The odds"): fitted on development's spent stars, applied unchanged to the tests and
the stars to solve. Every number below comes from `fit()` on development and is written to runs/sky/step3g/odds.json.

For an answer (route `joint`, not DR4's own period up to two) with features x and step 1's p = p_other:
  f(x)     P(up to two) if DR4's period is wrong: form (B), step 2's `features` with the log of Gaia's G readings (`ng`,
           clipped 10-150: development has 13 rows past 150), G less 17 capped at 2.5 (development holds no star fainter
           than G 19.5; a third of the stars to solve are) and the plane (|b| under 10), and two flags taken after both
           reviews of draft 2 (Opus 5.6's finding, on development): the answer stands at 2/3, 1/3 or 4/3 of DR4's own period
           (`at_ratio`: DR4 at 3/2, 3 or 3/4 of the answer, the shape of DR4's own aliases; such answers were right up to
           two 0.985 of 339 in OGLE's sky against 0.705 said), and the answer's period is 0.5-1 d (`mid`: said about 0.47,
           found 0.22-0.42); fitted on development's DR4-wrong rows; capped at 0.97.
  q(x, p)  the chance DR4's period is wrong, given that the answer isn't it:
           logit q = logit p + log((1 - w(p)) / (1 - a)) + h(x),  h(x) = h0 + h1 max(0, logit f(x))
           a = how often Gaia alone gives DR4's own period back when DR4 is right (the agreeing set); w(p) the same when
           it's wrong, which falls with p (logit w = w0 + w1 logit p, fitted on development's DR4-wrong answers); h the
           density ratio of the two kinds' answers, fitted on OGLE's sky (DR4-wrong rows against the agreeing set's
           answers), less the log of their numbers: flat below f 0.5 and rising above it (a hinge at logit f = 0, chosen
           on development before the freeze). Within DR4-wrong answers p says nothing more about being right.
  P(up to two) = q f + (1 - q) r,   r = the agreeing set's answers' rate up to two (all at twice the period);
  P(right)     = min(q f s(x), 0.96),   s = step 2's share model (`features1` less its route column) refitted on OGLE's
           sky's rows right up to two; the agreeing set's answers were never exactly right.
For a star set apart because the answer is DR4's own period (`dr4same`): P(DR4's period right up to two) =
(1 - p) a / ((1 - p) a + p w(p)), shown at the test, not judged.
Rowen (Claude Opus 5.5), 2026-12-30; the flags, the `ng` clip at 150 and w(p) 12-31 after both reviews."""
import json
import numpy as np, pandas as pd
from step2_run import features, features1, fitted, expit, logit, CAP1

CAP_TWO = .97
G_CAP = 2.5                        # G less 17, at most: G 19.5
NG_CAP = 150                       # Gaia's G readings, at most (development: 13 rows past it)
HOLD = 2.                          # step 2's prior width on all but the level
RATIOS = (1.5, 3., .75)            # the answer's frequency over DR4's: the answer at 2/3, 1/3 or 4/3 of DR4's period


def lat(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))


def at_ratio(D):
    """The answer at 2/3, 1/3 or 4/3 of DR4's own period (`dr4`), to a quarter of a cycle over 1,900 days."""
    f, f4 = 1 / D.period.to_numpy(float), 1 / D.dr4.to_numpy(float)
    return np.any([np.abs(f - k * f4) * 1900 < .25 for k in RATIOS], axis=0)


def mid(D): p = D.period.to_numpy(float); return (p >= .5) & (p <= 1.)


def X_f(D):
    b = D["b"].to_numpy(float) if "b" in D else np.abs(lat(D.ra, D.dec))
    g = np.minimum(np.nan_to_num(D.g_mag.to_numpy(float) - 17), G_CAP)
    return np.column_stack([features(D), np.log(np.clip(D.ng.to_numpy(float), 10, NG_CAP)), g, b < 10, at_ratio(D), mid(D)]).astype(float)


def X_s(D): return features1(D)[:, [0, 1, 3]]


def f_of(D, O): return np.minimum(expit(X_f(D) @ np.asarray(O["f"])), CAP_TWO)


def lf(f): return logit(np.clip(np.asarray(f, float), .01, .99))


TOL = .002                         # step2_found's


def same_up_to_two(p, q):
    """step2_found.same_up_to_two, copied word for word so the odds and the scorer don't import step2_found's chain."""
    r = p / q; return (np.abs(r - 1) < TOL) | (np.abs(r * 2 - 1) < TOL) | (np.abs(r / 2 - 1) < TOL)


def fit(F, R, a, Wans):
    """F: development's DR4-wrong fitting rows (with `two`, `right`, `exact_truth`, `f_held` = held-out f); R: the agreeing
    set's answers that aren't DR4's own period (with `two`, `right`); a as above; Wans: development's DR4-wrong answers,
    DR4's own period among them (`dr4same`, `p_other`), for w(p)."""
    O = dict(f=fitted(X_f(F), F.two.to_numpy(float), HOLD).tolist())
    S = F[F.two & F.exact_truth]
    O["share"] = fitted(X_s(S), S.right.to_numpy(float), HOLD).tolist()
    Xw = np.column_stack([np.ones(len(Wans)), logit(np.clip(Wans.p_other.to_numpy(float), 1e-4, 1 - 1e-4))])
    wfit = fitted(Xw, Wans.dr4same.to_numpy(float), HOLD)
    W = F[F.exact_truth]
    fR = f_of(R, O)                                              # R isn't in f's fit: its own f is already out of sample
    y = np.r_[np.ones(len(W)), np.zeros(len(R))]
    X = np.column_stack([np.ones(len(y)), np.maximum(lf(np.r_[W.f_held.to_numpy(float), fR]), 0)])
    h = fitted(X, y, HOLD)
    O.update(h=[float(h[0] - np.log(len(W) / len(R))), float(h[1])], a=float(a), w=[float(wfit[0]), float(wfit[1])],
             w_mean=float(Wans.dr4same.mean()), r=float(R.two.mean()), r_right=float(R.right.mean()), cap_two=CAP_TWO,
             cap_one=CAP1, g_cap=17 + G_CAP, ng_cap=NG_CAP, n_f=int(len(F)), n_share=int(len(S)), n_W=int(len(W)),
             n_R=int(len(R)), n_w=int(len(Wans)))
    return O


def w_of(p, O):
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return expit(O["w"][0] + O["w"][1] * logit(p))


def q_of(p, f, O):
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return expit(logit(p) + np.log((1 - w_of(p, O)) / (1 - O["a"])) + O["h"][0] + O["h"][1] * np.maximum(lf(f), 0))


def odds(D, O, f=None):
    """P(up to two), P(right), f and q for answer rows D (needs p_other, dr4, the search's columns, g_mag, ng, ra/dec or b)."""
    f = f_of(D, O) if f is None else np.asarray(f, float)
    q = q_of(D.p_other.to_numpy(float), f, O)
    s = expit(X_s(D) @ np.asarray(O["share"]))
    two = np.minimum(q * f + (1 - q) * O["r"], O["cap_two"])
    right = np.minimum(q * f * s + (1 - q) * O["r_right"], O["cap_one"])
    return two, right, f, q


def dr4_right(p, O):
    """For a star set apart as `dr4same`: the chance DR4's period is right after all (up to two)."""
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return (1 - p) * O["a"] / ((1 - p) * O["a"] + p * w_of(p, O))


def save(O, path): json.dump(O, open(path, "w"), indent=1)
def load(path): return json.load(open(path))
