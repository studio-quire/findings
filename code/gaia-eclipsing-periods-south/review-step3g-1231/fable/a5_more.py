"""Any-criterion rates; a sky-to-sky offset per pool; where dev_disk lies; the edge pool in restg.ids; w(p) for the set-apart."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, pandas as pd, common as C
import a3_sim as S
O = S.O; P = S.P
D = pd.read_parquet(C.OUT + "/D.parquet"); F = pd.read_parquet(C.OUT + "/F.parquet")
print("where the OGLE-sky sets lie (fitting rows): dec, |b|, G, ng medians; share at dec <= -28")
for s, v in F[F.ogle].groupby("setname"):
    print(f"  {s:10s} n {len(v):5d} dec {v.dec.median():+6.1f} ({(v.dec <= -28).mean():.2f} south)  |b| {v.b.median():4.1f}  G {v.g_mag.median():5.2f}  ng {v.ng.median():4.0f}  said {v.f.mean():.3f} found {v.two.mean():.3f}")
so = F[F.ogle & (F.dec <= -28)]; print(f"all OGLE-sky fitting rows at dec <= -28: n {len(so)} said {so.f.mean():.3f} found {so.two.mean():.3f}; by set", so.groupby("setname").agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_dict("index"))
gd = F[F.ogle]; ids = pd.read_parquet(C.SKY + "/table-public.parquet", columns=["source_id", "ogle_id"]).set_index("source_id").ogle_id
gd = gd.assign(coll=gd.source_id.map(ids).str.split("-").str[1]); print("by OGLE collection:", gd.groupby("coll").agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean"), G=("g_mag", "median")).round(3).to_dict("index"))
print("GD rows by G band:"); g = gd[gd.coll == "GD"]; print(g.groupby(pd.cut(g.g_mag, [0, 16, 17, 18, 19, 20])).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_string())
print("GD rows by dec <= -28:", g.groupby(g.dec <= -28).agg(n=("two", "size"), f=("f", "mean"), two=("two", "mean")).round(3).to_dict("index"))

rest = [int(l) for l in open(C.SKY + "/step3/restg.ids") if l.strip()]; e = P[P.pool == "edge"]
print("\nedge pool in step3/restg.ids:", int(e.source_id.isin(rest).sum()), "of", len(e))

def any_rates(label, n=800, seed=9, e=.01, tau=0., mode="kind", boots=None):
    rng = np.random.default_rng(seed); fails = np.zeros(4); pools = P.pool.to_numpy()
    for it in range(n):
        k, ag, idx, p = S.draw(rng); X, Sx = S.feats(ag, idx); f, q, P2, PR = S.pieces(O, X, Sx, p); s = C.expit(Sx @ np.asarray(O["share"]))
        off = {n_: rng.normal(0, tau) for n_ in ("disk", "clouds", "edge")}; sh = np.array([off[x] for x in pools[k]])
        ft = C.expit(C.logit(f) + sh) if tau else f
        t2, tr = (P2, PR) if mode == "mixture" else (np.where(ag, O["r"], ft), np.where(ag, 0., ft * s))
        u = rng.random(len(k)); c = S.judge(P2, PR, u < t2 * (1 - e), u < tr * (1 - e)); fails += [*c, any(c)]
    print(f"  {label}: (1) {fails[0] / n:.3f} (2) {fails[1] / n:.3f} (3) {fails[2] / n:.3f}  any {fails[3] / n:.3f}")
print("\nchance that any criterion fails (the test's verdict):")
for e_ in (0, .01, .02): any_rates(f"stated odds exactly right, e {e_}", e=e_, mode="mixture")
for e_ in (0, .01, .02): any_rates(f"by kind on the pools' own p_other, e {e_}", e=e_)
for tau in (.15, .3, .45): any_rates(f"by kind, e 0.01, each pool's f off by N(0, {tau}) in logit (development's sets scatter by about 0.3)", tau=tau)

# the set-apart stars: w by p_other
A = D[(D.setname == "agree") & D.ans]; W = D[D.ans & D.dr4wrong & (D.setname != "agree")]
X = np.c_[np.ones(len(W)), C.logit(W.p_other)]; b = C.ridge_logit(X, W.dr4same.to_numpy(float), 5.)
print("\nw as a function of p_other: logit w =", np.round(b, 3).tolist())
for p in (.55, .6, .86, .97, .99):
    wp = C.expit(b[0] + b[1] * C.logit(p)); a = O["a"]
    print(f"  p {p}: w(p) {wp:.3f}; P(DR4 right | set apart) frozen {(1 - p) * a / ((1 - p) * a + p * O['w']):.3f}, with w(p) {(1 - p) * a / ((1 - p) * a + p * wp):.3f}")
# check on development: set-apart stars, said vs found in a natural mix can't be had; show w(p) data
print(W.groupby(pd.cut(W.p_other, [.5, .6, .7, .8, .9, .95, .98, 1.001]), observed=True).dr4same.agg(["size", "sum", "mean"]).round(3).to_string())
