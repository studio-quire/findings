"""Pools against target from catalogue columns only, and simulations of the scorer's criteria (Opus 5.6). Run dev.py first."""
import os,sys,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from dev import *
F=pd.read_parquet(H+"/F.parquet"); R=pd.read_parquet(H+"/R.parquet")
N=pd.read_parquet("eb_core.parquet",columns=["source_id","g_num_obs"]).set_index("source_id").g_num_obs
r=pd.read_parquet("rest/rest.parquet",columns=["source_id"]); pub=pd.read_parquet("step3/public-v2.parquet"); 
c=[x for x in pub.columns if x.startswith("period")][0]; done=set(pub[pub[c].notna()].source_id)
tg=T.reindex([i for i in r.source_id if i not in done]).copy(); tg["n"]=N.reindex(tg.index); tg["b"]=glat(tg.ra,tg.dec)
P={}
for s in ("disk","clouds","edge"):
    q=pd.read_parquet(f"step3g/pool_{s}.parquet").set_index("source_id"); q["n"]=N.reindex(q.index); q["b"]=glat(q.ra,q.dec); q["ag"]=q.ogle_relation.isin(["1/1","1/2","2/1"]); P[s]=q
F["n"]=F.source_id.map(N); print("dev: g_num_obs / ng median",(F.n/F.ng).median().round(3), "corr",F.n.corr(F.ng).round(3))
qs=[.05,.1,.25,.5,.75,.9,.95]
for k,v in dict(dev_ogle=F[~F.off],dev_off=F[F.off],**P,target=tg).items():
    print(f"{k:9s} n {len(v):5d} g_num_obs",v.n.quantile(qs).round(0).tolist(),"over 100: %.3f over 150: %.3f | G>19.5 %.3f | p_other null %d, mean %.3f"%((v.n>100).mean(),(v.n>150).mean(),(v.g_mag>19.5).mean(),v.p_other.isna().sum(),v.p_other.mean()))
print("target p_binary mean %.4f min %.3f; quantiles"%(tg.p_binary.mean(),tg.p_binary.min()),tg.p_binary.quantile([.05,.25,.5]).round(3).tolist())
print("target cells: G>19.5 & |b|<10 %d, G>19.5 & |b|>=10 %d; |b|>=10 %d"%(((tg.g_mag>19.5)&(tg.b<10)).sum(),((tg.g_mag>19.5)&(tg.b>=10)).sum(),(tg.b>=10).sum()))
for s,q in list(P.items())+[("all",pd.concat(P.values()))]:
    e=(1-q.p_other).sum(); se=np.sqrt((q.p_other*(1-q.p_other)).sum()); print(f"agreeing {s}: {q.ag.sum()} against {e:.0f} expected, {(q.ag.sum()-e)/se:+.1f} SE")
    lo=q[q.p_other<.9]; e=(1-lo.p_other).sum(); se=np.sqrt((lo.p_other*(1-lo.p_other)).sum()); print(f"      p_other under 0.9: {lo.ag.sum()} of {len(lo)}, {e:.0f} expected, {(lo.ag.sum()-e)/se:+.1f} SE")
# --- answers simulated: each pool star keeps its p_other, kind, G; f and share-odds drawn from development stars of its kind, nearest in G and log n
rng=np.random.default_rng(11); a,w,rr,h0,h1=.592,.043,.0328,-.302,.789
S=F[(~F.off)&F.two]; bs=fit(XS(S),S.right.to_numpy(float)); F["s"]=expit(XS(F)@bs); R["s"]=expit(XS(R)@bs); W=F[~F.off]
def odds(p,f,s):
    q=expit(lgt(np.clip(p,1e-4,1-1e-4))+np.log((1-w)/(1-a))+h0+h1*np.maximum(lgt(np.clip(f,.01,.99)),0)); return np.minimum(q*f+(1-q)*rr,.97),np.minimum(q*f*s,.96)
def draw(q,nn=60):
    out=[]; Wg,Wn=W.g_mag.to_numpy(),np.log(W.ng.to_numpy(float)); m=q.n.fillna(60).to_numpy()*(F.ng/F.n).median()
    for p,g,n,ag,set_ in zip(q.p_other,q.g_mag,m,q.ag,q.set):
        if rng.random()<(a if ag else w): continue
        if ag: i=R.iloc[rng.integers(len(R))]
        else:
            d=((Wg-min(g,19.4))/.5)**2+((Wn-np.log(np.clip(n,35,110)))/.15)**2; i=W.iloc[np.argpartition(d,nn)[rng.integers(nn)]]
        out.append((p,g,ag,set_,i.f,i.s))
    X=pd.DataFrame(out,columns="p g ag set f s".split()); X["P2"],X["P1"]=odds(X.p,X.f,X.s); return X
def short(p,y): d=p.mean()-y.mean(); return d>.05 and d>2*np.sqrt((p*(1-p)).sum())/len(p)
def crit(X,two,right):
    P2,P1=X.P2.to_numpy(),X.P1.to_numpy(); t=P2>=.9; q=pd.qcut(pd.Series(P2).rank(method="min"),5,labels=False,duplicates="drop").to_numpy()
    c1=short(P2[t],two[t]); c2=any(short(P2[q==k],two[q==k]) for k in np.unique(q)); c3=short(P1[t],right[t])
    b=(X.g>19.5).to_numpy(); c4=short(P2[b],two[b]); return c1,c2,c3,c1|c2|c3,c4
X=draw(pd.concat([v.assign(set=k) for k,v in P.items()]))
print("\nsimulated answers",len(X),"agreeing",X.ag.sum(),"said",X.P2.mean().round(3),"top",(X.P2>=.9).sum(),"at G>19.5:",(X.g>19.5).sum(),"top there",((X.P2>=.9)&(X.g>19.5)).sum())
def run(name,truth,M=2000,e=.01):
    z=np.zeros(5)
    for _ in range(M):
        u=rng.random(len(X)); t2,t1=truth(); two=u<t2*(1-e); right=u<t1*(1-e); z+=crit(X,two,right)
    print(f"{name:66s} (1) {z[0]/M:.3f} (2) {z[1]/M:.3f} (3) {z[2]/M:.3f} any {z[3]/M:.3f} | G>19.5 alone, all answers {z[4]/M:.3f}")
ag=X.ag.to_numpy(); f,s=X.f.to_numpy(),X.s.to_numpy(); fa=(X.g>19.5).to_numpy(); off=(X.set!="disk").to_numpy()
for e in (0,.01,.02,.04): run(f"odds exactly right, truth error {e:.0%}",lambda:(X.P2.to_numpy(),X.P1.to_numpy()),e=e)
kind=lambda ff:(np.where(ag,rr,ff),np.where(ag,0,ff*s))
run("by kind: f right for DR4-wrong, r for agreeing, truth error 1%",lambda:kind(f))
for k in (.9,.8,.7,.6,.5): run(f"  same, but at G>19.5 the right rate is {k} of f",lambda:kind(np.where(fa,f*k,f)))
for k in (.9,.8,.7): run(f"  same, but off the disk the right rate is {k} of f",lambda:kind(np.where(off,f*k,f)))
for k in (.95,.9,.85,.8): run(f"  same, everywhere the right rate is {k} of f",lambda:kind(f*k))
Y=X[~X.ag]; print("mean said by set, and by kind truth:",X.assign(t=np.where(ag,rr,f)).groupby("set")[["P2","t"]].mean().round(3).to_dict("index"))
yy=X.assign(t=np.where(ag,rr,f)); yy=yy[yy.P2>=.9]; print("top group: said %.3f, true by kind %.3f, agreeing in it %d of %d"%(yy.P2.mean(),yy.t.mean(),yy.ag.sum(),len(yy)))
