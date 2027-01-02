"""1. rows and counts; 2. A against B: many splits, leave-one-set-out, caps on G and ng."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, common as C
pd.set_option("display.width", 220)
D = C.rows(); print("stars", len(D), "dups dropped", D.attrs["ndup"], "answers", int(D.ans.sum()), "fit", int(D.fit.sum()))
print(pd.crosstab(D.setname, [D.ans, D.dr4same]).to_string())
F = D[D.fit].reset_index(drop=True); y = F.two.to_numpy(float)
forms = {"A": C.XA(F), "B": C.XB(F), "B G<=19.5": C.XB(F, 19.5), "B G<=19.5 ng<=150": C.XB(F, 19.5, 150), "B no G": np.delete(C.XB(F), 6, 1), "B no ng": np.delete(C.XB(F), 5, 1), "B no plane": np.delete(C.XB(F), 7, 1)}
res = {n: [] for n in forms}; diffs = []
for seed in range(20):
    k = np.random.default_rng(1000 + seed).permutation(len(F)) % 10
    L = {n: C.ll(y, C.cvpred(X, y, k)) for n, X in forms.items()}
    for n in forms: res[n].append(L[n].mean())
    d = L["A"] - L["B"]; diffs.append((d.mean(), d.std(ddof=1) / np.sqrt(len(d))))
print("\nten-fold log-loss over 20 splits (mean, sd across splits):")
for n in forms: print(f"  {n:22s} {np.mean(res[n]):.4f}  {np.std(res[n]):.4f}")
d = np.array(diffs); print(f"A less B: {d[:,0].mean():.4f}; paired per-row standard error {d[:,1].mean():.4f}")
print("\nleave one set out (fit on the others, judge on this one): n, found, said and log-loss A / B(G capped)")
for s in sorted(F.setname.unique()):
    m = (F.setname == s).to_numpy()
    if m.sum() < 30: continue
    out = [s, int(m.sum()), round(y[m].mean(), 3)]
    for n in ("A", "B G<=19.5"):
        X = forms[n]; p = np.minimum(C.expit(X[m] @ C.ridge_logit(X[~m], y[~m])), .97); top = p >= .9
        out += [round(p.mean(), 3), round(C.ll(y[m], p).mean(), 4), f"top {int(top.sum())}: said {p[top].mean():.3f} found {y[m][top].mean():.3f}" if top.any() else "top 0"]
    print("  ", out)
print("\nleave one sky out: fit on OGLE's sky, judge off it, and the reverse")
for name, m in (("judge off", ~F.ogle.to_numpy()), ("judge ogle", F.ogle.to_numpy())):
    for n in ("A", "B G<=19.5"):
        X = forms[n]; p = np.minimum(C.expit(X[m] @ C.ridge_logit(X[~m], y[~m])), .97); top = p >= .9
        print(f"  {name} {n}: n {m.sum()} said {p.mean():.3f} found {y[m].mean():.3f} loss {C.ll(y[m], p).mean():.4f}; top {top.sum()} said {p[top].mean():.3f} found {y[m][top].mean():.3f}")
b = C.ridge_logit(forms["B G<=19.5"], y); print("\nf coefficients (mine):", np.round(b, 3).tolist())
# faint and high-ng ends, held out
k = np.random.default_rng(7).permutation(len(F)) % 10
F["f"] = C.cvpred(forms["B G<=19.5"], y, k); F["fA"] = C.cvpred(forms["A"], y, k)
print("\nng quantiles of fitting rows:", np.quantile(F.ng, [.5, .9, .95, .99, 1]).tolist(), "; over 100:", int((F.ng > 100).sum()), "over 150:", int((F.ng > 150).sum()))
for lab, m in (("G>=19", F.g_mag >= 19), ("G>=18 off plane", (F.g_mag >= 18) & (F.b >= 10)), ("off plane, G>=17", (F.g_mag >= 17) & (F.b >= 10)), ("ng>100", F.ng > 100), ("ng>100 & f>=.9", (F.ng > 100) & (F.f >= .9)), ("G>=18 & f>=.9", (F.g_mag >= 18) & (F.f >= .9)), ("G>=19 & f>=.9", (F.g_mag >= 19) & (F.f >= .9))):
    v = F[m]; print(f"  {lab}: n {len(v)} said f {v.f.mean():.3f} A {v.fA.mean():.3f} found {v.two.mean():.3f}")
print("off-plane fitting rows by G band:"); print(F[F.b >= 10].groupby(pd.cut(F.g_mag, [0, 14, 16, 17, 18, 19, 20])).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
F.to_parquet(C.OUT + "/F.parquet"); D.to_parquet(C.OUT + "/D.parquet")
