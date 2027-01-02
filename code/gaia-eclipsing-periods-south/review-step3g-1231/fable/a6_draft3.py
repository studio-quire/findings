"""Second look (draft 3): the flags at_ratio and mid with my own features; where the additive form could break; the
four criteria simulated with pool stars matched on OGLE's relation to DR4's period (3/2 or other) and G band."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, pandas as pd, common as C
from scipy.stats import binom
pd.set_option("display.width", 220)
O = json.load(open(C.SKY + "/step3g/odds.json"))
D = pd.read_parquet(C.OUT + "/D.parquet")
def atr(D):
    f, f4 = 1 / D.period.to_numpy(float), 1 / D.dr4.to_numpy(float)
    return np.any([np.abs(f - k * f4) * 1900 < .25 for k in (1.5, 3., .75)], axis=0)
def X3(D): return np.column_stack([C.XB(D, 19.5, 150), atr(D), (D.period >= .5) & (D.period <= 1)]).astype(float)
F = D[D.fit].reset_index(drop=True); y = F.two.to_numpy(float); X = X3(F)
b = C.ridge_logit(X, y); print("f coefficients mine:", np.round(b, 3).tolist()); print("frozen-to-be:        ", np.round(O["f"], 3).tolist())
L2, L3 = [], []
for seed in range(10):
    k = np.random.default_rng(seed).permutation(len(F)) % 10
    L2.append(C.ll(y, C.cvpred(C.XB(F, 19.5), y, k)).mean()); p3 = C.cvpred(X, y, k); L3.append(C.ll(y, p3).mean())
print(f"ten-fold log-loss, 10 splits: draft 2's f {np.mean(L2):.4f}, with the flags and ng clip {np.mean(L3):.4f}")
F["f"] = p3; F["atr"] = atr(F); F["mid"] = X[:, -1] > 0
print("\nheld out, at the ratio or not, by sky:"); print(F.groupby(["ogle", "atr"]).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
a = F[F.atr]
print("at the ratio, which ratio (answer's frequency over DR4's):", {k: (int(m.sum()), round(float(a.two[m].mean()), 3)) for k in (1.5, 3., .75) for m in [np.abs(1 / a.period - k / a.dr4) * 1900 < .25]})
print("at the ratio by set:"); print(a.groupby("setname").agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("at the ratio by margin:"); print(a.groupby(pd.cut(a.margin, [0, 3, 10, 30, 1e9])).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("at the ratio by found period:"); print(a.groupby(pd.cut(a.period, [0, .5, 1, 8, 1e4])).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("at the ratio by G:"); print(a.groupby(pd.cut(a.g_mag, [0, 16, 18, 19, 20])).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("at the ratio, chi over 3 / f under 0.9:", a.groupby(a.chi > 3).two.agg(["size", "mean"]).round(3).to_dict("index"), a[a.f < .9].two.agg(["size", "mean"]).round(3).to_dict())
n = F[~F.atr]; print("\nnot at the ratio, top (f>=.9):", n[n.f >= .9].groupby("ogle").agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_dict("index"))
print("0.5-1 d by set (held out; and what draft 2's f said):"); F["f2"] = C.cvpred(C.XB(F, 19.5), y, k)
print(F[F.mid].groupby("setname").agg(n=("two", "size"), f2=("f2", "mean"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("found period bands, all fitting rows:"); print(F.groupby(pd.cut(F.period, [0, .3, .5, .75, 1, 1.5, 2, 4, 8, 16, 1e4])).agg(n=("two", "size"), f2=("f2", "mean"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("leave one sky out with the flags:")
for name, m in (("judge off", ~F.ogle.to_numpy()), ("judge ogle", F.ogle.to_numpy())):
    p = np.minimum(C.expit(X[m] @ C.ridge_logit(X[~m], y[~m])), .97); t = p >= .9
    print(f"  {name}: n {m.sum()} said {p.mean():.3f} found {y[m].mean():.3f}; top {t.sum()} said {p[t].mean():.3f} found {y[m][t].mean():.3f}; at ratio said {p[F.atr[m]].mean():.3f} found {y[m][F.atr[m]].mean():.3f}")
# agreeing answers and the flag
A = D[(D.setname == "agree") & D.ans]; R = A[~A.dr4same].reset_index(drop=True); R["f"] = np.minimum(C.expit(X3(R) @ np.asarray(O["f"])), .97); R["atr"] = atr(R)
print("\nagreeing answers at the ratio:", int(R["atr"].sum()), "of", len(R), "; f mean", round(R.f.mean(), 3), "; f>=.9:", int((R.f >= .9).sum()), "; f>=.7:", int((R.f >= .7).sum()))
print(R[R["atr"] | (R.f >= .7)][["g_mag", "p_other", "period", "dr4", "truth", "word", "margin", "f", "atr"]].round(3).to_string(index=False))
# the target-like question: DR4-wrong stars whose answer is at the ratio but DR4 isn't at 3/2 etc. of the truth
print("at the ratio and wrong:", a[~a.two][["setname", "g_mag", "period", "dr4", "truth", "word", "margin", "f"]].round(3).to_string(index=False))

# --- simulation, four criteria ---
lf = lambda f: C.logit(np.clip(f, .01, .99))
def odds(X, S, p):
    f = np.minimum(C.expit(X @ np.asarray(O["f"])), .97); s = C.expit(S @ np.asarray(O["share"])); p = np.clip(p, 1e-4, 1 - 1e-4)
    w = C.expit(O["w"][0] + O["w"][1] * C.logit(p)); q = C.expit(C.logit(p) + np.log((1 - w) / (1 - O["a"])) + O["h"][0] + O["h"][1] * np.maximum(lf(f), 0))
    return f, s, np.minimum(q * f + (1 - q) * O["r"], .97), np.minimum(q * f * s, .96)
def se_of(p): return np.sqrt(np.sum(p * (1 - p))) / max(len(p), 1)
def short(said, k, n):
    if n == 0: return False
    S_ = said.mean(); d = S_ - k / n
    return (d > .05 and binom.cdf(k, n, S_) < .0228) if n < 20 else (d > .05 and d > 2 * se_of(said))
def judge(P2, PR, two, right, faint):
    top = P2 >= .9; q = pd.qcut(pd.Series(P2).rank(method="min"), 5, labels=False, duplicates="drop").to_numpy()
    return (short(P2[top], int(two[top].sum()), int(top.sum())), any(short(P2[q == k], int(two[q == k].sum()), int((q == k).sum())) for k in np.unique(q)),
            short(PR[top], int(right[top].sum()), int(top.sum())), short(P2[faint], int(two[faint].sum()), int(faint.sum())))
P = pd.concat([pd.read_parquet(C.SKY + f"/step3g/pool_{n}.parquet").assign(pool=n) for n in ("disk", "clouds", "edge")], ignore_index=True)
ag = P.ogle_relation.isin(["1/1", "1/2", "2/1"]).to_numpy(); r32 = (P.ogle_relation == "3/2").to_numpy(); gb = np.digitize(P.g_mag, [16, 17, 18, 19]); pool = P.pool.to_numpy(); faintP = (P.g_mag >= 19.5).to_numpy()
Wd = D[D.ans & D.dr4wrong & D.ogle & ~D.theirs & (D.setname != "agree")].reset_index(drop=True)      # DR4-wrong answers, DR4's own among them
print("\ndevelopment's DR4-wrong OGLE rows: relation 3/2 share", round(float((Wd.ogle_relation == "3/2").mean()), 3), "; pools:", {n: round(float(r32[(pool == n) & ~ag].mean()), 3) for n in ("disk", "clouds", "edge")})
print("of relation-3/2 stars, answers at the ratio:", round(float(atr(Wd[Wd.ogle_relation == '3/2']).mean()), 3), "; of the others:", round(float(atr(Wd[Wd.ogle_relation != '3/2']).mean()), 3))
XW, SW, XR, SR = X3(Wd), C.XS(Wd), X3(R), C.XS(R); keepW = ~Wd.dr4same.to_numpy()
cells = {(a_, g_): np.flatnonzero(((Wd.ogle_relation == "3/2").to_numpy() == a_) & (np.digitize(Wd.g_mag, [16, 17, 18, 19]) == g_)) for a_ in (False, True) for g_ in range(5)}
print("smallest cell:", min(len(v) for v in cells.values()))
def run(label, n=500, e=.01, tau=0., mode="kind", seed=3):
    rng = np.random.default_rng(seed); fails = np.zeros(5); tops = []; nf = []
    for _ in range(n):
        Xs, Ss, ps, kinds, pl, fa = [], [], [], [], [], []
        idx = np.array([(rng.integers(len(R)) if ag[i] else rng.choice(cells[(r32[i], gb[i])])) for i in range(len(P))])
        keep = np.where(ag, rng.random(len(P)) >= O["a"], keepW[np.minimum(idx, len(Wd) - 1)])       # a DR4-wrong star keeps its development row's own fate
        k = np.flatnonzero(keep); a_ = ag[k]
        Xk = np.zeros((len(k), XW.shape[1])); Sk = np.zeros((len(k), 3)); Xk[a_] = XR[idx[k][a_]]; Xk[~a_] = XW[idx[k][~a_]]; Sk[a_] = SR[idx[k][a_]]; Sk[~a_] = SW[idx[k][~a_]]
        f, s, P2, PR = odds(Xk, Sk, P.p_other.to_numpy()[k])
        off = {x: rng.normal(0, tau) if tau else 0. for x in ("disk", "clouds", "edge")}; ft = C.expit(C.logit(f) + np.array([off[x] for x in pool[k]])) if tau else f
        t2, tr = (P2, PR) if mode == "mixture" else (np.where(a_, O["r"], ft), np.where(a_, 0., ft * s))
        u = rng.random(len(k)); c = judge(P2, PR, u < t2 * (1 - e), u < tr * (1 - e), faintP[k]); fails += [*c, any(c)]; tops.append((P2 >= .9).sum()); nf.append(faintP[k].sum())
    print(f"  {label}: (1) {fails[0] / n:.3f} (2) {fails[1] / n:.3f} (3) {fails[2] / n:.3f} (4) {fails[3] / n:.3f} any {fails[4] / n:.3f}   top {np.mean(tops):.0f}, faint {np.mean(nf):.0f}")
print("\nTHE TEST simulated my way (pool stars matched on relation 3/2 or not, and G band):")
for e in (0, .01, .02): run(f"odds exactly right, e {e}", e=e, mode="mixture")
for e in (0, .01, .02): run(f"by kind, e {e}", e=e)
for tau in (.15, .3): run(f"by kind, e 0.01, pools off N(0, {tau})", tau=tau)
