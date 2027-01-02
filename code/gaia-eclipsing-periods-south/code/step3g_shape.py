"""Part 5 after THE TEST failed: the shape refit, the odds the table carries (design-step3g.md, "The table's odds after the
failure"). f = step3g_odds.X_f's columns with `plane` held at its frozen coefficient (an offset), plus the recipe's step at
G 19.5, log sigma1 (the fitted width of the search's first eclipse, clipped 0.001-0.12; the first is the deeper in 71-76% of
rows, and the deeper one's width does no better: Opus 5.6's review of draft 1), off-centre (|gap - 0.5| over 0.02) and
impossible (the two eclipses' light lost over 1.05 of the total); fitted with the frozen prior on development's fitting
rows and the pools' DR4-wrong answers, the excused miss out; a, w(p), r, r_right and h as the recipe's refit
(step3g_refit.py); the share model frozen.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_shape.py > runs/sky/step3g/shape.txt     (from the repo root; light)

Writes runs/sky/step3g/odds-shape.json. Prints the coefficients and, shown only (the pools are in the fit and were seen),
the pools' calibration held out two ways: ten folds by star, and each pool left out whole (Opus 5.6: random folds share
each pool's sky). Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_dev as V                       # chdirs to runs/sky
import step3g_odds as Q
import step3g_test as T
from step3g_refit import pieces, line, STEP
from step2_run import expit, logit

INNER, OUTER = 3307, 3308
SIG = (1e-3, .12)
NAMES = ["level", "log margin", "period > 8 d", "chi > 3", "period < 0.5 d", "log ng", "G - 17 capped", "at_ratio", "0.5-1 d",
         "G 19.5 step", "log sigma1", "off-centre", "impossible"]
pd.set_option("display.width", 220)


def shape_cols(D):
    ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    return np.log(np.clip(D.sigma1.to_numpy(float), *SIG)), ecc, lost > 1.05


def X_shape(D):
    """-> (columns, plane): the frozen X_f less its plane column, the step, the three shape terms; and the plane column."""
    Xf = Q.X_f(D); s, e, i = shape_cols(D)
    return np.column_stack([np.delete(Xf, 7, axis=1), D.g_mag.to_numpy(float) >= STEP, s, e, i]).astype(float), Xf[:, 7]


def fit_off(X, y, off, hold):
    """step2_run.fitted with a fixed offset: logistic regression held near nothing by a mild prior on all but the level."""
    b = np.zeros(X.shape[1]); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(60):
        p = expit(X @ b + off); A = X.T @ (X * (p * (1 - p))[:, None]) + H; b = b + np.linalg.solve(A, X.T @ (y - p) - H @ b)
    return b


def f_shape(D, O):
    X, pl = X_shape(D); return np.minimum(expit(X @ np.asarray(O["f"]) + O["plane"] * pl), O["cap_two"])


def odds(D, O):
    """P(up to two), P(right), f and q under the shape refit (step3g_odds.odds with this f)."""
    return Q.odds(D, O, f=f_shape(D, O))


def refit(F, R, Aj, Wans, frozen):
    X, pl = X_shape(F); off = frozen["f"][7] * pl; y = F.two.to_numpy(float)
    b = fit_off(X, y, off, Q.HOLD)
    k = np.random.default_rng(INNER).integers(0, 10, len(F)); fh = np.empty(len(F))
    for j in range(10):
        bj = fit_off(X[k != j], y[k != j], off[k != j], Q.HOLD); fh[k == j] = np.minimum(expit(X[k == j] @ bj + off[k == j]), Q.CAP_TWO)
    Xw = np.column_stack([np.ones(len(Wans)), logit(np.clip(Wans.p_other.to_numpy(float), 1e-4, 1 - 1e-4))])
    from step2_run import fitted
    wfit = fitted(Xw, Wans.dr4same.to_numpy(float), Q.HOLD)
    ex = F.exact_truth.to_numpy(bool); fW = fh[ex]
    XR, plR = X_shape(R); fR = np.minimum(expit(XR @ b + frozen["f"][7] * plR), Q.CAP_TWO)
    yh = np.r_[np.ones(len(fW)), np.zeros(len(R))]
    Xh = np.column_stack([np.ones(len(yh)), np.maximum(Q.lf(np.r_[fW, fR]), 0)])
    h = fitted(Xh, yh, Q.HOLD)
    return dict(f=b.tolist(), plane=float(frozen["f"][7]), share=frozen["share"],
                h=[float(h[0] - np.log(len(fW) / len(R))), float(h[1])], a=float(Aj.dr4same.mean()),
                w=[float(wfit[0]), float(wfit[1])], w_mean=float(Wans.dr4same.mean()), r=float(R.two.mean()),
                r_right=float(R.right.mean()), cap_two=Q.CAP_TWO, cap_one=frozen["cap_one"], g_cap=frozen["g_cap"],
                ng_cap=Q.NG_CAP, step_at=STEP, sigma_clip=list(SIG), gap_off=.02, lost_max=1.05, names=NAMES,
                n_f=int(len(F)), n_W=int(ex.sum()), n_R=int(len(R)), n_a=int(len(Aj)), n_w=int(len(Wans)))


COLS = ["two", "right", "exact_truth", "margin", "period", "chi", "ng", "g_mag", "b", "dr4", "gap", "depth1", "depth2", "sigma1"]


def development():
    D = V.rows()
    F0 = D[D.fit].copy()
    ans = D[D.route == "joint"]
    A0 = ans[ans.setname == "agree"]; R0 = A0[~A0.dr4same]
    W0 = ans[ans.dr4wrong & (ans.setname != "agree")]
    return F0, R0, A0, W0


def all_rows(dev, P, Pa):
    F0, R0, A0, W0 = dev; F1, R1, A1, W1 = pieces(P, Pa); rc = [c for c in COLS if c != "exact_truth"]
    return (pd.concat([F0[COLS], F1[COLS]], ignore_index=True), pd.concat([R0[rc], R1[rc]], ignore_index=True),
            pd.concat([A0[["dr4same"]], A1], ignore_index=True), pd.concat([W0[["dr4same", "p_other"]], W1], ignore_index=True))


def pools():
    tag = "pool_disk-pool_clouds-pool_edge"
    Pall = pd.read_parquet(f"step3g/scored-{tag}.parquet"); Pa = pd.read_parquet(f"step3g/scored-{tag}-apart.parquet")
    return Pall, Pa


def with_odds(D, O):
    two, right, f, q = odds(D, O); return D.assign(p_two=two, p_right=right, f=f, q=q)


def main():
    frozen = Q.load("step3g/odds.json"); dev = development(); Pall, Pa = pools(); P = Pall[~Pall.theirs].reset_index(drop=True)
    O = refit(*all_rows(dev, P, Pa), frozen)
    Q.save(O, "step3g/odds-shape.json")
    print("== the shape refit, all of development and the pools (odds-shape.json); plane held at", round(O["plane"], 3))
    for nm, b in zip(NAMES, O["f"]):
        print(f"  {nm:16s} {b:+.3f}")
    print(f"  a {O['a']:.4f}  r {O['r']:.4f}  r_right {O['r_right']:.4f}  w(p): logit w = {O['w'][0]:+.3f} {O['w'][1]:+.3f} logit p"
          f"  h {O['h'][0]:+.3f} + {O['h'][1]:.3f} max(0, logit f)")
    print(f"  rows: f {O['n_f']} (OGLE's truth {O['n_W']}), agreeing answers {O['n_R']}, a on {O['n_a']}, w on {O['n_w']}")

    def held(groups, label):
        parts = []
        for g in np.unique(groups):
            out = groups == g
            Og = refit(*all_rows(dev, P[~out[:len(P)]], Pa[~out[len(P):]]), frozen)
            parts.append(with_odds(P[out[:len(P)]], Og))
        H = pd.concat(parts)
        print(f"\n== held out, {label} (shown: the pools were seen and are in the fit)")
        T.criteria(H, H, f"pooled, {label}", judged=False)
        for s, g in H.groupby("set"):
            print(f"-- {s}"); T.criteria(g, g, s, judged=False)
        H = H.assign(at=Q.at_ratio(H))
        for (s, at), g in H[H.p_two >= .9].groupby(["set", "at"]):
            print(line(f"top {s} {'at the ratio' if at else 'not at the ratio'}", g))
        return H
    ids = np.r_[P.source_id.to_numpy(), Pa.source_id.to_numpy()]
    rng = np.random.default_rng(OUTER); u = np.unique(ids); m = dict(zip(u, rng.integers(0, 10, len(u))))
    held(np.array([m[i] for i in ids]), "ten folds by star")
    held(np.r_[P.set.to_numpy(), Pa.set.to_numpy()], "each pool left out whole")


if __name__ == "__main__":
    main()
