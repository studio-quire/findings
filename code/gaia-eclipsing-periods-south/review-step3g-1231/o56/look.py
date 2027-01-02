import os,sys,numpy as np,pandas as pd
os.chdir("runs/sky"); pd.set_option("display.width",220); pd.set_option("display.max_columns",80)
import pyarrow.parquet as pq
print(pq.read_schema("table-public.parquet").names)
print(pq.read_schema("rest/rest.parquet").names)
print(pq.read_schema("step3g/dev-rows.parquet").names)
print(pq.read_schema("step3g/pool_disk.parquet").names)
for s in ("tess3","css3","dev_bright"): print(s,pq.read_schema(f"step3/{s}.parquet").names)
T=pd.read_parquet("table-public.parquet",columns=["source_id","ogle_id","ogle_relation","p_other","p_binary","sky","g_mag","ogle_period","period"])
print(len(T),T.source_id.is_unique); print(pd.crosstab(T.ogle_relation.fillna("-"),T.sky))
W=T[(T.p_binary>.9)&(T.p_other>.5)]
print("chosen as the rest, by sky, has OGLE id:"); print(W.assign(has=W.ogle_id.notna()).groupby(["sky",pd.cut(W.g_mag,[0,16,17,18,19,19.5,21])],observed=True).has.agg(["size","mean"]).round(3).to_string())
for p in ("disk","clouds","edge"):
    P=pd.read_parquet(f"step3g/pool_{p}.parquet"); print(p,P.ogle_relation.value_counts().to_dict())
    r=P.period/P.ogle_period; same=np.zeros(len(P),bool)
    for k in (1,2,.5): same|=np.abs(r/k-1)<.002
    ag=P.ogle_relation.isin(["1/1","1/2","2/1"]); print("  flag vs 0.2% test:",pd.crosstab(ag,same).to_dict(), P[ag!=same][["period","ogle_period","ogle_relation"]].head(8).to_string())
