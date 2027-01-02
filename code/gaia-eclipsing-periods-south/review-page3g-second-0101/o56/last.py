import os,sys
import numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,"..","..","..")); sys.path.insert(0,os.path.join(ROOT,"sky")); os.chdir(os.path.join(ROOT,"runs","sky"))
import step3g_odds as Q, step3g_shape as SH
pd.set_option("display.width",230); pd.set_option("display.max_columns",40)
A=pd.read_csv(os.path.join(ROOT,"findings/code/gaia-eclipsing-periods-south/data/stability3a.csv")); print(list(A.columns))
same=lambda p,q:np.abs(p/q-1)<1e-3
V=pd.read_parquet("step3/public-v3.parquet")[["source_id","answer","p_two","period"]]; A=A.merge(V,on="source_id"); print(A[~same(A.period,A.period_0)].to_string())
O=pd.read_parquet("step3g/table-0101-before-rerun.parquet"); T=pd.read_parquet("step3g/table.parquet")
E=pd.concat([pd.read_parquet(f"step3g/scored-pool_disk-pool_clouds-pool_edge{x}.parquet") for x in("","-apart")]); e=E[E.set=="pool_edge"]
m=e.merge(O,on="source_id",suffixes=("_e","")); d=(~np.isclose(m.period_e.astype(float),m.period.astype(float),rtol=1e-3,equal_nan=True))|(np.abs(m.margin_e.astype(float)-m.margin.astype(float))>.5)|(m.route_e!=m.route)
print("edge, old table against the test's run:"); print(m[d][["source_id","g_mag","ng_e","ng","period_e","period","margin_e","margin","route","answer"]].to_string())
od=Q.load("step3g/odds-shape.json"); P=pd.read_parquet("step3g/scored-pool_disk-pool_clouds-pool_edge.parquet"); P=P[P.answer&~P.theirs].copy(); P["p"]=SH.odds(P,od)[0]
def off(v):
    b=0.; l=np.log(v.p/(1-v.p)); y=v.two.astype(float)
    for _ in range(50): q=1/(1+np.exp(-l-b)); b+=(y-q).sum()/(q*(1-q)).sum()
    return round(b,2),round((1/(q*(1-q)).sum())**.5,2)
F=pd.read_parquet("step3g/scored-fresh.parquet"); F=F[F.answer&~F.theirs].assign(p=lambda d:d.p_two)
for n,v in(("edge plane",P[(P.set=="pool_edge")&(P.b<10)]),("edge off plane",P[(P.set=="pool_edge")&(P.b>=10)]),("pool_disk",P[P.set=="pool_disk"]),("pool_clouds",P[P.set=="pool_clouds"]),*[(s,F[F.set==s]) for s in("fresh_disk","fresh_clouds","fresh_bulge")]):
    w=v[(v.p>=.15)&(v.p<.5)]; mid=v[(v.p>=.05)&(v.p<.9)]; print(n,len(v),"offset all",off(v),"under .9",off(v[v.p<.9]),"0.05-.9",len(mid),off(mid),"| .15-.5:",int(w.two.sum()),len(w),round(w.p.mean(),3))
