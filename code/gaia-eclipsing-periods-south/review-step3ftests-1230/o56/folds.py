"""Claude Opus 5.6, 2026-12-30: the wrong answers no excuse covers (and part (b)'s), on OGLE's readings, ASAS-SN's and Gaia's; OGLE's
own say on found against listed ALONE for every answer at half or twice; Gaia's correlation over all witness answers.
Fits at given periods only; searches nothing. One process.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/o56/folds.py   (repo root)"""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
ROOT = os.getcwd(); OUT = os.path.join(ROOT, "sky/review-step3ftests-1230/o56/"); sys.path.insert(0, os.path.join(ROOT, "sky"))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
os.chdir("runs/sky")
import newp as N
from step2_test import windowed, flattened
from ogle_fold import curve
from asassn_flux import read
from step3_run import gaia_for
pd.set_option("display.width", 220, "display.max_columns", 40)
S = pd.concat([pd.read_parquet(f"step3f/scored-{n}.parquet") for n in ("test3f-north3f", "bulge3f", "agree3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f")], ignore_index=True)
V = [5334212290607746560, 6016842297997365120, 5825335753603277440, 6727998790984305280, 5958699298463553024, 5835276365196367104, 5239760565285194752]
G, _ = gaia_for(V)
def fits(a, Ps):
    f = [windowed(a, p) for p in Ps]; sc = max(min(r[0] for r in f)/max(len(a["w"])-10, 10), 1.); return [round((r[0]-f[0][0])/sc, 1) for r in f], f
fig, ax = plt.subplots(len(V), 6, figsize=(17, 2.5*len(V)))
for k, i in enumerate(V):
    r = S[S.source_id == i].iloc[0]; Ps = [r.period, r.period/2, r.period*2, r.known, r.known/2, r.known*2]
    o = curve(r.ogle_id); z = read(f"asassn/v3/{i}.csv")[0]; g = G[i]; print(f"\n{i} {r.ogle_id} {r['set']} {r.kindf} found {r.period:.5f} listed {r.known:.5f} own(scorer) {r.own:.1f}")
    print("   chi2 above the found period's, at found, /2, x2, listed, /2, x2")
    d, ff = fits(N.pack(N.join(None, o)), Ps); print("   OGLE   ", d, "n", len(o), "dips at found", np.round(ff[0][2], 3), "at listed", np.round(ff[3][2], 3))
    d, ff = fits(flattened(z, r.period), Ps); print("   ASAS-SN", d, "n", len(z))
    for a, P in zip(ax[k, :3], (r.period,)*3): pass
    gq = g[g[:, 3] == 0]; t0 = o[np.argmax(o[:, 1]), 0]
    for j, (P, lab) in enumerate(((r.period, "found"), (r.known, "listed"))):
        for m, (t, y, n) in enumerate(((o[:, 0], o[:, 1], "OGLE I"), (z[:, 0], z[:, 1], "ASAS-SN"), (gq[:, 0]+2455197.5, gq[:, 1]-np.median(gq[:, 1]), "Gaia G"))):
            q = ax[k, 3*j+m]; ph = ((t-t0)/P+.25) % 1; q.scatter(ph, y, s=4, c="k", lw=0, alpha=.5); lo, hi = np.percentile(y, [.5, 99.8]); q.set_ylim(hi+.03, lo-.03)
            b = (ph*50).astype(int); q.plot((np.arange(50)+.5)/50, [np.median(y[b == u]) if (b == u).sum() > 2 else np.nan for u in range(50)], "r-", lw=1); q.set_title(f"{str(i)[-6:]} {n} {lab} {P:.4f}", fontsize=7); q.tick_params(labelsize=6)
fig.tight_layout(); fig.savefig(OUT+"folds.png", dpi=80)
W = S[S.kindf == "witness"]
print("\nGaia's correlation, witness:", W["corr"].quantile([0, .002, .01, .05, .25, .5]).round(3).to_dict()); print(W[W["corr"] < .65][["set", "source_id", "period", "known", "word_", "why", "corr", "ratio", "a_excess", "crowd", "own_sn"]].round(3).to_string(index=False))
try:
    A = pd.concat([pd.read_parquet(f"step3/run-{n}.parquet") for n in ("test3", "tess3", "agree3", "css3", "bulge3")]); A = A[A.route == "witness"]; print("3a's test witness corr < .5:", int((A["corr"] < .5).sum()), "of", len(A)); print(A[A["corr"] < .5][["source_id", "period", "corr", "ratio", "a_excess"]].round(3).to_string(index=False) if "a_excess" in A else "")
except Exception as e: print("3a:", repr(e))
print("\nOGLE's readings on answers at half or twice the listed: listed minus found (positive: prefers ours)")
H = S[(S.kindf == "witness") & S.word_.isin(["half", "double"]) & (S.kind == "ogle")]; R = []
for r in H.itertuples():
    o = curve(r.ogle_id)
    if len(o) >= 40: d, f = fits(N.pack(N.join(None, o)), [r.period, r.known]); R.append((r.set, r.source_id, r.word_, round(r.p_right, 3), r.period, r.known, d[1], *np.round(f[0][2][:2], 3), *np.round(f[1][2][:2], 3)))
R = pd.DataFrame(R, columns="set source_id word p_right period known lead f_d1 f_d2 l_d1 l_d2".split()); print(R.round(3).to_string(index=False)); print(R.assign(ours=R.lead > 50, theirs=R.lead < -50).groupby(["set", "word"])[["ours", "theirs"]].sum().to_string())
