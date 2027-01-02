"""Fable 5.2, 12-31: (1) the fresh test's false-failure rates with stand-ins matched to the fresh pools' catalogue mix
(OGLE's relation to DR4's period, and the pools' lowest p_binary band) rather than scaled by size; (2) an at-ratio x
over-8-d term; (3) a southern-bulge fresh sky, counted. Seen pools, development and catalogue columns only.
Run from the repo root: runs/venv-sky/Scripts/python.exe -I sky/review-step3g-after-1231/fable/b_sim.py"""
import os, sys, json
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, "sky"))
import numpy as np, pandas as pd
import step3g_odds as Q
os.chdir(ROOT); R = "runs/sky/"
O = json.load(open(R + "step3g/odds-shape.json")); SIG = tuple(O["sigma_clip"])
ex = lambda x: 1 / (1 + np.exp(-x)); lg = lambda p: np.log(p / (1 - p))
def X_shape(D):
    Xf = Q.X_f(D); ecc = (D.gap - .5).abs().to_numpy(float) > .02
    lost = sum(1 - 10 ** (-.4 * np.clip(D[c].to_numpy(float), 0, 20)) for c in ("depth1", "depth2"))
    return np.column_stack([np.delete(Xf, 7, axis=1), D.g_mag.to_numpy(float) >= O["step_at"], np.log(np.clip(D.sigma1.to_numpy(float), *SIG)), ecc, lost > 1.05]).astype(float), Xf[:, 7]
def f_shape(D):
    X, pl = X_shape(D); return np.minimum(ex(X @ np.asarray(O["f"]) + O["plane"] * pl), O["cap_two"])
def short(S, F, d_se):                               # step3g_test.short for n >= 20
    return (S - F > .05) and (S - F > 2 * d_se)
tag = "pool_disk-pool_clouds-pool_edge"
A = pd.read_parquet(R + f"step3g/scored-{tag}.parquet"); B = pd.read_parquet(R + f"step3g/scored-{tag}-apart.parquet")
two, right, f, q = Q.odds(A, O, f=f_shape(A)); A["ps"] = two; A["pr"] = right; B["ps"] = np.nan; B["pr"] = np.nan
A["atr"] = Q.at_ratio(A); B["atr"] = False
P = pd.concat([A, B], ignore_index=True)
T = pd.read_parquet(R + "table-public.parquet", columns=["source_id", "p_binary"])
P = P.merge(T, on="source_id", how="left")
cls = lambda rel: np.where(rel.isin(["1/1", "1/2", "2/1"]), "agreeing", np.where(rel == "3/2", "3/2", np.where(rel == "other", "other", "rest")))
P["cls"] = cls(P.ogle_relation)
print("1. the pools under the shape refit: answers said 0.9 or more a star, by OGLE's relation and p_binary")
P["pb"] = pd.cut(P.p_binary, [.9, .95, .98, 1.001])
t = P[P.set != "pool_edge"].groupby(["set", "cls", "pb"], observed=True).agg(stars=("ps", "size"), top=("ps", lambda s: (s >= .9).mean())).round(3)
print(t.unstack(2).to_string())
rng = np.random.default_rng(5201); N = 3000; out = {}
for fresh, pool in (("fresh_disk", "pool_disk"), ("fresh_clouds", "pool_clouds")):
    Fd = pd.read_parquet(R + f"step3g/{fresh}.parquet"); Fd["cls"] = cls(Fd.ogle_relation)
    need = Fd.cls.value_counts().to_dict()
    print(f"\n{fresh}: {len(Fd)} stars, by relation {need}; {pool}: {P[P.set == pool].cls.value_counts().to_dict()}")
    for band, lab in ((None, "matched on relation"), (.95, "matched on relation, stand-ins at p_binary 0.90-0.95 only")):
        S = P[(P.set == pool) & ((P.p_binary <= band) if band else True)]
        groups = {c: S[S.cls == c] for c in need}
        exp_top = sum(need[c] * (groups[c].ps >= .9).mean() for c in need)
        exp_ratio = sum(need[c] * ((groups[c].ps >= .9) & groups[c].atr).mean() for c in need)
        res = {}; ns = []
        for err in (0., .01, .02):
            fails = np.zeros((N, 2), bool)
            for k in range(N):
                p2 = []; pr = []
                for c, n in need.items():
                    g = groups[c]; i = rng.integers(0, len(g), n); a = g.ps.to_numpy()[i]; m = a >= .9
                    p2.append(a[m]); pr.append(g.pr.to_numpy()[i][m])
                p2 = np.concatenate(p2); pr = np.concatenate(pr); ns.append(len(p2))
                if len(p2) < 20: continue
                u = rng.random(len(p2)); lost = rng.random(len(p2)) < err
                y2 = (u < p2) & ~lost; yr = (u < pr) & ~lost
                fails[k, 0] = short(p2.mean(), y2.mean(), np.sqrt((p2 * (1 - p2)).sum()) / len(p2))
                fails[k, 1] = short(pr.mean(), yr.mean(), np.sqrt((pr * (1 - pr)).sum()) / len(pr))
            res[f"{err:.2f}"] = dict(f1=float(fails[:, 0].mean()), f3=float(fails[:, 1].mean()), any=float(fails.any(axis=1).mean()))
        out[f"{fresh}, {lab}"] = dict(expected_top=round(float(exp_top), 1), at_ratio=round(float(exp_ratio), 1), rates=res)
        print(f"  {lab}: expected said 0.9 or more {exp_top:.0f} (at the ratio {exp_ratio:.0f}; the design's sim: {531 if fresh == 'fresh_disk' else 152}); median drawn {int(np.median(ns))}")
        for e, r in res.items(): print(f"     truth error {e}: (1') {r['f1']:.4f}  (3') {r['f3']:.4f}  either {r['any']:.4f}")
        n = int(np.median(ns)); S0 = .953; s = np.sqrt(S0 * (1 - S0) / n)
        print(f"     (1') fails below found {S0 - max(.05, 2 * s):.3f} at n {n} (said about {S0})")
json.dump(out, open("sky/review-step3g-after-1231/fable/b_sim.json", "w"), indent=1)

print("\n2. at the ratio over 8 d: one more term? (DR4-wrong rows, the shape refit's f as offset)")
D = pd.read_parquet(R + "step3g/dev-rows.parquet"); D = D[D.fit].copy(); D["fs"] = f_shape(D)
W = A[~A.theirs & ~A.agreeing].copy(); W["fs"] = f_shape(W)
from scipy.optimize import minimize
for nm, V in (("development", D), ("pools", W), ("both", pd.concat([D[["two", "fs", "period", "dr4"]], W[["two", "fs", "period", "dr4"]]]))):
    x0 = lg(np.clip(V.fs.to_numpy(float), .001, .999)); y = V.two.to_numpy(float); z = (Q.at_ratio(V) & (V.period > 8).to_numpy()).astype(float)
    X = np.column_stack([np.ones(len(V)), z])
    nll = lambda t: -np.sum(y * np.log(np.clip(ex(x0 + X @ t), 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - ex(x0 + X @ t), 1e-9, 1)))
    r = minimize(nll, np.zeros(2), method="BFGS"); e = np.sqrt(np.diag(r.hess_inv))
    v = V[z > 0]; print(f"  {nm:12s} n {int(z.sum()):3d} said {v.fs.mean():.3f} found {v.two.mean():.3f}; term {r.x[1]:+.2f} +- {e[1]:.2f}")

print("\n3. a sky no fit has seen: OGLE's bulge lists at dec -28 and south, p_binary 0.8-0.9 (catalogue columns)")
cols = ["source_id", "ra", "dec", "g_mag", "p_binary", "p_other", "sky", "ogle_id", "ogle_period", "ogle_relation"]
C = pd.read_parquet(R + "table-public.parquet", columns=cols)
Wt = C[(C.p_binary > .8) & (C.p_binary <= .9) & (C.p_other > .5) & C.ogle_id.notna() & (C.ogle_period > 0) & (C.sky == "ogle") & C.ogle_id.str.contains("-BLG-") & (C.dec <= -28)]
ag = Wt.ogle_relation.isin(['1/1', '1/2', '2/1'])
print(f"  {len(Wt)} stars; G 17 and fainter {int((Wt.g_mag >= 17).sum())}; G median {Wt.g_mag.median():.2f}; p_other mean {Wt.p_other.mean():.3f}; DR4 within two {ag.mean():.3f}; 3/2 among the others {(Wt.ogle_relation[~ag] == '3/2').mean():.3f}; dec {Wt.dec.min():.1f} to {Wt.dec.max():.1f}")
Do = D[D.sky == "ogle"]
print("  development's fitting rows in OGLE's sky: dec", round(Do.dec.min(), 1), "to", round(Do.dec.max(), 1), "; south of -28:", int((Do.dec <= -28).sum()), "of", len(Do))
bl = A.ogle_id.str.contains("-BLG-")
print("  the pools' BLG answers (edge pool):", int(bl.sum()), "; of them dec -28 and south:", int((bl & (A.dec <= -28)).sum()))
