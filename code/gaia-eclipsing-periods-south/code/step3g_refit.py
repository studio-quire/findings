"""Part 5 after THE TEST failed: the recipe's one refit, as written (design-step3g.md, "If THE TEST fails"; how its words
are read, and what is printed beside the four criteria, fixed before it ran in "After the test").

  runs/venv-sky/Scripts/python.exe -I sky/step3g_refit.py > runs/sky/step3g/refit.txt     (from the repo root; light)

f: the frozen columns (step3g_odds.X_f) plus a step for G 19.5 and fainter, with the frozen prior, on development's
fitting rows and the pools' DR4-wrong answers; a, w(p), r, r_right and h on development's rows and the pools' of each
kind; the share model frozen. The one excused miss is out of every fit and out of the count. Held-out calibration: the
pools' stars in ten seeded folds, the whole refit redone without each, development's rows always in; the four criteria
by the scorer's own function (step3g_test.criteria), then by pool, for the edge pool's two halves, the top group by
pool and ratio, and G 19.5+ and `ng` 60-100 by pool, each beside the frozen odds as scored. Writes
runs/sky/step3g/odds-refit.json (all the pools in). Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_dev as V                       # chdirs to runs/sky
import step3g_odds as Q
import step3g_test as T
from step2_run import fitted, expit, logit

STEP = 19.5
OUTER, INNER = 3301, 3302                    # seeds of the pools' folds and of the folds inside each fit
pd.set_option("display.width", 220)


def X_r(D): return np.column_stack([Q.X_f(D), D.g_mag.to_numpy(float) >= STEP]).astype(float)
def f_r(D, O): return np.minimum(expit(X_r(D) @ np.asarray(O["f"])), Q.CAP_TWO)


def refit(F, R, Aj, Wans, frozen):
    """F: DR4-wrong fitting rows (two, right, exact_truth); R: agreeing answers; Aj: agreeing stars with a `joint` route
    (dr4same); Wans: DR4-wrong stars with a `joint` route (dr4same, p_other). As step3g_odds.fit, with the step."""
    X = X_r(F); y = F.two.to_numpy(float)
    b = fitted(X, y, Q.HOLD)
    k = np.random.default_rng(INNER).integers(0, 10, len(F)); fh = np.empty(len(F))
    for j in range(10):
        bj = fitted(X[k != j], y[k != j], Q.HOLD); fh[k == j] = np.minimum(expit(X[k == j] @ bj), Q.CAP_TWO)
    Xw = np.column_stack([np.ones(len(Wans)), logit(np.clip(Wans.p_other.to_numpy(float), 1e-4, 1 - 1e-4))])
    wfit = fitted(Xw, Wans.dr4same.to_numpy(float), Q.HOLD)
    ex = F.exact_truth.to_numpy(bool); fW = fh[ex]
    fR = np.minimum(expit(X_r(R) @ b), Q.CAP_TWO)
    yh = np.r_[np.ones(len(fW)), np.zeros(len(R))]
    Xh = np.column_stack([np.ones(len(yh)), np.maximum(Q.lf(np.r_[fW, fR]), 0)])
    h = fitted(Xh, yh, Q.HOLD)
    return dict(f=b.tolist(), share=frozen["share"], h=[float(h[0] - np.log(len(fW) / len(R))), float(h[1])],
                a=float(Aj.dr4same.mean()), w=[float(wfit[0]), float(wfit[1])], w_mean=float(Wans.dr4same.mean()),
                r=float(R.two.mean()), r_right=float(R.right.mean()), cap_two=Q.CAP_TWO, cap_one=frozen["cap_one"],
                g_cap=frozen["g_cap"], ng_cap=Q.NG_CAP, step_at=STEP, n_f=int(len(F)), n_W=int(ex.sum()), n_R=int(len(R)),
                n_a=int(len(Aj)), n_w=int(len(Wans)))


def pieces(P, Pa):
    """The pools' rows of each kind (the excused miss already out): F rows, agreeing answers, agreeing `joint` stars,
    DR4-wrong `joint` stars."""
    F = P[~P.agreeing].assign(exact_truth=True)
    R = P[P.agreeing]
    j = Pa[Pa.route == "joint"]
    Aj = pd.concat([P[P.agreeing][["dr4same"]], j[j.agreeing][["dr4same"]]], ignore_index=True)
    Wans = pd.concat([P[~P.agreeing][["dr4same", "p_other"]], j[~j.agreeing][["dr4same", "p_other"]]], ignore_index=True)
    return F, R, Aj, Wans


def with_odds(D, O):
    f = f_r(D, O); two, right, f, q = Q.odds(D, O, f=f)
    return D.assign(p_two=two, p_right=right, f=f, q=q)


def line(name, D, col="p_two", obs="two"):
    if not len(D):
        return f"  {name:44s} none"
    s, n = D[col].to_numpy(float), len(D); k = int(D[obs].sum()); e = T.se_of(s)
    off = T.short(s, D[obs], k, n); over = k / n - s.mean() > .05 and k / n - s.mean() > 2 * e
    return f"  {name:44s} n {n:5d}  said {s.mean():.3f}  found {k / n:.3f} +- {e:.3f}  {'SHORT' if off else 'over' if over else ''}"


def main():
    frozen = Q.load("step3g/odds.json")
    D = V.rows()
    F0 = D[D.fit].copy()
    ans = D[D.route == "joint"]
    A0 = ans[ans.setname == "agree"]; R0 = A0[~A0.dr4same]
    W0 = ans[ans.dr4wrong & (ans.setname != "agree")]
    tag = "pool_disk-pool_clouds-pool_edge"
    Pall = pd.read_parquet(f"step3g/scored-{tag}.parquet"); Pa = pd.read_parquet(f"step3g/scored-{tag}-apart.parquet")
    excused = Pall[Pall.theirs]; P = Pall[~Pall.theirs].reset_index(drop=True)
    print(f"development: {len(F0)} fitting rows, {len(R0)} agreeing answers of {len(A0)} agreeing `joint` stars, {len(W0)} DR4-wrong `joint` answers")
    print(f"pools: {len(Pall)} answers, {len(excused)} excused out ({', '.join(excused.ogle_id)}); {len(Pa)} not answers "
          f"({int((Pa.route == 'joint').sum())} `joint`, set apart as DR4's own period)")
    cols = ["two", "right", "exact_truth", "margin", "period", "chi", "ng", "g_mag", "b", "dr4"]
    def all_rows(P_, Pa_):
        F1, R1, A1, W1 = pieces(P_, Pa_)
        return (pd.concat([F0[cols], F1[cols]], ignore_index=True), pd.concat([R0[cols[:2] + cols[3:]], R1[cols[:2] + cols[3:]]], ignore_index=True),
                pd.concat([A0[["dr4same"]], A1], ignore_index=True), pd.concat([W0[["dr4same", "p_other"]], W1], ignore_index=True))

    # 1. the refit on everything: the odds the recipe gives
    O = refit(*all_rows(P, Pa), frozen)
    names = ["level", "log margin", "period > 8 d", "chi > 3", "period < 0.5 d", "log ng", "G - 17 capped", "plane", "at_ratio", "0.5-1 d"]
    print("\n== 1. The refit, all of development and the pools (odds-refit.json)")
    print("f coefficients, frozen -> refit:")
    for nm, a, b in zip(names + ["G 19.5 step"], frozen["f"] + [None], O["f"]):
        print(f"  {nm:16s} {'' if a is None else f'{a:+.3f}':>8s} -> {b:+.3f}")
    for k in ("a", "r", "r_right", "w_mean"):
        print(f"  {k:8s} {frozen[k]:.4f} -> {O[k]:.4f}")
    print(f"  w(p)     logit w = {frozen['w'][0]:+.3f} {frozen['w'][1]:+.3f} logit p -> {O['w'][0]:+.3f} {O['w'][1]:+.3f} logit p")
    print(f"  h        {frozen['h'][0]:+.3f} + {frozen['h'][1]:.3f} max(0, logit f) -> {O['h'][0]:+.3f} + {O['h'][1]:.3f} max(0, logit f)")
    print(f"  rows: f {O['n_f']} (OGLE's truth {O['n_W']}), agreeing answers {O['n_R']}, a on {O['n_a']}, w on {O['n_w']}")
    Q.save(O, "step3g/odds-refit.json")

    # 2. held out: the pools' stars in ten folds, the whole refit without each
    ids = np.unique(np.r_[Pall.source_id.to_numpy(), Pa.source_id.to_numpy()])
    fold = dict(zip(ids, np.random.default_rng(OUTER).integers(0, 10, len(ids))))
    P["fold"] = P.source_id.map(fold); Pa = Pa.assign(fold=Pa.source_id.map(fold))
    Pall = Pall.assign(fold=Pall.source_id.map(fold))
    parts = []
    for j in range(10):
        Oj = refit(*all_rows(P[P.fold != j], Pa[Pa.fold != j]), frozen)
        parts.append(with_odds(Pall[Pall.fold == j], Oj).assign(step=Oj["f"][-1], plane=Oj["f"][7]))
    Raw = pd.concat(parts)                                  # every answer at its own fold's odds, the excused star too
    H = Raw[~Raw.theirs].copy()
    print(f"\nfolds' plane coefficient {H.groupby('fold').plane.first().round(3).tolist()}; step {H.groupby('fold').step.first().round(3).tolist()}")
    Fz = P.copy()                                           # the frozen odds as scored, for comparison
    print("\n== 2. THE TEST's four criteria on the refit's held-out odds, the pools together (the recipe's calibration; not a test)")
    T.criteria(H, Raw, "the refit held out, pooled", judged=False)
    H["field"] = np.where(H.ogle_id.str.contains("-LMC-|-SMC-"), "Clouds", "bulge/disk")
    for s, g in H.groupby("set"):
        print(f"\n== {s}, held out"); T.criteria(g, g, s, judged=False)
    for fl, g in H[H.set == "pool_edge"].groupby("field"):
        print(f"\n== pool_edge, its {fl} half, held out"); T.criteria(g, g, f"pool_edge {fl}", judged=False)

    print("\n== 3. Beside the frozen odds as scored (frozen, then the refit held out)")
    Fz["field"] = np.where(Fz.ogle_id.str.contains("-LMC-|-SMC-"), "Clouds", "bulge/disk")
    for nm, sel in (("all answers", lambda d: d), ("pool_disk", lambda d: d[d.set == "pool_disk"]),
                    ("pool_clouds", lambda d: d[d.set == "pool_clouds"]), ("pool_edge", lambda d: d[d.set == "pool_edge"]),
                    ("pool_edge, Clouds half", lambda d: d[(d.set == "pool_edge") & (d.field == "Clouds")]),
                    ("pool_edge, bulge/disk half", lambda d: d[(d.set == "pool_edge") & (d.field == "bulge/disk")])):
        a, b = sel(Fz), sel(H)
        print(line(f"{nm}, frozen", a)); print(line(f"{nm}, refit", b))
        m = lambda d: d[(d.p_two > .422) & (d.p_two <= .758)]
        print(line(f"  said 0.422-0.758, frozen", m(a))); print(line(f"  said 0.422-0.758, refit", m(b)))
    print("\ntop group (said 0.9 or more), by pool and by ratio:")
    for d, nm in ((Fz, "frozen"), (H, "refit")):
        d = d.assign(at=Q.at_ratio(d))
        for (s, at), g in d[d.p_two >= .9].groupby(["set", "at"]):
            print(line(f"{nm} {s} {'at the ratio' if at else 'not at the ratio'}", g))
    print("\nG 19.5 and fainter, and Gaia readings 60-100, by pool:")
    for d, nm in ((Fz, "frozen"), (H, "refit")):
        for s, g in d.groupby("set"):
            print(line(f"{nm} {s} G 19.5+", g[g.g_mag >= 19.5])); print(line(f"{nm} {s} ng 60-100", g[(g.ng >= 60) & (g.ng <= 100)]))
    print("\nset apart as DR4's own period: P(DR4's period right), all-in refit against frozen, by OGLE's word")
    j = Pa[Pa.route == "joint"]
    print(f"  n {len(j)}: frozen said {Q.dr4_right(j.p_other, frozen).mean():.3f}, refit said {Q.dr4_right(j.p_other, O).mean():.3f}, found {j.agreeing.mean():.3f} (shown, not tested)")


if __name__ == "__main__":
    main()
