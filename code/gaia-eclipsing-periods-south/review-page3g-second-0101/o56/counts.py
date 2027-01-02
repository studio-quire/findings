import os,sys
import numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,"..","..","..")); sys.path.insert(0,os.path.join(ROOT,"sky")); os.chdir(os.path.join(ROOT,"runs","sky"))
from step2_found import same_up_to_two as st
T=pd.read_parquet("step3g/table.parquet"); O=pd.read_parquet("step3g/table-0101-before-rerun.parquet"); P=pd.read_parquet("step3g/public.parquet")
E=pd.concat([pd.read_parquet(f"step3g/scored-pool_disk-pool_clouds-pool_edge{x}.parquet") for x in("","-apart")]); E=E[E.set=="pool_edge"]
for n,D in(("now",T),("before",O)):
    m=E.merge(D,on="source_id",suffixes=("_e","")); print("edge",n,len(m),"period same",int(np.isclose(m.period_e.astype(float),m.period.astype(float),rtol=1e-3,equal_nan=True).sum()))
l=pd.read_csv(os.path.join(ROOT,"findings/code/gaia-eclipsing-periods-south/data/lists3g.csv")); u=P[(P.answer=="gaia alone")&(P.p_two>=.9)&P.test_set.isna()]
m=l.merge(u[["source_id","period"]],on="source_id",suffixes=("_l","")); m=m[m.period_l>0]; m["hit"]=st(m.period_l.to_numpy(float),m.period.to_numpy(float))
h=set(m.source_id[m.hit]); new=u[~u.source_id.isin(h)]; print("looked up",len(u),"in lists file",u.source_id.isin(l.source_id).sum(),"new",len(new)); print(m.groupby("list").agg(stars=("source_id","nunique"),hit=("hit","sum")))
print("expected two/right of new",(new.p_two*new.p_binary).sum(),(new.p_right*new.p_binary).sum())
tt=T.set_index("source_id").part; print(new.source_id.map(tt).value_counts().to_dict())
R=pd.read_parquet("step3/gaia-rerun.parquet"); print("rerun readings",R.readings.value_counts().to_dict()); s=T[T.source_id.isin(O.source_id[O.ng==0])]; print("stale: g",s.g_mag.min(),s.g_mag.max())
