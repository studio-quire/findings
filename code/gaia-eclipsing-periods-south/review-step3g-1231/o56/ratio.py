"""An unused witness: does the answer stand at a simple ratio (2/3, 1/3, 4/3 ...) of DR4's own period? (Opus 5.6). Development rows only."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from dev import *
F=pd.read_parquet(H+"/F.parquet"); R=pd.read_parquet(H+"/R.parquet"); F["odd"]=False
def cls(D,drift=.25):
    x=D.dr4/D.period; fq=lambda n,m: np.abs(1/D.period-(n/m)/D.dr4)*1900<drift      # answer's frequency = n/m of DR4's
    c=np.full(len(D),"none",object)
    for nm,L in (("4,1/4",((4,1),(1,4))),("3,1/3 family: 2/3,1/3,4/3 of DR4's period",((3,2),(3,1),(3,4))),("inverse: 3/2,3,3/4 of DR4's period",((2,3),(1,3),(4,3)))):
        for n,m in L: c[fq(n,m).to_numpy()]=nm
    return c
F["c"]=cls(F); R["c"]=cls(R)
R["f_"]=R.f
for nm,D in (("OGLE's sky, DR4 wrong",F[~F.off]),("off, DR4 wrong",F[F.off]),("agreeing (DR4 right)",R)):
    print(nm,len(D)); print(D.groupby("c").agg(n=("two","size"),f=("f","mean"),two=("two","mean"),right=("right","mean")).round(3).to_string())
key="3,1/3 family: 2/3,1/3,4/3 of DR4's period"
D=F[F.c==key]; print("family by band of f:\n",D.groupby(pd.cut(D.f,[0,.1,.3,.5,.7,.9,1]),observed=True).agg(n=("two","size"),f=("f","mean"),two=("two","mean")).round(3).to_string())
D=F[F.c=="none"]; print("no ratio, by band of f:\n",D.groupby(pd.cut(D.f,[0,.1,.3,.5,.7,.9,1]),observed=True).agg(n=("two","size"),f=("f","mean"),two=("two","mean")).round(3).to_string())
# chance rate of the coincidence: the same test against another star's DR4 period (shuffled among wrong answers)
w=F[~F.two].copy(); rng=np.random.default_rng(5); h=[]
for _ in range(50):
    s=w.copy(); s["dr4"]=rng.permutation(w.dr4.to_numpy()); h.append((cls(s)==key).mean())
print("wrong answers at the family: %.4f; with DR4 periods shuffled: %.4f"%((w.c==key).mean(),np.mean(h)))
y=F.two.to_numpy(float); X=XB(F); Z=np.column_stack([X,F.c==key,(F.c!=key)&(F.c!="none")]).astype(float); d=[]
for s in range(12):
    k=np.random.default_rng(100+s).permutation(len(F))%10; b,z=held(X,y,k),held(Z,y,k); d.append(ll(y,b)-ll(y,z))
    if s==0: F["z"]=z
d=np.mean(d,0); print("f with the two flags: log-loss better by %.4f +- %.4f (B beat A by 0.0150); coefficients"%(d.mean(),d.std()/len(d)**.5),fit(Z,y).round(2).tolist())
for nm in ("f","z"):
    t=F[F[nm]>=.9]; print(nm,"0.9 or more: n",len(t),"said %.3f found %.3f"%(t[nm].mean(),t.two.mean()),"; fifths said/found",[(round(g[nm].mean(),3),round(g.two.mean(),3)) for _,g in F.groupby(pd.qcut(F[nm].rank(method="first"),5,labels=False))])
F["rel"]=F.source_id.map(T.ogle_relation); W=F[~F.off]
W=W.assign(k=W.rel.where(W.rel.isin(["other","3/2"]),"rest")); cal=W.groupby("k").agg(f=("f","mean"),z=("z","mean"),two=("two","mean"))
print("said and found by OGLE's relation to DR4:\n",cal.round(3).to_string()); g=(cal.two-cal.f)
print("top group (f>=.9) by relation:\n",W[W.f>=.9].groupby("k").agg(n=("f","size"),f=("f","mean"),two=("two","mean")).round(3).to_string())
for s in ("disk","clouds","edge"):
    q=pd.read_parquet(f"step3g/pool_{s}.parquet"); q=q[~q.ogle_relation.isin(["1/1","1/2","2/1"])]; m=q.ogle_relation.where(q.ogle_relation.isin(["other","3/2"]),"rest").value_counts(normalize=True)
    print(f"  {s}: found less said expected from the relation mix alone, f as frozen {(m*g).sum():+.3f}; with the flags {(m*(cal.two-cal.z)).sum():+.3f}   mix",m.round(3).to_dict())
print("DR4-wrong rows' 3/2 share by dec and G in OGLE's sky, chosen stars:"); C=T[(T.p_binary>.9)&(T.p_other>.5)&T.ogle_id.notna()&~T.ogle_relation.isin(["1/1","1/2","2/1"])]
print(C.assign(q=C.ogle_relation=="3/2",reg=C.ogle_id.str.extract(r"OGLE-(\w+)-")[0],d=pd.cut(C.dec,[-90,-60,-45,-28,-10,40])).groupby(["reg","d"],observed=True).q.agg(["size","mean"]).round(3).to_string())
