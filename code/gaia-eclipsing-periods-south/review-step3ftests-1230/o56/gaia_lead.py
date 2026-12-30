"""Claude Opus 5.6, 2026-12-30: Gaia's readings on found against listed (and halves, doubles) for the wrong answers; where Gaia's low
readings fall. The orbit fitted to ASAS-SN alone at the given period, then carried to Gaia (newp.witness), and Gaia alone refitted.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/o56/gaia_lead.py   (repo root)"""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.join(os.getcwd(), "sky")); os.chdir("runs/sky")
import numpy as np, pandas as pd, newp as N
from step2_test import windowed, flattened
from ogle_fold import curve
from asassn_flux import read
from step3_run import gaia_for
S = pd.concat([pd.read_parquet(f"step3f/scored-{n}.parquet") for n in ("test3f-north3f", "bulge3f")], ignore_index=True)
S = S[~S.two]; G, _ = gaia_for(list(S.source_id))
def orb(r, s): return dict(freq=r[1][0], c1=r[1][1], s1=r[1][2], c2=r[1][3], s2=r[1][4], d1=r[2][0], d2=r[2][1], w1=r[2][2], w2=r[2][3], start=s)
for r in S.itertuples():
    g = G[r.source_id]; a = flattened(read(f"asassn/v3/{r.source_id}.csv")[0], r.period); print(f"\n{r.source_id} {r.set} {r.kindf} found {r.period:.5f} listed {r.known:.5f} why '{r.why}'")
    for lab, p in (("found", r.period), ("listed", r.known), ("listed/2", r.known/2), ("listed*2", r.known*2)):
        w = N.witness(orb(windowed(a, p), a["start"]), g); print(f"   ASAS-SN's curve at {lab:9s} carried to Gaia: {w['word']:9s} corr {w['corr']:.3f} ratio {w['ratio']:.2f} inside {w['inside']}")
    b = N.pack(N.join(g, None)); f = [windowed(b, p)[0] for p in (r.period, r.known, r.known/2, r.known*2)]; print("   Gaia alone, chi2 above found:", np.round(np.array(f)-f[0], 1), "n", len(b["w"]), "chi2 found", round(f[0], 1))
    q = g[g[:, 3] == 0]; y = q[:, 1]-np.median(q[:, 1]); s = 1.4826*np.median(abs(y)); low = y > max(6*s, .04); t = q[:, 0]
    print("   Gaia's low readings:", int(low.sum()), "epochs", len(set(np.round(t[low]*2))), "phases at found", np.sort(np.round(t[low]/r.period % 1, 2)), "at listed", np.sort(np.round(t[low]/r.known % 1, 2)))
