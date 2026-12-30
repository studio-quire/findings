"""Step 3a's answers and odds as published (design-step3.md > "The tests read, with both reviews"): the frozen path's rows,
with the changes made after the test and said so:
  - 3a's answers are step3_run.answer3's rows, less `joint` answers on under 200 ASAS-SN visits (part 5's, as Gaia's
    nearly alone);
  - `witness` keeps 0.98, and P(right) by step 2's share term;
  - `joint` at the 0.97 cap keeps both odds; below it P(up to two) stays step 2's and P(right) is P(up to two) times
    8/17, the share exactly right of the test stars outside the bulge right up to two below the cap;
  - `agrees`: whether a `joint` answer is ASAS-SN's own period, its half or its double, within 0.5% (shown, not used).

  runs/venv-sky/Scripts/python.exe -I sky/step3_table.py check    the rules on the scored test rows (in sample)
  runs/venv-sky/Scripts/python.exe -I sky/step3_table.py solve    runs/sky/step3/table.parquet from run-solve3a.parquet

Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-28, after the tests."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step3_run import answer3
from step2_run import odds, CAP2

MIN_JOINT_VISITS = 200
RIGHT_BELOW_CAP = 8 / 17
JOINT_CAP = .97


def agrees(D):
    r = (D.period / D.ztf_period).to_numpy(float)
    return (np.abs(r - 1) < .005) | (np.abs(r - .5) < .0025) | (np.abs(r - 2) < .01)


def published(D):
    """D's rows with `a3` (a 3a answer), `apart` (why not), `p_two`, `p_right` (the published odds) and `agrees`."""
    D = D.copy()
    for c in ("ztf_period", "word", "a_excess", "nz"):
        if c not in D:
            D[c] = np.nan
    a3 = answer3(D)
    few = (D.route == "joint").to_numpy() & (pd.to_numeric(D.nz, errors="coerce").fillna(0) < MIN_JOINT_VISITS).to_numpy()
    heavy = (pd.to_numeric(D.a_excess, errors="coerce") > 1.5).to_numpy()
    D["apart"] = np.select([~D.route.isin(["witness", "joint"]).to_numpy(), a3 & few, ~a3 & D.ztf_period.isna().to_numpy(), ~a3 & heavy],
                           ["no answer", "joint on under 200 visits", "no ASAS-SN answer", "heavy blend, no yes"], "")
    D["a3"] = a3 & ~few
    ok = D.a3.to_numpy()
    two, right = np.full(len(D), np.nan), np.full(len(D), np.nan)
    if ok.any():
        two[ok], right[ok] = odds(D[ok], json.load(open("step2/odds-test.json")))
    below = ok & (D.route == "joint").to_numpy() & (two < JOINT_CAP - 1e-9)
    right[below] = two[below] * RIGHT_BELOW_CAP
    D["p_two"], D["p_right"] = two, right
    D["agrees"] = np.where((D.route == "joint").to_numpy() & D.ztf_period.notna().to_numpy(), agrees(D), False)
    return D


def check():
    T = pd.concat([pd.read_parquet(f"step3/scored-{n}.parquet").assign(src=n) for n in ("test3-tess3", "agree3", "css3")]
                  + [pd.read_parquet(f"step3/scored-{n}-apart.parquet").assign(src=n) for n in ("test3-tess3", "agree3", "css3")],
                  ignore_index=True)
    T = T[(T.set != "css3") | (T.g_mag < 16)].drop_duplicates(["source_id", "set"])
    P = published(T.drop(columns=["p_two", "p_right", "a3", "apart"], errors="ignore"))
    A = P[P.a3]
    print("test stars outside the bulge (css3 under G 16):", len(P), "rows;", int(P.a3.sum()), "3a answers;",
          P[~P.a3].apart.value_counts().to_dict())
    f = dict(n=("two", "size"), said_two=("p_two", "mean"), two=("two", "mean"), said_right=("p_right", "mean"), right=("right", "mean"))
    g = np.where(A.route == "witness", "witness", np.where(A.p_two >= JOINT_CAP - 1e-9, "joint at the cap", "joint below it"))
    print("in sample (the joint rows are where the odds were taken from):\n" + A.groupby(g).agg(**f).round(3).to_string())
    print("\njoint by agreement with ASAS-SN's own period:\n" + A[A.route == "joint"].groupby("agrees").agg(**f).round(3).to_string())


def solve():
    D = published(pd.read_parquet("step3/run-solve3a.parquet").drop(columns=["p_two", "p_right"], errors="ignore"))
    D.to_parquet("step3/table.parquet", index=False)
    print("step3/table.parquet:", len(D), "stars;", int(D.a3.sum()), "3a answers",
          D[D.a3].route.value_counts().to_dict(), "; apart:", D[~D.a3].apart.value_counts().to_dict())
    A = D[D.a3]
    print("p_two over 0.9:", int((A.p_two > .9).sum()), "; mean p_two by route:", A.groupby("route").p_two.mean().round(3).to_dict())


if __name__ == "__main__":
    {"check": check, "solve": solve}[sys.argv[1]]()
