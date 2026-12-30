"""Reads inject_path.csv. Claude Fable 5.2, 2026-12-30.   runs/venv-sky/Scripts/python.exe -I sky/review-step3f-1230/fable/read_inject.py"""
import os, numpy as np, pandas as pd
D = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "inject_path.csv"))
TWO = ["1/1", "1/2", "2/1"]; two = lambda s: s.isin(TWO)
def within2(a, b): r = a / b; return (np.abs(r - 1) < .01) | (np.abs(r - 2) < .02) | (np.abs(r - .5) < .005)
def line(d, tag):
    w = d[d[tag + "_route"] == "witness"]; j = d[d[tag + "_route"] == "joint"]
    o = dict(n=len(d), asas_two=int(two(d[tag + "_arel"]).sum()) if tag != "G" else "", witness=len(w), w_two=int(two(w[tag + "_rel"]).sum()), w_right=int((w[tag + "_rel"] == "1/1").sum()),
             joint=len(j), j_two=int(two(j[tag + "_rel"]).sum()))
    if tag != "G":
        ag = within2(j[tag + "_period"], j[tag + "_aperiod"]); o.update(j_agree=int(ag.sum()), j_agree_two=int(two(j[tag + "_rel"])[ag].sum()), j_differ=int((~ag).sum()), j_differ_two=int(two(j[tag + "_rel"])[~ag].sum()))
    o["any_two"] = int(two(d[tag + "_rel"]).sum()); return o
names = dict(F="flux+conv (design)", N="flux, no conv", M="3a's reader", G="Gaia alone")
def table(d, title):
    print("\n" + title); print(pd.DataFrame({names[t]: line(d, t) for t in "FNMG"}).T.to_string())
table(D, "ALL")
for nz in D.noise.unique(): table(D[D.noise == nz], f"noise {nz}")
for s in D.set.unique(): table(D[D.set == s], f"cadences: {s}")
table(D[D.own < .5], "heavy-ish blends (own share under 0.5, excess over 0.75)"); table(D[D.own >= .5], "own share 0.5 and over")
sn = D.sn_g * D.own; table(D[sn < 4], "own signal to noise a visit under 4"); table(D[(sn >= 4) & (sn < 7)], "4 to 7"); table(D[sn >= 7], "7 and over")
table(D[D.D1 < .4], "depth under 0.4 mag"); table(D[D.D1 >= .4], "depth 0.4 and over")
table(D[D.gaia_in <= 1], "Gaia G readings in the primary: 0 or 1"); table(D[D.gaia_in >= 2], "2 and more")
print("\nF and N differ in route or answer:", int(((D.F_route != D.N_route) | (D.F_rel != D.N_rel) | (D.F_arel != D.N_arel)).sum()), "of", len(D))
print(D[(D.F_route != D.N_route) | (D.F_rel != D.N_rel) | (D.F_arel != D.N_arel)][["k", "noise", "P", "D1", "D2", "own", "F_route", "N_route", "F_arel", "N_arel", "F_rel", "N_rel"]].round(3).to_string(index=False))
print("\nwitness answers not right up to two, any path:")
for t in "FNM":
    b = D[(D[t + "_route"] == "witness") & ~two(D[t + "_rel"])]
    if len(b): print(t); print(b[["k", "noise", "set", "sn_g", "own", "P", "D1", "D2", "gaia_in", t + "_aperiod", t + "_period", t + "_arel", t + "_rel", t + "_ratio"]].round(3).to_string(index=False))
print("\nASAS-SN's own answer wrong (not up to two) and Gaia's word, by path:")
for t in "FNM":
    b = D[~two(D[t + "_arel"]) & D[t + "_aperiod"].notna()]; print(names[t], len(b), b[t + "_word"].value_counts().to_dict())
print("\nASAS-SN's own answer right up to two and Gaia's word:")
for t in "FNM":
    b = D[two(D[t + "_arel"])]; print(names[t], len(b), b[t + "_word"].value_counts().to_dict())
print("\ndepths given (F path) over depth put in, own share 0.9 and over, answer right:")
u = D[(D.own >= .9) & (D.F_rel == "1/1")]; r = np.maximum(u.F_d1, u.F_d2) / u.D1
for lab, m in (("witness, Gaia in primary 2+", (u.F_route == "witness") & (u.gaia_in >= 2)), ("witness, Gaia in primary 0-1", (u.F_route == "witness") & (u.gaia_in < 2)), ("joint", u.F_route == "joint")):
    print(f"  {lab}: n {int(m.sum())}, median {r[m].median():.2f}, range {r[m].min():.2f}-{r[m].max():.2f}" if m.any() else f"  {lab}: none")
u = D[(D.own < .6) & (D.F_rel == "1/1")]; r = np.maximum(u.F_d1, u.F_d2) / u.D1; print(f"  blends (own under 0.6), right: n {len(u)}, median {r.median():.2f}, range {r.min():.2f}-{r.max():.2f}" if len(u) else "")
