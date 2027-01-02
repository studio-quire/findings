"""The mixture's pieces (a, w, r, h and its hinge), their dependence on p_other, G and ng; flags; the lists' mistakes."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, pandas as pd, common as C
pd.set_option("display.width", 220)
D = pd.read_parquet(C.OUT + "/D.parquet"); F = pd.read_parquet(C.OUT + "/F.parquet")
O = json.load(open(C.SKY + "/step3g/odds.json"))
A = D[(D.setname == "agree") & D.ans]; R = A[~A.dr4same].copy()
Wall = D[D.ans & D.dr4wrong & (D.setname != "agree")]
print(f"a {A.dr4same.mean():.4f} ({A.dr4same.sum()}/{len(A)})  w {Wall.dr4same.mean():.4f} of {len(Wall)}  r {R.two.mean():.4f} ({R.two.sum()}/{len(R)}) words {R.word.value_counts().to_dict()}")
print("agree set: dr4wrong by my 0.2% rule:", int(A.dr4wrong.sum()), "; ogle_relation:", A.ogle_relation.value_counts().to_dict())
print("agree set p_other quantiles:", np.round(np.quantile(A.p_other, [0, .1, .5, .9, 1]), 3).tolist(), " G:", np.round(np.quantile(A.g_mag, [0, .1, .5, .9, 1]), 2).tolist(), " |b|<10:", round(float((A.b < 10).mean()), 3), " ng:", np.quantile(A.ng, [.1, .5, .9]).tolist())
def tab(d, by, col="dr4same"): return d.groupby(by, observed=True)[col].agg(["size", "sum", "mean"]).round(3)
print("\na (DR4's own period back) in the agreeing set, by p_other:"); print(tab(A, pd.cut(A.p_other, [.5, .7, .9, .97, 1.001])).to_string())
print("by G:"); print(tab(A, pd.cut(A.g_mag, [0, 16, 17, 18, 19, 20])).to_string())
print("by ng:"); print(tab(A, pd.cut(A.ng, [0, 50, 60, 70, 90, 2000])).to_string())
Xa = np.column_stack([np.ones(len(A)), C.logit(A.p_other), A.g_mag - 17, np.log(A.ng / 60)]); ba = C.ridge_logit(Xa, A.dr4same.to_numpy(float), 5.)
Hs = Xa.T @ (Xa * (C.expit(Xa @ ba) * (1 - C.expit(Xa @ ba)))[:, None]); se = np.sqrt(np.diag(np.linalg.inv(Hs)))
print("logit a ~ 1, logit p, G-17, log(ng/60):", np.round(ba, 3).tolist(), "+-", np.round(se, 3).tolist())
print("\nw among DR4-wrong answers by p_other:"); print(tab(Wall, pd.cut(Wall.p_other, [.5, .7, .9, .97, 1.001])).to_string())
print("w by sky / G:"); print(tab(Wall, "ogle").to_string()); print(tab(Wall, pd.cut(Wall.g_mag, [0, 16, 17, 18, 19, 20])).to_string())
# stars DR4 had right outside the agree set (bright dev sets): a there
oth = D[D.ans & ~D.dr4wrong & (D.setname != "agree")]
print("\nDR4 right in other sets:"); print(tab(oth, "setname").to_string()); o2 = oth[~oth.dr4same]; print("  their answers not DR4's own:", len(o2), "up to two", int(o2.two.sum()))

# f on R (full fit) and held-out f on W (OGLE's sky)
W = F[F.ogle].copy(); bf = np.asarray(O["f"]); R["f"] = np.minimum(C.expit(C.XB(R, 19.5) @ bf), .97)
lf = lambda f: C.logit(np.clip(f, .01, .99))
bands = [0, .1, .3, .5, .7, .9, 1.01]
cw = pd.cut(W.f, bands, right=False).value_counts().sort_index(); cr = pd.cut(R.f, bands, right=False).value_counts().sort_index()
T = pd.DataFrame(dict(W=cw, R=cr)); T["ratio"] = (T.W / len(W)) / (T.R / len(R)); print("\ndensity ratio by band of f (W in OGLE's sky held out, R the agreeing answers):"); print(T.round(2).to_string())
y = np.r_[np.ones(len(W)), np.zeros(len(R))]; z = np.r_[lf(W.f.to_numpy()), lf(R.f.to_numpy())]
def hfit(X): b = C.ridge_logit(X, y); return b
one = np.ones(len(y)); fits = {"flat": np.c_[one], "line": np.c_[one, z], "hinge0": np.c_[one, np.maximum(z, 0)], "hinge1": np.c_[one, np.maximum(z - 1, 0)], "hinge-1": np.c_[one, np.maximum(z + 1, 0)]}
off = np.log(len(W) / len(R))
for n, X in fits.items():
    b = hfit(X); L = []
    for seed in range(40):
        k = np.random.default_rng(seed).permutation(len(y)) % 10; p = np.zeros(len(y))
        for i in range(10): p[k == i] = C.expit(X[k == i] @ C.ridge_logit(X[k != i], y[k != i]))
        L.append(C.ll(y, p).mean())
    print(f"  h {n:8s} coef {np.round(np.r_[b[0] - off, b[1:]], 3).tolist()}  cv log-loss {np.mean(L):.5f} (sd {np.std(L):.5f})")
print("frozen h:", O["h"])
# bootstrap of the hinge and what it does to the top answers
rng = np.random.default_rng(11); bs = []
for _ in range(400):
    iw = rng.integers(len(W), size=len(W)); ir = rng.integers(len(R), size=len(R))
    yy = np.r_[np.ones(len(W)), np.zeros(len(R))]; zz = np.r_[lf(W.f.to_numpy())[iw], lf(R.f.to_numpy())[ir]]
    b = C.ridge_logit(np.c_[np.ones(len(yy)), np.maximum(zz, 0)], yy); aa = rng.binomial(len(A), O["a"]) / len(A); rr = rng.binomial(len(R), O["r"]) / len(R)
    bs.append((b[0] - off, b[1], aa, rr))
bs = np.array(bs)
def two_at(p, f, h0, h1, a, r, w=O["w"]):
    q = C.expit(C.logit(p) + np.log((1 - w) / (1 - a)) + h0 + h1 * max(lf(f), 0)); return q * f + (1 - q) * r
print("\nfinal P(up to two) at (p, f): frozen, and the bootstrap's 2.5-97.5% over h, a, r")
for p in (.6, .86):
    for f in (.3, .5, .7, .9, .95, .97):
        v = [two_at(p, f, *x) for x in bs]; print(f"  p {p} f {f}: {two_at(p, f, O['h'][0], O['h'][1], O['a'], O['r']):.3f}  [{np.quantile(v, .025):.3f}, {np.quantile(v, .975):.3f}]   no mixture {f}")
# does f among agreeing answers depend on p? among W?
print("\nR: f by p_other band:"); print(R.groupby(pd.cut(R.p_other, [.5, .7, .9, .97, 1.001]), observed=True).f.agg(["size", "mean", "median"]).round(3).to_string())
print("W: f by p_other band:"); print(W.groupby(pd.cut(W.p_other, [.5, .7, .9, .97, 1.001]), observed=True).f.agg(["size", "mean", "median"]).round(3).to_string())
print("R by G:", R.groupby(pd.cut(R.g_mag, [0, 17, 18, 19, 20]), observed=True).f.agg(["size", "mean"]).round(3).to_dict("index"))
print("R top answers (f>=.7):"); print(R[R.f >= .7][["source_id", "g_mag", "ng", "p_other", "period", "truth", "dr4", "word", "margin", "f"]].round(4).to_string(index=False))

# the lists' mistakes by step 2's rule: what Gaia alone says of them
th = D[D.theirs & D.ans].copy(); th["f"] = np.minimum(C.expit(C.XB(th, 19.5) @ bf), .97)
th["gaia_is_s2"] = C.up2(th.period, th.s2_period)
print(f"\nstep 2's 'theirs' rows with a Gaia-alone answer: {len(th)}; by set {th.setname.value_counts().to_dict()}; why {th.why.value_counts().to_dict()}")
print(th[["source_id", "setname", "why", "s2_route", "g_mag", "period", "s2_period", "truth", "gaia_is_s2", "word", "dr4same", "f", "own", "own_n"]].round(3).to_string(index=False))
ogl = D[D.ogle & D.ans & ~D.dr4same & (D.setname.isin(["test", "known", "agree"]))]
print("step 2's OGLE sets, Gaia-alone answers:", len(ogl), "; right up to two by OGLE", int(ogl.two.sum()))
