"""The found period: development never tabulated it. Frozen f and the flagged one by period; a cut at 1 d or a smooth term; the replay (Opus 5.6)."""
import os,sys,io,contextlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
with contextlib.redirect_stdout(io.StringIO()):
    import flagged as G
    from flagged import *
bins=[0,.3,.5,.6,.8,1,1.5,2,4,8,16,200]
for nm,m in (("OGLE",~F.off),("off",F.off)):
    print(nm,"frozen f by found period:\n",F[m].groupby(pd.cut(F[m].period,bins),observed=True).agg(n=("f","size"),f=("f","mean"),z=("z","mean"),two=("two","mean")).round(3).to_string())
lp=lambda D:np.log(D.period).to_numpy(); D1=lambda D:(D.period.between(.5,1)).to_numpy()
forms={"frozen f":XB,"flag":Z,"no flag + 0.5-1 d":lambda D:np.column_stack([XB(D),D1(D)]),"flag + 0.5-1 d":lambda D:np.column_stack([Z(D),D1(D)]),"flag + log period and square":lambda D:np.column_stack([Z(D),lp(D),lp(D)**2]),"flag + 0.5-1 d and 1-2 d":lambda D:np.column_stack([Z(D),D1(D),D.period.between(1,2)])}
y=F.two.to_numpy(float); L0=None
for nm,X in forms.items():
    L=[];Q=[]
    for s in range(8):
        kk=np.random.default_rng(100+s).permutation(len(F))%10; p=held(X(F).astype(float),y,kk); L.append(ll(y,p)); Q.append(p)
    L=np.mean(L,0); L0=L if L0 is None else L0; F["q"]=Q[0]; W["z"]=F.loc[W.index,"q"]; R["z"]=np.minimum(expit(X(R).astype(float)@fit(X(F).astype(float),y)),.97); h=hh("z")
    G.cells={c:v for c,v in W.groupby(["k","gb"])}; rng=np.random.default_rng(21); d=pd.DataFrame([replay("z",h,rng) for _ in range(200)]).astype(float).mean(); t=F[F.q>=.9]
    print(f"{nm}: loss {L.mean():.4f}, better than frozen by {(L0-L).mean():.4f} +- {(L0-L).std()/len(L)**.5:.4f}; development 0.9+: {len(t)} said {t.q.mean():.3f} found {t.two.mean():.3f} (off OGLE's sky {t.off.sum()}: {t[t.off].q.mean():.3f}/{t[t.off].two.mean():.3f}); R mean {R.z.mean():.3f}")
    print("    replay",d[["top","top_said","top_found","top_right_said","top_right_found","said","found","c1","c2","c3","disk","clouds","edge"]].round(3).to_dict())
