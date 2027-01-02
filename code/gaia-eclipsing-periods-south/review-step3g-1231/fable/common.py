"""Fable's own rebuild of part 5's development rows and odds pieces (review of 2026-12-31). Nothing imported from sky/."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKY = os.path.join(ROOT, "runs", "sky")
OUT = os.path.dirname(os.path.abspath(__file__))

def expit(x): return 1 / (1 + np.exp(-np.clip(x, -30, 30)))
def logit(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))

def up2(p, q, tol=.002):
    r = np.asarray(p, float) / np.asarray(q, float)
    return (np.abs(r - 1) < tol) | (np.abs(2 * r - 1) < tol) | (np.abs(r / 2 - 1) < tol)

def relword(period, true, span=1900., drift=.25):
    """found period against the truth: 'right', 'half', 'double' or a ratio / 'other' (quarter cycle over 1,900 d)."""
    f = 1 / period
    for name, k in (("right", 1), ("half", 2), ("double", .5), ("1/4", 4), ("4", .25), ("1/3", 3), ("3", 1 / 3), ("2/3", 1.5), ("3/2", 2 / 3), ("3/4", 4 / 3), ("4/3", .75)):
        if abs(f - k / true) * span < drift: return name
    return "other"

def glat(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))

def ridge_logit(X, y, hold=2., w=None, iters=80):
    """Logistic MAP, Gaussian prior of width `hold` on all but the first column."""
    X = np.asarray(X, float); y = np.asarray(y, float); w = np.ones(len(y)) if w is None else w
    b = np.zeros(X.shape[1]); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)])
    for _ in range(iters):
        p = expit(X @ b); g = X.T @ (w * (y - p)) - H @ b; A = X.T @ (X * (w * p * (1 - p))[:, None]) + H
        b = b + np.linalg.solve(A, g)
    return b

def rows():
    T = pd.read_parquet(os.path.join(SKY, "table-public.parquet"), columns=["source_id", "ra", "dec", "g_mag", "period", "p_other", "ogle_period", "ogle_relation"]).set_index("source_id")
    parts = []
    for short, name in (("test", "test"), ("known", "known"), ("agree", "agree"), ("otc", "outside-tess-css")):
        g = pd.read_parquet(os.path.join(SKY, f"step3/gaia-g5_s2{short}.parquet"))
        s = pd.read_parquet(os.path.join(SKY, f"step2/scored-{name}.parquet"))[["source_id", "known", "theirs", "why", "set", "period", "route", "own", "own_n"]].rename(columns={"period": "s2_period", "route": "s2_route"})
        g = g.merge(s, on="source_id", how="inner", validate="1:1")
        g["truth"] = g.known; g["setname"] = np.where(short == "otc", g.set, short)
        parts.append(g.drop(columns=["known", "set"]))
    for s in ("disk", "bulge", "tess", "bright"):
        g = pd.read_parquet(os.path.join(SKY, f"step3/gaia-dev_{s}.parquet")); d = pd.read_parquet(os.path.join(SKY, f"step3/dev_{s}.parquet")).set_index("source_id")
        g["truth"] = g.source_id.map(d.tess_period if "tess_period" in d else T.ogle_period); g["theirs"] = False; g["setname"] = "dev_" + s
        parts.append(g)
    D = pd.concat(parts, ignore_index=True)
    D = D[D.truth.notna() & (D.truth > 0)]
    ndup = int(D.source_id.duplicated().sum())
    D = D.drop_duplicates("source_id", keep="first").reset_index(drop=True)
    for c in ("ra", "dec", "g_mag", "p_other", "ogle_relation"): D[c] = D.source_id.map(T[c])
    D["dr4"] = D.source_id.map(T.period); D["b"] = np.abs(glat(D.ra, D.dec))
    D["ogle"] = ~D.setname.isin(["outside", "tess", "css", "dev_tess", "dev_bright"])
    D["ans"] = D.route == "joint"
    D["word"] = [relword(p, t) if a else "none" for p, t, a in zip(D.period, D.truth, D.ans)]
    D["two"] = D.word.isin(["right", "half", "double"]); D["right"] = D.word == "right"
    D["dr4same"] = D.ans & up2(D.period, D.dr4)
    D["dr4wrong"] = ~up2(D.dr4, D.truth)
    D["theirs"] = D.theirs.fillna(False).astype(bool)
    D["fit"] = D.ans & ~D.dr4same & D.dr4wrong & ~D.theirs
    D.attrs["ndup"] = ndup
    return D

def XA(D):
    return np.column_stack([np.ones(len(D)), np.log(np.clip(D.margin.to_numpy(float), 1, 2000)), D.period > 8, D.chi > 3, D.period < .5]).astype(float)
def XB(D, gcap=None, ngclip=400):
    g = np.nan_to_num(D.g_mag.to_numpy(float) - 17)
    if gcap is not None: g = np.minimum(g, gcap - 17)
    return np.column_stack([XA(D), np.log(np.clip(D.ng.to_numpy(float), 10, ngclip)), g, (D.b < 10).to_numpy()]).astype(float)
def XS(D):
    seen = np.minimum(D.depth1 / D.depth1_error, D.depth2 / D.depth2_error).to_numpy(float) > 4
    return np.column_stack([np.ones(len(D)), logit(np.clip(D.share.to_numpy(float), .3, .999)), seen]).astype(float)
def ll(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def cvpred(X, y, k, cap=.97):
    p = np.zeros(len(y))
    for i in np.unique(k):
        p[k == i] = np.minimum(expit(X[k == i] @ ridge_logit(X[k != i], y[k != i])), cap)
    return p
