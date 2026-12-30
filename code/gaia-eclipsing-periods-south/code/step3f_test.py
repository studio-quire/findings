"""3a-flux's tests (design-step3f.md, draft 3 > The tests), each scored once after the freeze (step3f-frozen.sha256), on
stars nobody searched while 3a-flux was made. Written 2026-12-30 before the development run had a row; the rules that
development decides (answers (ii) or (iii), the odds' levels, the wide settle) are read from runs/sky/step3f/rules.json,
written and fingerprinted at the freeze, and the false-failure rates from step3f/sim.json, simulated then.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_test.py test3f north3f    THE TEST: criteria (1)-(3) below
  runs/venv-sky/Scripts/python.exe -I sky/step3f_test.py bulge3f | agree3f | css3f    shown
  runs/venv-sky/Scripts/python.exe -I sky/step3f_test.py dev_disk_f north3f_dev ...   development sets: a check that this runs
  (from the repo root) -> runs/sky/step3f/scored-NAMES.parquet (the answers), scored-NAMES-apart.parquet (the rest)

Answers: every `witness` answer; under rule (ii) also `joint` answers that agree with ASAS-SN's own period up to two on a
star that isn't a heavy blend (a_excess over 1.5). The rest are listed apart with how their withdrawn answers fared.
Truths: OGLE's period (test3f, bulge3f, agree3f; word() to a quarter cycle over 1,900 days), ZTF's own period for north3f
(the set's `ztf_period`, renamed `known` before any merge, so it can't meet the run's `ztf_period`, ASAS-SN's own), and
Catalina's for css3f. Wrong means not the known period, its half or its double.
Criteria: (1) `witness` right up to two at least 0.97, test3f and north3f pooled, judged on the rate with only part (a)
of step 2's excuse rule (step2_test.mistake: OGLE's own readings, 40 or more, preferring the found period to the listed
one, its half and its double by over 50; such a star leaves the count) (draft 4, after development, Fable's check of it);
the raw rate and the rate with part (b) too printed beside; no excuse on north3f (ZTF's own margin is 100 or more by
construction). (2) `witness` P(right) on test3f, stated against found, over
all and in thirds by stated odds with ties kept together, failing past 5 points and 2 standard errors (an exact
binomial under 20 stars). (3) Under (ii), agreeing `joint`: P(up to two) on test3f and north3f pooled, P(right) on
test3f, on a shortfall only. Everything is computed (excuses included) before any rate is printed. A test isn't scored
on part of a set, and isn't rerun, whatever it says. Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_run import features1, expit, CAP1
from step2_test import word, mistake
from step2_known import rel
from ogle_fold import curve
from asassn_flux import read as read_flux
from step3_run import gaia_for
from step3f_dev import one_dip, own_sn, crowding, latitude

SETS = {"test3f": "ogle", "north3f": "ztf", "bulge3f": "ogle", "agree3f": "ogle", "css3f": "css",
        "dev_disk_f": "ogle", "north3f_dev": "ztf", "dev_bulge_f": "ogle", "dev_css_f": "css"}
TRUTH = {"ogle": "ogle_period", "ztf": "ztf_period", "css": "css_period"}
STEP = {"ogle": 1e-7, "ztf": 1e-7, "css": 1e-6}
BLEND = 1.5
TWO = ["right", "half", "double"]


def rules():
    p = "step3f/rules.json"
    if os.path.exists(p):
        return json.load(open(p)), True
    return dict(answers="ii", witness_p_two=.98, joint_p_two=.97, share_shift=dict(witness=0., joint=0.), wide=False), False


def scored(name, R):
    D = pd.read_parquet(f"step3f/run-{name}.parquet"); K = pd.read_parquet(f"step3f/{name}.parquet")
    kind = SETS[name]; K = K.drop(columns=["known"], errors="ignore").rename(columns={TRUTH[kind]: "known"})   # the OGLE sets carry
                                                         # step 1's boolean `known`, which would clash (Fable's look at development)
    K["ogle_id"] = K.ogle_id if "ogle_id" in K else None
    gone = ~K.source_id.isin(D.source_id)
    if gone.any():
        sys.exit(f"{gone.sum()} of the {len(K)} stars of {name} have no row in run-{name}.parquet: fetch and run them first")
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec"])
    K = K[["source_id", "g_mag", "known", "ogle_id"]].merge(T, on="source_id", how="left")
    K["b"] = np.abs(latitude(K.ra, K.dec)); K["kind"] = kind
    D = D.merge(K, on="source_id"); D["set"] = name
    if R.get("wide") and os.path.exists(f"step3f/wide-{name}.parquet"):
        W = pd.read_parquet(f"step3f/wide-{name}.parquet")[["source_id", "wide_period"]]; D = D.merge(W, on="source_id", how="left")
        w = (D.route == "witness") & D.wide_period.notna(); D.loc[w, "period"] = D.loc[w, "wide_period"]
    print(f"{name}: {len(D)} stars, {D.route.value_counts().to_dict()}")
    for c in ("ztf_period", "a_excess", "word"):
        if c not in D:
            D[c] = np.nan
    D["a_excess"] = pd.to_numeric(D.a_excess, errors="coerce")
    agrees = np.array([word(p, z, 0.) in TWO if np.isfinite(p) and np.isfinite(z) else False for p, z in zip(D.period, D.ztf_period)])
    heavy = (D.a_excess > BLEND).to_numpy()
    D["kindf"] = np.select([D.route == "witness", (D.route == "joint") & agrees & ~heavy, (D.route == "joint") & agrees & heavy,
                            D.route == "joint"], ["witness", "joint agreeing", "joint agreeing, heavy blend", "joint differing"], "none")
    D["answer"] = (D.kindf == "witness") | ((D.kindf == "joint agreeing") & (R["answers"] == "ii"))
    D = D[D.route.isin(["witness", "joint"])].reset_index(drop=True)
    w = (D.kindf == "witness").to_numpy(); j = (D.kindf == "joint agreeing").to_numpy()
    D["p_two"] = np.where(w, R["witness_p_two"], np.where(j, R["joint_p_two"], np.nan))
    shift = np.where(w, R["share_shift"]["witness"], R["share_shift"]["joint"])
    D["p_right"] = D.p_two * np.minimum(expit(features1(D) @ np.array(json.load(open("step2/odds-test.json"))["share"]) + shift), CAP1)
    od = one_dip(D); D.loc[od, "p_right"] = np.minimum(D.p_right, D.p_two / 2)[od]
    D["word_"] = [word(p, k, STEP[kind]) for p, k in zip(D.period, D.known)]
    D["detail"] = [rel(1 / p, k) if np.isfinite(p) and np.isfinite(k) else "" for p, k in zip(D.period, D.known)]
    D["two"] = D.word_.isin(TWO); D["right"] = D.word_ == "right"
    D["crowd"] = [crowding(s) for s in D.source_id]; D["own_sn"] = [own_sn(s, e) for s, e in zip(D.source_id, D.a_excess)]
    return D


def excuses(D):
    """step2_test.mistake on every OGLE- or Catalina-judged answer wrong even up to two, ASAS-SN through the flux reader."""
    D["theirs"] = False; D["why"] = ""
    W = D[~D.two & D.kind.isin(["ogle", "css"])]
    if not len(W):
        return D
    G, _ = gaia_for(list(W.source_id)); J = []
    for r in W.itertuples():
        csv = f"asassn/v3/{r.source_id}.csv"
        z = read_flux(csv)[0] if os.path.exists(csv) else None
        J.append((r.source_id, r.period, r.known, z if z is not None else np.zeros((0, 5)), G.get(int(r.source_id)),
                  curve(r.ogle_id) if r.kind == "ogle" and isinstance(r.ogle_id, str) else None, 0.))
    with Pool(6) as p:
        M = pd.DataFrame(p.map(mistake, J, chunksize=2))
    D = D.drop(columns=["theirs", "why"]).merge(M, on="source_id", how="left")
    D["theirs"] = D.theirs.fillna(False).astype(bool); D["why"] = D.why.fillna("")
    return D


def thirds(v, said, found, both_ways=True):
    """Stated against found, over all and in thirds by stated odds (ties kept together); off past 5 points and 2 standard
    errors, or by an exact binomial (two-sided 0.0455) under 20 stars. -> list of (label, n, said, found, off)."""
    out = []
    def judge(u, label):
        m = len(u)
        if not m:
            return
        s, f, k = u[said].mean(), u[found].mean(), int(u[found].sum()); d = f - s if both_ways else min(f - s, 0)
        if m < 20:
            p = 2 * min(binom.cdf(k, m, s), 1 - binom.cdf(k - 1, m, s)); off = abs(d) > .05 and p < .0455
        else:
            off = abs(d) > .05 and abs(d) > 2 * np.sqrt(s * (1 - s) / m)
        out.append((label, m, s, f, bool(off)))
    judge(v, "all")
    v = v.sort_values(said); n = len(v)
    if n >= 3:
        cuts = sorted(set(v[said].iloc[int(n * k / 3)] for k in (1, 2)))
        g = np.digitize(v[said].to_numpy(), cuts)
        for x in sorted(set(g)):
            judge(v[g == x], f"third {x + 1}")
    return out


def report(title, rows, judged, note=""):
    bad = False
    for label, m, s, f, off in rows:
        print(f"   {label:9s} n {m:4d}  said {s:.3f}  found {f:.3f}", ("FAILS" if judged else "off, shown") if off else "")
        bad |= off
    print("   ->", ("FAILS" if bad else "HOLDS") if judged else "shown", f"[{note}]" if note else "")
    return not bad


def main():
    names = sys.argv[1:]
    if not names or any(n not in SETS for n in names):
        sys.exit(__doc__)
    R, frozen = rules()
    dev = all(n.startswith("dev_") or n.endswith("_dev") for n in names)
    if not frozen and not dev:
        sys.exit("no step3f/rules.json: the rules are frozen before any test is scored")
    sim = json.load(open("step3f/sim.json")) if os.path.exists("step3f/sim.json") else {}
    S = pd.concat([scored(n, R) for n in names], ignore_index=True)
    A = S[~S.answer].reset_index(drop=True)
    D = excuses(S[S.answer].reset_index(drop=True))          # everything computed before any rate is printed
    D.to_parquet(f"step3f/scored-{'-'.join(names)}.parquet", index=False)
    A.to_parquet(f"step3f/scored-{'-'.join(names)}-apart.parquet", index=False)
    print(f"\nrules: {R}" + ("" if frozen else " (not frozen: a development check)"))
    print(f"answers {len(D)} ({D.kindf.value_counts().to_dict()}); answered but set apart {len(A)} ({A.kindf.value_counts().to_dict()})")
    bad = D[~D.two]
    print(f"\nwrong even up to two: {len(bad)}; excused by step 2's rule (test3f and the shown OGLE/Catalina sets only): {int(D.theirs.sum())}")
    if len(bad):
        print(bad[["set", "source_id", "g_mag", "kindf", "period", "known", "detail", "ztf_period", "word", "a_excess", "crowd", "own_sn", "b", "theirs", "why"]]
              .round(4).to_string(index=False))
    print("\nset apart (withdrawn answers, raw):")
    print(A.groupby(["set", "kindf"]).agg(n=("two", "size"), two=("two", "mean")).round(3).to_string() if len(A) else "   none")
    W = D[D.kindf == "witness"]; J = D[D.kindf == "joint agreeing"]
    if set(names) == {"test3f", "north3f"}:
        print("\n======== THE TEST ========")
        raw = W.two.mean(); own = W.theirs & (W.why == "own readings"); J1 = W[~own]; judged = J1.two.mean(); both = W[~W.theirs].two.mean()
        print(f"\n1. `witness`, test3f and north3f pooled (draft 4, rule (C)): judged on the rate with only part (a)'s excuses"
              f" (OGLE's own readings prefer the found period by over 50; the excused star leaves the count): {judged:.4f} of"
              f" {len(J1)}; the mark is 0.97:", "HOLDS" if judged >= .97 else "FAILS", f"[{sim.get('c1', '')}]")
        print(f"   beside it: raw {raw:.4f} of {len(W)} (test3f {W[W.set == 'test3f'].two.mean():.4f} of {int((W.set == 'test3f').sum())},"
              f" north3f {W[W.set == 'north3f'].two.mean():.4f} of {int((W.set == 'north3f').sum())}); with both parts' excuses {both:.4f}")
        X = W[W.theirs]
        if len(X):
            print("   excused stars (part (a) = 'own readings' counts; 'both telescopes' is part (b), printed only):")
            print(X.assign(ratio=X.period / X.known)[["set", "source_id", "period", "known", "ratio", "why", "own", "own_n", "said"]].round(4).to_string(index=False))
        print("\n2. `witness` P(right) on test3f, both ways:")
        report("c2", thirds(W[W.set == "test3f"], "p_right", "right"), True, sim.get("c2", ""))
        if R["answers"] == "ii":
            print("\n3. agreeing `joint`, on a shortfall only: P(up to two), test3f and north3f pooled")
            report("c3a", thirds(J, "p_two", "two", both_ways=False), True, sim.get("c3a", ""))
            print("   P(right), test3f")
            report("c3b", thirds(J[J.set == "test3f"], "p_right", "right", both_ways=False), True, sim.get("c3b", ""))
        print("\n======== shown beside the test ========")
        print("north3f's P(right), by ZTF's exact choice (itself about 0.9):"); report("", thirds(W[W.set == "north3f"], "p_right", "right"), False)
    else:
        for n in names:
            v = W[W.set == n]
            print(f"\n{n} (shown): `witness` {len(v)}, right up to two raw {v.two.mean() if len(v) else np.nan:.4f};"
                  f" agreeing joint {int((J.set == n).sum())}, right {J[J.set == n].two.mean() if (J.set == n).any() else np.nan:.4f}")
            if len(v):
                report("P(right)", thirds(v, "p_right", "right"), False)
    f = dict(n=("two", "size"), two=("two", "mean"), said_right=("p_right", "mean"), right=("right", "mean"))
    for t, col, bins in (("crowding (%)", "crowd", [-1, 20, 50, 101]), ("a_excess", "a_excess", [-9, .3, .75, 1.5, 9]),
                         ("own S/N a visit", "own_sn", [0, 2.7, 4, 5.5, 7, 999]), ("|b|", "b", [0, 5, 10, 20, 91]),
                         ("G", "g_mag", [16, 16.5, 17.01]), ("period found", "period", [0, .5, 1, 2, 5, 10, 20, 60, 1e4])):
        print(f"\nshown: by {t}\n" + D.groupby([pd.cut(D[col], bins), "set", "kindf"], observed=True).agg(**f).round(3).to_string())
    L = D[(D.kindf == "witness") & (D.ztf_period >= 20)]
    print(f"\n`witness` answers at an ASAS-SN period of 20 d or more (3a's limit lifted): {len(L)}, right up to two raw {L.two.mean() if len(L) else np.nan:.3f}")


if __name__ == "__main__":
    main()
