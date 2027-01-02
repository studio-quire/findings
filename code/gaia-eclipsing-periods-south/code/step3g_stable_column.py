"""The table's stability columns for part 5 (a look after the fresh test, not a test): for every answer, how many of
step3g_stability.py's three reruns with 1e-7 mag of noise on its Gaia readings give the table's period (`runs_same`, to
0.1%) and how many give it up to two (`runs_two`), each counted only where the rerun's route is `joint` as the table's
is; and `rerun_fits_better` (Opus 5.6's second look, B1): of the four runs, the one whose best fit is the lowest isn't run 0,
gave another answer (not the table's period up to two), and beat run 0's best fit by more than 0.01 in misfit a reading and by
over 3 in chi-squared counted over run 0's readings less ten, in units where its own best fit has one a reading (star()'s `chi` is the best misfit a reading, dof n - 10); the threshold set once, in
that review. Run 0 of the same job (the readings as they are, today's copy) must be the table's own row: any answer where it
isn't is listed, and the columns aren't written until there are none.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_stable_column.py > sky/logs3g/stable-column.txt
-> runs/sky/step3g/stable-column.parquet (source_id, runs_same, runs_two, rerun_fits_better). Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_found import same_up_to_two

SETS = ("bright", "stale", "faint", "table")        # the target's sets; stale's 21 are bright's too
NOISY = (1, 2, 3)


def same(p, q, tol=1e-3):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return np.isfinite(p) & np.isfinite(q) & (np.abs(p / q - 1) < tol)


def two(p, q):
    return np.array([bool(same_up_to_two(a, b)) if np.isfinite(a) and np.isfinite(b) else False
                     for a, b in zip(np.asarray(p, float), np.asarray(q, float))])


def main():
    T = pd.read_parquet("step3g/table.parquet")
    A = T[T.answer.fillna(False).astype(bool)][["source_id", "g_mag", "period", "p_two", "use", "ng"]]
    parts = [pd.read_parquet(f"step3g/stability-{n}.parquet").assign(set=n) for n in SETS
             if os.path.exists(f"step3g/stability-{n}.parquet")]
    S = pd.concat(parts, ignore_index=True).drop_duplicates("source_id", keep="first")
    D = A.merge(S, on="source_id", how="left")
    have = D.route_0.notna()
    print(f"answers {len(A)}; with the four runs {int(have.sum())}; without {int((~have).sum())}")
    D = D[have].copy()
    ok0 = (D.route_0 == "joint") & same(D.period_0, D.period)
    print(f"run 0 is the table's answer: {int(ok0.sum())} of {len(D)}")
    if (~ok0).any():
        print("NOT the table's row (rerun these before writing the columns):")
        print(D[~ok0][["source_id", "set", "g_mag", "period", "route_0", "period_0"]].to_string(index=False))
    D["runs_same"] = sum(((D[f"route_{k}"] == "joint") & same(D[f"period_{k}"], D.period)).astype(int) for k in NOISY)
    D["runs_two"] = sum(((D[f"route_{k}"] == "joint") & two(D[f"period_{k}"], D.period)).astype(int) for k in NOISY)
    C = np.stack([D[f"chi_{k}"].to_numpy(float) for k in (0,) + NOISY], 1); P = np.stack([D[f"period_{k}"].to_numpy(float) for k in (0,) + NOISY], 1)
    R_ = np.stack([(D[f"route_{k}"] == "joint").to_numpy() for k in (0,) + NOISY], 1)
    C = np.where(R_ & np.isfinite(C), C, 1e9); b = np.argmin(C, 1); cb = C[np.arange(len(D)), b]; pb = P[np.arange(len(D)), b]
    c0 = D.chi_0.to_numpy(float); dchi = (c0 - cb) * (D.n_0.to_numpy(float) - 10) / cb
    D["rerun_fits_better"] = (b > 0) & (cb < c0 - .01) & ~two(pb, D.period) & (dchi > 3)
    print(f"rerun_fits_better: {int(D.rerun_fits_better.sum())} of {len(D)} answers; of the offered {int(D[D.use].rerun_fits_better.sum())} of {int(D.use.sum())}")
    print("\nruns_same (of 3) by said band; the share at 3 and, up to two, runs_two at 3:")
    band = pd.cut(D.p_two, [0, .05, .15, .3, .5, .7, .9, 1.01], right=False)
    print(D.groupby(band, observed=True).agg(n=("source_id", "size"), same3=("runs_same", lambda x: (x == 3).mean()),
                                             two3=("runs_two", lambda x: (x == 3).mean()),
                                             same0=("runs_same", lambda x: (x == 0).mean())).round(3).to_string())
    u = D[D.use]
    print(f"\noffered (said 0.9 or more): {len(u)}; all three reruns at the period {int((u.runs_same == 3).sum())}, "
          f"up to two {int((u.runs_two == 3).sum())}; none at the period {int((u.runs_same == 0).sum())}, "
          f"none up to two {int((u.runs_two == 0).sum())}")
    print(f"all answers: all three at the period {int((D.runs_same == 3).sum())} of {len(D)} "
          f"({(D.runs_same == 3).mean():.3f}); up to two {int((D.runs_two == 3).sum())} ({(D.runs_two == 3).mean():.3f})")
    gb = pd.cut(D.g_mag, [0, 17, 18, 19, 19.5, 30], right=False)
    print("\nby G (all answers, then the offered):")
    print(D.groupby(gb, observed=True).agg(n=("source_id", "size"), same3=("runs_same", lambda x: (x == 3).mean()),
                                           two3=("runs_two", lambda x: (x == 3).mean())).round(3).to_string())
    print(u.groupby(pd.cut(u.g_mag, [0, 17, 18, 19, 19.5, 30], right=False), observed=True).agg(
        n=("source_id", "size"), same3=("runs_same", lambda x: (x == 3).mean()),
        two3=("runs_two", lambda x: (x == 3).mean())).round(3).to_string())
    if (~ok0).any() or (~have).any():
        print("\ncolumns NOT written: every answer needs its four runs, and run 0 must be the table's row")
        return 1
    D[["source_id", "runs_same", "runs_two", "rerun_fits_better"]].to_parquet("step3g/stable-column.parquet", index=False)
    print("\nstep3g/stable-column.parquet written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
