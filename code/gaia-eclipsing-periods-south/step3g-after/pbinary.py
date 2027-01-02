"""Part 5 after the failure: within the scored pools (p_binary over 0.9 by their draw), does step 1's p_binary go with the
frozen f's offset? The fresh test's stars would sit at p_binary 0.8-0.9, so this says which way such a test leans.
Catalogue column joined from table-public; a diagnosis on seen rows. Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "runs", "sky"))
import step3g_odds as Q
from step2_run import expit
T = pd.read_parquet("table-public.parquet", columns=["source_id", "p_binary"])
P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet").merge(T, on="source_id", how="left")
W = P[~P.theirs & ~P.agreeing]
print("p_binary in the pools' DR4-wrong answers:", W.p_binary.quantile([0, .1, .5, .9, 1]).round(4).tolist())
def offset(g):
    lf = Q.lf(g.f.to_numpy()); y = g.two.to_numpy(float)
    o = brentq(lambda c: (expit(lf + c) - y).sum(), -10, 10); p = expit(lf + o); return o, 1 / np.sqrt((p * (1 - p)).sum())
W = W.assign(pb=pd.cut(W.p_binary, [.9, .95, .98, .995, 1.0001]))
for (s, b), g in W.groupby(["set", "pb"], observed=True):
    o, e = offset(g); print(f"  {s:12s} p_binary {str(b):16s} n {len(g):4d}  f {g.f.mean():.3f} found {g.two.mean():.3f}  offset {o:+.2f} +- {e:.2f}")
for b, g in W.groupby("pb", observed=True):
    o, e = offset(g); print(f"  all          p_binary {str(b):16s} n {len(g):4d}  f {g.f.mean():.3f} found {g.two.mean():.3f}  offset {o:+.2f} +- {e:.2f}")
