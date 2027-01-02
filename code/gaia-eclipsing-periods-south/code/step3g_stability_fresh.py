"""On the fresh test's answers (a look after the test, not a test): do answers the search doesn't keep under 1e-7 mag of
noise (step3g_stability.py's fresh set: run 0 on the readings as they are, runs 1-3 with noise) come out right less often
than those it keeps, at the same said odds? Stability here is against the scored answer itself: how many of the four runs
give the scored period (to 0.1%), and how many a period up to two of it. Reads whatever part of the set is done.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_stability_fresh.py > sky/logs3g/stability-fresh.txt
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_found import same_up_to_two

RUNS = (0, 1, 2, 3)
BANDS = (0, .05, .15, .3, .5, .7, .9, 1.01)
pd.set_option("display.width", 220)


def same(p, q, tol=1e-3):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return np.isfinite(p) & np.isfinite(q) & (np.abs(p / q - 1) < tol)


def two(p, q):
    return np.array([bool(same_up_to_two(a, b)) if np.isfinite(a) and np.isfinite(b) else False
                     for a, b in zip(np.asarray(p, float), np.asarray(q, float))])


def better(S, k_runs=(1, 2, 3), bar=3.):
    """Any rerun that gave another answer (not up to two of the period) and whose best fit beat this run's by over `bar`
    in chi-squared, in units of that rerun's best fit a reading."""
    out = np.zeros(len(S), bool)
    for k in k_runs:
        d = (S.chi_0 - S[f"chi_{k}"]) * (S.n_0 - 10) / S[f"chi_{k}"]
        out |= ((S[f"route_{k}"] == "joint") & ~two(S[f"period_{k}"], S.period) & (d > bar)).to_numpy()
    return out


def better_best(S, bar=3.):
    """Opus 5.6's form: the run of the four with the lowest best misfit, if it isn't run 0, gave another answer, and beat
    run 0 by over `bar` (and by over 0.01 a reading)."""
    C = np.stack([S[f"chi_{k}"].to_numpy(float) for k in RUNS], 1); P = np.stack([S[f"period_{k}"].to_numpy(float) for k in RUNS], 1)
    b = np.nanargmin(np.where(np.isfinite(C), C, 1e9), 1); cb = C[np.arange(len(S)), b]; pb = P[np.arange(len(S)), b]
    d = (S.chi_0.to_numpy(float) - cb) * (S.n_0.to_numpy(float) - 10) / cb
    return (cb < S.chi_0.to_numpy(float) - .01) & ~two(pb, S.period) & (d > bar)


def rate(v, col="two"):
    return f"{int(v[col].sum())}/{len(v)} {v[col].mean():.3f} (said {v['p_right' if col == 'right' else 'p_two'].mean():.3f})" if len(v) else "-"


def main():
    F = pd.read_parquet("step3g/scored-fresh.parquet")
    F = F[F.answer & ~F.theirs][["source_id", "set", "g_mag", "ng", "period", "p_two", "p_right", "two", "right", "margin"]]
    S = pd.read_parquet("step3g/stability-fresh.parquet").merge(F, on="source_id", how="inner")
    S["n_same"] = sum(same(S[f"period_{k}"], S.period).astype(int) for k in RUNS)
    S["n_two"] = sum(two(S[f"period_{k}"], S.period).astype(int) for k in RUNS)
    S["stable"] = S.n_same == 4
    S["stable_two"] = S.n_two == 4
    print(f"fresh answers scored (less the excused): {len(F)}; with the four runs done: {len(S)} (done in order of said odds, "
          f"highest first: the lowest said among them {S.p_two.min():.3f})")
    print(f"run 0 gives the scored period: {int(same(S.period_0, S.period).sum())} of {len(S)}")
    print(f"stable (all four runs at the scored period): {int(S.stable.sum())}; up to two: {int(S.stable_two.sum())}")
    print("\nright up to two, said band by band: stable | not stable (up to two or not) | of those, moving outside up to two")
    for lo, hi in zip(BANDS[:-1], BANDS[1:]):
        b = S[(S.p_two >= lo) & (S.p_two < hi)]
        if not len(b):
            continue
        print(f"  {lo:g} to {hi:g} ({len(b)}): stable {rate(b[b.stable])} | not {rate(b[~b.stable])} | "
              f"outside two {rate(b[~b.stable_two])}")
    t = S[S.p_two >= .9]
    print(f"\nsaid 0.9 or more ({len(t)}): stable {int(t.stable.sum())} ({t.stable.mean():.3f}), up to two {int(t.stable_two.sum())}")
    print(f"  right up to two: stable {rate(t[t.stable])}; not stable {rate(t[~t.stable])}; moving outside up to two {rate(t[~t.stable_two])}")
    print(f"  exactly right: stable {rate(t[t.stable], 'right')}; not stable {rate(t[~t.stable], 'right')}")
    for s_ in ("fresh_disk", "fresh_clouds", "fresh_bulge"):
        v = t[t.set == s_]
        print(f"  {s_}: {len(v)}, stable {int(v.stable.sum())}; right: stable {rate(v[v.stable])}; not {rate(v[~v.stable])}")
    print("\nby the number of runs at the scored period (all answers done):")
    print(S.groupby("n_same").agg(n=("two", "size"), said=("p_two", "mean"), found=("two", "mean"),
                                  exactly=("right", "mean"), margin=("margin", "median")).round(3).to_string())
    # the table's columns on the fresh stars: runs_same / runs_two as the table defines them (the three noisy runs at the
    # answer's period, route joint), for the page's table
    S["runs_same"] = sum(((S[f"route_{k}"] == "joint") & same(S[f"period_{k}"], S.period)).astype(int) for k in (1, 2, 3))
    S["runs_two"] = sum(((S[f"route_{k}"] == "joint") & two(S[f"period_{k}"], S.period)).astype(int) for k in (1, 2, 3))
    print("\nas the table's columns say it (runs_same: of the three reruns, at the period): right up to two, n found (said)")
    for lo, hi in zip(BANDS[:-1], BANDS[1:]):
        b = S[(S.p_two >= lo) & (S.p_two < hi)]
        if not len(b):
            continue
        cells = []
        for name, m in (("3", b.runs_same == 3), ("1-2", b.runs_same.between(1, 2)), ("0", b.runs_same == 0),
                        ("two 0", b.runs_two == 0)):
            v = b[m]
            cells.append(f"{name}: {int(v.two.sum())}/{len(v)} {v.two.mean():.3f} ({v.p_two.mean():.3f})" if len(v) else f"{name}: -")
        print(f"  {lo:g} to {hi:g} ({len(b)}): " + " | ".join(cells))
    for lo, hi in ((0, .9), (.9, 1.01)):
        b = S[(S.p_two >= lo) & (S.p_two < hi)]
        print(f"  exactly right, said {lo:g} to {hi:g}: runs_same 3 {b[b.runs_same == 3].right.mean():.3f} (said {b[b.runs_same == 3].p_right.mean():.3f}) "
              f"of {int((b.runs_same == 3).sum())}; under 3 {b[b.runs_same < 3].right.mean():.3f} (said {b[b.runs_same < 3].p_right.mean():.3f}) of {int((b.runs_same < 3).sum())}")
    print("  by sky, said 0.9 or more: " + "; ".join(f"{s_} runs_same 3 {int(v[v.runs_same == 3].two.sum())}/{int((v.runs_same == 3).sum())}, under 3 "
                                                   f"{int(v[v.runs_same < 3].two.sum())}/{int((v.runs_same < 3).sum())}"
                                                   for s_ in ("fresh_disk", "fresh_clouds", "fresh_bulge") for v in [S[(S.set == s_) & (S.p_two >= .9)]]))
    # Opus 5.6's second look, B1: a rerun that gave another answer (not up to two of this one) after finding a better
    # fit than this run's (its best misfit lower by over 3 in chi-squared, in units where that best fit has one a
    # reading; star()'s `chi` is the best misfit a reading, dof n - 10). Both its form (the single best run) and mine
    # (any of the three), the threshold 3 as Opus 5.6 set it, once.
    S["fits_better_any"] = better(S)
    S["fits_better"] = better_best(S)          # the column's definition: Opus 5.6's, its threshold set once
    print(f"\nrerun_fits_better (the column: the best of the four runs' fits is a rerun's, at another answer, by over 3): "
          f"{int(S.fits_better.sum())} of {len(S)}; with any of the three reruns instead {int(S.fits_better_any.sum())}")
    for lo, hi in ((0, .15), (.15, .5), (.5, .9), (.9, 1.01)):
        b = S[(S.p_two >= lo) & (S.p_two < hi)]; mv = b[b.runs_same < 3]
        cells = [(nm, v) for nm, v in (("a rerun fits better", b[b.fits_better]), ("moved, none fits better", mv[~mv.fits_better]),
                                       ("kept by all three", b[b.runs_same == 3]))]
        print(f"  {lo:g} to {hi:g}: " + " | ".join(f"{nm} {int(v.two.sum())}/{len(v)} {v.two.mean():.3f} (said {v.p_two.mean():.3f})" if len(v) else f"{nm} -" for nm, v in cells))
    # is the better fit's own period right? (the best of the reruns that fit better, against the scored truth)
    S["period_best"] = np.nan
    for k in (1, 2, 3):
        d = (S.chi_0 - S[f"chi_{k}"]) * (S.n_0 - 10) / S[f"chi_{k}"]
        take = (S[f"route_{k}"] == "joint") & ~two(S[f"period_{k}"], S.period) & (d > 3) & (S.period_best.isna() | (S[f"chi_{k}"] < S.get("chi_best", np.inf)))
        S.loc[take, "period_best"] = S.loc[take, f"period_{k}"]; S.loc[take, "chi_best"] = S.loc[take, f"chi_{k}"]
    F2 = pd.read_parquet("step3g/scored-fresh.parquet")[["source_id", "known"]]
    B = S[S.fits_better & (S.p_two >= .15)].merge(F2, on="source_id")
    print(f"  over 0.15 with a better-fitting rerun: {len(B)}; the table's period right up to two {int(B.two.sum())}, the better fit's "
          f"{int(two(B.period_best, B.known).sum())}")
    # B2: the odds are drawn too. For answers whose period a rerun keeps, the odds rebuilt with that rerun's margin, chi,
    # share, half and double (the eclipse's shape, readings and place as run 0's): does an offered answer fall under 0.9?
    import step3g_shape as SH, step3g_odds as Q
    O = Q.load("step3g/odds-shape.json")
    R = pd.read_parquet("step3g/scored-fresh.parquet"); R = R[R.answer & ~R.theirs].merge(S[["source_id"] + [f"{c}_{k}" for k in (1, 2, 3) for c in ("route", "period", "margin", "chi", "share", "half", "double")]], on="source_id")
    p0 = R.p_two.to_numpy(float); top = p0 >= .9; fall = np.zeros(len(R), bool); moved = np.zeros(len(R), bool)
    for k in (1, 2, 3):
        d = R.copy()
        for c in ("margin", "chi", "share", "half", "double"):
            d[c] = d[f"{c}_{k}"]
        kept = ((R[f"route_{k}"] == "joint") & same(R[f"period_{k}"], R.period)).to_numpy()
        pk = np.full(len(R), np.nan); pk[kept] = SH.odds(d[kept], O)[0]
        fall |= kept & top & (pk < .9); moved |= ~kept
    print(f"\nthe odds drawn too (Opus 5.6's B2; approximate, the shape as run 0's): of {int(top.sum())} offered fresh answers, "
          f"the period kept by all three but the odds under 0.9 in one or more {int((top & ~moved & fall).sum())}; moved in one or "
          f"more {int((top & moved).sum())}; either {int((top & (moved | fall)).sum())} ({(top & (moved | fall)).sum() / top.sum():.3f})")
    # does stability carry information the odds leave out? logistic fit of `two` on logit(said) and stable
    a = S[(S.p_two > 1e-4) & (S.p_two < 1 - 1e-4)]
    if len(a) > 50 and a.stable.nunique() == 2 and a[~a.stable].two.nunique() == 2:
        X = np.c_[np.ones(len(a)), np.log(a.p_two / (1 - a.p_two)), a.stable.astype(float)]; y = a.two.astype(float).to_numpy()
        b = np.zeros(3)
        for _ in range(50):
            p = 1 / (1 + np.exp(-X @ b)); H = X.T @ (X * (p * (1 - p))[:, None]); b += np.linalg.solve(H, X.T @ (y - p))
        se = np.sqrt(np.diag(np.linalg.inv(H)))
        print(f"\nlogit(found) = {b[0]:.3f} + {b[1]:.3f} logit(said) + {b[2]:.3f} stable   (se {se[0]:.3f}, {se[1]:.3f}, {se[2]:.3f}; "
              f"{len(a)} answers)")


if __name__ == "__main__":
    main()
