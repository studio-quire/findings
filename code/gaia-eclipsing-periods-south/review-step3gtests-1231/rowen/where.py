"""Rowen, 12-31: the edge pool split by OGLE field (the Clouds' outskirts against the bulge and disk edges), and where
the target's own stars sit on the same cuts (catalogue columns only: position, G). Plane = |b| < 10, as the scorer."""
import numpy as np, pandas as pd
A = pd.read_parquet("runs/sky/step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); A = A[A.answer & ~A.theirs].copy()
A["field"] = A.ogle_id.str.extract(r"OGLE-(\w+)-")[0].map({"LMC": "Clouds", "SMC": "Clouds", "BLG": "bulge/disk", "GD": "bulge/disk"})
A["fb"] = pd.cut(A.p_two, [0, .2, .42, .76, .96, 1])
for (s, fl), D in A.groupby(["set", "field"]):
    w = D[~D.agreeing]
    print(f"{s:12s} {fl:11s} n {len(D):5d} said {D.p_two.mean():.3f} found {D.two.mean():.3f} short {D.p_two.sum() - D.two.sum():6.1f}"
          f" | DR4-wrong f {w.f.mean():.3f} found {w.two.mean():.3f} | agreeing {int(D.agreeing.sum())} vs {(1 - D.q).sum():.1f}")
print("\nsaid band 0.42-0.76 (about the pooled middle fifth):")
M = A[(A.p_two > .42) & (A.p_two <= .76)]
for (s, fl), D in M.groupby(["set", "field"]):
    print(f"  {s:12s} {fl:11s} n {len(D):4d} said {D.p_two.mean():.3f} found {D.two.mean():.3f}")
# the target's sky, from catalogue columns
T = pd.read_parquet("runs/sky/step3g/target.parquet")
ra, dec = np.radians(T.ra.values), np.radians(T.dec.values)
# galactic latitude (J2000 pole at ra 192.85948, dec 27.12825)
rp, dp = np.radians(192.85948), np.radians(27.12825)
sinb = np.sin(dec) * np.sin(dp) + np.cos(dec) * np.cos(dp) * np.cos(ra - rp); T["absb"] = np.degrees(np.abs(np.arcsin(sinb)))
def near(r0, d0, rad):
    c = np.sin(dec) * np.sin(np.radians(d0)) + np.cos(dec) * np.cos(np.radians(d0)) * np.cos(ra - np.radians(r0))
    return np.degrees(np.arccos(np.clip(c, -1, 1))) < rad
T["clouds"] = near(80.9, -69.75, 10) | near(13.2, -72.8, 6)
T["plane"] = T.absb < 10
ok = T.ra.notna()
print(f"\ntarget {len(T)}, with a position {ok.sum()}")
print(T[ok].groupby("part").agg(n=("absb", "size"), plane=("plane", "mean"), clouds=("clouds", "mean"), absb_med=("absb", "median"), g_med=("g_mag", "median")).round(3).to_string())
print("all with a position: plane", round(T[ok].plane.mean(), 3), "near the Clouds", round(T[ok].clouds.mean(), 3))
