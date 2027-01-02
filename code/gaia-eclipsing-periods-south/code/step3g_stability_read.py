"""Reads step3g_stability.py's output (a look after the tests): how often the Gaia-alone search gives the same period on
readings as they are and with 1e-7 mag of noise (three seeds), by brightness; on the target, whether run 0 is the table's
period; on the fresh test's stars, whether the runs' agreement goes with being right, beside the odds said.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_stability_read.py > sky/logs3g/stability.txt
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_found import same_up_to_two

RUNS = (0, 1, 2, 3)
GB = [0, 12.5, 16, 17, 18, 19, 19.5, 30]
pd.set_option("display.width", 220)


def same(p, q, tol=1e-3):
    return np.isfinite(p) & np.isfinite(q) & (np.abs(p / q - 1) < tol)


def agreement(S):
    """Per star: routes all joint; n of the three noisy runs whose period is run 0's (to 0.1%), and up to two."""
    S = S.copy()
    j = np.all([S[f"route_{k}"] == "joint" for k in RUNS], axis=0)
    p0 = S.period_0.to_numpy(float)
    S["all_joint"] = j
    S["n_same"] = sum(same(p0, S[f"period_{k}"].to_numpy(float)).astype(int) for k in RUNS[1:])
    S["n_two"] = sum(np.array([bool(same_up_to_two(a, b)) if np.isfinite(a) and np.isfinite(b) else False
                               for a, b in zip(p0, S[f"period_{k}"].to_numpy(float))]).astype(int) for k in RUNS[1:])
    S["stable"] = j & (S.n_same == 3)
    S["stable_two"] = j & (S.n_two == 3)
    return S


def by_g(S, label):
    S = S.assign(G=pd.cut(S.g_mag, GB, right=False))
    g = S[S.route_0 == "joint"].groupby("G", observed=True)
    print(f"\n{label}: stars with a run-0 answer {int((S.route_0 == 'joint').sum())} of {len(S)}")
    print(g.agg(n=("source_id", "size"), stable=("stable", "mean"), stable_up_to_two=("stable_two", "mean"),
                margin_median=("margin_0", "median")).round(3).to_string())
    a = S[S.route_0 == "joint"]
    print(f"  all: stable {a.stable.mean():.3f}, stable up to two {a.stable_two.mean():.3f}; by run-0 margin: " + ", ".join(
        f"{lo}-{hi}: {a[(a.margin_0 >= lo) & (a.margin_0 < hi)].stable.mean():.3f} of {int(((a.margin_0 >= lo) & (a.margin_0 < hi)).sum())}"
        for lo, hi in ((0, 5), (5, 20), (20, 100), (100, 1e9))))


def main():
    T = pd.read_parquet("step3g/table.parquet")[["source_id", "g_mag", "period", "answer", "dr4same", "p_two", "ng"]].rename(columns={"period": "table_period", "ng": "table_ng"})
    for name in ("stale", "bright", "faint"):
        f = f"step3g/stability-{name}.parquet"
        if not os.path.exists(f):
            print(f"\n{name}: not yet"); continue
        S = agreement(pd.read_parquet(f).merge(T, on="source_id", how="left"))
        by_g(S, f"the target, {name}")
        a = S[S.route_0 == "joint"]
        print(f"  run 0 is the table's period (to 0.1%): {same(a.period_0.to_numpy(float), a.table_period.to_numpy(float)).mean():.3f} of {len(a)}"
              f" (the table's rows came from the column, some from V3's copy of the readings)")
        t = a[a.answer.fillna(False) & (a.p_two > .9)]
        if len(t):
            print(f"  the table's answers over 0.9 among them: {len(t)}, stable {t.stable.mean():.3f}, stable up to two {t.stable_two.mean():.3f}")
    f = "step3g/stability-fresh.parquet"
    if os.path.exists(f):
        F = pd.read_parquet("step3g/scored-fresh.parquet")[["source_id", "set", "g_mag", "period", "p_two", "two", "theirs"]]
        S = agreement(pd.read_parquet(f).merge(F, on="source_id", how="inner"))
        by_g(S, "the fresh test's answers")
        print(f"  run 0 is the scored period (to 0.1%): {same(S.period_0.to_numpy(float), S.period.to_numpy(float)).mean():.3f} of {len(S)}")
        S = S[~S.theirs]
        print("  right up to two as scored, stable against not, by said band (n said/found):")
        for lo, hi in ((0, .15), (.15, .5), (.5, .9), (.9, 1.01)):
            b = S[(S.p_two >= lo) & (S.p_two < hi)]
            print(f"    {lo:g} to {hi:g}: " + " | ".join(f"{'stable' if k else 'not'} {len(v)} {v.p_two.mean():.3f}/{v.two.mean():.3f}" for k, v in b.groupby("stable")))
        for s_ in ("fresh_disk", "fresh_clouds", "fresh_bulge"):
            v = S[S.set == s_]; t = v[v.p_two >= .9]
            print(f"  {s_}: stable {v.stable.mean():.3f} of {len(v)}; top {len(t)}: stable {int(t.stable.sum())}, right {int(t.two.sum())}; unstable top right {int(t[~t.stable].two.sum())} of {int((~t.stable).sum())}")


if __name__ == "__main__":
    main()
