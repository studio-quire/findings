"""Reads step3_stability.py's output, or published_stability.py's (a look after publication): for 300 of a part's
published answers, how often its frozen star() gives the same route and period on the readings as they are and with
1e-7 mag of noise on both telescopes (three seeds); whether run 0 is the published period; where the moves go (up to two
or not), by route, G and margin.
  runs/venv-sky/Scripts/python.exe -I sky/step3_stability_read.py [PART] > sky/logs3/stability-PART.txt
  PART: 3a (default; step3/stability-3a.parquet), 3a-flux or step2 (stability/PART.parquet)
Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_found import same_up_to_two

RUNS = (0, 1, 2, 3)
pd.set_option("display.width", 220)


def same(p, q, tol=1e-3):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return np.isfinite(p) & np.isfinite(q) & (np.abs(p / q - 1) < tol)


def two(p, q):
    return np.array([bool(same_up_to_two(a, b)) if np.isfinite(a) and np.isfinite(b) else False
                     for a, b in zip(np.asarray(p, float), np.asarray(q, float))])


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "3a"
    if part == "step2":
        T = pd.read_parquet("step2/table.parquet")[["source_id", "g_mag", "answer", "period", "p_two", "p_right"]]
    else:
        T = pd.read_parquet("step3/public-v2.parquet")
        T = T[T.part == part][["source_id", "g_mag", "answer", "period", "p_two", "p_right", "test_set"]]
    S = pd.read_parquet("step3/stability-3a.parquet" if part == "3a" else f"stability/{part}.parquet").merge(T, on="source_id", how="left")
    print(f"{part}'s published answers sampled: {len(S)} (answer: {S.answer.value_counts().to_dict()})")
    p0 = S.period_0.to_numpy(float)
    S["route_same"] = np.all([S[f"route_{k}"] == S.route_0 for k in RUNS[1:]], axis=0)
    S["n_same"] = sum(same(p0, S[f"period_{k}"]).astype(int) for k in RUNS[1:])
    S["n_two"] = sum(two(p0, S[f"period_{k}"]).astype(int) for k in RUNS[1:])
    S["stable"] = S.route_same & (S.n_same == 3)
    S["stable_two"] = S.route_same & (S.n_two == 3)
    S["pub0"] = same(p0, S.period)
    S["pub_any"] = np.any([same(S[f"period_{k}"], S.period) for k in RUNS], axis=0)
    S["pub_all"] = np.all([same(S[f"period_{k}"], S.period) for k in RUNS], axis=0)
    print(f"run 0 is the published period (to 0.1%): {S.pub0.sum()} of {len(S)}; route 0 is the published answer: "
          f"{(S.route_0 == S.answer).sum()} of {len(S)}")
    print(f"all four runs give the published period: {S.pub_all.sum()}; at least one does: {S.pub_any.sum()}")
    print(f"stable (same route, all three noisy runs at run 0's period to 0.1%): {S.stable.sum()} of {len(S)}; "
          f"stable up to two: {S.stable_two.sum()}")
    print("\nby published answer:")
    print(S.groupby("answer").agg(n=("source_id", "size"), stable=("stable", "sum"), stable_two=("stable_two", "sum"),
                                  route_same=("route_same", "sum"), pub0=("pub0", "sum"),
                                  said_two=("p_two", "mean")).to_string())
    S["G"] = pd.cut(S.g_mag, [0, 11, 12, 13, 14, 15, 16, 17, 30], right=False)
    print("\nby G:")
    print(S.groupby("G", observed=True).agg(n=("source_id", "size"), stable=("stable", "sum"),
                                            stable_two=("stable_two", "sum")).to_string())
    S["M"] = pd.cut(S.margin_0, [0, 5, 20, 100, 1e9], right=False)
    print("\nby run-0 margin:")
    print(S.groupby("M", observed=True).agg(n=("source_id", "size"), stable=("stable", "sum"),
                                            stable_two=("stable_two", "sum")).to_string())
    U = S[~S.stable]
    print(f"\nnot stable: {len(U)}")
    cols = ["source_id", "g_mag", "answer", "p_two", "period"] + [f"{c}_{k}" for k in RUNS for c in ("route", "period", "margin")]
    if len(U):
        print(U[cols].round(5).to_string(index=False))
    # how far the noisy runs move the published row's answer in what it means: up to two of the published period?
    moved = [(k, r) for k in RUNS[1:] for r in [S[f"route_{k}"] != S.answer]]
    for k in RUNS[1:]:
        m = ~same(S[f"period_{k}"], S.period) | (S[f"route_{k}"] != S.answer)
        print(f"run {k}: differs from the published row in {int(m.sum())}; of those, up to two of it {int((m & two(S[f'period_{k}'], S.period)).sum())}")


if __name__ == "__main__":
    main()
