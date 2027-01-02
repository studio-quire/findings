"""With the ratio flag in, does the margin term need a bend? Held-out calibration by tenths and the replay's fifths (Opus 5.6)."""
import os,sys,io,contextlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
with contextlib.redirect_stdout(io.StringIO()): import flagged as G
from flagged import *
lm=lambda D:np.log(D.margin.clip(1,2000)).to_numpy()
forms={"flag":Z,"flag + margin hinge at 10":lambda D:np.column_stack([Z(D),np.maximum(lm(D)-np.log(10),0)]),"flag + log-margin squared":lambda D:np.column_stack([Z(D),lm(D)**2]),"f + log-margin squared, no flag":lambda D:np.column_stack([XB(D),lm(D)**2])}
base=None
for nm,X in forms.items():
    L=[]; 
    for s in range(10):
        kk=np.random.default_rng(100+s).permutation(len(F))%10; p=held(X(F),y,kk); L.append(ll(y,p)); 
        if s==0: F["q"]=p
    L=np.mean(L,0); base=L if base is None else base; print(f"{nm}: loss {L.mean():.4f}; better than flag alone by {(base-L).mean():.4f} +- {(base-L).std()/len(L)**.5:.4f}; coef",fit(X(F),y).round(3).tolist())
    for sk,m in (("OGLE",~F.off),("off",F.off)): print("   ",sk,"tenths said/found:"," ".join(f"{v.q.mean():.2f}/{v.two.mean():.2f}" for _,v in F[m].groupby(pd.qcut(F[m].q.rank(method='first'),10,labels=False))))
    W["z"]=F.loc[W.index,"q"]; R["z"]=np.minimum(expit(X(R)@fit(X(F),y)),.97); W.loc[:,"z"]=W.z
    G.cells={c:v for c,v in W.groupby(["k","gb"])}; h=hh("z"); rng=np.random.default_rng(21); D=pd.DataFrame([replay("z",h,rng) for _ in range(200)]).astype(float).mean()
    print("    h",np.round(h,3),"replay:",D[["top","top_said","top_found","said","found","c1","c2","c3","disk","clouds","edge"]].round(3).to_dict())
