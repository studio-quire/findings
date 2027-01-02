"""Part 5 after the failure: after the shape terms, the residuals tool (sky/residuals.py) on development's held-out rows
puts the search's own shares at half and double the period (`half`, `double`) on top (z 7.3, 5.2). Does a term for them
add to the shape form on DEVELOPMENT ONLY (ten folds, plane held)? Forms tried: log10 of each (floored at 1e-12), and
one flag for any support (half + double over 1e-3). Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import step3g_dev as V
import step3g_odds as Q
import step3g_shape as S
from step2_run import expit
frozen = Q.load("step3g/odds.json")
D = V.rows(); F = D[D.fit].reset_index(drop=True)
X, pl = S.X_shape(F); off = frozen["f"][7] * pl; y = F.two.to_numpy(float)
X = np.delete(X, 9, axis=1)                 # the G 19.5 step: no development star there
lh = np.log10(np.clip(F.half.to_numpy(float), 1e-12, 1)); ld = np.log10(np.clip(F.double.to_numpy(float), 1e-12, 1))
sup = (F.half.to_numpy(float) + F.double.to_numpy(float)) > 1e-3
fold = np.random.default_rng(3310).integers(0, 10, len(F))
def ll(p): p = np.clip(p, 1e-6, 1 - 1e-6); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
L0 = None
for nm, t in (("shape form", np.zeros((len(F), 0))), ("+ log half, log double", np.c_[lh, ld]), ("+ support flag", np.c_[sup]),
              ("+ log half, log double, flag", np.c_[lh, ld, sup])):
    Xt = np.c_[X, t].astype(float); h = np.empty(len(F))
    for k in range(10):
        b = S.fit_off(Xt[fold != k], y[fold != k], off[fold != k], Q.HOLD); h[fold == k] = np.minimum(expit(Xt[fold == k] @ b + off[fold == k]), Q.CAP_TWO)
    b = S.fit_off(Xt, y, off, Q.HOLD); L = ll(h); L0 = L if L0 is None else L0; d = L0 - L
    print(f"{nm:32s} ten-fold log-loss {L.mean():.4f}  gain {d.mean():+.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f}  added {np.round(b[X.shape[1]:], 3).tolist()}")
print("\nsupport (half + double over 1e-3) against found, development:", F.groupby(sup).two.agg(["size", "mean"]).round(3).to_dict())

# the pools, seen (a diagnosis): the shape form with and without the support flag, fitted on development alone
from scipy.optimize import brentq
P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs & ~P.agreeing]
Xp, plp = S.X_shape(P); Xp = np.delete(Xp, 9, axis=1); offp = frozen["f"][7] * plp
supp = (P.half.to_numpy(float) + P.double.to_numpy(float)) > 1e-3
yp = P.two.to_numpy(float)
def llp(p): p = np.clip(p, 1e-6, 1 - 1e-6); return -(yp * np.log(p) + (1 - yp) * np.log(1 - p))
print("\npools' DR4-wrong answers (seen), fitted on development alone:")
for nm, t, tp in (("shape form", np.zeros((len(F), 0)), np.zeros((len(P), 0))), ("+ support flag", np.c_[sup], np.c_[supp])):
    b = S.fit_off(np.c_[X, t].astype(float), y, off, Q.HOLD); f = np.minimum(expit(np.c_[Xp, tp].astype(float) @ b + offp), Q.CAP_TWO)
    row = [f"{nm:16s} log-loss {llp(f).mean():.4f}"]
    for s in ("pool_clouds", "pool_disk", "pool_edge"):
        m = (P.set == s).to_numpy(); lf = Q.lf(f[m])
        o = brentq(lambda c: (expit(lf + c) - yp[m]).sum(), -10, 10); row.append(f"{s} {o:+.2f}")
    top = f >= .9; row.append(f"top {top.sum()} found {yp[top].mean():.3f}")
    print("  " + "; ".join(row))
print("  support share by pool:", pd.Series(supp).groupby(P.set.to_numpy()).mean().round(3).to_dict(), " development", round(sup.mean(), 3))
