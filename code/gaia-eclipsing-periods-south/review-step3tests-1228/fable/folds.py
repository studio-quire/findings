"""Fable: folds of step 3a's test stars (scored already), ASAS-SN, Gaia and OGLE's I, each at the found period and the
listed one, with a phase-binned statistic of my own (weighted chi2 about bin means, after a local period refinement,
as a share of the chi2 about a constant; lower is a cleaner fold). Run from the repo root:
   python -I folds.py TAG ID,ID,...      -> folds/TAG-k.png, and lines on stdout"""
import os, sys, io, urllib.request
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
ROOT = os.getcwd(); HERE = os.path.join(ROOT, "sky/review-step3tests-1228/fable"); OUT = os.path.join(HERE, "folds"); os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(HERE, "ogle_lc"), exist_ok=True)
A = pd.read_parquet(os.path.join(HERE, "all.parquet"))
T = {s: pd.read_parquet(f"runs/sky/step3/{s}.parquet") for s in ("test3", "bulge3", "agree3")}
OG = pd.concat([t[["source_id", "ogle_id"]] for t in T.values()]).dropna().drop_duplicates("source_id").set_index("source_id").ogle_id
sys.path.insert(0, os.path.join(ROOT, "sky"))
import step3_run as R          # chdir runs/sky

def ogle(sid):
    i = OG.get(sid)
    if not isinstance(i, str): return None
    p = f"ogle_lc/{i}.npy"; q = os.path.join(HERE, "ogle_lc", f"{i}.npy")
    if os.path.exists(p): a = np.load(p)
    elif os.path.exists(q): a = np.load(q)
    else:
        r = i.split("-")[1].lower()
        b = urllib.request.urlopen(urllib.request.Request(f"https://www.astrouw.edu.pl/ogle/ogle4/OCVS/{r}/ecl/phot_ogle4/I/{i}.dat", headers={"User-Agent": "research-script/1.0"}), timeout=60).read()
        a = np.loadtxt(io.BytesIO(b), ndmin=2) if b.strip() else np.zeros((0, 3)); np.save(q, a)
    if not len(a): return None
    a = a[:, :3].copy(); a[:, 0] += 2450000 if a[0, 0] < 100000 else 0
    return np.c_[a[:, 0] - 2455197.5, a[:, 1] - np.median(a[:, 1]), a[:, 2]]

def data(sid):
    csv = f"asassn/v3/{sid}.csv"; z = R.read_asassn(csv)[0] if os.path.exists(csv) else None
    G, _ = R.gaia_for([sid]); g = G.get(int(sid))
    return (None if z is None else np.c_[z[:, 0] - 2455197.5, z[:, 1], z[:, 2], z[:, 3]]), g, ogle(sid)

def pdm(t, y, e, P, nb):
    w = 1 / (e ** 2 + 1e-6); b = np.floor(((t / P) % 1) * nb).astype(int)
    m = np.bincount(b, w * y, nb) / np.maximum(np.bincount(b, w, nb), 1e-30)
    return np.sum(w * (y - m[b]) ** 2) / np.sum(w * (y - np.sum(w * y) / np.sum(w)) ** 2)

def best(t, y, e, P, nb, quarter=.25):
    """pdm at the best period within a quarter cycle over the span (two bin offsets)."""
    span = np.ptp(t); f = 1 / P + np.linspace(-quarter / span, quarter / span, 41)
    v = [min(pdm(t, y, e, 1 / x, nb), pdm(t + .5 / x / nb, y, e, 1 / x, nb)) for x in f]; k = int(np.argmin(v)); return v[k], 1 / f[k]

def degroup(z):
    y = z[:, 1].copy()
    for k in np.unique(z[:, 3]): y[z[:, 3] == k] -= np.median(y[z[:, 3] == k])
    return y

def show(ax, t, y, e, P, title, c, nb):
    if t is None or not len(t): ax.set_title(title + " (none)", fontsize=8); return
    ph = (t / P) % 1; ax.scatter(np.r_[ph, ph + 1], np.r_[y, y], s=4, c=c if isinstance(c, str) else np.r_[c, c], alpha=.35, lw=0)
    w = 1 / (e ** 2 + 1e-6); b = np.floor(ph * nb).astype(int); n = np.bincount(b, minlength=nb)
    md = np.array([np.median(y[b == i]) if n[i] > 2 else np.nan for i in range(nb)])
    x = (np.arange(nb) + .5) / nb; ax.plot(np.r_[x, x + 1], np.r_[md, md], "k.-", lw=.8, ms=3)
    lo, hi = np.nanpercentile(y, [.5, 99.5]); ax.set_ylim(hi + .05, lo - .05); ax.set_xlim(0, 2); ax.set_title(title, fontsize=8); ax.tick_params(labelsize=6)

if __name__ == "__main__":
    tag = sys.argv[1]; ids = [int(x) for x in sys.argv[2].split(",")]
    extra = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None     # other periods in place of `known`, per star
    W = A.set_index("source_id").loc[ids].reset_index()
    for k in range(0, len(W), 3):
        S = W.iloc[k:k + 3]; f, ax = plt.subplots(len(S), 6, figsize=(24, 3.4 * len(S)), squeeze=False)
        for n, (row, r) in enumerate(zip(ax, S.itertuples())):
            z, g, o = data(r.source_id); alt = extra[k + n] if extra else r.known
            gc = None if g is None else np.array(["tab:gray", "tab:blue", "tab:red"])[g[:, 3].astype(int)]
            line = f"{r.set} {r.source_id} G{r.g_mag:.2f} {r.route} word {r.word} p_two {r.p_two:.3f} found {r.period:.5f} listed {r.known:.5f} (x{r.period / r.known:.4f}) asas-alone {r.ztf_period:.5f} nz {r.nz:.0f} ex {r.a_excess:.2f}"
            for name, d, nb in (("asas", z, 40), ("gaia", g, 20), ("ogle", o, 25)):
                if d is None or len(d) < 30: continue
                y = degroup(d) if name == "asas" else d[:, 1]
                if name == "gaia": m = d[:, 3] == 0; dd, y = d[m], y[m]
                else: dd = d
                line += f"\n   {name:4s} n {len(dd):4d} pdm:" + "".join(f"  {lab} {best(dd[:, 0], y, dd[:, 2], P, nb)[0]:.3f}" for lab, P in (("found", r.period), ("listed", r.known), ("listed/2", r.known / 2), ("listed*2", r.known * 2), ("found*2", r.period * 2)))
            print(line, flush=True)
            for j, (P, lab) in enumerate(((r.period, "found"), (alt, "listed" if not extra else "other"))):
                show(row[j], *(None,) * 3 if z is None else (z[:, 0], degroup(z), z[:, 2]), P, f"{r.set} {r.source_id} G{r.g_mag:.1f} {r.route} p{r.p_two:.2f} ex{r.a_excess:.2f} nz{r.nz:.0f}\nASAS-SN at {lab} {P:.5f}", "tab:green", 50)
                show(row[2 + j], *(None,) * 3 if g is None else (g[:, 0], g[:, 1], g[:, 2]), P, f"Gaia (word {r.word}) at {lab} {P:.5f}", gc, 25)
                show(row[4 + j], *(None,) * 3 if o is None else (o[:, 0], o[:, 1], o[:, 2]), P, f"OGLE I ({0 if o is None else len(o)}) at {lab} {P:.5f}", "tab:orange", 30)
        plt.tight_layout(); p = os.path.join(OUT, f"{tag}-{k // 3}.png"); plt.savefig(p, dpi=62); plt.close(); print(p, flush=True)
