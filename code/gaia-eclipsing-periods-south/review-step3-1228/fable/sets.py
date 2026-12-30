"""Counts and brightness of step 3a's stars and truth sets, from catalogue columns only (nothing searched or folded).
runs/venv-sky/Scripts/python.exe -I sky/review-step3-1228/fable/sets.py     Fable 5.2, 2026-12-28."""
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
T = pd.read_parquet("runs/sky/table-public.parquet"); R = pd.read_parquet("runs/sky/rest/rest.parquet"); print(R.part.value_counts().to_dict()); print(list(T.columns)); print(list(R.columns))
GB = [0, 9, 10, 11, 12, 12.5, 13, 14, 15, 15.5, 16, 30]
south = R[(R.part.str.contains("south")) & (R.g_mag < 16)]; bn = R[R.part.str.contains("bright")]
print("\n3a south G<16:", len(south), " bright north:", len(bn))
A = pd.concat([south, bn]); print(pd.crosstab(pd.cut(A.g_mag, GB, right=False), A.part).to_string())
b = np.abs(A.b) if "b" in A else None
W = T[(T.p_binary > .9) & (T.p_other > .5)]
O = W[(W.sky == "ogle") & W.ogle_id.notna() & (W.dec <= -28) & W.ogle_id.str.contains("-GD-", na=False) & (W.g_mag < 16)]
wrong = ~O.ogle_relation.isin(["1/1", "1/2", "2/1", "alias"]); print("\nOGLE southern disk, G<16, wanted:", len(O), "relations:", O.ogle_relation.value_counts().to_dict())
print("wrong by OGLE:", int(wrong.sum())); print(pd.cut(O[wrong].g_mag, GB, right=False).value_counts().sort_index().to_string())
print("OGLE periods of the wrong ones, quantiles:", O[wrong].ogle_period.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), " >20 d:", int((O[wrong].ogle_period > 20).sum()), " <0.5 d:", int((O[wrong].ogle_period < .5).sum()))
ag = O[O.ogle_relation.isin(["1/1", "1/2", "2/1"])]; print("agree-like (1/1, 1/2, 2/1):", len(ag), ag.ogle_relation.value_counts().to_dict(), " alias:", int((O.ogle_relation == "alias").sum()))
# what step 2's prior() would feed on now: is any southern disk star in it?
P = T[(T.p_binary > .9) & (T.p_other > .5) & (T.dec > -28) & (T.g_mag < 19.5)]; P = P[(P.sky == "ogle") & P.ogle_id.notna() & ~P.ogle_relation.isin(["1/1", "1/2", "2/1", "alias"])]; print("prior pool (dec > -28 by wanted()):", len(P), " of them dec <= -28:", int((P.dec <= -28).sum()))
# TESS
M = pd.read_parquet("runs/sky/tess/matched.parquet"); print("\ntess matched columns:", list(M.columns)); print(M.tess_rel.value_counts().to_dict() if "tess_rel" in M else "")
X = A.merge(M[[c for c in M.columns if c not in A.columns or c == "source_id"]], on="source_id"); print("3a stars with a TESS period:", len(X), X.tess_rel.value_counts().to_dict())
ids = [int(l) for l in open("runs/sky/rest/rest.ids") if l.strip()]; pilot = set(ids[:600])
Xo = X[~X.tess_rel.isin(["1/1", "1/2", "2/1"])]; print("TESS differs:", len(Xo), "in the Gaia pilot:", int(Xo.source_id.isin(pilot).sum())); print(pd.crosstab(pd.cut(Xo.g_mag, GB, right=False), Xo.part).to_string())
Xa = X[X.tess_rel.isin(["1/1", "1/2", "2/1"])]; print("TESS agrees up to two:", len(Xa)); print(pd.crosstab(pd.cut(Xa.g_mag, GB, right=False), Xa.part).to_string())
# all rest stars with a TESS period, any brightness
Y = R.merge(M[["source_id", "tess_rel"]], on="source_id"); print("\nall rest stars with a TESS period:", pd.crosstab(Y.part, Y.tess_rel.isin(["1/1", "1/2", "2/1"])).to_string())
# the pilot's 3a stars, for an ASAS-SN look
Ap = A[A.source_id.isin(pilot)]; print("\n3a stars in the Gaia pilot's 600:", len(Ap)); print(pd.crosstab(pd.cut(Ap.g_mag, GB, right=False), Ap.part).to_string())
Ap.assign(order=Ap.source_id.map({s: i for i, s in enumerate(ids)})).sort_values("order")[["source_id", "g_mag", "dec", "part"]].to_csv("sky/review-step3-1228/fable/pilot3a.csv", index=False)
