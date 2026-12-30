"""Folds of the development answers wrong even up to two with p_two over 0.8 or by witness: ASAS-SN, Gaia and (OGLE stars)
OGLE's own I readings, each at the found period and at the listed one. Development stars only. Run from the repo root."""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
ROOT = os.getcwd(); OUT = os.path.join(ROOT, "sky/review-step3dev-1228/folds"); os.makedirs(OUT, exist_ok=True)
A = pd.read_parquet("sky/review-step3dev-1228/all.parquet")
dev = set()
for s in ("dev_disk", "dev_tess", "dev_bulge", "dev_bright"):
    dev |= {int(l) for l in open(f"runs/sky/step3/{s}.ids") if l.strip()}
if len(sys.argv) > 1:
    W = A[A.source_id.isin([int(x) for x in sys.argv[2].split(",")])]; tag = sys.argv[1]
else:
    W = A[A.route.isin(["witness", "joint"]) & ~A.two & ((A.p_two > .8) | (A.route == "witness"))]; tag = "wrong"
W = W.sort_values(["set", "route", "p_two"], ascending=[True, False, False]); assert set(W.source_id) <= dev
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3_run as R
G, _ = R.gaia_for(list(W.source_id))
def ogle(i):
    p = f"ogle_lc/{i}.npy"
    if not isinstance(i, str) or not os.path.exists(p): return None
    a = np.load(p)[:, :3]
    if not len(a): return None
    a[:, 0] += 2450000 if a[0, 0] < 100000 else 0; return np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2]]
def show(ax, t, y, P, title, c="tab:blue", nb=60):
    if t is None or not len(t): ax.set_title(title + " (none)", fontsize=8); return
    ph = (t / P) % 1; ax.scatter(np.r_[ph, ph + 1], np.r_[y, y], s=4, c=c if isinstance(c, str) else np.r_[c, c], alpha=.4, lw=0)
    b = np.floor(ph * nb).astype(int); md = np.array([np.median(y[b == i]) if (b == i).sum() > 2 else np.nan for i in range(nb)])
    x = (np.arange(nb) + .5) / nb; ax.plot(np.r_[x, x + 1], np.r_[md, md], "k-", lw=1)
    lo, hi = np.nanpercentile(y, [.5, 99.5]); ax.set_ylim(hi + .05, lo - .05); ax.set_xlim(0, 2); ax.set_title(title, fontsize=8); ax.tick_params(labelsize=6)
W = W.reset_index(drop=True)
for k in range(0, len(W), 3):
    S = W.iloc[k:k + 3]; f, ax = plt.subplots(len(S), 6, figsize=(24, 3.4 * len(S)), squeeze=False)
    for row, r in zip(ax, S.itertuples()):
        z, _ = R.read_asassn(f"asassn/v3/{r.source_id}.csv"); g = G.get(int(r.source_id)); o = ogle(getattr(r, "ogle_id", None))
        gc = None if g is None else np.array(["tab:gray", "tab:blue", "tab:red"])[g[:, 3].astype(int)]
        gt = None if g is None else g[:, 0]
        for j, (P, lab) in enumerate(((r.period, "found"), (r.known, "listed"))):
            show(row[j], None if z is None else z[:, 0] - 2455197.5, None if z is None else z[:, 1], P, f"{r.set[4:]} {r.source_id} G{r.g_mag:.1f} {r.route} p{r.p_two:.2f} ex{r.a_excess:.2f}\nASAS-SN at {lab} {P:.5f}", "tab:green")
            show(row[2 + j], gt, None if g is None else g[:, 1], P, f"Gaia (word {r.word}) at {lab} {P:.5f}", gc, 40)
            show(row[4 + j], None if o is None else o[:, 0] - 2455197.5, None if o is None else o[:, 1], P, f"OGLE I at {lab} {P:.5f}", "tab:orange", 40)
    plt.tight_layout(); p = os.path.join(OUT, f"{tag}-{k // 3}.png"); plt.savefig(p, dpi=62); plt.close(); print(p, list(S.source_id))
