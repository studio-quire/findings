import glob,pandas as pd,os
for i in(5383380973099760000,5638615314550157824,5993682047632872192):
    print(i)
    for f in sorted(glob.glob("*.parquet")):
        try: D=pd.read_parquet(f)
        except Exception: continue
        if "source_id" in D and "period" in D:
            d=D[D.source_id==i]
            if len(d): print("  ",f,{c:d[c].iloc[0] for c in("route","answer","period","margin","ng","nz","one_dip_a_cycle","n_gaia","n_asassn","run") if c in d})
