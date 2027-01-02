"""The criteria as the scorer applies them, simulated my own way: (i) odds exactly right, truth errs on a share e of right
answers; (ii) outcomes drawn by each pool star's own kind (DR4 wrong: f; agreeing: r), so the mixture has to add up on the
pools' own p_other; (iii) the odds' own fitting noise (bootstrap of development); (iv) what wrong odds the test catches."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, pandas as pd, common as C
from scipy.stats import binom
D = pd.read_parquet(C.OUT + "/D.parquet"); F = pd.read_parquet(C.OUT + "/F.parquet")
O = json.load(open(C.SKY + "/step3g/odds.json"))
A = D[(D.setname == "agree") & D.ans]; R = A[~A.dr4same].reset_index(drop=True); W = F[F.ogle].reset_index(drop=True)
lf = lambda f: C.logit(np.clip(f, .01, .99))

def pieces(O, X, S, p):
    """f, q, P2, PR for feature rows X (form B, capped), share rows S and p_other p under odds O."""
    f = np.minimum(C.expit(X @ np.asarray(O["f"])), .97); s = C.expit(S @ np.asarray(O["share"]))
    q = C.expit(C.logit(np.clip(p, 1e-4, 1 - 1e-4)) + np.log((1 - O["w"]) / (1 - O["a"])) + O["h"][0] + O["h"][1] * np.maximum(lf(f), 0))
    return f, q, np.minimum(q * f + (1 - q) * O["r"], .97), np.minimum(q * f * s, .96)

def se_of(p): return np.sqrt(np.sum(p * (1 - p))) / max(len(p), 1)
def short(said, k, n):
    S = said.mean(); d = S - k / n
    return (d > .05 and binom.cdf(k, n, S) < .0228) if n < 20 else (d > .05 and d > 2 * se_of(said))
def judge(P2, PR, two, right):
    """The scorer's three criteria -> (fail1, fail2, fail3)."""
    top = P2 >= .9; n = int(top.sum())
    c1 = short(P2[top], int(two[top].sum()), n) if n else False; c3 = short(PR[top], int(right[top].sum()), n) if n else False
    q = pd.qcut(pd.Series(P2).rank(method="min"), 5, labels=False, duplicates="drop").to_numpy()
    c2 = any(short(P2[q == k], int(two[q == k].sum()), int((q == k).sum())) for k in np.unique(q))
    return c1, c2, c3

# the pools' catalogue columns
P = pd.concat([pd.read_parquet(C.SKY + f"/step3g/pool_{n}.parquet").assign(pool=n) for n in ("disk", "clouds", "edge")], ignore_index=True)
P["agree"] = P.ogle_relation.isin(["1/1", "1/2", "2/1"])
gb = lambda g: np.digitize(g, [16, 17, 18, 19])
Wband = {k: np.flatnonzero(gb(W.g_mag.to_numpy()) == k) for k in range(5)}
XW, SW, XR, SR = C.XB(W, 19.5), C.XS(W), C.XB(R, 19.5), C.XS(R)
XWA = C.XA(W); XRA = C.XA(R)

def draw(rng):
    """One simulated set of answers: for each pool star, set apart by a / w, else a development row of its kind (and G band)."""
    u = rng.random(len(P)); ag = P.agree.to_numpy(); keep = u >= np.where(ag, O["a"], O["w"])
    idx = np.zeros(len(P), int); b = gb(P.g_mag.to_numpy())
    for i in np.flatnonzero(keep):
        idx[i] = rng.integers(len(R)) if ag[i] else Wband[b[i]][rng.integers(len(Wband[b[i]]))]
    k = np.flatnonzero(keep); return k, ag[k], idx[k], P.p_other.to_numpy()[k]

def pick(ag, idx, MW, MR):
    out = np.zeros((len(idx), MW.shape[1])); out[ag] = MR[idx[ag]]; out[~ag] = MW[idx[~ag]]; return out
def feats(ag, idx): return pick(ag, idx, XW, XR), pick(ag, idx, SW, SR)

def run(mode, e=0., n=1500, seed=5, said_odds=None, shift=0., said="frozen", pool=None):
    rng = np.random.default_rng(seed); fails = np.zeros(3); tops = []; gaps = []
    for it in range(n):
        k, ag, idx, p = draw(rng)
        if pool is not None:
            m = (P.pool.to_numpy()[k] == pool); k, ag, idx, p = k[m], ag[m], idx[m], p[m]
        X, S = feats(ag, idx); f, q, P2, PR = pieces(O, X, S, p); s = C.expit(S @ np.asarray(O["share"]))
        u = rng.random(len(k))
        if mode == "mixture":                       # the stated odds are the truth
            t2 = P2; tr = PR
        else:                                       # by kind: DR4 wrong -> f (shifted in logit by `shift`), agreeing -> r, never exactly right
            ft = C.expit(C.logit(f) + shift) if shift else f
            t2 = np.where(ag, O["r"], ft); tr = np.where(ag, 0., ft * s)
        two = u < t2 * (1 - e); right = u < tr * (1 - e)
        if said == "frozen": S2, SRr = P2, PR
        elif said == "f only": S2, SRr = f, np.minimum(f * s, .96)
        elif said == "A":
            XA_ = pick(ag, idx, XWA, XRA); fa = np.minimum(C.expit(XA_ @ said_odds), .97); S2, SRr = fa, np.minimum(fa * s, .96)
        else:
            Ob = said_odds[it % len(said_odds)]; _, _, S2, SRr = pieces(Ob, X, S, p)
        fails += judge(S2, SRr, two, right); top = S2 >= .9; tops.append(top.sum()); gaps.append(S2[top].mean() - two[top].mean() if top.any() else 0)
    return fails / n, np.mean(tops), np.mean(gaps)

if __name__ == "__main__":
    k, ag, idx, p = draw(np.random.default_rng(0)); print("one draw: answers", len(k), "agreeing", int(ag.sum()))
    print("\n(i) stated odds exactly right (outcome ~ stated), truth errs on e of the right answers: fail (1) (2) (3), top n, top gap")
    for e in (0, .01, .02, .04):
        r, t, g = run("mixture", e); print(f"  e {e:.2f}: {np.round(r, 3).tolist()}  top {t:.0f}  gap {g:+.4f}")
    print("\n(ii) outcomes by the pool star's own kind (DR4 wrong ~ f, agreeing ~ r): does the mixture add up on the pools' p_other?")
    for e in (0, .01, .02):
        r, t, g = run("kind", e); print(f"  e {e:.2f}: {np.round(r, 3).tolist()}  top {t:.0f}  gap {g:+.4f}")
    for pool in ("disk", "clouds", "edge"):
        r, t, g = run("kind", 0, n=600, pool=pool); print(f"  {pool} alone (not judged), e 0: {np.round(r, 3).tolist()}  top {t:.0f}  gap {g:+.4f}")
    # said and found over all, by kind, one big draw
    rng = np.random.default_rng(1); acc = []
    for _ in range(200):
        k, ag, idx, p = draw(rng); X, S = feats(ag, idx); f, q, P2, PR = pieces(O, X, S, p)
        acc.append((P2.mean(), np.where(ag, O["r"], f).mean(), P2[P2 >= .9].mean(), np.where(ag, O["r"], f)[P2 >= .9].mean(), ag.mean(), (1 - q).mean(), ag[P2 >= .9].mean(), (1 - q)[P2 >= .9].mean()))
    print("  means over 200 draws: said all %.4f, true all %.4f; said top %.4f, true top %.4f; agreeing share %.4f, said (1-q) %.4f; in top %.4f, said %.4f" % tuple(np.mean(acc, 0)))

    print("\n(iii) the odds' own fitting noise: development resampled, everything refitted (f, share, h, a, w, r); truth = the frozen odds by kind")
    rng = np.random.default_rng(2); boots = []
    Fall = F.reset_index(drop=True); Wn = Fall[~Fall.ogle]
    for b in range(200):
        Fb = Fall.iloc[rng.integers(len(Fall), size=len(Fall))].reset_index(drop=True); Ab = A.iloc[rng.integers(len(A), size=len(A))]; Rb = Ab[~Ab.dr4same]
        Xb = C.XB(Fb, 19.5); yb = Fb.two.to_numpy(float); bf = C.ridge_logit(Xb, yb)
        kf = rng.permutation(len(Fb)) % 10; fh = C.cvpred(Xb, yb, kf); Sb = Fb[Fb.two & Fb.ogle]; bs = C.ridge_logit(C.XS(Sb), Sb.right.to_numpy(float))
        wm = Fb.ogle.to_numpy(); fR = np.minimum(C.expit(C.XB(Rb, 19.5) @ bf), .97)
        y = np.r_[np.ones(wm.sum()), np.zeros(len(Rb))]; z = np.maximum(lf(np.r_[fh[wm], fR]), 0); h = C.ridge_logit(np.c_[np.ones(len(y)), z], y)
        boots.append(dict(f=bf, share=bs, h=[h[0] - np.log(wm.sum() / len(Rb)), h[1]], a=Ab.dr4same.mean(), w=rng.binomial(3018, O["w"]) / 3018, r=Rb.two.mean()))
    for e in (0, .01, .02):
        r, t, g = run("kind", e, n=1600, said="boot", said_odds=boots); print(f"  e {e:.2f}: {np.round(r, 3).tolist()}  top {t:.0f}  gap {g:+.4f}")

    print("\n(iv) what the test catches (truth by kind from the frozen odds, e 0.01 left): fail (1) (2) (3), any")
    bA = C.ridge_logit(C.XA(Fall), Fall.two.to_numpy(float))
    for lab, kw in (("said = f alone (draft 1, no mixture)", dict(said="f only")), ("said = form A alone", dict(said="A", said_odds=bA)),
                    ("truth's f lower by 0.25 in logit", dict(shift=-.25)), ("lower by 0.5", dict(shift=-.5)), ("lower by 0.75", dict(shift=-.75)), ("lower by 1.0", dict(shift=-1.))):
        r, t, g = run("kind", .01, n=600, **kw); print(f"  {lab}: {np.round(r, 3).tolist()}  top {t:.0f}  gap {g:+.4f}")
