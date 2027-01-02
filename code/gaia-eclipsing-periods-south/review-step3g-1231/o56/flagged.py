"""The ratio flag through the whole mixture, and the test replayed with development's real outcomes, each pool given its own mix of OGLE's relations
(catalogue column) (Opus 5.6). No pool star's search or readings are touched."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from dev import *
F=pd.read_parquet(H+"/F.parquet"); R=pd.read_parquet(H+"/R.parquet")
def fam(D): return sum((np.abs(1/D.period-k/D.dr4)*1900<.25).astype(int) for k in (1.5,3.,.75)).to_numpy()>0
F["fam"],R["fam"]=fam(F),fam(R); y=F.two.to_numpy(float); Z=lambda D:np.column_stack([XB(D),D.fam]).astype(float)
k=np.random.default_rng(100).permutation(len(F))%10; F["z"]=held(Z(F),y,k); bz=fit(Z(F),y); R["z"]=np.minimum(expit(Z(R)@bz),.97)
print("one flag: loss f %.4f, with flag %.4f; coefficients"%(ll(y,F.f).mean(),ll(y,F.z).mean()),bz.round(3).tolist())
print("family by G:\n",F[F.fam].assign(g=pd.cut(F.g_mag,[0,14,16,18,19,19.5])).groupby(["off","g"],observed=True).agg(n=("two","size"),two=("two","mean"),z=("z","mean")).round(3).T.to_string())
print("family share of answers by G:",F.assign(g=pd.cut(F.g_mag,[0,14,16,18,19,19.5])).groupby("g",observed=True).fam.mean().round(3).to_dict())
W=F[~F.off].copy(); a,w,r=.592,.043,.0328
def hh(c):
    L=lgt(np.r_[W[c],R[c]].clip(.01,.99)); yy=np.r_[np.ones(len(W)),np.zeros(len(R))]; h=fit(np.column_stack([np.ones(len(L)),np.maximum(L,0)]),yy); return h[0]-np.log(len(W)/len(R)),h[1]
hf,hz=hh("f"),hh("z"); print("h with f",np.round(hf,3),"with z",np.round(hz,3)); print("R: f mean %.3f z mean %.3f; 0.9 or more %d, %d"%(R.f.mean(),R.z.mean(),(R.f>=.9).sum(),(R.z>=.9).sum()))
ss=fit(XS(W[W.two]),W[W.two].right.to_numpy(float)); W["s"],R["s"]=expit(XS(W)@ss),expit(XS(R)@ss); W["rel"]=W.source_id.map(T.ogle_relation); grp=lambda v:v.where(v.isin(["other","3/2"]),"rest"); W["k"]=grp(W.rel)
def od(p,f,s,h): q=expit(lgt(np.clip(p,1e-4,1-1e-4))+np.log((1-w)/(1-a))+h[0]+h[1]*np.maximum(lgt(np.clip(f,.01,.99)),0)); return np.minimum(q*f+(1-q)*r,.97),np.minimum(q*f*s,.96)
P=pd.concat([pd.read_parquet(f"step3g/pool_{s}.parquet").assign(set=s) for s in ("disk","clouds","edge")]); P["ag"]=P.ogle_relation.isin(["1/1","1/2","2/1"]); P["k"]=grp(P.ogle_relation)
gb=lambda g:np.digitize(g,[17,18,19]); W["gb"]=gb(W.g_mag); cells={c:v for c,v in W.groupby(["k","gb"])}
def short(p,t): d=p.mean()-t.mean(); return d>.05 and d>2*np.sqrt((p*(1-p)).sum())/len(p)
def replay(c,h,rng):
    out=[]
    for s in ("disk","clouds","edge"):
        q=P[P.set==s]; q=q[rng.random(len(q))>=np.where(q.ag,a,w)]
        for (ag,kk,g),v in q.assign(gb=gb(q.g_mag)).groupby(["ag","k","gb"]):
            src=R if ag else cells.get((kk,g),W[W.k==kk]); d=src.iloc[rng.integers(len(src),size=len(v))]; A,B=od(v.p_other.to_numpy(),d[c].to_numpy(),d.s.to_numpy(),h)
            out.append(pd.DataFrame(dict(set=s,A=A,B=B,two=d.two.to_numpy(),right=d.right.to_numpy(),fam=d.fam.to_numpy(),g=v.g_mag.to_numpy())))
    X=pd.concat(out); t=X[X.A>=.9]; q=pd.qcut(X.A.rank(method="min"),5,labels=False,duplicates="drop")
    c1,c2,c3=short(t.A,t.two),any(short(v.A,v.two) for _,v in X.groupby(q)),short(t.B,t.right); n=X[~X.fam]; m=X[X.fam]; res=dict(answers=len(X),top=len(t),top_said=t.A.mean(),top_found=t.two.mean(),top_right_said=t.B.mean(),top_right_found=t.right.mean(),said=X.A.mean(),found=X.two.mean(),off_said=n.A.mean(),off_found=n.two.mean(),fam_n=len(m),fam_said=m.A.mean(),fam_found=m.two.mean(),c1=c1,c2=c2,c3=c3)
    for s,v in X.groupby("set"): res[s]=v.two.mean()-v.A.mean()
    return res
for nm,c,h in (("frozen f","f",hf),("f with the flag","z",hz)):
    rng=np.random.default_rng(21); D=pd.DataFrame([replay(c,h,rng) for _ in range(300)]).astype(float); print("\nreplay,",nm,"(means of 300; c1-c3 are failure rates):\n",D.mean().round(3).to_dict())
