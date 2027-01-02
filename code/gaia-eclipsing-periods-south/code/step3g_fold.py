"""Part 5, after scoring (design-step3g.md, "The excuse rule"): stars excused by OGLE's own readings at a simple ratio of
OGLE's period, folded on OGLE's I-band readings and Gaia's G at the found period and at OGLE's, one cycle each, medians in
50 bins, one time zero (OGLE's faintest reading, full JD): does OGLE's lead for the found period come from a clean fold?
Decides nothing; shown beside the scored counts.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_fold.py OUT.png SCORED.parquet ID,ID,...     (from the repo root)

SCORED is a scorer's (step3g/scored-*.parquet) or development's (step3g/dev-excuse.parquet): it gives each star's found
period (`period`), OGLE's (`known` or `truth`) and its OGLE id. Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT, SRC = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); IDS = [int(x) for x in sys.argv[3].split(",")]
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step3g_ogle import curve3g
from step3_run import gaia_for


def show(a, t, y, P, t0, title, c="k"):
    ph = ((t - t0) / P) % 1; a.scatter(ph, y, s=3, c=c, alpha=.5, lw=0); b = np.floor(ph * 50).astype(int)
    md = np.array([np.median(y[b == i]) if (b == i).sum() > 2 else np.nan for i in range(50)])
    a.plot((np.arange(50) + .5) / 50, md, "r-", lw=1.2); a.invert_yaxis(); a.set_title(title, fontsize=8); a.tick_params(labelsize=7)


def main():
    S = pd.read_parquet(SRC).set_index("source_id")
    known = "known" if "known" in S else "truth"
    G, _ = gaia_for(IDS)
    fig, ax = plt.subplots(len(IDS), 4, figsize=(13, 2.6 * len(IDS)), squeeze=False)
    for row, sid in zip(ax, IDS):
        r = S.loc[sid]; P1, P0 = float(r.period), float(r[known])
        o = curve3g(r.ogle_id); t, y = o[:, 0], o[:, 1]; t0 = t[np.argmax(y)]
        show(row[0], t, y, P1, t0, f"{r.ogle_id} OGLE I at found {P1:.5f} d")
        show(row[1], t, y, P0, t0, f"OGLE I at OGLE's {P0:.5f} d (ratio {P1 / P0:.4f})")
        g = G.get(sid)
        if g is not None:
            m = g[:, 3] == 0; tg = g[m, 0] + 2455197.5 if g[m, 0].max() < 1e5 else g[m, 0]
            show(row[2], tg, g[m, 1], P1, t0, f"Gaia G at found ({m.sum()} readings)", "b")
            show(row[3], tg, g[m, 1], P0, t0, "Gaia G at OGLE's", "b")
    fig.tight_layout(); fig.savefig(OUT, dpi=110); print("wrote", OUT)


if __name__ == "__main__":
    main()
