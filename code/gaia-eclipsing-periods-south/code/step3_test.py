"""Step 3a's tests (design-step3.md > The tests, draft 4), each scored once after the freeze (step3-frozen.sha256), on
stars nobody searched while 3a was made. Written 2026-12-28 before any test star was searched: step 2's criteria
(step2_test.py) with ASAS-SN's visits in ZTF's place, and draft 4's changes from the development run.

  runs/venv-sky/Scripts/python.exe -I sky/step3_test.py test3 tess3   THE TEST: three verdicts (below), and tess3's bright
                                                                    line (G < 12.5) shown on its own
  runs/venv-sky/Scripts/python.exe -I sky/step3_test.py agree3        stars whose Gaia period OGLE or TESS bears out (or half or
                                                                    twice it): shown
  runs/venv-sky/Scripts/python.exe -I sky/step3_test.py css3          Catalina's southern list (Drake et al. 2017), under G 16: shown
  runs/venv-sky/Scripts/python.exe -I sky/step3_test.py bulge3        shown (a measure of blending)
  runs/venv-sky/Scripts/python.exe -I sky/step3_test.py dev_disk ...  the development sets, to see that this runs (no verdict counts)
  (from the repo root) -> runs/sky/step3/scored-NAMES.parquet (3a's answers), scored-NAMES-apart.parquet (the rest)

Which rows are judged: 3a's answers only (step3_run.answer3): every `witness` answer, and `joint` answers where ASAS-SN
answered by itself and the star isn't a heavy blend without Gaia's yes. The others (no ASAS-SN answer: Gaia's alone,
part 5's; heavy blends) are listed apart with how their withdrawn answers fared. `witness` answers at an ASAS-SN period
of 20 d or more (step 2's limit lifted) are counted in and also printed apart.
A star's answer is wrong if it isn't the known period, its half or its double: OGLE's to a quarter of a cycle over 1,900
days and its rounding (step2_test.word), Catalina's the same with its six decimals, TESS's within 0.5%
(step2_tess.relation). The excuse rule is step 2's (step2_test.mistake, fixed 12-21 10:48 before step 2's first test):
OGLE's own I-band readings first; for every star, (a) ASAS-SN alone prefers the found orbit to the known period, its
half and its double by more than 50 and (b) Gaia bears out the found orbit and none of the three; TESS's periods are
refitted within 0.5%. With ASAS-SN's many readings (a) is nearly automatic, so every line prints the raw rate beside the
excused one, and the raw rate is published beside it.
THE TEST is three verdicts: (1) `witness` answers right up to two at least 97% of the time, test3 and tess3 pooled;
(2) on test3, stated against found, P(up to two) both ways and P(right), over all, for `witness` and for each third of
`joint`, failing past 5 points and 2 standard errors; (3) the same on tess3, P(up to two) on a shortfall only. Every
other line is shown. Beside each, how often it fails with the stated odds exactly true (Fable's simulation from the
development rows, sky/review-step3dev-1228/sim.txt, before draft 4's rule on 3a's answers, which leaves fewer `joint`
stars and so, if anything, raises the small lines' rates).
The odds are the frozen ones: step2/odds-test.json's functions with step3/odds.json's level shift and cap for `joint`
per sky (a star within `plane_deg` of the plane takes the disk's, beyond it tess's) and its `witness` value.
Everything is computed (excuses included) before any rate is printed, so a stop on the way has shown nothing. A test
isn't scored on part of a set, and isn't rerun, whatever it says. Rowen (Claude Opus 5.5), 2026-12-28."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import glob, json
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_run import features, features1, expit, CAP1
from step2_test import word, mistake
from step2_tess import relation
from ogle_fold import curve
from asassn_read import read as read_asassn
from step3_run import gaia_for, answer3

SETS = {"test3": "ogle", "bulge3": "ogle", "tess3": "tess", "css3": "css", "agree3": None,   # agree3: per star
        "dev_disk": "ogle", "dev_bulge": "ogle", "dev_tess": "tess", "dev_bright": "tess"}     # development: a check that it runs
CARRIED = {"witness": .98, "plane_deg": 10, "disk": {"shift": 0., "cap": .97}, "tess": {"shift": 0., "cap": .97}}
JUDGED_BOTH_WAYS = {"ogle"}
STEP = {"ogle": 1e-7, "css": 1e-6}
FALSE = {   # how often a line fails with the stated odds exactly true (sim.txt)
    "c1 pooled": "with a true 0.98 it falls under 0.97 5% of the time (a true 0.99 never, a true 0.96 85%)",
    "c2 test3": "fails 11.7% of the time on P(up to two), 19.7% with P(right) judged too",
    "c2 tess3": "fails 9.8% of the time",
    "c1 bright": "with a true 0.98 it falls under 0.97 29-37% of the time (a true 0.99 13%)",
    "c2 bright": "fails 17-21% of the time",
    "c1 css3": "with a true 0.98 it falls under 0.97 35% of the time",
    "c2 css3": "fails 17.5% of the time",
    "c1 agree3": "with a true 0.98 it falls under 0.97 21% of the time",
    "c2 agree3": "fails 10.1% of the time",
    "c2 agree3 ogle": "fails 10.4% of the time on P(up to two), 18.4% with P(right) judged too",
}


def latitude(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))


def crowding(sid):
    """V3's neighbours' share of the default aperture's flux, in percent (NaN without a record)."""
    p = f"asassn/v3/{sid}.json"
    if not os.path.exists(p):
        return np.nan
    j = json.load(open(p, encoding="utf-8")); c = j.get("crowding") or {}
    ap = [a for a in c.get("apertures", []) if a.get("radius_pix") == j.get("default_aperture")] or c.get("apertures", [])
    return float(ap[0]["percent"]) if ap and ap[0].get("percent") is not None else np.nan


def odds3(D, O3):
    """p_two and p_right: step 2's test-star functions, with the frozen per-sky level and cap for `joint`."""
    O = json.load(open("step2/odds-test.json"))
    w, j = (D.route == "witness").to_numpy(), (D.route == "joint").to_numpy()
    two = np.full(len(D), np.nan); two[w] = O3["witness"]
    if j.any():
        sky = np.where(np.abs(D.b.to_numpy(float)) < O3["plane_deg"], "disk", "tess")
        shift = np.array([O3[s]["shift"] for s in sky]); cap = np.array([O3[s]["cap"] for s in sky])
        x = features(D) @ np.array(O["joint"])
        two[j] = np.minimum(expit(x[j] + shift[j]), cap[j])
    return two, two * np.minimum(expit(features1(D) @ np.array(O["share"])), CAP1)


def judged_word(period, known, kind):
    return str(relation(np.array([period]), np.array([known]))[0]) if kind == "tess" else word(period, known, STEP[kind])


def scored(name, O3):
    """A set's answers beside the known periods. Every star must have been through step3_run.py."""
    D = pd.read_parquet(f"step3/run-{name}.parquet"); K = pd.read_parquet(f"step3/{name}.parquet")
    if name == "agree3":
        K["kind"] = K.truth; K["known"] = np.where(K.truth == "ogle", K.ogle_period, K.tess_period)
    else:
        K["kind"] = SETS[name]; K["known"] = K[{"ogle": "ogle_period", "tess": "tess_period", "css": "css_period"}[SETS[name]]]
    if "ogle_id" not in K:
        K["ogle_id"] = None
    gone = ~K.source_id.isin(D.source_id)
    if gone.any():
        sys.exit(f"{gone.sum()} of the {len(K)} stars of {name} have no row in run-{name}.parquet: fetch and run them first")
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec"])
    K = K[["source_id", "g_mag", "known", "kind", "ogle_id"]].merge(T, on="source_id", how="left")
    K["b"] = latitude(K.ra, K.dec)
    D = D.merge(K, on="source_id"); D["set"] = name
    out = D[~D.route.isin(["witness", "joint"])]
    print(f"{name}: {len(D)} stars, {D.route.value_counts().to_dict()}" + (
        f"; without an answer: {int((out.ng.fillna(0) == 0).sum())} with no Gaia readings, {int((out.route == 'error').sum())} errors "
        f"{out.error.dropna().unique().tolist() if 'error' in out else ''}, the rest too few readings" if len(out) else ""))
    D = D[D.route.isin(["witness", "joint"])].reset_index(drop=True)
    for c in ("ztf_period", "word", "a_excess"):
        if c not in D:
            D[c] = np.nan
    D["a3"] = answer3(D)
    D["apart"] = np.where(D.a3, "", np.where(D.ztf_period.isna(), "no ASAS-SN answer", "heavy blend, no yes"))
    D["kind3"] = np.select([D.route == "witness", D.word == "no", D.word == "can't say"],
                           ["", "ASAS-SN answered, Gaia said no", "Gaia couldn't say"], "other")
    D["p_two"], D["p_right"] = odds3(D, O3)
    D["word_"] = [judged_word(p, k, kd) for p, k, kd in zip(D.period, D.known, D.kind)]
    D["two"] = D.word_ != "other"; D["right"] = D.word_ == "right"
    D["crowd"] = [crowding(s) for s in D.source_id]
    return D


def excuses(D):
    """step2_test.mistake on every answer wrong even up to two: whose mistake it is by the frozen rule."""
    W = D[~D.two]
    if not len(W):
        D["theirs"] = False; return D
    G, _ = gaia_for(list(W.source_id)); J = []
    for r in W.itertuples():
        csv = f"asassn/v3/{r.source_id}.csv"
        z = read_asassn(csv)[0] if os.path.exists(csv) else None
        J.append((r.source_id, r.period, r.known, z if z is not None else np.zeros((0, 5)), G.get(int(r.source_id)),
                  curve(r.ogle_id) if r.kind == "ogle" and isinstance(r.ogle_id, str) else None, .005 if r.kind == "tess" else 0.))
    with Pool(6) as p:
        M = pd.DataFrame(p.map(mistake, J, chunksize=2))
    D = D.merge(M, on="source_id", how="left"); D["theirs"] = D.theirs.fillna(False).astype(bool)
    return D


def line(v, q, y, both_ways):
    n = len(v)
    if not n:
        return n, np.nan, np.nan, np.nan, False
    s, f = v[q].mean(), v[y].mean(); e = np.sqrt(np.sum(v[q] * (1 - v[q]))) / n
    d = f - s if both_ways else min(f - s, 0)
    return n, s, f, e, bool(abs(d) > .05 and abs(d) > 2 * e)


def criterion2(C, D, title, both_ways, exact, note=""):
    """Stated and found, over all, for witness and for each third of joint (C: the stars in the count; D: all)."""
    print(f"\n2. {title}: stated and found; fails only beyond 5 points and beyond 2 standard errors" + ("" if both_ways else " below"))
    j = C[C.route == "joint"]; b = pd.Series("witness", C.index)
    if len(j) >= 3:
        b[j.index] = "joint, third " + (pd.qcut(j.p_two.rank(method="first"), 3, labels=False) + 1).astype(str)
    else:
        b[j.index] = "joint"
    worst = False
    for q, y in (("p_two", "two"), ("p_right", "right")):
        judged = q == "p_two" or exact
        for k, v in [("all", C)] + list(C.groupby(b)):
            n, s, f, e, bad = line(v, q, y, both_ways); worst |= bad and judged
            raw = D[D.source_id.isin(v.source_id) | (D.theirs & ((D.route == k) | (k == "all")))]   # as step2_test.verdict: excused stars have no third
            print(f"   {q:8s} {k:15s} n {n:5d}  said {s:.3f}  found {f:.3f}  +/- {e:.3f}   raw {raw[y].mean():.3f}",
                  ("FAILS" if judged else "low, not judged") if bad else "")
    print("   ->", "FAILS" if worst else "HOLDS", "" if exact else "(P(right) shown only)", f"[{note}]" if note else "")
    return not worst


def criterion1(C, D, title, judged=True, note=""):
    w, raw = C[C.route == "witness"], D[D.route == "witness"]
    if not len(w):
        print(f"\n1. {title}: no `witness` answers"); return False
    rate = w.two.mean()
    print(f"\n1. {title}: Gaia's yes, {len(w)} stars, right up to two {rate:.4f} (raw {raw.two.mean() if len(raw) else np.nan:.4f} of {len(raw)}); "
          f"the mark is 0.97:", ("HOLDS" if rate >= .97 else "FAILS") if judged else ("under it" if rate < .97 else "over it"), f"[{note}]" if note else "")
    return rate >= .97


def shown(C):
    f = dict(n=("two", "size"), said=("p_two", "mean"), two=("two", "mean"), said_right=("p_right", "mean"), right=("right", "mean"))
    J = C[C.route == "joint"]
    for t, k, X in (("crowding (%)", lambda X: [pd.cut(X.crowd, [-1, 20, 50, 101], labels=["<20", "20-50", ">50"]), "route"], C),
                    ("a_excess (mag)", lambda X: [pd.cut(pd.to_numeric(X.a_excess, errors="coerce"), [-np.inf, -.1, .3, .75, 1.5, np.inf]), "route"], C),
                    ("joint's kinds", lambda X: ["set", "kind3"], J),
                    ("period found", lambda X: [pd.cut(X.period, [0, .5, 1, 2, 5, 10, 20, 60, 1e4]), "route"], C),
                    ("G", lambda X: pd.cut(X.g_mag, [0, 10, 11, 12.5, 14, 15, 16, 17, 21], right=False), C),
                    ("set", lambda X: ["set", "route"], C)):
        if len(X):
            print(f"\nshown: by {t}\n" + X.groupby(k(X), observed=True).agg(**f).round(3).to_string())


def apart(A, D):
    """The answered stars that aren't 3a's (their withdrawn answers, raw), and the `witness` answers at an ASAS-SN period
    of 20 d or more (counted in, printed apart)."""
    print("\nnot 3a's answers, listed apart (withdrawn: Gaia's alone or a heavy blend's; part 5's):")
    if len(A):
        print(A.groupby(["set", "apart"]).agg(n=("two", "size"), said=("p_two", "mean"), two=("two", "mean")).round(3).to_string())
        print(A[["source_id", "set", "apart", "g_mag", "a_excess", "nz", "route", "period", "known", "word_", "p_two"]].round(4).to_string(index=False))
    else:
        print("   none")
    L = D[(D.route == "witness") & (D.ztf_period >= 20)]
    print(f"\n`witness` answers at an ASAS-SN period of 20 d or more (step 2's limit lifted): {len(L)}")
    if len(L):
        print(L.groupby("set").agg(n=("two", "size"), raw_two=("two", "mean"), theirs=("theirs", "sum")).round(3).to_string())
        print(L[["source_id", "set", "ztf_period", "period", "known", "word_", "theirs"]].round(4).to_string(index=False))


def main():
    names = sys.argv[1:]
    if not names or any(n not in SETS for n in names):
        sys.exit(__doc__)
    dev = all(n.startswith("dev_") for n in names)
    if os.path.exists("step3/odds.json"):
        O3 = json.load(open("step3/odds.json"))
    elif dev:
        O3 = CARRIED; print("development sets with step 2's odds carried (no step3/odds.json yet): no verdict counts")
    else:
        sys.exit("no step3/odds.json: the odds are frozen before any test is scored")
    S = pd.concat([scored(n, O3) for n in names], ignore_index=True)
    A = S[~S.a3].reset_index(drop=True)
    D = excuses(S[S.a3].reset_index(drop=True))          # everything computed before any rate is printed
    D.to_parquet(f"step3/scored-{'-'.join(names)}.parquet", index=False)
    A.to_parquet(f"step3/scored-{'-'.join(names)}-apart.parquet", index=False)
    print(f"\n3a's answers {len(D)}, answered but not 3a's {len(A)}")
    print("wrong even up to two:", int((~D.two).sum()), "; the other survey's mistakes by the rule:",
          D[D.theirs].groupby(["set", "route", "why"]).size().to_dict())
    L = D[~D.two & (D.theirs | (D.p_two > .8))].sort_values(["theirs", "p_two"], ascending=False)
    cols = ["source_id", "set", "ogle_id", "g_mag", "crowd", "a_excess", "route", "period", "known", "p_two", "own", "own_n", "ztf", "said", "theirs", "why"]
    if len(L):
        print(L[[c for c in cols if c in L]].round(3).to_string(index=False))
    apart(A, D)
    C = D[~D.theirs]
    if set(names) == {"test3", "tess3"}:
        print("\n======== THE TEST: three verdicts ========")
        criterion1(C, D, "test3 and tess3 pooled (THE TEST, 1 of 3)", note=FALSE["c1 pooled"])
        criterion2(C[C.set == "test3"], D[D.set == "test3"], "test3, OGLE's southern disk (THE TEST, 2 of 3)", True, True, note=FALSE["c2 test3"])
        criterion2(C[C.set == "tess3"], D[D.set == "tess3"], "tess3, TESS in 3a's own sky (THE TEST, 3 of 3)", False, False, note=FALSE["c2 tess3"])
        print("\n======== shown beside the test ========")
        B, Bd = C[(C.set == "tess3") & (C.g_mag < 12.5)], D[(D.set == "tess3") & (D.g_mag < 12.5)]
        criterion1(B, Bd, "tess3's bright line, G < 12.5, on its own (shown)", judged=False, note=FALSE["c1 bright"])
        criterion2(B, Bd, "tess3's bright line, G < 12.5, on its own (shown)", False, False, note=FALSE["c2 bright"])
    elif names == ["agree3"]:
        criterion1(C, D, "agree3 (shown)", judged=False, note=FALSE["c1 agree3"])
        criterion2(C, D, "agree3, all of it: its own verdict (shown; P(right) against OGLE's part below)", False, False, note=FALSE["c2 agree3"])
        criterion2(C[C.kind == "ogle"], D[D.kind == "ogle"], "agree3's OGLE stars, P(right) judged (shown)", False, True, note=FALSE["c2 agree3 ogle"])
    elif names == ["css3"]:
        U, Ud = C[C.g_mag < 16], D[D.g_mag < 16]
        criterion1(U, Ud, "css3 under G 16 (shown)", judged=False, note=FALSE["c1 css3"])
        criterion2(U, Ud, "css3 under G 16 (Catalina; shown)", False, False, note=FALSE["c2 css3"])
    else:
        for n in names:
            criterion1(C[C.set == n], D[D.set == n], f"{n} (shown)", judged=False)
            criterion2(C[C.set == n], D[D.set == n], f"{n} (shown)", SETS.get(n) in JUDGED_BOTH_WAYS, SETS.get(n) == "ogle")
    shown(C)


if __name__ == "__main__":
    main()
