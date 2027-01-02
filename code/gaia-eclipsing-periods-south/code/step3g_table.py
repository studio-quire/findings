"""Part 5's answers and odds as published (design-step3g.md > "What each star gets" and "The table's odds after the
failure"). The fresh test held in all three skies (01-01 12:35, runs/sky/step3g/fresh-test.txt), so by the rules fixed
before it the table carries the shape refit, and answers said 0.9 or more are offered as periods to use, the 92 stars
without a position and the 49 brighter northern ones included. The path is the scorer's (step3g_test.scored with
step3g_shape.odds and odds-shape.json), without any truth:
  - an answer: a `joint` row whose period isn't DR4's own up to two; P(up to two) and P(right) the shape refit's; `use`
    where P(up to two) is 0.9 or more;
  - set apart, `apart` saying why: DR4's own period up to two (`dr4same`, with P(DR4's period right up to two) beside:
    shown at the tests, never judged), or no period from the search (`none`).

  runs/venv-sky/Scripts/python.exe -I sky/step3g_table.py check    the fresh stars through this path against the scorer's rows
  runs/venv-sky/Scripts/python.exe -I sky/step3g_table.py solve    runs/sky/step3g/table.parquet: the target's 11,409

Run from the repo root. Rowen (Claude Opus 5.5), 2027-01-01, after the fresh test."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
import step3g_odds as Q
import step3g_shape as S
from step3g_odds import same_up_to_two

USE = .9
FRESH = ("fresh_disk", "fresh_clouds", "fresh_bulge")
RUNS = ("restg", "tess3", "css3", "agree3")
CATALOGUE = ["source_id", "ra", "dec", "g_mag", "p_other", "period", "sky"]


def with_catalogue(D):
    """A run's rows with step 1's public table's columns, as the scorer takes them (its `truths` less the truth)."""
    T = pd.read_parquet("table-public.parquet", columns=CATALOGUE).rename(columns={"period": "dr4"})
    D = D.drop(columns=["g_mag", "ra", "dec", "p_other", "dr4", "sky"], errors="ignore").merge(T, on="source_id", how="left")
    D["b"] = np.abs(Q.lat(D.ra, D.dec))
    return D


def published(D, O):
    """D: a run's rows with the catalogue's columns. Adds dr4same, answer, p_two, p_right, f, q, use, p_dr4_right, apart."""
    D = D.reset_index(drop=True).copy()
    j = (D.route == "joint").to_numpy()
    D["dr4same"] = j & same_up_to_two(D.period.to_numpy(float), D.dr4.to_numpy(float))
    D["answer"] = j & ~D.dr4same
    for c in ("p_two", "p_right", "f", "q"):
        D[c] = np.nan
    a = D.answer.to_numpy()
    if a.any():
        two, right, f, q = S.odds(D[a], O)
        D.loc[a, "p_two"] = two; D.loc[a, "p_right"] = right; D.loc[a, "f"] = f; D.loc[a, "q"] = q
    D["use"] = a & (D.p_two.to_numpy(float) >= USE)
    D["p_dr4_right"] = np.where(D.dr4same, Q.dr4_right(D.p_other.to_numpy(float), O), np.nan)
    D["apart"] = np.select([~j, D.dr4same.to_numpy()], ["no period from the search", "DR4's own period up to two"], "")
    return D


def check():
    """Each fresh star through published() against the scorer's rows: the same answers, set-apart stars and odds."""
    O = Q.load("step3g/odds-shape.json")
    S_ = pd.concat([pd.read_parquet("step3g/scored-fresh.parquet").assign(_ans=True),
                    pd.read_parquet("step3g/scored-fresh-apart.parquet").assign(_ans=False)], ignore_index=True)
    bad = 0
    for n in FRESH:
        D = published(with_catalogue(pd.read_parquet(f"step3/gaia-{n}.parquet")), O)
        M = D.merge(S_[S_.set == n][["source_id", "_ans", "dr4same", "p_two", "p_right", "p_dr4_right"]], on="source_id",
                    how="outer", suffixes=("", "_s"), indicator=True)
        close = lambda x, y: np.where(np.isnan(x) & np.isnan(y), True, np.abs(x - y) < 1e-12)
        b = int((M._merge != "both").sum() + (M.answer != M._ans).sum() + (M.dr4same != M.dr4same_s).sum())
        for c in ("p_two", "p_right", "p_dr4_right"):
            b += int((~close(M[c].to_numpy(float), M[c + "_s"].to_numpy(float))).sum())
        bad += b
        print(f"{n}: {len(D)} stars, {int(D.answer.sum())} answers, {int(D.use.sum())} said {USE} or more, "
              f"{int(D.dr4same.sum())} DR4's own, {int((D.route != 'joint').sum())} none; against the scorer: "
              + ("same, row by row" if not b else f"{b} DIFFER"))
    print("all as the scorer's" if not bad else f"{bad} DIFFERENCES: look before using the table")
    return bad


def counts(D):
    """The counts, fixed before the table was first made (both reviews of the fresh test, 01-01): by place, OGLE's sky,
    brightness, ratio, period over 8 d, readings, and the search's support at half and double (outside the odds)."""
    bands = {
        "part": D.part,
        "latitude": pd.cut(D.b, [0, 10, 30, 91], right=False, labels=["1 |b| under 10", "2 10-30", "3 30 and over"])
                      .astype(str).where(D.b.notna(), "4 no position"),
        "brightness": pd.cut(D.g_mag, [0, 17, 18, 19, 19.5, 30], right=False,
                             labels=["1 under 17", "2 17-18", "3 18-19", "4 19-19.5", "5 19.5 and fainter"]).astype(str),
        "OGLE's sky (step 1's `sky`)": D.sky,
        "at the ratio": pd.Series(np.where(D.answer, Q.at_ratio(D), False), D.index),
        "period over 8 d": D.period > 8,
        "readings under 60": D.ng < 60,
        "readings": pd.cut(D.ng, [0, 50, 70, 100, 150, 1e4], right=False,
                           labels=["1 under 50", "2 50-70", "3 70-100", "4 100-150", "5 150 and over"]).astype(str),
        "support (half + double over 1e-3)": (D.half.fillna(0) + D.double.fillna(0)) > 1e-3,
    }
    for name, by in bands.items():
        g = D.assign(by=by.to_numpy()).groupby("by")
        print(f"\nby {name}:")
        print(g.agg(stars=("source_id", "size"), answers=("answer", "sum"), said_09=("use", "sum"),
                    mean_p_two=("p_two", "mean"), dr4same=("dr4same", "sum")).round(3).to_string())


def solve():
    """The column (step3/gaia-restg.parquet, on restg.ids) left out the 203 stars of step 3's sets with another survey's
    period (tess3, css3, agree3: kept unseen for part 5's tests, work/sky.md); 17 of them are in the target, and their
    rows are those sets' own runs by the same frozen path (step3_run.py SET --gaia-alone).
    Rows in step3/gaia-rerun.parquet (step3g_rerun.py: the 21 stale rows and every star brighter than G 17, whose first
    pass read V3's copy of the readings) take the place of the column's, `run` 'rerun'."""
    O = Q.load("step3g/odds-shape.json")
    T = pd.read_parquet("step3g/target.parquet")
    R = pd.concat([pd.read_parquet(f"step3/gaia-{n}.parquet").assign(run=n) for n in RUNS], ignore_index=True)
    R = R[R.source_id.isin(set(T.source_id))]
    if os.path.exists("step3/gaia-rerun.parquet"):
        X = pd.read_parquet("step3/gaia-rerun.parquet").assign(run="rerun")
        X = X[X.source_id.isin(set(T.source_id))]
        old = R[R.source_id.isin(set(X.source_id))].set_index("source_id")
        x = X.set_index("source_id").reindex(old.index)
        moved = ~np.isclose(old.period.to_numpy(float), x.period.to_numpy(float), rtol=1e-3, equal_nan=True)
        print(f"rerun rows: {len(X)} in place of the column's; period changed for {int(moved.sum())}, route for "
              f"{int((old.route != x.route).sum())}")
        R = pd.concat([R[~R.source_id.isin(set(X.source_id))], X.drop(columns=["readings"], errors="ignore")],
                      ignore_index=True)
    missing = sorted(set(T.source_id) - set(R.source_id))
    if missing:
        sys.exit(f"{len(missing)} of the target's {len(T)} stars have no row in {RUNS}: no table")
    assert R.source_id.is_unique, "a target star in two runs"
    print("rows by run:", R.run.value_counts().to_dict())
    D = published(with_catalogue(R), O).merge(T[["source_id", "part"]], on="source_id", how="left")
    D.to_parquet("step3g/table.parquet", index=False)
    A = D[D.answer]
    print(f"step3g/table.parquet: {len(D)} stars; answers {len(A)}, said {USE} or more {int(D.use.sum())};"
          f" apart {D[~D.answer].apart.value_counts().to_dict()}")
    counts(D)
    return 0


if __name__ == "__main__":
    r = {"check": check, "solve": solve}[sys.argv[1]]()
    sys.exit(1 if r else 0)
