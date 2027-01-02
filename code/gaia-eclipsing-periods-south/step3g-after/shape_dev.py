"""Part 5 after the failure, for the addendum's design: the eclipse-shape terms both reviews found (Fable: log sigma1,
the fitted width of the deeper eclipse; Opus 5.6: off-centre, |gap - 0.5| > 0.02, and impossible, the two eclipses'
light lost over 1.05 of the total) on DEVELOPMENT ONLY: ten-fold log-loss gains alone and together, coefficients,
and whether they overlap; `plane` held at its frozen value as an offset (no sky term). No pool star enters.
  runs/venv-sky/Scripts/python.exe -I sky/step3g-after/shape_dev.py      (from the repo root; light)
Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import step3g_dev as V                       # chdirs to runs/sky
import step3g_odds as Q
from step2_run import expit
pd.set_option("display.width", 220)
frozen = Q.load("step3g/odds.json"); PLANE = frozen["f"][7]

def fit_off(X, y, off, hold):
    """step2_run.fitted with a fixed offset: logistic regression, mild prior on all but the level."""
    b = np.zeros(X.shape[1]); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(60):
        p = expit(X @ b + off); A = X.T @ (X * (p * (1 - p))[:, None]) + H; b = b + np.linalg.solve(A, X.T @ (y - p) - H @ b)
    return b

def shape(D):
    ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    return ecc, lost > 1.05, np.log(np.clip(D.sigma1.to_numpy(float), 1e-3, .12))

D = V.rows(); F = D[D.fit].copy().reset_index(drop=True)
Xf = Q.X_f(F); base = np.delete(Xf, 7, axis=1); off = PLANE * Xf[:, 7]          # plane as a fixed offset
ecc, imp, lsig = shape(F); at = Xf[:, 8].astype(bool)
F["ecc"], F["imp"], F["lsig"] = ecc, imp, lsig
y = F.two.to_numpy(float); fold = np.random.default_rng(3305).integers(0, 10, len(F))
def ll(p): p = np.clip(p, 1e-6, 1 - 1e-6); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
T = {"frozen columns (plane held)": np.zeros((len(F), 0)),
     "+ log sigma1": np.c_[lsig], "+ off-centre": np.c_[ecc], "+ impossible": np.c_[imp],
     "+ off-centre, impossible": np.c_[ecc, imp],
     "+ log sigma1, off-centre, impossible": np.c_[lsig, ecc, imp],
     "+ log sigma1, off-centre (apart at the ratio), impossible": np.c_[lsig, ecc & ~at, ecc & at, imp]}
L0 = None
for nm, t in T.items():
    X = np.c_[base, t].astype(float); h = np.empty(len(F))
    for k in range(10):
        b = fit_off(X[fold != k], y[fold != k], off[fold != k], Q.HOLD); h[fold == k] = np.minimum(expit(X[fold == k] @ b + off[fold == k]), Q.CAP_TWO)
    b = fit_off(X, y, off, Q.HOLD); L = ll(h); L0 = L if L0 is None else L0; d = L0 - L
    F["h_" + str(len(t[0]) if t.size else 0)] = h
    print(f"{nm:58s} ten-fold log-loss {L.mean():.4f}  gain {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f}  added {np.round(b[base.shape[1]:], 2).tolist()}")
    if nm.startswith("+ log sigma1, off-centre (apart"):
        F["hfull"] = h
F.drop(columns=["sb"], errors="ignore").to_parquet("step3g/dev-rows-shape.parquet", index=False)   # hfull: held-out shape form
print("\noverlap on development's fitting rows: off-centre share by sigma1 band, and impossible share")
F["sb"] = pd.cut(F.sigma1, [0, .003, .005, .008, .012, .02, .2])
print(F.groupby("sb", observed=True).agg(n=("two", "size"), ecc=("ecc", "mean"), imp=("imp", "mean"), two=("two", "mean")).round(3).to_string())
print("\nheld out, the full shape form, by sky and shape (said, found):")
F["at"] = at
print(F.groupby(["sky", "at", "ecc"], observed=True).agg(n=("two", "size"), said=("hfull", "mean"), found=("two", "mean")).round(3).to_string())
print("\nheld out, the full shape form, by set (logit offset of found from said, its se):")
for s, g in F.groupby("setname"):
    from scipy.optimize import brentq
    lf = Q.lf(g.hfull.to_numpy()); yy = g.two.to_numpy(float)
    try:
        o = brentq(lambda c: (expit(lf + c) - yy).sum(), -10, 10)
    except ValueError:
        print(f"  {s:12s} n {len(g):5d}  offset not bracketed (found {yy.mean():.3f}, said {g.hfull.mean():.3f})"); continue
    p = expit(lf + o); se = 1 / np.sqrt((p * (1 - p)).sum())
    print(f"  {s:12s} n {len(g):5d}  said {g.hfull.mean():.3f} found {yy.mean():.3f}  offset {o:+.2f} +- {se:.2f}")
