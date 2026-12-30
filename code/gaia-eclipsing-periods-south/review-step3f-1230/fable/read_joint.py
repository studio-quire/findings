"""inject_path.csv: `joint` against Gaia alone on the same made-up stars, and the two readers' `joint` on the same stars. Claude Fable 5.2, 2026-12-30."""
import os, numpy as np, pandas as pd
D = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "inject_path.csv")); two = lambda s: s.isin(["1/1", "1/2", "2/1"])
for t, nm in (("F", "flux reader"), ("M", "3a's reader")):
    j = D[D[t + "_route"] == "joint"]; a, g = two(j[t + "_rel"]), two(j.G_rel)
    print(f"{nm}: joint {len(j)}; joint right up to two {a.sum()}, Gaia alone on the same stars {g.sum()}; joint right & Gaia wrong {(a & ~g).sum()}, joint wrong & Gaia right {(~a & g).sum()}")
    for lab, m in (("ASAS-SN's own right up to two", two(j[t + "_arel"])), ("ASAS-SN's own wrong", ~two(j[t + "_arel"]))):
        print(f"    {lab}: {m.sum()}; joint {a[m].sum()}, Gaia alone {g[m].sum()}")
b = D[(D.F_route == "joint") & (D.M_route == "joint")]; print("both readers joint:", len(b), "flux right", two(b.F_rel).sum(), "3a's right", two(b.M_rel).sum(), "Gaia alone", two(b.G_rel).sum())
x = D[(D.F_route == "joint") & ~two(D.F_rel) & two(D.G_rel)]
print("\nflux-reader joint wrong where Gaia alone is right:"); print(x[["k", "noise", "set", "sn_g", "own", "P", "D1", "D2", "gaia_in", "nf", "nm", "F_aperiod", "F_period", "F_rel", "M_route", "M_rel", "G_period", "F_margin", "G_margin"]].round(3).to_string(index=False))
print("\nrule (ii): answers = witness + joint within two of ASAS-SN's own period")
for t in "FM":
    lr = np.abs(np.log2(D[t + "_period"] / D[t + "_aperiod"])); ag = (D[t + "_route"] == "joint") & ((lr < .02) | (np.abs(lr - 1) < .02))
    ans = (D[t + "_route"] == "witness") | ag; print(t, "answers under (ii):", ans.sum(), "of", len(D), "right up to two", two(D[t + "_rel"])[ans].sum(), "; by set:", {s: f"{(ans & (D.set == s)).sum()}/{(D.set == s).sum()}" for s in D.set.unique()},
          "; heavy blends (own under 0.25) among joint answers kept:", (ag & (D.own < .25)).sum(), "; joint differing:", ((D[t + "_route"] == "joint") & ~ag).sum(), "right", two(D[t + "_rel"])[(D[t + "_route"] == "joint") & ~ag].sum(), ", of them own >= 0.25:", ((D[t + "_route"] == "joint") & ~ag & (D.own >= .25)).sum(), "right", two(D[t + "_rel"])[(D[t + "_route"] == "joint") & ~ag & (D.own >= .25)].sum())
print("\nwitness yield by own signal to noise (sn_g x own), F and M:"); sn = D.sn_g * D.own
print(pd.DataFrame({"n": D.groupby(pd.cut(sn, [0, 2.7, 4, 5.5, 7, 99])).size(), "F": (D.F_route == "witness").groupby(pd.cut(sn, [0, 2.7, 4, 5.5, 7, 99])).sum(), "M": (D.M_route == "witness").groupby(pd.cut(sn, [0, 2.7, 4, 5.5, 7, 99])).sum(),
                    "F_asas": two(D.F_arel).groupby(pd.cut(sn, [0, 2.7, 4, 5.5, 7, 99])).sum(), "M_asas": two(D.M_arel).groupby(pd.cut(sn, [0, 2.7, 4, 5.5, 7, 99])).sum()}).to_string())
