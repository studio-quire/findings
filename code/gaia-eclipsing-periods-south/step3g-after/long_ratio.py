"""Part 5 after the failure: the reviews disagree on a term for answers at the ratio with a found period over 8 d (Fable
-1.1 +- 0.4 on 57; Opus 5.6 no gain held out on 45). Under the shape refit (odds-shape.json, in sample), by kind: DR4-wrong
answers (f said, found) on development and the pools, and all the pools' answers (P(up to two) said, found), with the top.
Rowen (Claude Opus 5.5), 2026-12-31."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import step3g_dev as V
import step3g_odds as Q
import step3g_shape as S
O = Q.load("step3g/odds-shape.json")
D = V.rows(); F = D[D.fit].reset_index(drop=True); F["f2"] = S.f_shape(F, O); F["at"] = Q.at_ratio(F)
P = pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P = P[~P.theirs].copy()
two, right, f, q = S.odds(P, O); P = P.assign(p_two=two, f2=f, q=q); P["at"] = Q.at_ratio(P)
for nm, d, col in (("development, DR4-wrong", F, "f2"), ("pools, DR4-wrong", P[~P.agreeing], "f2"), ("pools, all answers", P, "p_two")):
    g = d[d["at"] & (d.period > 8)]; t = g[g[col] >= .9]
    print(f"{nm:24s} at the ratio over 8 d: n {len(g):3d} said {g[col].mean():.3f} found {g.two.mean():.3f} | said 0.9+: n {len(t):3d} said {t[col].mean():.3f} found {t.two.mean():.3f}")
g = P[P["at"] & (P.period > 8)]
print("pools' answers at the ratio over 8 d, by kind:", g.groupby("agreeing").agg(n=("two", "size"), said=("p_two", "mean"), q=("q", "mean"), found=("two", "mean")).round(3).to_dict("index"))
