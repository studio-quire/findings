"""Step 3's pilot look at Gaia's readings for the rest (amounts and noise only; no period is searched, so nothing here
can tune a search or touch a test): for each fetched star among the first N of rest/rest.ids, how many G, BP and RP
readings it has, the noise of one G reading, and k, the readings that sit loudly below the star's usual level (fainter
than the median by more than 4 sigma and 0.02 mag), which is what Fable's ceilings for Gaia alone are counted in
(review-design-1220.md 2b: the fold right for 7% at 2-3 readings in eclipse, 44% at 4-5, 81% at 6-7, 91% at 8-10, 100%
at 11-16, on a bright clean star; fainter, a wing reading stops counting, so the loud count is the honest one).

  runs/venv-sky/Scripts/python.exe -I sky/rest_pilot.py [--n 600] [--csv runs/sky/rest/pilot.csv]

The pilot's stars are not to be drawn into any of step 3's test sets. Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-28."""
import argparse, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load

SKY = "runs/sky"
CEIL = [(0, 1, 0.0), (2, 3, 0.07), (4, 5, 0.44), (6, 7, 0.81), (8, 10, 0.91), (11, 10**6, 1.0)]


def ceiling(k):
    return next(c for lo, hi, c in CEIL if lo <= k <= hi)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=600); ap.add_argument("--csv"); a = ap.parse_args()
    ids = [int(l) for l in open(f"{SKY}/rest/rest.ids") if l.strip()][:a.n]
    meta = pd.read_parquet(f"{SKY}/rest/rest.parquet", columns=["source_id", "g_mag", "dec", "part"]).set_index("source_id")
    lc = load(f"{SKY}/lc/rest")
    rows = []
    for sid in ids:
        if sid not in lc:
            continue
        x = lc[sid]
        g = x[x[:, 3] == 0]
        r = dict(source_id=sid, part=meta.loc[sid].part, G=meta.loc[sid].g_mag, n_g=len(g),
                 n_bp=int((x[:, 3] == 1).sum()), n_rp=int((x[:, 3] == 2).sum()))
        if len(g) >= 5:
            m, e = g[:, 1], g[:, 2]
            bright = m[m <= np.quantile(m, 0.8)]
            sig = max(np.median(e), 1.4826 * np.median(np.abs(bright - np.median(bright))))
            loud = m > np.median(m) + max(4 * sig, 0.02)
            r.update(sigma=sig, k=int(loud.sum()), deepest=float(m.max()), span_d=float(g[:, 0].max() - g[:, 0].min()))
        rows.append(r)
    s = pd.DataFrame(rows)
    s["ceiling"] = s.k.fillna(0).astype(int).map(ceiling)
    print(f"{len(s)} of the first {a.n} fetched")
    s["Gbin"] = pd.cut(s.G, [0, 12.5, 16, 18.5, 19.5, 30], right=False)
    s["kbin"] = pd.cut(s.k.fillna(0), [-1, 1, 3, 5, 7, 10, 10**6], labels=["0-1", "2-3", "4-5", "6-7", "8-10", "11+"])
    pd.set_option("display.width", 220)
    for part, d in s.groupby("part"):
        print(f"\n== {part}: {len(d)} stars; G readings median {d.n_g.median():.0f} (10%-90% {d.n_g.quantile(.1):.0f}-{d.n_g.quantile(.9):.0f}), "
              f"BP {d.n_bp.median():.0f}, RP {d.n_rp.median():.0f}; sigma median {d.sigma.median():.4f} mag")
        print(pd.crosstab(d.Gbin, d.kbin, margins=True).to_string())
        print("expected share with the fold right at Fable's ceiling (a bright clean star's):",
              d.groupby("Gbin", observed=True).ceiling.mean().round(2).to_dict(), "all", round(d.ceiling.mean(), 2))
    if a.csv:
        s.drop(columns=["Gbin", "kbin"]).to_csv(a.csv, index=False)


if __name__ == "__main__":
    main()
