"""Second look (Fable 5.2, 2026-12-28): where 3a's stars, its development stars and its test stars lie (|b|, G), from catalogue columns only; overlaps of the
ASAS-SN curves the two reviews fetched with draft 2's sets; bright stars with TESS's word that are not stars to solve. Nothing searched.
runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/second/skies.py"""
import numpy as np, pandas as pd
pd.set_option("display.width", 250)
T = pd.read_parquet("runs/sky/table-public.parquet"); R = pd.read_parquet("runs/sky/rest/rest.parquet"); M = pd.read_parquet("runs/sky/tess/matched.parquet")
def glat(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.degrees(np.arcsin(np.sin(d) * np.sin(np.radians(27.12825)) + np.cos(d) * np.cos(np.radians(27.12825)) * np.cos(a - np.radians(192.85948))))
T["b"] = np.abs(glat(T.ra, T.dec)); BB = [0, 3, 6, 10, 20, 91]; GB = [0, 10, 12.5, 14, 15, 16]
def show(name, D, extra=""):
    D = D.merge(T[["source_id", "b"]], on="source_id") if "b" not in D else D
    print(f"{name:42s} {len(D):5d}  |b| " + "  ".join(f"{k.left:g}-{k.right:g}: {v:4d}" for k, v in pd.cut(D.b, BB, right=False).value_counts().sort_index().items()) + "   G " + "  ".join(f"<{k.right:g}: {v:4d}" for k, v in pd.cut(D.g_mag, GB, right=False).value_counts().sort_index().items()) + extra); return D
A = R[(R.part.str.contains("south") & (R.g_mag < 16)) | R.part.str.contains("bright")]; A = show("3a's stars to solve", A)
print("   of them at |b| under 6:", round((A.b < 6).mean(), 3), "; over 10:", round((A.b > 10).mean(), 3))
W = T[(T.p_binary > .9) & (T.p_other > .5)]; O = W[(W.sky == "ogle") & W.ogle_id.notna() & (W.g_mag < 16)]; wrong = ~O.ogle_relation.isin(["1/1", "1/2", "2/1", "alias"])
disk = O.ogle_id.str.contains("-GD-", na=False); print("OGLE id kinds:", O.ogle_id.str.extract(r"OGLE-(\w+)-")[0].value_counts().to_dict())
test3 = show("test3 (southern disk, wrong)", O[wrong & disk & (O.dec <= -28)]); show("southern bulge, wrong (left out)", O[wrong & ~disk & (O.dec <= -28)])
devO = O[wrong & (O.dec > -28)]; show("development: OGLE north of -28, disk", devO[devO.ogle_id.str.contains("-GD-")]); show("development: OGLE north of -28, not disk", devO[~devO.ogle_id.str.contains("-GD-")])
K = {f: set(pd.read_parquet(f"runs/sky/step2/{f}.parquet").source_id) for f in ("known", "test", "tess", "outside", "css", "agree")}
print("   of the", len(devO), ": in step 2's known", int(devO.source_id.isin(K["known"]).sum()), ", test", int(devO.source_id.isin(K["test"]).sum()), "; over 20 d by OGLE", int((devO.ogle_period > 20).sum()), "; under 0.5 d", int((devO.ogle_period < .5).sum()))
ts = pd.read_parquet("runs/sky/step2/tess.parquet"); ts = ts[ts.g_mag < 16]; show("development: step 2's tess, G<16", ts)
S2 = pd.read_parquet("runs/sky/step2/scored-outside-tess-css.parquet"); s = S2[S2.source_id.isin(ts.source_id)]; print("   step 2's routes for them:", s.route.value_counts().to_dict(), "; joint with a ZTF search:", int(((s.route == "joint") & (s.nz >= 60)).sum()))
s1 = pd.read_parquet("runs/sky/step2/scored-test.parquet"); s1 = s1[s1.source_id.isin(devO.source_id)]; print("   step 2's routes for the OGLE development stars that were in its test:", s1.route.value_counts().to_dict())
# tess3 and the bright line
X = A.merge(M[["source_id", "tess_rel", "tess_period"]].drop_duplicates("source_id"), on="source_id"); diff = X.tess_rel == "other"; show("tess3 (before the pilot's are dropped)", X[diff]); show("agree3, TESS part", X[~diff])
# bright stars with TESS's word that are NOT stars to solve and in no step 2 set: could they give the bright line development truth?
used = set().union(*K.values()); Bn = M[(M.g_mag < 12.5) & ~M.source_id.isin(R.source_id) & ~M.source_id.isin(used) & (M.p_binary > .9)].drop_duplicates("source_id").merge(T[["source_id", "b"]], on="source_id")
print("\nbright (G<12.5) table stars TESS lists, p_binary > 0.9, not among the 14,955 and in no step 2 set:", len(Bn))
print(pd.crosstab(pd.cut(Bn.g_mag, [0, 9, 10, 11, 12.5], right=False), [np.where(Bn.tess_rel == "right", "Gaia right", np.where(Bn.tess_rel == "other", "Gaia wrong", "half or double")), pd.cut(Bn.p_other, [0, .1, .5, 1.01], right=False)]).to_string())
print("declination of those TESS says Gaia has wrong: south of -28", int(((Bn.dec <= -28) & (Bn.tess_rel == "other")).sum()), ", north", int(((Bn.dec > -28) & (Bn.tess_rel == "other")).sum()))
# overlaps of fetched curves with the sets
ids = [int(l) for l in open("runs/sky/rest/rest.ids") if l.strip()]; pilot = set(ids[:600]); got = {}
for who, f in (("fable", "sky/review-step3-1228/fable/look.ids"), ("o56", "sky/review-step3-1228/o56/asassn.ids")): got[who] = {int(l.split()[0]) for l in open(f) if l.strip() and l.split()[0].isdigit()}
import os
p24 = {int(f.split(".")[0]) for f in os.listdir("runs/sky/asassn/pilot") if f.split(".")[0].isdigit()}; got["rowen24"] = p24
C = pd.read_csv("runs/sky/css/sss2017-ecl.tsv", sep="\t", comment="#") if os.path.exists("runs/sky/css/sss2017-ecl.tsv") else None
agO = O[O.ogle_relation.isin(["1/1", "1/2", "2/1"]) & disk & (O.dec <= -28)]
for who, g in got.items(): print(f"{who}: {len(g)} curves; in tess3 {len(g & set(X[diff].source_id))}, agree3 TESS {len(g & set(X[~diff].source_id))}, test3 {len(g & set(test3.source_id))}, agree3 OGLE {len(g & set(agO.source_id))}, in the pilot's 600 {len(g & pilot)}")
print("pilot's 600 in: tess3", len(pilot & set(X[diff].source_id)), ", agree3 TESS", len(pilot & set(X[~diff].source_id)), ", test3", len(pilot & set(test3.source_id)), ", agree3 OGLE", len(pilot & set(agO.source_id)))
