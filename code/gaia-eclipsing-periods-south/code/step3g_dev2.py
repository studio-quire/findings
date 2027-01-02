"""Part 5's development reading, second look (design-step3g.md, "Development, read"): what the first reading
(`step3g_dev.py` -> runs/sky/step3g/dev-reading.txt) left open before (A) or (B) and the criteria's allowance are fixed.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_dev2.py > runs/sky/step3g/dev-reading-2.txt     (from the repo root)

Spent stars only (step 2's four scored sets and 3a's development sets, searched with Gaia alone), plus catalogue columns
of the target and the pools (G, p_other, position, OGLE's relation to Gaia's period: no answer, no light curve).
Prints: form (B)'s held-out tables beside (A)'s; G within each sky; the agreeing stars' answers under both forms; how
often the answer is DR4's own period, DR4 right and wrong; the target's and the pools' mix beside development's; and
which development misses have OGLE's own readings cached (for the excuse rule).
Rowen (Claude Opus 5.5), 2026-12-30."""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3g_dev as G3                     # chdirs to runs/sky
from step2_run import expit

pd.set_option("display.width", 220)


def said_with(D, X, w, cap=G3.CAP_TWO):
    return np.minimum(expit(X(D) @ np.asarray(w)), cap)


def main():
    D = G3.rows()
    pA, LA = G3.cv(D, G3.X_A); pB, LB = G3.cv(D, G3.X_B)
    F = D[D.fit].copy(); F["said"] = pA; F["saidB"] = pB
    F["gband"] = pd.cut(F.g_mag, [0, 14, 16, 17, 18, 19, 22]); F["ngband"] = pd.cut(F.ng, [0, 40, 60, 80, 100, 150, 2000])
    F["mband"] = pd.cut(np.log10(F.margin.clip(1, 1e6)), [-1, 1, 1.5, 2, 2.5, 3, 7])
    F["plane"] = F.b < 10

    print("== 1. Form B held out, the same tables as A's (said = A, saidB = B; both ten-fold, the same folds)")
    for by in ("setname", "sky", "gband", "ngband", "mband", "plane"):
        g = F.groupby(by, observed=True)
        t = g.agg(n=("two", "size"), A=("said", "mean"), B=("saidB", "mean"), two=("two", "mean"), right=("right", "mean")).round(3)
        print(f"\nby {by}:\n" + t.to_string())

    print("\n== 2. G within each sky (does fainter mean more often right inside one sky?)")
    t = F.groupby(["sky", "gband"], observed=True).agg(n=("two", "size"), A=("said", "mean"), B=("saidB", "mean"), two=("two", "mean")).round(3)
    print(t.to_string())
    print("\nG within OGLE's sky by set (bulge, disk, test, known):")
    t = F[F.sky == "ogle"].groupby(["setname", "gband"], observed=True).agg(n=("two", "size"), A=("said", "mean"), B=("saidB", "mean"), two=("two", "mean")).round(3)
    print(t.to_string())
    print("\nmargin band within sky (what the odds rest on):")
    t = F.groupby(["sky", "mband"], observed=True).agg(n=("two", "size"), A=("said", "mean"), B=("saidB", "mean"), two=("two", "mean")).round(3)
    print(t.to_string())

    print("\n== 3. Top group (said 0.9 or more), each form, held out")
    for name, s in (("A", "said"), ("B", "saidB")):
        top = F[F[s] >= .9]
        ex = top[top.exact_truth]
        print(f"form {name}: {len(top)} of {len(F)} ({len(top) / len(F):.1%}); said {top[s].mean():.3f}, up to two {top.two.mean():.3f}"
              f" (misses {int((~top.two).sum())}); OGLE judges {len(ex)}: up to two {ex.two.mean():.3f}, right {ex.right.mean():.3f};"
              f" at the cap {(F[s] >= G3.CAP_TWO - 1e-9).sum()}, found {F[F[s] >= G3.CAP_TWO - 1e-9].two.mean():.3f}")
        print("   by sky:", top.groupby("sky").agg(n=("two", "size"), said=(s, "mean"), two=("two", "mean")).round(3).to_dict("index"))
        print("   by G band:", top.groupby("gband", observed=True).agg(n=("two", "size"), two=("two", "mean")).round(3).to_dict("index"))
    print("\nform B's top-group misses (OGLE judges where exact_truth):")
    m = F[(F.saidB >= .9) & ~F.two]
    print(m[["source_id", "setname", "g_mag", "ng", "period", "truth", "dr4", "rel", "margin", "saidB", "said"]].round(4).to_string(index=False))

    print("\n== 4. P(right) for the top group: share model (features1 less route) fitted ten-fold on rows right up to two in OGLE's sky")
    O = json.load(open("step3g/odds-dev.json"))
    S = F[F.two & F.exact_truth]
    k = np.random.default_rng(3205).permutation(len(S)) % 10; share = np.zeros(len(S))
    Xs = G3.X_S(S); yr = S.right.to_numpy(float)
    for i in range(10):
        share[k == i] = expit(Xs[k == i] @ G3.fitted(Xs[k != i], yr[k != i], 2.))
    S = S.assign(share=share)
    print(f"held-out share on {len(S)} rows: said {share.mean():.3f}, found {yr.mean():.3f}")
    for name, s in (("A", "said"), ("B", "saidB")):
        E = F[F.exact_truth].copy()
        E["share"] = expit(G3.X_S(E) @ np.asarray(O["share"]))     # in-sample share (its fitting rows are these' right-up-to-two ones)
        E["p_right"] = np.minimum(E[s] * E.share, O["cap_one"])
        top = E[E[s] >= .9]
        print(f"form {name}, OGLE judges, said up to two 0.9 or more: {len(top)}; P(right) said {top.p_right.mean():.3f}, found {top.right.mean():.3f}")

    print("\n== 5. The agreeing stars (DR4 right by OGLE; `agree`, not fitted): their answers under both forms (odds fitted on all fitting rows)")
    A = D[(D.setname == "agree") & (D.route == "joint")].copy()
    A["A"] = said_with(A, G3.X_A, O["A"]); A["B"] = said_with(A, G3.X_B, O["B"])
    a = A[~A.dr4same]
    print(f"{len(A)} answers; DR4's own up to two {int(A.dr4same.sum())} ({A.dr4same.mean():.3f}); the other {len(a)}: right up to two {int(a.two.sum())}")
    for c in ("A", "B"):
        print(f"  form {c} on those {len(a)}: mean said {a[c].mean():.3f}; said 0.9 or more {int((a[c] >= .9).sum())}; 0.5 or more {int((a[c] >= .5).sum())};"
              f" quartiles {np.round(np.quantile(a[c], [.25, .5, .75]), 3).tolist()}")
    print("  their margins:", np.round(np.quantile(a.margin, [.1, .25, .5, .75, .9, 1.]), 1).tolist(),
          "; the fitting rows':", np.round(np.quantile(F.margin, [.1, .25, .5, .75, .9, 1.]), 1).tolist())
    print("  form B said by band, agreeing answers against fitting rows:")
    bands = [0, .1, .3, .5, .7, .9, 1]
    print(pd.DataFrame({"agree": pd.cut(a.B, bands).value_counts().sort_index(), "fit": pd.cut(F.saidB, bands).value_counts().sort_index()}).to_string())
    big = a[a.B >= .5]
    if len(big):
        print("  agreeing answers with B 0.5 or more:")
        print(big[["source_id", "g_mag", "ng", "period", "truth", "dr4", "rel", "margin", "A", "B", "p_other"]].round(4).to_string(index=False))

    print("\n== 6. How often the answer is DR4's own period (set apart), by DR4 right or wrong")
    ans = D[D.route == "joint"]
    for nm, d in (("DR4 wrong (all sets but agree)", ans[ans.dr4wrong & (ans.setname != "agree")]), ("DR4 right (agree)", ans[ans.setname == "agree"]),
                  ("DR4 right (other sets)", ans[~ans.dr4wrong & (ans.setname != "agree")])):
        print(f"  {nm}: {len(d)} answers, DR4's own up to two {d.dr4same.mean():.3f}")
    print("  DR4 wrong, by set:", ans[ans.dr4wrong & (ans.setname != "agree")].groupby("setname").dr4same.mean().round(3).to_dict())
    print("  DR4 wrong, by G band:", ans[ans.dr4wrong & (ans.setname != "agree")].groupby(pd.cut(ans.g_mag, [0, 14, 16, 17, 18, 19, 22]), observed=True).dr4same.agg(["size", "mean"]).round(3).to_dict("index"))
    th = D[D.theirs.fillna(False).astype(bool)]
    print(f"  rows step 2's scoring called the list's mistake (left out of the fit): {len(th)}", th.setname.value_counts().to_dict())

    print("\n== 7. The mix: development, the pools, the target (catalogue columns only)")
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec", "g_mag", "p_other", "sky"]).set_index("source_id")
    R = pd.read_parquet("rest/rest.parquet", columns=["source_id"])
    P2 = pd.read_parquet("step3/public-v2.parquet")
    pcol = "period" if "period" in P2 else None
    answered = set(P2.source_id[P2[pcol].notna()]) if pcol else set()
    tgt = R[~R.source_id.isin(answered)].source_id
    print(f"public-v2 rows {len(P2)}, with a period {len(answered)}; target (rest less those) {len(tgt)}")
    def mix(ids, name):
        x = T.reindex(ids); b = np.abs(G3.lat(x.ra, x.dec))
        g = x.g_mag
        return dict(set=name, n=len(x), G_med=round(float(g.median()), 2), G_under17=round(float((g < 17).mean()), 3), G_17_19=round(float(((g >= 17) & (g < 19)).mean()), 3),
                    G_19up=round(float((g >= 19).mean()), 3), plane=round(float((b < 10).mean()), 3), south=round(float((x.dec <= -28).mean()), 3),
                    p_other=round(float(x.p_other.mean()), 3), nopos=int(x.ra.isna().sum()))
    rows = [mix(F.source_id[F.sky == "ogle"], "dev fit, OGLE's sky"), mix(F.source_id[F.sky == "off"], "dev fit, off"), mix(D.source_id[D.setname == "agree"], "dev agree")]
    pools = {}
    for p in ("disk", "clouds", "edge"):
        q = pd.read_parquet(f"step3g/pool_{p}.parquet"); pools[p] = q
        wrong = ~q.ogle_relation.isin(["1/1", "1/2", "2/1"])
        rows += [mix(q.source_id[wrong], f"pool {p}, judged"), mix(q.source_id[~wrong], f"pool {p}, agreeing")]
    rows.append(mix(tgt, "target"))
    print(pd.DataFrame(rows).to_string(index=False))
    print("\nstep 1's p_other against the pools' own agreeing share (is it calibrated there?):")
    for p, q in pools.items():
        agree = q.ogle_relation.isin(["1/1", "1/2", "2/1"])
        print(f"  {p}: agreeing {agree.mean():.3f} of {len(q)}; mean 1 - p_other {1 - q.p_other.mean():.3f}; by p_other band:",
              q.groupby(pd.cut(q.p_other, [.5, .7, .9, .97, 1.0001]), observed=True).apply(lambda d: (round(float(d.ogle_relation.isin(['1/1', '1/2', '2/1']).mean()), 3), round(float(1 - d.p_other.mean()), 3), len(d))).to_dict())
    rg = pd.read_parquet("step3/gaia-restg.parquet", columns=["source_id", "ng"])
    rg = rg[rg.source_id.isin(set(tgt))]
    print("\nGaia readings (ng) of the target's rows in the column (only ng is read):", np.round(np.quantile(rg.ng.dropna(), [.1, .25, .5, .75, .9]), 0).tolist(), f"of {rg.ng.notna().sum()}")
    print("development fitting rows' ng: OGLE's sky", np.round(np.quantile(F.ng[F.sky == "ogle"], [.1, .25, .5, .75, .9]), 0).tolist(),
          "; off", np.round(np.quantile(F.ng[F.sky == "off"], [.1, .25, .5, .75, .9]), 0).tolist())

    print("\n== 8. Development misses in OGLE's sky and OGLE's own readings (cached in ogle_lc/)")
    O2 = pd.concat([pd.read_parquet(f, columns=["source_id", "ogle_id"]) for f in ("step2/scored-test.parquet", "step2/scored-known.parquet")]
                   + [pd.read_parquet(f"step3/dev_{s}.parquet", columns=["source_id", "ogle_id"]) for s in ("disk", "bulge")]).drop_duplicates("source_id").set_index("source_id").ogle_id
    M = F[F.exact_truth & ~F.two].copy(); M["ogle_id"] = M.source_id.map(O2)
    M["cached"] = [isinstance(i, str) and os.path.exists(f"ogle_lc/{i}.npy") for i in M.ogle_id]
    print(f"misses {len(M)}; with an OGLE id {M.ogle_id.notna().sum()}; cached {int(M.cached.sum())}; top group (B 0.9+) misses {int((M.saidB >= .9).sum())}, cached {int(M.cached[M.saidB >= .9].sum())}")
    M[["source_id", "ogle_id", "setname", "saidB", "said"]].to_parquet("step3g/dev-misses-ogle.parquet", index=False)


if __name__ == "__main__":
    main()
