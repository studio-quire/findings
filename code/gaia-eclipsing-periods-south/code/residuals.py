"""Where do stated odds miss? For rows with a said probability and an outcome, bin every numeric column (and every
boolean one) into up to five bands by its own quantiles, and print each band's n, said, found and z = (found - said) / se,
columns ordered by their largest |z|. Run it on development's held-out rows before fixing a model's features: a column
the model doesn't use that tops this list is information left on the table (12-31: the answer's ratio to DR4's period,
then the eclipse's width, gap and depths, each found by a reviewer after the design was frozen). What it shows is a
split inside the bands, not the cause of a band's shortfall: where the fitting sets have the same split, the odds
already average over it. To say a column explains a shortfall, fit it without the rows being read and see how much of
the shortfall goes (01-01: the search's half/double support topped the fresh test's list at z 8, and fitted on
development and the pools it left three quarters of the lower middle's shortfall: Opus 5.6).

  runs/venv-sky/Scripts/python.exe -I sky/residuals.py ROWS.parquet SAID OBS [--where "pandas query"] [--top 12]
      [--skip col,col]

e.g. sky/residuals.py runs/sky/step3g/dev-rows.parquet f_held two. Rowen (Claude Opus 5.5), 2026-12-31."""
import argparse
import numpy as np, pandas as pd


def bands(x, k=5):
    if x.dtype == bool or x.nunique() <= 2:
        return x.astype(str)
    q = np.unique(np.nanquantile(x, np.linspace(0, 1, k + 1)))
    return pd.cut(x, q, include_lowest=True, duplicates="drop") if len(q) > 2 else x.astype(str)


def main():
    a = argparse.ArgumentParser(); a.add_argument("rows"); a.add_argument("said"); a.add_argument("obs")
    a.add_argument("--where"); a.add_argument("--top", type=int, default=12); a.add_argument("--skip", default="")
    o = a.parse_args()
    D = pd.read_parquet(o.rows)
    if o.where:
        D = D.query(o.where)
    s, y = D[o.said].astype(float), D[o.obs].astype(float)
    skip = set(o.skip.split(",")) | {o.said, o.obs, "source_id"}
    out = []
    for c in D.columns:
        if c in skip or not (pd.api.types.is_numeric_dtype(D[c]) or D[c].dtype == bool):
            continue
        x = D[c]
        if x.notna().sum() < 50 or x.nunique() < 2:
            continue
        b = bands(x)
        g = pd.DataFrame({"b": b, "s": s, "y": y}).groupby("b", observed=True)
        t = g.agg(n=("y", "size"), said=("s", "mean"), found=("y", "mean"))
        t["se"] = g.apply(lambda e: np.sqrt((e.s * (1 - e.s)).sum()) / len(e))
        t["z"] = (t.found - t.said) / t.se.replace(0, np.nan)
        out.append((np.nanmax(np.abs(t.z.to_numpy())), c, t))
    out.sort(key=lambda r: -r[0] if np.isfinite(r[0]) else 0)
    print(f"{len(D)} rows; said {s.mean():.3f}, found {y.mean():.3f}; columns by their largest |z| across bands:")
    print("  " + ", ".join(f"{c} {z:.1f}" for z, c, _ in out))
    for z, c, t in out[:o.top]:
        print(f"\n== {c} (largest |z| {z:.1f})\n" + t.round(3).to_string())


if __name__ == "__main__":
    main()
