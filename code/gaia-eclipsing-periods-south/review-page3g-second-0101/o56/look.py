"""Opus 5.6, second look: the stability runs, the rerun rows, and what a better-fitting rerun says. Reads only."""
import os,sys
import numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,"..","..",".."))
sys.path.insert(0,os.path.join(ROOT,"sky")); os.chdir(os.path.join(ROOT,"runs","sky"))
from step2_found import same_up_to_two
pd.set_option("display.width",200); pd.set_option("display.max_columns",40)
same=lambda p,q:np.isfinite(p)&np.isfinite(q)&(np.abs(p/q-1)<1e-3)
def two(p,q):
    r=np.zeros(len(p),bool); k=np.isfinite(p)&np.isfinite(q); r[k]=same_up_to_two(p[k],q[k]); return r
B=[0,.05,.15,.3,.5,.7,.9,1.01]
def prep(S,per):
    S=S.copy(); p=S[per].to_numpy(float)
    S["rs"]=sum(((S[f"route_{k}"]=="joint").to_numpy()&same(S[f"period_{k}"].to_numpy(float),p)).astype(int) for k in (1,2,3))
    S["rt"]=sum(((S[f"route_{k}"]=="joint").to_numpy()&two(S[f"period_{k}"].to_numpy(float),p)).astype(int) for k in (1,2,3))
    C=np.stack([S[f"chi_{k}"].to_numpy(float) for k in range(4)],1); P=np.stack([S[f"period_{k}"].to_numpy(float) for k in range(4)],1)
    b=np.nanargmin(np.where(np.isfinite(C),C,1e9),1); S["pbest"]=P[np.arange(len(S)),b]; S["cbest"]=C[np.arange(len(S)),b]
    S["better"]=(S.cbest<S.chi_0-.01)&~two(S.pbest.to_numpy(),p)   # a rerun fits better by >0.01 chi2 a reading, at another period
    S["dchi"]=(S.chi_0-S.cbest)*(S.n_0-10)/S.cbest          # in units of the best fit's scale
    return S
F=pd.read_parquet("step3g/scored-fresh.parquet"); F=F[F.answer&~F.theirs]
print("fresh cols",list(F.columns))
S=prep(pd.read_parquet("step3g/stability-fresh.parquet").merge(F,on="source_id",suffixes=("","_s")),"period")
S["band"]=pd.cut(S.p_two,B,right=False)
print("\nFRESH shares"); print(S.groupby("band",observed=True).agg(n=("rs","size"),s3=("rs",lambda x:(x==3).mean()),s0=("rs",lambda x:(x==0).mean()),t3=("rt",lambda x:(x==3).mean()),t0=("rt",lambda x:(x==0).mean())).round(3))
m=S[(S.p_two>=.15)&(S.p_two<.5)]
for n,x in (("kept",m[m.rs==3]),("moved",m[m.rs<3])): print("0.15-0.5",n,len(x),x.two.mean().round(3),x.p_two.mean().round(3),"shortfall",round((x.p_two-x.two).sum(),1))
print("fresh G<17:",int((S.g_mag<17).sum()),"G range",S.g_mag.min(),S.g_mag.max())
print("\nFRESH: a rerun fits better (chi2 by > 3 in best-fit units) at a period not up to two of the answer")
S["bet"]=S.better&(S.dchi>3)
for lo,hi in zip(B[:-1],B[1:]):
    v=S[(S.p_two>=lo)&(S.p_two<hi)]; x=v[v.bet]; y=v[~v.bet]
    print(f"{lo}-{hi}: better rerun {len(x)}: found {x.two.mean():.3f} said {x.p_two.mean():.3f} | none {len(y)}: {y.two.mean():.3f} said {y.p_two.mean():.3f}")
# is the better rerun's period right? truth column
tc=[c for c in F.columns if c in("truth","ogle_period","true","p_true","period_truth","listed")]; print("truth col",tc)
T=pd.read_parquet("step3g/table.parquet"); A=T[T.answer.fillna(False).astype(bool)]
parts=[]
for n in("bright","stale","faint","table"):
    f=f"step3g/stability-{n}.parquet"
    if os.path.exists(f): parts.append(pd.read_parquet(f).assign(src=n)); print(n,len(parts[-1]))
X=pd.concat(parts).drop_duplicates("source_id")
X=prep(X.drop(columns=["ng"]).merge(A[["source_id","g_mag","period","p_two","use","at_ratio"] if "at_ratio" in A else ["source_id","g_mag","period","p_two","use"]],on="source_id"),"period")
print("run0==table",int(same(X.period_0.to_numpy(float),X.period.to_numpy(float)).sum()),len(X), X.src.value_counts().to_dict())
X["band"]=pd.cut(X.p_two,B,right=False); X["bet"]=X.better&(X.dchi>3)
for n,v in X.groupby(X.g_mag<17):
    print("\nTARGET G<17" if n else "\nTARGET G>=17",len(v)); print(v.groupby("band",observed=True).agg(n=("rs","size"),s3=("rs",lambda x:(x==3).mean()),s0=("rs",lambda x:(x==0).mean()),t3=("rt",lambda x:(x==3).mean()),t0=("rt",lambda x:(x==0).mean()),bet=("bet","mean")).round(3))
    u=v[v.use]; print("offered",len(u),"rs",u.rs.value_counts().to_dict(),"rt",u.rt.value_counts().to_dict(),"better",int(u.bet.sum())); print("all s3",(v.rs==3).mean(),"t3",(v.rt==3).mean())
u=S[S.p_two>=.9]; print("fresh offered better",int(u.bet.sum()),len(u),"s3",(S.rs==3).mean(),"t3",(S.rt==3).mean())
print(u[u.bet][["set","g_mag","period","p_two","two","rs","rt","pbest","chi_0","cbest","dchi","margin"]].to_string())
# before / after
O=pd.read_parquet("step3g/table-0101-before-rerun.parquet"); M=O.merge(T,on="source_id",suffixes=("_o",""))
ch=~np.isclose(M.period_o.astype(float),M.period.astype(float),rtol=1e-3,equal_nan=True)
bright=M[(M.g_mag<17)]; print("\nrows changed",int(ch.sum()),"bright",int((ch&(M.g_mag<17)).sum()))
d=np.abs(M.p_two_o.astype(float)-M.p_two.astype(float))
print("p_two moved with same period",int((~ch&(d>1e-6)).sum()))
print("offered before",int(M.use_o.sum()),"after",int(M.use.sum()),"lost",int((M.use_o&~M.use).sum()),"gained",int((~M.use_o&M.use).sum()))
q=M[(M.use_o!=M.use)|(M.use&ch)]; print(q[["source_id","g_mag","ng_o","ng","period_o","p_two_o","period","p_two","use_o","use","chi_o","chi","margin_o","margin"]].to_string())
s=M[M.ng_o==0]; print("stale",len(s),s.answer.sum(),s.use.sum(),s.ng.min(),s.ng.max(),s.dr4same.sum(), "stale G<17",(s.g_mag<17).sum())
c=M[ch&(M.ng_o>0)]; print("changed nonstale",len(c),"up to two",int(two(c.period_o.to_numpy(float),c.period.to_numpy(float)).sum()),"answers both",int((c.answer&c.answer_o).sum()))
