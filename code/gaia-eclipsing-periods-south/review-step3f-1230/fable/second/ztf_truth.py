"""How good is ZTF's own period (margin >= 100) as a truth, on step 2's spent OGLE test, under north3f's own selection
(ZTF says Gaia's period is wrong up to two)? And on north3f_dev: how often step 2's final answer differs from ztf_period.
Spent sets only; nothing of north3f's test half."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "sky"); root = os.getcwd()
from step2_known import rel
os.chdir(root)
UP2 = ("1/1", "1/2", "2/1")
S = pd.read_parquet("runs/sky/step2/scored-test.parquet")
T = pd.read_parquet("runs/sky/step2/test.parquet")[["source_id", "period", "ogle_period", "ogle_relation"]].rename(columns={"period": "gaia_period"})
S = S.merge(T, on="source_id")
print("scored-test", len(S), "ogle_relation of Gaia:", S.ogle_relation.value_counts().to_dict())
Z = S[S.ztf_period.notna() & (S.ztf_margin >= 100)].copy()
Z["z_ogle"] = [rel(1 / z, o) for z, o in zip(Z.ztf_period, Z.ogle_period)]
Z["z_gaia"] = [rel(1 / z, g) for z, g in zip(Z.ztf_period, Z.gaia_period)]
Z["ok"] = Z.z_ogle.isin(UP2); Z["sel"] = ~Z.z_gaia.isin(UP2)
def line(tag, d):
    n, k = len(d), int(d.ok.sum())
    print(f"  {tag:34s} {k:4d} of {n:4d}  {k / n if n else float('nan'):.3f}   misses: {d[~d.ok].z_ogle.value_counts().to_dict()}")
print("ZTF alone, margin >= 100, right up to two by OGLE")
line("all", Z); line("north3f's selection (ZTF != Gaia)", Z[Z.sel]); line("ZTF agrees with Gaia up to two", Z[~Z.sel])
for lo, hi in ((0, 14), (14, 15), (15, 16), (16, 17), (17, 18), (18, 30), (15, 18)):
    line(f"G {lo}-{hi}, selected", Z[Z.sel & (Z.g_mag >= lo) & (Z.g_mag < hi)])
for r in Z.route.unique():
    line(f"selected, step 2 route {r}", Z[Z.sel & (Z.route == r)])
    line(f"   and G 16-17", Z[Z.sel & (Z.route == r) & (Z.g_mag >= 16) & (Z.g_mag < 17)])
for lo, hi in ((100, 300), (300, 1000), (1000, 1e9)):
    line(f"selected, margin {lo}-{hi:g}", Z[Z.sel & (Z.ztf_margin >= lo) & (Z.ztf_margin < hi)])
m = Z[Z.sel & ~Z.ok]
print("misses under the selection, by G:", np.round(np.sort(m.g_mag.values), 1).tolist())
if "why" in m: print("  scored 'why':", m.why.value_counts(dropna=False).to_dict())
D = pd.read_parquet("runs/sky/step3f/north3f_dev.parquet")
D["s2"] = [rel(1 / z, p) if np.isfinite(p) else "none" for z, p in zip(D.ztf_period, D.step2_period)]
print("north3f_dev", len(D), "step 2's final period against ztf_period, by route:")
print(D.groupby("step2_route").s2.value_counts().to_string())
print("margin quartiles", D.ztf_margin.quantile([.1, .25, .5, .75]).round(0).tolist())
X = pd.read_parquet("runs/sky/step2/run-solve.parquet").merge(pd.read_parquet("runs/sky/table-public.parquet", columns=["source_id", "g_mag"]), on="source_id")
X = X[(X.g_mag >= 16) & (X.g_mag < 17)]
print("step 2's stars to solve at G 16-17:", len(X), "with a ZTF period", int(X.ztf_period.notna().sum()), "margin >= 100:", int((X.ztf_margin >= 100).sum()))
