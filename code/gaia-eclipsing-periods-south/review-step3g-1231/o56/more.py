"""Does f transfer? DR4's relation, depth, class, p_binary; the top group's share by ng; step 1's odds shifted; the excuse leads (Opus 5.6)."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from dev import *
F=pd.read_parquet(H+"/F.parquet"); R=pd.read_parquet(H+"/R.parquet"); W=F[~F.off].copy(); y=F.two.to_numpy(float)
E=pd.read_parquet("eb_core.parquet",columns=["source_id","derived_primary_ecl_depth","g_num_obs"]).set_index("source_id")
print("OGLE's sky: top share by ng"); print(W.assign(k=pd.cut(W.ng,[0,50,60,70,80,90,110,2000]),top=W.f>=.9).groupby("k",observed=True).agg(n=("f","size"),f=("f","mean"),two=("two","mean"),top=("top","mean")).round(3).T.to_string())
t=W[W.f>=.9]; print("top by ng: ",t.assign(k=pd.cut(t.ng,[0,60,80,2000])).groupby("k",observed=True).agg(n=("f","size"),f=("f","mean"),two=("two","mean")).round(3).to_dict("index"))
W["rel"]=W.source_id.map(T.ogle_relation); v=W.assign(k=W.rel.where(W.rel.isin(["other","3/2"]),"rest"))
print("by OGLE's relation to DR4 (share of rows, f, found):\n",v.groupby("k").agg(share=("f",lambda s:len(s)/len(v)),f=("f","mean"),two=("two","mean")).round(3).to_string())
for s in ("disk","clouds","edge"):
    q=pd.read_parquet(f"step3g/pool_{s}.parquet"); q=q[~q.ogle_relation.isin(["1/1","1/2","2/1"])]; print("  ",s,"3/2 share",(q.ogle_relation=="3/2").mean().round(3),"other",(q.ogle_relation=="other").mean().round(3))
F["dep"]=F.source_id.map(E.derived_primary_ecl_depth); F["pb"]=F.source_id.map(T.p_binary)
base=XB(F); k=np.random.default_rng(1).permutation(len(F))%10; l0=ll(y,held(base,y,k))
for nm,c in (("log depth",np.log(F.dep.clip(.01,3)).fillna(np.log(F.dep.median()))),("logit p_binary",lgt(F.pb.clip(.5,.999))),("logit p_other",lgt(F.p_other.clip(.5,.999)))):
    c=((c-c.mean())/c.std()).to_numpy(); d=l0-ll(y,held(np.column_stack([base,c]),y,k)); print(f"f plus {nm}: better by {d.mean():.4f} +- {d.std()/len(d)**.5:.4f}; coefficient per SD {fit(np.column_stack([base,c]),y)[-1]:+.3f}")
A=T[(T.p_binary>.9)&(T.p_other>.5)].copy(); sk=pd.read_parquet("table-public.parquet",columns=["source_id","sky"]).set_index("source_id").sky; A["sky"]=sk; A["dep"]=E.derived_primary_ecl_depth.reindex(A.index)
A["g"]=pd.cut(A.g_mag,[0,17,18,19,19.5,21]); A["has"]=A.ogle_id.notna(); print("catalogue depth and p_binary, chosen stars by OGLE listing:\n",A.groupby(["g","sky","has"],observed=True).agg(n=("dep","size"),depth=("dep","median"),pb=("p_binary","mean")).round(3).to_string())
a,w,r,h0,h1=.592,.043,.0328,-.302,.789
def PP(p,f,sh=0,aa=a): q=expit(lgt(p)+sh+np.log((1-w)/(1-aa))+h0+h1*np.maximum(lgt(np.clip(f,.01,.99)),0)); return q*f+(1-q)*r
for sh in (-.2,-.4): print("step 1's odds shifted by",sh,{(p,f):(round(float(PP(p,f)),3),round(float(PP(p,f,sh)),3)) for p in (.55,.7,.86) for f in (.5,.7,.95)})
print("a 0.708 (G 19-19.5) in place of 0.592:",{(p,f):(round(float(PP(p,f)),3),round(float(PP(p,f,0,.708)),3)) for p in (.55,.86) for f in (.5,.95)})
print("P(DR4 right | set apart), w pooled or by p:",{p:(round((1-p)*a/((1-p)*a+p*w),3),round((1-p)*a/((1-p)*a+p*ww),3)) for p,ww in ((.6,.065),(.8,.070),(.94,.033),(.985,.019))})
X=pd.read_parquet("step3g/dev-excuse.parquet"); print("excuse leads:",X.lead.describe().round(0).to_dict(),"above -50:",(X.lead>-50).sum(),"above 0:",(X.lead>0).sum(),"above 50:",(X.lead>50).sum()); print(X[X.lead>-50][["ogle_id","ratio","lead","own_n"]].round(4).to_string())
