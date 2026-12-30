"""Claude Opus 5.6, 2026-12-30: how a flag for a heavy blend with a weak Gaia yes would have fallen; the 1.995 d star against Gaia's word
at other periods; criterion 2's edge; yield standardised; V3's missing stars. Rows and fits at given periods only.
  runs/venv-sky/Scripts/python.exe -I sky/review-step3ftests-1230/o56/flag.py   (repo root)"""
import os, sys, glob, json
import numpy as np, pandas as pd
from scipy.stats import norm, fisher_exact
D = "runs/sky/step3/"; F = "runs/sky/step3f/"
def two(p, k): return any(abs(1/p - m/k) < .25/1900 for m in (1, 2, .5))
T = dict(test3="ogle_period", tess3="tess_period", agree3="ogle_period", css3="css_period", bulge3="ogle_period")
r = []
for n, t in T.items():
    R = pd.read_parquet(D+f"run-{n}.parquet"); K = pd.read_parquet(D+f"{n}.parquet"); 
    if t not in K: print(n, [c for c in K if "period" in c]); continue
    R = R.merge(K[["source_id", t]].rename(columns={t: "known"}), on="source_id"); r.append(R.assign(set=n))
A = pd.concat(r); A = A[A.route == "witness"]; A["two"] = [two(p, k) for p, k in zip(A.period, A.known)]
print("3a tests, corr<.5\n", A[A["corr"] < .5][["set", "source_id", "period", "known", "two", "corr", "ratio", "a_excess"]].round(3).to_string(index=False))
V = pd.read_parquet(D+"run-solve3a.parquet"); V = V[V.route == "witness"]
print("3a's own published witness", len(V), "corr<.5:", int((V["corr"] < .5).sum()), "corr<.5 and a_excess>1.5:", int(((V["corr"] < .5) & (V.a_excess > 1.5)).sum()))
S = pd.concat([pd.read_parquet(F+f"scored-{n}{x}.parquet") for n in ("test3f-north3f", "bulge3f", "agree3f", "dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f") for x in ("", "-apart")], ignore_index=True)
W = S[S.kindf == "witness"]; print("3a-flux witness", len(W), "corr<.5:", int((W["corr"] < .5).sum()))
near = lambda P: np.min([abs(P/d-1) for d in (.5, 1, 2, 3)], axis=0) < .01
q = S[S.ztf_period.notna()].copy(); q["near"] = near(q.ztf_period); q["asok"] = [two(p, k) for p, k in zip(q.ztf_period, q.known)]
print("\nASAS-SN's own period within 1% of 0.5, 1, 2, 3 d, by heavy blend and Gaia's word (right up to two)\n", q[q.near].assign(heavy=lambda v: v.a_excess > 1.5).groupby(["heavy", "word"]).asok.agg(["size", "sum"]).to_string())
for k in (92, 91): n, s = 106, .919346; print(f"criterion 2 top value {k}/106: off {abs(k/n-s):.4f}, limit {2*np.sqrt(s*(1-s)/n):.4f}")
m = 0.  # chance the top group fails if P(right) is true but OGLE's listing errs on 5 in 106 as found
from scipy.stats import binom
for e in (0, .028, .047): s = .919346*(1-e); n = 106; ks = np.arange(n+1); bad = abs(ks/n-.919346) > max(.05, 2*np.sqrt(.919346*.080654/n)); print(f"   top value fails {binom.pmf(ks, n, s)[bad].sum():.3f} of the time if P(right) is true and OGLE's list errs {e}")
d, t = S[S.set == "dev_disk_f"], S[S.set == "test3f"]; B = [0, 2.7, 4, 5.5, 7, 999]
dd, tt = (x[x.nz > 0].assign(b=pd.cut(x[x.nz > 0].own_sn, B), ans=lambda v: v.kindf.isin(["witness", "joint agreeing"])) for x in (d, t))
w = tt.b.value_counts(normalize=True); print("\nyield disk: dev", round(dd.ans.mean(), 3), "test", round(tt.ans.mean(), 3), "dev reweighted to test's own S/N", round((dd.groupby("b", observed=False).ans.mean()*w).sum(), 3), "fisher p", fisher_exact([[dd.ans.sum(), (~dd.ans).sum()], [tt.ans.sum(), (~tt.ans).sum()]])[1])
for lab, x in (("dev", dd), ("test", tt)): print(lab, "no-answer rows, ASAS-SN right:", x[~x.ans].shape[0], "; Gaia's word on wrong ones", x[~x.ans].word.value_counts().to_dict(), "; median P listed", x.known.median().round(2), " answered", x[x.ans].known.median().round(2), "not", x[~x.ans].known.median().round(2))
um = {int(l.split()[0]) for l in open("runs/sky/asassn/v3/unmatched.txt")}
for n in ("test3f", "bulge3f", "agree3f", "north3f", "dev_disk_f", "dev_bulge_f"):
    R = pd.read_parquet(F+f"run-{n}.parquet"); K = pd.read_parquet(F+f"{n}.parquet"); o = R[R.nz.fillna(0) == 0]
    print(n, len(R), "no curve", len(o), "in V3's unmatched list", int(o.source_id.isin(um).sum()), "route", o.route.value_counts().to_dict(), "G", K[K.source_id.isin(o.source_id)].g_mag.median().round(2), "rest", K[~K.source_id.isin(o.source_id)].g_mag.median().round(2))
