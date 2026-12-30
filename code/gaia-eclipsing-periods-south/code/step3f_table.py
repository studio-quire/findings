"""3a-flux's answers and odds as published (design-step3f.md > "What each star gets", "The odds", and "The tests read,
with both reviews" for the one rule added after the test). step3_table.py is the pattern; the rules are the frozen
scorer's (step3f_test.scored), read from runs/sky/step3f/rules.json:
  - the answers are rule (ii): every `witness` answer, and a `joint` answer where it agrees with ASAS-SN's own period up
    to two (step2_test.word with step 0, a quarter cycle over 1,900 days: the scorer's test, not 3a's 0.5% `agrees`,
    which 3a's table shows and doesn't use) on a star that isn't a heavy blend (`a_excess` over 1.5);
  - after the test (12-30, chosen on one star and said so): a `witness` answer is set apart where the star is a heavy
    blend (`a_excess` over 1.5) and Gaia's yes is weak (`corr` under 0.5);
  - P(up to two) 0.98 for `witness`, 0.97 for agreeing `joint`; P(right) that times step 2's share function
    (`odds-test.json`, with rules.json's shifts, both 0), at most half of P(up to two) for one dip a cycle
    (step3f_dev.one_dip, from the run's own columns: the frozen scorer's);
  - every other row is set apart, `apart` saying why, and gets no period in the public table.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_table.py check    the rules on the scored test rows, row by row
  runs/venv-sky/Scripts/python.exe -I sky/step3f_table.py solve    runs/sky/step3f/table.parquet from run-solve3f.parquet

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-30, after the test."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_run import features1, expit, CAP1
from step2_test import word
from step3f_dev import one_dip

BLEND = 1.5
WEAK_YES = .5
TWO = ("right", "half", "double")
TESTS = ("test3f", "north3f")
SHOWN = ("bulge3f", "agree3f", "css3f")


def published(D, after_test=True):
    """D's rows (a run's columns) with `kindf` (the scorer's kinds), `a3f` (a 3a-flux answer), `apart` (why not),
    `p_two`, `p_right` and `agrees`. after_test=False gives the frozen scorer's answers, for the check."""
    R = json.load(open("step3f/rules.json"))
    assert R["answers"] == "ii" and not R["wide"], R
    D = D.copy()
    for c in ("ztf_period", "a_excess", "corr"):
        D[c] = pd.to_numeric(D[c], errors="coerce") if c in D else np.nan
    p, z = D.period.to_numpy(float), D.ztf_period.to_numpy(float)
    D["agrees"] = [bool(np.isfinite(a) and np.isfinite(b) and word(a, b, 0.) in TWO) for a, b in zip(p, z)]
    heavy = (D.a_excess > BLEND).to_numpy()
    w, j = (D.route == "witness").to_numpy(), (D.route == "joint").to_numpy()
    D["kindf"] = np.select([w, j & D.agrees & ~heavy, j & D.agrees & heavy, j], ["witness", "joint agreeing", "joint agreeing, heavy blend",
                                                                                "joint differing"], "none")
    weak = w & heavy & (D["corr"] < WEAK_YES).to_numpy() if after_test else np.zeros(len(D), bool)
    D["a3f"] = (w & ~weak) | (D.kindf == "joint agreeing").to_numpy()
    D["apart"] = np.select([~(w | j), weak, j & np.isnan(z), (D.kindf == "joint differing").to_numpy(), (D.kindf == "joint agreeing, heavy blend").to_numpy()],
                           ["no answer", "heavy blend, weak yes", "no ASAS-SN answer", "not ASAS-SN's period", "heavy blend, no yes"], "")
    ok = D.a3f.to_numpy()
    two, right = np.full(len(D), np.nan), np.full(len(D), np.nan)
    two[ok & w] = R["witness_p_two"]; two[ok & j] = R["joint_p_two"]
    if ok.any():
        shift = np.where(w, R["share_shift"]["witness"], R["share_shift"]["joint"])[ok]
        share = np.array(json.load(open("step2/odds-test.json"))["share"])
        right[ok] = two[ok] * np.minimum(expit(features1(D[ok]) @ share + shift), CAP1)
        od = ok & one_dip(D)
        right[od] = np.minimum(right[od], two[od] / 2)
    D["p_two"], D["p_right"] = two, right
    D["one_dip"] = one_dip(D)
    return D


def check():
    """The frozen rules (after_test=False) against the scorer's rows, row by row, then the test's numbers with and
    without the after-test rule."""
    out, fails = [], 0
    for names in (TESTS,) + tuple((n,) for n in SHOWN):
        tag = "-".join(names)
        S = pd.concat([pd.read_parquet(f"step3f/scored-{tag}.parquet").assign(_ans=True),
                       pd.read_parquet(f"step3f/scored-{tag}-apart.parquet").assign(_ans=False)], ignore_index=True)
        for n in names:
            D = pd.read_parquet(f"step3f/run-{n}.parquet").assign(set=n)
            P = published(D, after_test=False); Q = published(D)
            P = P[P.route.isin(["witness", "joint"])]
            M = P.merge(S[S.set == n][["source_id", "set", "_ans", "kindf", "p_two", "p_right", "two", "right", "theirs", "why"]],
                        on=["source_id", "set"], how="outer", suffixes=("", "_s"), indicator=True)
            bad = (M._merge != "both").sum()
            bad += (M.a3f != M._ans).sum() + (M.kindf != M.kindf_s).sum()
            close = lambda a, b: np.where(np.isnan(a) & np.isnan(b), True, np.abs(a - b) < 1e-12)
            m = M.a3f.to_numpy(bool)
            bad += (~close(M.p_two.to_numpy(float)[m], M.p_two_s.to_numpy(float)[m])).sum()
            bad += (~close(M.p_right.to_numpy(float)[m], M.p_right_s.to_numpy(float)[m])).sum()
            fails += bad
            print(f"{n}: {len(P)} rows with a route, {int(P.a3f.sum())} answers ({P[P.a3f].kindf.value_counts().to_dict()});"
                  f" against the scorer: {'same, row by row' if not bad else f'{bad} DIFFER'}")
            moved = Q[Q.route.isin(['witness', 'joint']) & (Q.a3f != P.reindex(Q.index).a3f.fillna(False))]
            for r in moved.itertuples():
                print(f"   after the test, set apart: {r.source_id} ({r.apart}; a_excess {r.a_excess:.3f}, corr {r.corr:.3f}, period {r.period:.4f})")
            out.append(M.assign(after=M.source_id.isin(Q[Q.a3f].source_id)))
    M = pd.concat(out, ignore_index=True); A = M[M._ans.astype(bool)]
    W = A[A.kindf == "witness"]; Wt = W[W.set.isin(TESTS)]; J = A[(A.kindf == "joint agreeing") & A.set.isin(TESTS)]
    print("\nTHE TEST, recomputed from these rows (the scorer's truths and excuses):")
    for label, V in (("as frozen", Wt), ("with the after-test rule", Wt[Wt.after])):
        own = V.theirs.astype(bool) & (V.why == "own readings"); J1 = V[~own]
        print(f"  {label}: criterion 1 {int(J1.two.sum())} of {len(J1)} ({J1.two.mean():.4f}); raw {int(V.two.sum())} of {len(V)}"
              f" ({V.two.mean():.4f}); both parts' excuses {V[~V.theirs.astype(bool)].two.mean():.4f};"
              f" criterion 2 on test3f said {V[V.set == 'test3f'].p_right.mean():.3f} found {V[V.set == 'test3f'].right.mean():.3f}"
              f" ({int((V.set == 'test3f').sum())})")
    print(f"  agreeing joint: {int(J.two.sum())} of {len(J)} up to two; P(right) on test3f said {J[J.set == 'test3f'].p_right.mean():.3f}"
          f" found {J[J.set == 'test3f'].right.mean():.3f} ({int((J.set == 'test3f').sum())})")
    print("\nall rows as the scorer's" if not fails else f"\n{fails} DIFFERENCES: look before using the table")
    return fails


def solve():
    D = published(pd.read_parquet("step3f/run-solve3f.parquet"))
    ids = [int(l) for l in open("step3f/solve3f.ids") if l.strip()]
    missing = sorted(set(ids) - set(D.source_id))
    if missing:
        sys.exit(f"{len(missing)} of solve3f's {len(ids)} stars have no row in run-solve3f.parquet: no table")
    D.to_parquet("step3f/table.parquet", index=False)
    A = D[D.a3f]
    print("step3f/table.parquet:", len(D), "stars;", len(A), "3a-flux answers", A.kindf.value_counts().to_dict(),
          "; apart:", D[~D.a3f].apart.value_counts().to_dict())
    print("of those with a curve (a_kept over 0):", f"{len(A)} of {int((D.a_kept.fillna(0) > 0).sum())}",
          f"({len(A) / max((D.a_kept.fillna(0) > 0).sum(), 1):.2f});", "of all:", f"{len(A) / len(D):.2f}")
    print("p_right over 0.9:", int((A.p_right > .9).sum()), "; mean p_right by kind:", A.groupby("kindf").p_right.mean().round(3).to_dict(),
          "; one dip a cycle:", int(A.one_dip.sum()))


if __name__ == "__main__":
    r = {"check": check, "solve": solve}[sys.argv[1]]()
    sys.exit(1 if r else 0)
