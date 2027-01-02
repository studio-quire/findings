"""Part 5's development reading (design-step3g.md, "Development, read"): Gaia alone on spent stars, against their truths.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_dev.py > runs/sky/step3g/dev-reading.txt     (from the repo root; light)

Rows: step 2's four scored sets searched again with Gaia alone (step3/gaia-g5_s2{test,known,agree,otc}.parquet; truth step
2's `known`, its `theirs` the lists' own mistakes as step 2's scoring judged them) and 3a's development sets with Gaia alone
(step3/gaia-dev_{disk,bulge,tess,bright}.parquet; truth OGLE's period for disk and bulge, TESS's for tess and bright), one
row a star. TESS's, ASAS-SN's catalogue's and Catalina's periods judge up to two only (the lists halve), OGLE's both.

Prints, for the design: (1) forms (A) and (B) by draft 1's rule (ten-fold log-loss, calibration off OGLE's sky by
fifths), and draft 2's f against the final one; (2) the final f (step3g_odds.X_f: B, G capped at 19.5, `ng` clipped at
150, the ratio and 0.5-1 d flags) held out, by the flags, found period, set, sky, G, `ng`, margin and plane, by fifths in
each sky, and each set's logit offset with chi-squared (how far development's own sets scatter); (3) the pieces of the
final odds (a, w(p), r, h, the share) and the agreeing set's answers under them; (4) the excuse rule (part (a)) on
development's misses, from step3g_ogle.py's `excuse`; (5) THE TEST simulated on the pools as they are (`pool_sim`: four
criteria and any, outcomes four ways). Writes runs/sky/step3g/odds.json (the odds to freeze), sim.json and
dev-rows.parquet. First version 12-30 21:2x (A against B only; its output, with 500 stars counted twice, is
dev-reading-1-dups.txt); draft 2's 12-30 23:5x; this one 12-31, after both reviews of draft 2 (the flags, the clip, w(p),
the pool simulation). Rowen (Claude Opus 5.5)."""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from step2_run import features, features1, fitted, expit, logit, CAP1
from step2_known import rel
from step3g_odds import same_up_to_two

CAP_TWO = .97                      # step 2's cap on a `joint` answer's P(up to two)
OFF = ("outside", "tess", "css", "dev_tess", "dev_bright")
G5 = {"test": "test", "known": "known", "agree": "agree", "otc": "outside-tess-css"}


def lat(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))


def rows():
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec", "g_mag", "period", "p_other", "ogle_period", "ogle_relation"]).set_index("source_id")
    out = []
    for short, name in G5.items():
        f = f"step3/gaia-g5_s2{short}.parquet"
        if not os.path.exists(f):
            print("not yet:", f); continue
        g = pd.read_parquet(f); s = pd.read_parquet(f"step2/scored-{name}.parquet", columns=["source_id", "known", "theirs", "set"])
        g = g.merge(s, on="source_id"); g["truth"] = g.known; g["setname"] = np.where(g.set.isin(["outside", "tess", "css"]), g.set, short)
        out.append(g.drop(columns=["known", "set"]))
    for s in ("disk", "bulge", "tess", "bright"):
        g = pd.read_parquet(f"step3/gaia-dev_{s}.parquet"); d = pd.read_parquet(f"step3/dev_{s}.parquet")
        truth = d.set_index("source_id").tess_period if "tess_period" in d else T.ogle_period
        g["truth"] = g.source_id.map(truth); g["theirs"] = False; g["setname"] = f"dev_{s}"; out.append(g)
    D = pd.concat(out, ignore_index=True)
    D = D[D.truth.notna() & (D.truth > 0)].copy()
    # 3a's development sets were drawn from step 2's scored sets: 500 stars stand in two sets with identical rows (dev_tess is
    # tess; dev_disk and dev_bulge overlap test and known). One row a star, step 2's set first (found 12-30 23:5x).
    D = D.drop_duplicates("source_id", keep="first")
    for c in ("ra", "dec", "g_mag", "p_other", "ogle_relation"):
        D[c] = D.source_id.map(T[c])
    D["dr4"] = D.source_id.map(T.period)
    D["b"] = np.abs(lat(D.ra, D.dec))
    D["sky"] = np.where(D.setname.isin(OFF), "off", "ogle")
    D["exact_truth"] = D.sky == "ogle"                                 # OGLE's periods judge `right`; the others up to two only
    ans = D.route == "joint"
    r = np.full(len(D), "none", object)
    r[ans.to_numpy()] = [rel(1 / p, t) for p, t in zip(D.period[ans], D.truth[ans])]
    D["rel"] = r; D["two"] = np.isin(r, ["1/1", "1/2", "2/1"]); D["right"] = r == "1/1"
    D["dr4same"] = ans & same_up_to_two(D.period.to_numpy(float), D.dr4.to_numpy(float))
    D["dr4wrong"] = ~same_up_to_two(D.dr4.to_numpy(float), D.truth.to_numpy(float))
    D["fit"] = ans & ~D.dr4same & D.dr4wrong & ~D.theirs.fillna(False).astype(bool)
    return D.reset_index(drop=True)


def X_A(D): return features(D)
def X_B(D):
    """(A) with the log of Gaia's readings, G less 17 (0 without a magnitude) and the plane (|b| under 10; not without a position)."""
    return np.column_stack([features(D), np.log(np.clip(D.ng.to_numpy(float), 10, 400)), np.nan_to_num(D.g_mag.to_numpy(float) - 17), (D.b < 10).to_numpy()])
def X_S(D): return features1(D)[:, [0, 1, 3]]                          # features1 less its route column (all `joint` here)


def loss(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def cv(D, X, folds=10, seed=3202):
    """Held-out P(up to two) for the fitting rows, and each fold's mean log-loss."""
    F = D[D.fit]; y = F.two.to_numpy(float); Xf = X(F); k = np.random.default_rng(seed).permutation(len(F)) % folds
    p = np.zeros(len(F)); L = []
    for i in range(folds):
        p[k == i] = np.minimum(expit(Xf[k == i] @ fitted(Xf[k != i], y[k != i], 2.)), CAP_TWO); L.append(loss(y[k == i], p[k == i]).mean())
    return pd.Series(p, F.index), np.array(L)


def table(D, by, said="said"):
    g = D.groupby(by, observed=True)
    return g.agg(n=("two", "size"), said=(said, "mean"), two=("two", "mean"), right=("right", "mean")).round(3)


def fifths(D, said="said"):
    q = pd.qcut(D[said].rank(method="min"), 5, labels=False, duplicates="drop")       # ties kept together
    return D.groupby(q).agg(n=("two", "size"), said=(said, "mean"), two=("two", "mean")).round(3)


def short(said, found):
    """The scorer's rule (step3g_test.short): off on a shortfall past 5 points and 2 standard errors (the root of the sum
    of p(1 - p), over n); an exact binomial at the mean under 20 answers."""
    from scipy.stats import binom
    said = np.asarray(said, float); n = len(said)
    if not n:
        return False
    S = said.mean(); k = int(np.sum(found)); d = S - k / n
    if n < 20:
        return d > .05 and binom.cdf(k, n, S) < .0228
    return d > .05 and d > 2 * np.sqrt(np.sum(said * (1 - said))) / n


def verdicts(P2, PR, two, right, faint):
    """The four judged criteria on one test: (1) P(up to two) said 0.9 or more, (2) fifths, (3) P(right) on (1)'s answers,
    (4) every answer at G 19.5 and fainter."""
    top = P2 >= .9
    q = pd.qcut(pd.Series(P2).rank(method="min"), 5, labels=False, duplicates="drop").to_numpy()
    return (short(P2[top], two[top]), any(short(P2[q == k], two[q == k]) for k in np.unique(q)),
            short(PR[top], right[top]), short(P2[faint], two[faint]))


RATIOS = {"3/2": 1.5, "2/3": 2 / 3, "3": 3., "1/3": 1 / 3, "4": 4., "1/4": .25, "4/3": 4 / 3, "3/4": .75}


def simple_ratio(x):
    for k, v in RATIOS.items():
        if abs(x / v - 1) < .01:
            return k
    return ""


def offsets(F, col):
    """Each set's logit offset from the held-out odds `col` (the one-parameter fit), its standard error, and chi-squared
    over sets of 20 or more: how far development's own sets scatter around f."""
    from step3g_odds import lf
    out = {}
    for s, v in F.groupby("setname"):
        y = v.two.to_numpy(float); L = lf(v[col].to_numpy(float)); d, h = 0., 1.
        for _ in range(40):
            p = expit(L + d); h = np.sum(p * (1 - p)); d += np.sum(y - p) / max(h, 1e-9)
        out[s] = (round(float(d), 3), round(float(1 / np.sqrt(h)), 3), len(v))
    chi = sum((d / se) ** 2 for d, se, n in out.values() if n >= 20); k = sum(n >= 20 for _, _, n in out.values())
    return out, round(float(chi), 1), k


def pool_sim(F, R, O, n_sims=1000, seed=3204):
    """THE TEST simulated on the pools as they are (catalogue columns: p_other, G, OGLE's relation to DR4's period, and
    `g_num_obs` for the number of Gaia readings). A DR4-wrong pool star is drawn from development's DR4-wrong rows in OGLE's
    sky with its relation group (3/2, other, the rest), G band (17, 18, 19) and readings band (60, 80), falling back to
    relation and G, then relation; an agreeing one from the agreeing set's answers; DR4's own period set apart at w(p) and
    a. Outcomes: (a) the stated odds exactly right; (b) by kind, f right for DR4-wrong stars and r for agreeing ones;
    (c) (b) with each pool's f off by N(0, sigma) in logit; (d) development's own outcomes for the rows drawn (a replay:
    its sampling noise taken as truth). A truth error e takes a right answer away."""
    import step3g_odds as Q
    rng = np.random.default_rng(seed)
    E = pd.read_parquet("eb_core.parquet", columns=["source_id", "g_num_obs"]).set_index("source_id").g_num_obs
    P = pd.concat([pd.read_parquet(f"step3g/pool_{n}.parquet").assign(pool=n) for n in ("disk", "clouds", "edge")], ignore_index=True)
    P["ngc"] = P.source_id.map(E).fillna(60)
    P["agree"] = P.ogle_relation.isin(["1/1", "1/2", "2/1"])
    grp = lambda v: v.where(v.isin(["other", "3/2"]), "rest").to_numpy()
    gb = lambda g: np.digitize(np.asarray(g, float), [17, 18, 19]); nb = lambda n: np.digitize(np.asarray(n, float), [60, 80])
    W = F[F.exact_truth].reset_index(drop=True)
    W["s"] = expit(Q.X_s(W) @ np.asarray(O["share"])); Rr = R.reset_index(drop=True).copy(); Rr["s"] = 0.
    keys = list(zip(grp(W.ogle_relation.fillna("other")), gb(W.g_mag), nb(W.ng)))
    cells = {}
    for i, (k, g, n) in enumerate(keys):
        for key in ((k, g, n), (k, g), (k,)):
            cells.setdefault(key, []).append(i)
    pk = list(zip(grp(P.ogle_relation.fillna("other")), gb(P.g_mag), nb(P.ngc)))
    pick = [next(c for c in ((k, g, n), (k, g), (k,)) if len(cells.get(c, [])) >= 8) for k, g, n in pk]
    groups = {}
    for j, c in enumerate(pick):
        if not P.agree.iat[j]:
            groups.setdefault(c, []).append(j)
    p = P.p_other.to_numpy(float); ag = P.agree.to_numpy(); faint_all = P.g_mag.to_numpy(float) >= 19.5
    pool_id = P.pool.map({"disk": 0, "clouds": 1, "edge": 2}).to_numpy()
    wf, ws, wt, wr = (W[c].to_numpy(float) for c in ("f_held", "s", "two", "right"))
    rf, rs, rt, rr = (Rr[c].to_numpy(float) for c in ("f", "s", "two", "right"))
    out = {}; sizes = []
    for scen in ("a", "b", "c0.15", "c0.3", "d"):
        for e in (0., .01, .02):
            fails = np.zeros(5)
            for it in range(n_sims):
                keep = rng.random(len(P)) >= np.where(ag, O["a"], Q.w_of(p, O))
                f = np.empty(len(P)); s = np.empty(len(P)); tr = np.empty(len(P)); rt_ = np.empty(len(P))
                for c, js in groups.items():
                    idx = np.asarray(cells[c])[rng.integers(len(cells[c]), size=len(js))]
                    f[js], s[js], tr[js], rt_[js] = wf[idx], ws[idx], wt[idx], wr[idx]
                ja = np.where(ag)[0]; idx = rng.integers(len(Rr), size=len(ja))
                f[ja], s[ja], tr[ja], rt_[ja] = rf[idx], rs[idx], rt[idx], rr[idx]
                m = keep
                q = Q.q_of(p[m], f[m], O)
                P2 = np.minimum(q * f[m] + (1 - q) * O["r"], O["cap_two"]); PR = np.minimum(q * f[m] * s[m], O["cap_one"])
                u = rng.random(m.sum()); lost = rng.random(m.sum()) < e
                if scen == "a":
                    two = u < P2; right = u < PR
                elif scen == "d":
                    two, right = tr[m].astype(bool), rt_[m].astype(bool)
                else:
                    ft = f[m].copy()
                    if scen.startswith("c"):
                        d = rng.normal(0, float(scen[1:]), 3)[pool_id[m]]
                        ft = np.where(ag[m], ft, expit(np.log(ft / (1 - ft)) + d))
                    pt = np.where(ag[m], O["r"], ft); two = u < pt; right = (u < np.where(ag[m], 0., ft * s[m]))
                two = two & ~lost; right = right & ~lost
                v = verdicts(P2, PR, two, right, faint_all[m])
                fails += np.r_[v, any(v)]
                if scen == "a" and e == 0 and it < 200:
                    sizes.append((m.sum(), int(ag[m].sum()), int((P2 >= .9).sum()), int(faint_all[m].sum()), int((P2[faint_all[m]] >= .9).sum()), float(P2.mean())))
            out[f"{scen} {e:.2f}"] = (fails / n_sims).round(4).tolist()
    return out, np.mean(sizes, axis=0)


def main():
    import step3g_odds as Q
    D = rows(); pd.set_option("display.width", 220)
    print(len(D), "stars with a truth (one row a star);", int((D.route == "joint").sum()), "answers;", int(D.fit.sum()), "fitting rows (DR4 wrong, not DR4's own period, not the list's mistake)")
    print(pd.crosstab(D.setname, [D.route == "joint", D.dr4same], margins=True).to_string())

    print("\n== 1. The draft's rule: (B) if it beats (A) by more than the folds' standard error and isn't worse calibrated off OGLE's sky")
    pA, LA = cv(D, X_A); pB, LB = cv(D, X_B)
    X_B2 = lambda E: Q.X_f(E)[:, :8]                                    # draft 2's f: (B), G capped, no flags (ng clipped at 150 now)
    pB2, LB2 = cv(D, X_B2); pf, Lf = cv(D, Q.X_f)
    d = LA - LB
    print(f"ten-fold log-loss: A {LA.mean():.4f}, B {LB.mean():.4f}; A less B {d.mean():.4f} +- {d.std(ddof=1) / np.sqrt(len(d)):.4f} (folds' standard error)")
    d2 = LB2 - Lf
    print(f"draft 2's f (B, G capped) {LB2.mean():.4f}; with the two flags {Lf.mean():.4f}: better by {d2.mean():.4f} +- {d2.std(ddof=1) / np.sqrt(len(d2)):.4f}")
    F = D[D.fit].copy(); F["said"] = pA; F["saidB"] = pB; F["f2"] = pB2; F["f"] = pf
    for name, s in (("A", "said"), ("B", "saidB")):
        print(f"\nform {name}, off OGLE's sky, by fifths of said odds:\n" + fifths(F[F.sky == "off"], s).to_string())
        print(f"form {name}, OGLE's sky, by fifths:\n" + fifths(F[F.sky == "ogle"], s).to_string())

    print("\n== 2. f (form B, G capped at 19.5, ng clipped at 150, the ratio and 0.5-1 d flags), held out; f2 = draft 2's (no flags)")
    F["at_ratio"] = Q.at_ratio(F); F["mid"] = Q.mid(F)
    F["gband"] = pd.cut(F.g_mag, [0, 14, 16, 17, 18, 19, 19.5]); F["ngband"] = pd.cut(F.ng, [0, 40, 60, 80, 100, 150, 2000])
    F["mband"] = pd.cut(np.log10(F.margin.clip(1, 1e6)), [-1, 1, 1.5, 2, 2.5, 3, 7]); F["plane"] = F.b < 10
    F["pband"] = pd.cut(F.period, [0, .5, 1, 2, 4, 8, 16, 1e4])
    for by in (["sky", "at_ratio"], ["sky", "pband"], "setname", "sky", "gband", "ngband", "mband", "plane"):
        t = F.groupby(by, observed=True).agg(n=("two", "size"), f2=("f2", "mean"), f=("f", "mean"), two=("two", "mean"), right=("right", "mean")).round(3)
        print(f"\nby {by}:\n" + t.to_string())
    print("\nf by fifths, each sky:")
    for sk in ("ogle", "off"):
        print(sk + ":\n" + fifths(F[F.sky == sk], "f").to_string())
    for col in ("f2", "f"):
        o, chi, k = offsets(F, col)
        print(f"sets' logit offsets from {col} (offset, its standard error, n): {o}; chi-squared {chi} on {k} sets")
    top = F[F.f >= .9]; ex = top[top.exact_truth]
    print(f"\nf 0.9 or more: {len(top)} of {len(F)} ({len(top) / len(F):.1%}); said {top.f.mean():.3f}, up to two {top.two.mean():.3f} (misses {int((~top.two).sum())});"
          f" OGLE judges {len(ex)}: up to two {ex.two.mean():.3f}, right {ex.right.mean():.3f}; at the cap {(F.f >= CAP_TWO - 1e-9).sum()}, found {F[F.f >= CAP_TWO - 1e-9].two.mean():.3f}")
    print("top group by sky and readings:", top.groupby(["sky", pd.cut(top.ng, [0, 60, 80, 100, 2000])], observed=True).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_dict("index"))

    print("\n== 3. The final odds' pieces (step3g_odds.py), fitted on all of development")
    ans = D[D.route == "joint"]
    A = ans[ans.setname == "agree"]; R = A[~A.dr4same].copy()
    Wans = ans[ans.dr4wrong & (ans.setname != "agree")]
    a = float(A.dr4same.mean())
    F["f_held"] = F.f
    O = Q.fit(F, R, a, Wans)
    print(f"a = {a:.3f} (DR4's own period back when DR4 is right: {int(A.dr4same.sum())} of {len(A)}); r = {O['r']:.3f} ({int(R.two.sum())} of {len(R)} up to two,"
          f" all {R[R.two].rel.unique().tolist()}), right {O['r_right']:.3f}")
    print(f"w(p): logit w = {O['w'][0]:.3f} + {O['w'][1]:.3f} logit p (mean {O['w_mean']:.3f} of {O['n_w']}); by band of p, found against fitted:",
          Wans.groupby(pd.cut(Wans.p_other, [.5, .7, .9, .95, .98, 1.0001]), observed=True).apply(
              lambda v: (len(v), round(float(v.dr4same.mean()), 3), round(float(Q.w_of(v.p_other, O).mean()), 3))).to_dict())
    print(f"h(x) = {O['h'][0]:.3f} + {O['h'][1]:.3f} max(0, logit f)   (OGLE's sky: {O['n_W']} DR4-wrong answers against {O['n_R']} of the agreeing set's)")
    W = F[F.exact_truth]; Rf = Q.f_of(R, O)
    t = pd.DataFrame({"W": pd.cut(W.f, [0, .1, .3, .5, .7, .9, 1]).value_counts(sort=False) / len(W), "R": pd.cut(pd.Series(Rf), [0, .1, .3, .5, .7, .9, 1]).value_counts(sort=False) / len(R)})
    t["ratio"] = t.W / t.R; print("density ratio by band of f (W share, R share, ratio):\n" + t.round(3).to_string())
    print("f coefficients (level, log margin, period over 8 d, chi over 3, period under 0.5 d, log ng, G less 17 capped, plane, at_ratio, 0.5-1 d):", np.round(O["f"], 3).tolist())
    print("share coefficients (level, logit share, both dips seen):", np.round(O["share"], 3).tolist())
    R["f"] = Rf; R["two_said"], R["right_said"], _, R["q"] = Q.odds(R, O)
    print(f"the agreeing set's {len(R)} answers: f mean {R.f.mean():.3f} (0.9 or more: {int((R.f >= .9).sum())}; at the ratio {int(Q.at_ratio(R).sum())});"
          f" final P(up to two) mean {R.two_said.mean():.3f}, q mean {R.q.mean():.3f}; found up to two {R.two.mean():.3f}")
    def two_at(p, f):
        q = Q.q_of([p], [f], O)[0]; return round(float(min(q * f + (1 - q) * O["r"], CAP_TWO)), 3)
    ps, fs = (.55, .7, .86, .95, .99), (.1, .3, .5, .7, .9, .95, .97)
    print("final P(up to two) at p_other (rows) and f (columns):")
    print(pd.DataFrame([[two_at(p, f) for f in fs] for p in ps], index=[f"p {p}" for p in ps], columns=[f"f {f}" for f in fs]).to_string())
    print("set-apart stars' P(DR4's period right up to two) at p 0.6, 0.8, 0.9, 0.97, 0.99:", np.round(Q.dr4_right(np.array([.6, .8, .9, .97, .99]), O), 3).tolist())
    os.makedirs("step3g", exist_ok=True); Q.save(O, "step3g/odds.json")
    F.drop(columns=["gband", "ngband", "mband", "pband"]).to_parquet("step3g/dev-rows.parquet", index=False)

    print("\n== 4. The excuse rule, part (a), on development's misses in OGLE's sky (OGLE's own readings, 40 or more, lead over 50)")
    if os.path.exists("step3g/dev-excuse.parquet"):
        E = pd.read_parquet("step3g/dev-excuse.parquet")
        E = E.merge(pd.concat([F[["source_id", "f"]], R[["source_id", "f"]]]), on="source_id", how="left")
        E["excused"] = (E.own_n >= 40) & (E.lead > 50)
        E["simple"] = [simple_ratio(x) for x in E.ratio]
        E["kind"] = np.where(E.setname == "agree", "agreeing", "DR4 wrong")
        print(f"misses {len(E)}; with 40 or more of OGLE's readings {int((E.own_n >= 40).sum())}; excused {int(E.excused.sum())}")
        print(E.groupby(["kind", pd.cut(E.f, [0, .3, .5, .7, .9, 1])], observed=True).agg(n=("excused", "size"), excused=("excused", "sum"),
              lead_median=("lead", "median")).round(1).to_string())
        x = E[E.excused]
        if len(x):
            print("excused:"); print(x[["source_id", "setname", "ogle_id", "period", "truth", "ratio", "simple", "lead", "own_n", "f"]].round(4).to_string(index=False))
    else:
        print("not yet: step3g/dev-excuse.parquet (step3g_ogle.py excuse)")

    print("\n== 5. THE TEST simulated on the pools (catalogue columns; see pool_sim): failure rates of (1), (2), (3), (4) and any")
    res, sz = pool_sim(F, R, O)
    print(f"expected: answers {sz[0]:.0f} ({sz[1]:.0f} of agreeing stars); said 0.9 or more {sz[2]:.0f}; at G 19.5 and fainter {sz[3]:.0f} ({sz[4]:.0f} said 0.9 or more);"
          f" said P(up to two) mean {sz[5]:.3f}")
    names = {"a": "odds exactly right", "b": "by kind (f, r)", "c0.15": "by kind, each pool's f off N(0, 0.15) in logit",
             "c0.3": "by kind, each pool's f off N(0, 0.3)", "d": "replay of development's own outcomes"}
    for k, v in res.items():
        sc, e = k.split()
        print(f"  {names[sc]:48s} truth error {float(e):.0%}:  (1) {v[0]:.3f}  (2) {v[1]:.3f}  (3) {v[2]:.3f}  (4) {v[3]:.3f}  any {v[4]:.3f}")
    json.dump(dict(answers=float(sz[0]), agreeing_answers=float(sz[1]), top=float(sz[2]), faint=float(sz[3]), faint_top=float(sz[4]),
                   said_mean=float(sz[5]), rates=res, order=["c1", "c2", "c3", "c4", "any"]), open("step3g/sim.json", "w"), indent=1)


if __name__ == "__main__":
    main()
