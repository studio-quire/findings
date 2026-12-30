"""3a-flux, after the test was scored (design draft 4): the stars excused by part (a) at a simple ratio of OGLE's period
folded on OGLE's own I-band readings, ASAS-SN's visits (flux reader) and Gaia's G, at the found period and at OGLE's, one
cycle each, with medians in 50 bins: does OGLE's lead for the found period come from a clean fold (Opus 5.6's watch)?
One time zero for all three, OGLE's faintest reading, every time a full JD (12-30 08:2x, after both reviews of the test: the
first version passed OGLE's full JD against the others' JD - 2,450,000, so each panel was right alone but phases didn't
compare across them; OGLE's HJD in UTC against the others' BJD in TDB is a matter of minutes).

  runs/venv-sky/Scripts/python.exe -I sky/step3f_fold.py OUT.png ID,ID,...      (test3f stars; from the repo root)

Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[1]); IDS = [int(x) for x in sys.argv[2].split(",")]
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from ogle_fold import curve
from asassn_flux import read as read_flux
from step3_run import gaia_for


def show(a, t, y, P, t0, title, c="k"):
    ph = ((t - t0) / P) % 1; a.scatter(ph, y, s=3, c=c, alpha=.5, lw=0); b = np.floor(ph * 50).astype(int)
    md = np.array([np.median(y[b == i]) if (b == i).sum() > 2 else np.nan for i in range(50)])
    a.plot((np.arange(50) + .5) / 50, md, "r-", lw=1)
    lo, hi = np.nanpercentile(y, [1, 99.5]) if len(y) else (0, 1)
    a.set_ylim(hi + .05, lo - .05); a.set_xlim(0, 1); a.set_title(title, fontsize=7); a.tick_params(labelsize=6)


K = pd.read_parquet("step3f/test3f.parquet").set_index("source_id"); R = pd.read_parquet("step3f/run-test3f.parquet").set_index("source_id")
G, _ = gaia_for(IDS)
fig, ax = plt.subplots(len(IDS), 6, figsize=(16, 2.6 * len(IDS)), squeeze=False)
for r, i in enumerate(IDS):
    P1, P0, oid = R.loc[i, "period"], K.loc[i, "ogle_period"], K.loc[i, "ogle_id"]
    o = curve(oid); z = read_flux(f"asassn/v3/{i}.csv")[0]; g = G.get(i)
    t0 = float(o[np.argmax(o[:, 1]), 0]) if o is not None and len(o) else 0.
    for k, (P, lab) in enumerate(((P1, "found"), (P0, "OGLE"))):
        if o is not None and len(o):
            show(ax[r, 3 * k], o[:, 0], o[:, 1], P, t0, f"{oid} OGLE I at {lab} {P:.5f}")
        if z is not None:
            show(ax[r, 3 * k + 1], z[:, 0], z[:, 1], P, t0, f"ASAS-SN flux at {lab}", c="b")
        if g is not None:
            m = g[:, 3] == 0; show(ax[r, 3 * k + 2], g[m, 0] + 2455197.5, g[m, 1], P, t0, f"Gaia G at {lab}", c="g")
fig.tight_layout(); fig.savefig(OUT, dpi=110); print(OUT)
