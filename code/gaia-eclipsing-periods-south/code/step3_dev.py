"""Step 3a's development reading (design-step3.md > Development; notes/work/sky.md > Step 3): what the development run
says, sky by sky, and what the design's odds rule would decide in each. Reads the run's files and writes nothing; the odds
are decided after Fable's look at this reading, then frozen.

  runs/venv-sky/Scripts/python.exe -I sky/step3_dev.py     (from the repo root; step3_dev_job.py runs it at the end,
                                                           into runs/sky/step3/dev-reading.txt; a partial run reads too)

The skies, never pooled (design, "Their sky isn't 3a's"):
  disk    dev_disk, OGLE's disk fields north of -28. Truth OGLE's period, by step 2's `word` (a quarter of a cycle over
          1,900 days). The rule both ways; P(right) judged too.
  tess    dev_tess, step 2's `tess` set under G 16, off OGLE's fields. Truth TESS's period, within 0.5% (`relation`).
          The rule on a shortfall only; P(right) shown, not judged (TESS's lists halve one star in six to ten).
  bulge   dev_bulge: printed beside the others, decides nothing.
  bright  dev_bright, 100 bright TESS stars: the search and the 60-visit floor only, no odds.
The odds rule (design, "The odds"; Fable's second look): `witness` keeps 0.98. `joint` carries step2/odds-test.json in a
sky unless one of that sky's thirds of `joint` (by p_two, cut as step2_test.verdict cuts them) is off by more than 5
points and 2 standard errors; then the sky's level is refitted (the intercept alone, by likelihood), and its cap is set
to the found rate among its stars at the cap if those are what reject. The false alarm rates go beside the outcome.
Wrong answers are raw here: the excuse rule (OGLE's own readings) is the tests', not development's.

Rowen (Claude Opus 5.5), 2026-12-28, written before the development run had a row."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_run import features, expit, CAP2
from step2_test import word
from step2_tess import relation
from step2_known import rel

SKIES = {"disk": "dev_disk", "tess": "dev_tess", "bulge": "dev_bulge", "bright": "dev_bright"}
EXACT = {"disk": True, "bulge": True, "tess": False, "bright": False}     # truth OGLE's (exact) or TESS's (0.5%)
JOINT_CAP = .97                                                          # step2_run.odds's cap on `joint`
FRACTIONS = ((1, 1), (1, 2), (2, 1), (1, 4), (4, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (4, 3))
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)


def latitude(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))


def score(period, truth, exact):
    """right / half / double / other, or '' where there's no answer."""
    p, t = np.asarray(period, float), np.asarray(truth, float); out = np.full(len(p), "", dtype=object)
    ok = np.isfinite(p) & np.isfinite(t) & (p > 0)
    if ok.any():
        out[ok] = [word(x, y, 1e-7) for x, y in zip(p[ok], t[ok])] if exact else relation(p[ok], t[ok])
    return out


def detail(p, t, exact):
    """The answer beside the truth as n/m (answer = n/m of the truth), or 'alias' (a whole cycle a day off the truth,
    its half or its double), else 'other'."""
    if not (np.isfinite(p) and np.isfinite(t) and p > 0):
        return ""
    if exact:
        r = rel(1 / p, t)
        if r != "other":
            return r
    else:
        for n, m in FRACTIONS:
            if abs(p / t * m / n - 1) < .005:
                return f"{n}/{m}"
    for n, m in FRACTIONS[:3]:
        for k in (1, 2):
            if min(abs(1 / p - m / n / t - k), abs(1 / p - m / n / t + k)) < (.25 / 1900 if exact else .005 / t):
                return "alias"
    return "other"


def load(sky):
    name = SKIES[sky]
    K = pd.read_parquet(f"step3/{name}.parquet")
    K = pd.DataFrame(dict(source_id=K.source_id.to_numpy(), g_mag=K.g_mag.to_numpy(float),
                          truth=(K.ogle_period if EXACT[sky] else K.tess_period).to_numpy(float),
                          dr4_period=K.period.to_numpy(float), b=latitude(K.ra, K.dec)))
    def read(path):
        return pd.read_parquet(path) if os.path.exists(path) else pd.DataFrame(dict(source_id=np.array([], np.int64)))
    R, G = read(f"step3/run-{name}.parquet"), read(f"step3/gaia-{name}.parquet")
    D = K.merge(R, on="source_id", how="left")
    G = G.rename(columns={c: f"g_{c}" for c in G.columns if c != "source_id"})
    D = D.merge(G[[c for c in ("source_id", "g_route", "g_period") if c in G]], on="source_id", how="left")
    for c in ("route", "g_route", "word", "error"):
        if c not in D:
            D[c] = np.nan
    for c in ("period", "ztf_period", "g_period", "p_two", "p_right", "nz", "ng", "a_med_g", "a_excess", "a_rows", "a_q0"):
        if c not in D:
            D[c] = np.nan
    ex = EXACT[sky]
    D["got"] = score(D.period, D.truth, ex)          # the answer (witness or joint)
    D["a_got"] = score(D.ztf_period, D.truth, ex)    # ASAS-SN searched alone (step 2's `ztf_period` column)
    D["g_got"] = score(D.g_period, D.truth, ex)      # Gaia alone, step 2's path with no second telescope
    D["dr4_got"] = score(D.dr4_period, D.truth, ex)  # Gaia DR4's own period
    D["two"] = D.got.isin(["right", "half", "double"]); D["right"] = D.got == "right"
    D["detail"] = [detail(p, t, ex) for p, t in zip(D.period, D.truth)]
    D["kind"] = np.select([D.route != "joint", D.ztf_period.isna(), D.word == "no", D.word == "can't say", D.word == "yes"],
                          ["", "no ASAS-SN answer", "ASAS-SN answered, Gaia said no", "Gaia couldn't say",
                           "Gaia said yes, period 20 d or more"], "?")
    D["q0_share"] = D.a_q0 / D.a_rows
    return D


def rates(v, col="got"):
    """n, answered, up to two and right (of those answered) for one answer column."""
    a = v[v[col] != ""]
    return dict(n=len(v), answered=len(a), two=a[col].isin(["right", "half", "double"]).mean() if len(a) else np.nan,
                right=(a[col] == "right").mean() if len(a) else np.nan)


def table(D, by, cols):
    rows = {}
    for k, v in D.groupby(by, observed=True):
        r = dict(n=len(v))
        for name, col in cols:
            x = rates(v, col); r[f"{name} ans"] = x["answered"]; r[f"{name} two"] = x["two"]; r[f"{name} right"] = x["right"]
        r["witness"] = (v.route == "witness").mean()
        rows[k] = r
    return pd.DataFrame(rows).T.round(3)


def line(v, q, y, both_ways):
    n = len(v)
    if n == 0:
        return n, np.nan, np.nan, np.nan, False
    s, f = v[q].mean(), v[y].mean(); e = np.sqrt(np.sum(v[q] * (1 - v[q]))) / n
    d = f - s if both_ways else min(f - s, 0)
    return n, s, f, e, bool(abs(d) > .05 and abs(d) > 2 * e)


def thirds(J):
    return pd.qcut(J.p_two.rank(method="first"), 3, labels=False) + 1 if len(J) >= 3 else pd.Series(1, J.index)


def odds_table(D, sky, p_two=None):
    """step2_test.verdict's lines (all, witness, each third of joint) plus joint at and below the cap; returns whether
    a third of joint fails on p_two, and whether the stars at the cap do."""
    both = EXACT[sky]
    C = D[D.route.isin(["witness", "joint"])].copy()
    if p_two is not None:
        C["p_two"] = p_two.reindex(C.index).fillna(C.p_two)
    J = C[C.route == "joint"]; t = thirds(J)
    groups = [("all", C), ("witness", C[C.route == "witness"])] + [(f"joint, third {k}", J[t == k]) for k in (1, 2, 3)]
    capped = J.p_two >= JOINT_CAP - 1e-9
    groups += [("joint at the cap", J[capped]), ("joint below it", J[~capped])]
    third_fails = cap_fails = False
    for q, y in (("p_two", "two"), ("p_right", "right")):
        judged = q == "p_two" or both
        for k, v in groups:
            if q == "p_right" and p_two is not None:
                continue
            n, s, f, e, bad = line(v, q, y, both)
            flag = ("FAILS" if judged else "low, not judged") if bad else ""
            if q == "p_two" and bad and k.startswith("joint, third"):
                third_fails = True
            if q == "p_two" and bad and k == "joint at the cap":
                cap_fails = True
            print(f"   {q:8s} {k:17s} n {n:4d}  said {s:.3f}  found {f:.3f}  +/- {e:.3f}  {flag}")
    return third_fails, cap_fails, J, capped


def fit_level(x, y, cap):
    """The intercept shift that makes min(expit(x + shift), cap) likeliest for outcomes y."""
    grid = np.arange(-6, 6.0001, .01)
    def ll(s):
        p = np.clip(np.minimum(expit(x + s), cap), 1e-6, 1 - 1e-6); return np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))
    return float(grid[np.argmax([ll(s) for s in grid])])


def main():
    O = json.load(open("step2/odds-test.json"))
    data = {s: load(s) for s in SKIES}
    unmatched = {int(l.split()[0]) for l in open("asassn/v3/unmatched.txt")} if os.path.exists("asassn/v3/unmatched.txt") else set()

    print("======== 1. What ran (rows in run-SET and gaia-SET; `none` = no answer; nz = ASAS-SN visits passed to the search)")
    for sky, D in data.items():
        ran = D.route.notna()
        print(f"\n{sky} ({SKIES[sky]}): {len(D)} stars, {int(ran.sum())} run with ASAS-SN, {int(D.g_route.notna().sum())} with Gaia alone; "
              f"no V3 curve {int(D.source_id.isin(unmatched).sum())}; nz >= 60: {int((D.nz >= 60).sum())}; ASAS-SN answered {int(D.ztf_period.notna().sum())}; "
              f"|b| < 10: {(D.b.abs() < 10).mean():.0%}; G {D.g_mag.min():.1f}-{D.g_mag.max():.1f}")
        print("   routes", D.route.value_counts(dropna=False).to_dict(), "; Gaia alone", D.g_route.value_counts(dropna=False).to_dict())
        none = D[D.route == "none"]
        if len(none):
            print(f"   none: {int((none.ng.fillna(0) == 0).sum())} without Gaia readings, {int((none.ng > 0).sum())} with (too few in all)")
        if D.error.notna().any():
            print("   errors:", D.error.dropna().value_counts().to_dict())
        if not ran.all() and ran.any():
            print(f"   (a partial run: {int((~ran).sum())} stars not in it yet)")

    print("\n======== 2. Right up to two and exactly, by answer (rates of the stars answered; for TESS 'right' is shown only)")
    rows = {}
    for sky, D in data.items():
        for name, col, sub in (("answer, witness", "got", D.route == "witness"), ("answer, joint", "got", D.route == "joint"),
                               ("answer, all", "got", D.route.isin(["witness", "joint"])), ("ASAS-SN alone", "a_got", D.ztf_period.notna()),
                               ("Gaia alone", "g_got", D.g_period.notna()), ("Gaia DR4's period", "dr4_got", D.dr4_period.notna())):
            x = rates(D[sub], col); rows[(sky, name)] = dict(stars=x["answered"], two=x["two"], right=x["right"])
    print(pd.DataFrame(rows).T.round(3).to_string())

    cols = [("answer", "got"), ("asas-sn", "a_got")]
    for title, by, bins in (("ASAS-SN's median measured g (a_med_g)", "a_med_g", [-np.inf, 10, 11, 12, 13, 14, 15, 16, 17, np.inf]),
                            ("G", "g_mag", [0, 10, 11, 12.5, 13.5, 14.5, 15.5, 16.1]),
                            ("a_excess (V3's catalogue g less the measured: other stars' light shows positive)", "a_excess",
                             [-np.inf, -.1, .1, .3, .75, np.inf])):
        print(f"\n======== by {title}; `ans` = answered, `witness` = share of all routed witness")
        for sky, D in data.items():
            if D.route.notna().any():
                print(f"\n{sky}\n" + table(D, pd.cut(D[by], bins), cols).to_string())

    print("\n======== 3. The 60-visit floor at the bright end (bright; q0 share = quality-0 rows of all rows, low = saturated)")
    B = data["bright"]
    if B.route.notna().any():
        g = pd.cut(B.g_mag, [0, 9, 10, 11, 12, 12.6])
        t = B.groupby(g, observed=True).agg(n=("source_id", "size"), no_curve=("source_id", lambda s: int(s.isin(unmatched).sum())),
                                            rows=("a_rows", "median"), q0_share=("q0_share", "median"), visits=("nz", "median"),
                                            floor=("nz", lambda s: (s >= 60).mean()))
        print(t.round(3).to_string())
        F = B[B.nz >= 60]
        print("\npast the floor, by q0 share\n" + table(F, pd.cut(F.q0_share, [0, .2, .5, .8, 1.01]), cols).to_string())
        print("\npast the floor, by G\n" + table(F, pd.cut(F.g_mag, [0, 9, 10, 11, 12, 12.6]), cols).to_string())
        print("\nGaia DR4's own period against TESS's here:", B.dr4_got.value_counts().to_dict())

    print("\n======== 4. By the true period (the 20-day witness limit: longer periods go joint)")
    for sky in ("disk", "tess", "bulge"):
        D = data[sky]
        if D.route.notna().any():
            print(f"\n{sky}\n" + table(D, pd.cut(D.truth, [0, .5, 1, 2, 5, 10, 20, 1e5]), cols).to_string())

    print("\n======== 5. joint's kinds (n, up to two, right, mean p_two)")
    for sky in ("disk", "tess", "bulge", "bright"):
        D = data[sky]; J = D[D.route == "joint"]
        if len(J):
            print(f"\n{sky}\n" + J.groupby("kind").agg(n=("two", "size"), two=("two", "mean"), right=("right", "mean"),
                                                       p_two=("p_two", "mean")).round(3).to_string())

    print("\n======== 6. The odds, carried (step2/odds-test.json): witness 0.98, joint capped at 0.97. The rule judges the thirds of joint;"
          "\n         the rule's own false alarm rate with odds carried 6-8%; a level refitted on 40-60 stars 25-31% (Fable's simulations)")
    for sky in ("disk", "tess", "bulge"):
        D = data[sky]
        if not D.route.isin(["witness", "joint"]).any():
            continue
        if D.p_two.isna().all():
            print(f"\n{sky}: no carried odds in the run's file yet (step3_run.py odds {SKIES[sky]})"); continue
        print(f"\n{sky}" + (" (printed beside; decides nothing)" if sky == "bulge" else "") + (" (a shortfall only; P(right) shown, not judged)" if sky == "tess" else ""))
        third_fails, cap_fails, J, capped = odds_table(D, sky)
        print(f"   joint {len(J)}, at the cap {int(capped.sum())} ({capped.mean():.0%})" if len(J) else "   no joint stars")
        if not third_fails:
            print("   -> the rule: CARRIED as they are")
            continue
        cap = J[capped].two.mean() if cap_fails else JOINT_CAP
        x = features(J) @ np.array(O["joint"]); shift = fit_level(x, J.two.to_numpy(float), cap)
        new = pd.Series(np.minimum(expit(x + shift), cap), J.index)
        print(f"   -> the rule: REJECTED; level shifted by {shift:+.2f}" + (f", cap set to {cap:.3f} (the found rate at the cap)" if cap_fails else ", cap kept at 0.97")
              + "; in sample, so it fits by construction:")
        odds_table(D, sky, p_two=new)

    print("\n======== 7. Answers wrong even up to two, with p_two over 0.8 or by witness (raw: OGLE's own mistakes not excused)")
    show = ["source_id", "g_mag", "a_med_g", "a_excess", "nz", "ng", "route", "kind", "word", "period", "truth", "detail", "ztf_period", "a_got", "g_got", "p_two"]
    for sky in ("disk", "tess", "bulge", "bright"):
        D = data[sky]; Wr = D[D.route.isin(["witness", "joint"]) & ~D.two]
        if len(Wr):
            print(f"\n{sky}: {len(Wr)} wrong of {int(D.route.isin(['witness', 'joint']).sum())}; how:", Wr.detail.value_counts().to_dict())
            L = Wr[(Wr.p_two > .8) | (Wr.route == "witness")].sort_values("p_two", ascending=False)
            if len(L):
                print(L[[c for c in show if c in L]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
