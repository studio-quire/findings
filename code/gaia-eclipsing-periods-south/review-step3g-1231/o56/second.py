"""Second look, draft 3 (Opus 5.6): refit with my own code, the scorer's odds against mine, transfer between skies, power of (4), and the refit recipe's reach."""
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from dev import *
O=json.load(open("step3g/odds.json"))
def X3(D,cap=2.5):
    f,f4=1/D.period,1/D.dr4; at=np.any([np.abs(f-k*f4)*1900<.25 for k in (1.5,3.,.75)],0); b=XB(D.assign(ng=D.ng.clip(10,150)),cap)
    return np.column_stack([b,at,D.period.between(.5,1)]).astype(float)
y=F.two.to_numpy(float); X=X3(F); bf=fit(X,y); print("f: largest difference from odds.json %.4f"%np.abs(bf-O["f"]).max())
k=np.random.default_rng(3202).permutation(len(F))%10; F["f"]=held(X,y,k); W=F[~F.off].copy(); R["f"]=np.minimum(expit(X3(R)@bf),.97)
L=lgt(np.r_[W.f,R.f].clip(.01,.99)); yy=np.r_[np.ones(len(W)),np.zeros(len(R))]; h=fit(np.column_stack([np.ones(len(L)),np.maximum(L,0)]),yy); print("h",round(h[0]-np.log(len(W)/len(R)),3),round(h[1],3),"frozen",np.round(O["h"],3))
W4=D[~D.ok4&(D.S!="agree")]; w=fit(np.column_stack([np.ones(len(W4)),lgt(W4.p_other.clip(1e-4,1-1e-4))]),W4.same.to_numpy(float)); print("w",w.round(3),"frozen",np.round(O["w"],3))
S=W[W.two]; ss=fit(XS(S),S.right.to_numpy(float)); print("share",ss.round(3))
def od(p,f,s):
    p=np.clip(p,1e-4,1-1e-4); wp=expit(O["w"][0]+O["w"][1]*lgt(p)); q=expit(lgt(p)+np.log((1-wp)/(1-O["a"]))+O["h"][0]+O["h"][1]*np.maximum(lgt(np.clip(f,.01,.99)),0)); return np.minimum(q*f+(1-q)*O["r"],.97),np.minimum(q*f*s,.96)
Z=pd.read_parquet("step3g/scored-g5_s2test-g5_s2known-g5_s2agree.parquet"); Z["b"]=glat(Z.ra,Z.dec); f=np.minimum(expit(X3(Z)@np.array(O["f"])),.97); A,B=od(Z.p_other.to_numpy(),f,expit(XS(Z)@ss)); print("scorer against mine, largest difference: P(two) %.5f, P(right) %.5f on %d"%(np.abs(A-Z.p_two).max(),np.abs(B-Z.p_right).max(),len(Z)))
for nm,m in (("fit OGLE, judge off",F.off.to_numpy()),("fit off, judge OGLE",~F.off.to_numpy())):
    p=np.minimum(expit(X[m]@fit(X[~m],y[~m])),.97); t=p>=.9; print(nm,"said %.3f found %.3f; 0.9+ n %d %.3f/%.3f"%(p.mean(),y[m].mean(),t.sum(),p[t].mean(),y[m][t].mean()),"fifths"," ".join(f"{g.p.mean():.2f}/{g.t.mean():.2f}" for _,g in pd.DataFrame(dict(p=p,t=y[m])).pipe(lambda d:d.groupby(pd.qcut(d.p.rank(method='first'),5,labels=False)))))
# power of (4) and of any, final odds: pools by relation, G and readings as pool_sim, by kind, true rate at G>=19.5 = c x f
N=pd.read_parquet("eb_core.parquet",columns=["source_id","g_num_obs"]).set_index("source_id").g_num_obs
P=pd.concat([pd.read_parquet(f"step3g/pool_{s}.parquet") for s in ("disk","clouds","edge")]).reset_index(drop=True); P["ag"]=P.ogle_relation.isin(["1/1","1/2","2/1"]); g3=lambda v:v.where(v.isin(["other","3/2"]),"rest")
P["k"]=g3(P.ogle_relation); P["gb"]=np.digitize(P.g_mag,[17,18,19]); P["nb"]=np.digitize(P.source_id.map(N).fillna(60),[60,80]); W["k"]=g3(W.source_id.map(T.ogle_relation)); W["gb"]=np.digitize(W.g_mag,[17,18,19]); W["nb"]=np.digitize(W.ng,[60,80]); W["s"]=expit(XS(W)@ss); W=W.reset_index(drop=True)
G=[(j.to_numpy(),next(c for c in (W.index[(W.k==a)&(W.gb==b)&(W.nb==c)],W.index[(W.k==a)&(W.gb==b)],W.index[W.k==a]) if len(c)>=8).to_numpy()) for (a,b,c),j in P[~P.ag].groupby(["k","gb","nb"]).groups.items()]
def short(p,t): d=p.mean()-t.mean(); return d>.05 and d>2*np.sqrt((p*(1-p)).sum())/len(p)
wp=expit(O["w"][0]+O["w"][1]*lgt(P.p_other.to_numpy().clip(1e-4,1-1e-4))); ag=P.ag.to_numpy(); rng=np.random.default_rng(8)
def sims(c,M=500,e=.01,cap=None):
    out=[]
    for _ in range(M):
        f=np.zeros(len(P)); s=np.zeros(len(P))
        for j,i in G: q=rng.choice(i,len(j)); f[j]=W.f.to_numpy()[q]; s[j]=W.s.to_numpy()[q]
        f[ag]=rng.choice(R.f.to_numpy(),ag.sum()); m=rng.random(len(P))>=np.where(ag,O["a"],wp); A,B=od(P.p_other.to_numpy(),f,s); fa=(P.g_mag>=19.5).to_numpy()
        t=np.where(ag,O["r"],np.where(fa,c*f,f))*(1-e); u=rng.random(len(P)); two=u<t; right=u<np.where(ag,0,t*s); A,B,two,right,fa=(v[m] for v in (A,B,two,right,fa)); tp=A>=.9; qq=pd.qcut(pd.Series(A).rank(method="min"),5,labels=False,duplicates="drop").to_numpy()
        out.append((short(A[tp],two[tp]),any(short(A[qq==z],two[qq==z]) for z in np.unique(qq)),short(B[tp],right[tp]),short(A[fa],two[fa]),A[fa].mean()-two[fa].mean()))
    o=np.array(out,float); print(f"true rate at G>=19.5 = {c} of f: (1)-(4) {o[:,:4].mean(0).round(3)}, any {o[:,:4].any(1).mean():.3f}; (1)-(3) alone {o[:,:3].any(1).mean():.3f}; shortfall there {o[:,4].mean():+.3f}")
for c in (1,.9,.85,.8,.7): sims(c)
# is the wait for every pool star real? step3_run counts V3's missing.txt as "asked", so a star ESA lost gets a row `none` at once
import glob
miss=set()
for q in glob.glob("lc/*/missing.txt"): miss|={int(v) for v in open(q).read().split() if v.strip().isdigit()}
done=set()
for q in glob.glob("lc/*/done.txt"): done|={int(v) for v in open(q).read().split() if v.strip().isdigit()}
have=set()
for q in glob.glob("lc/*/part-*.csv"):
    try: have|=set(pd.read_csv(q,usecols=["source_id"]).source_id)
    except Exception as e: print("unreadable part",q,repr(e)[:80])
for s in ("disk","clouds","edge"):
    i=set(pd.read_parquet(f"step3g/pool_{s}.parquet").source_id); print(s,len(i),"readings on disk now",len(i&have),"; none yet",len(i-have),", of them already 'asked' through a missing.txt",len((i-have)&miss),", through a done.txt",len((i-have)&done))
