"""Where the flagged odds run over in the middle (said 0.25-0.6), OGLE's sky, and one try at mending it: a model of its own for answers at no ratio (Opus 5.6)."""
import os,sys,io,contextlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
with contextlib.redirect_stdout(io.StringIO()): from flagged import *
M=F[~F.off&~F.fam&F.z.between(.25,.6)]; print("middle rows",len(M),"said %.3f found %.3f, SE %.3f"%(M.z.mean(),M.two.mean(),np.sqrt((M.z*(1-M.z)).sum())/len(M)))
for nm,c,b in (("period","period",[0,.5,1,2,4,8,100]),("ng","ng",[0,50,60,70,80,2000]),("chi","chi",[0,1,1.5,2,3,1e9]),("G","g_mag",[0,16,17,18,19,19.5]),("margin","margin",[-1e9,3,6,10,15,20,1e9]),("share","share",[0,.5,.7,.9,1.01])):
    print(nm,M.groupby(pd.cut(M[c],b),observed=True).agg(n=("z","size"),z=("z","mean"),two=("two","mean")).round(3).to_dict("index"))
P2=np.log(F.period).to_numpy(); forms={"flag":Z(F),"flag + log period, its square":np.column_stack([Z(F),P2,P2**2]),"flag x margin":np.column_stack([Z(F),F.fam*np.log(F.margin.clip(1,2000))])}
for nm,X in forms.items():
    L=[];Q=[]
    for s in range(8):
        kk=np.random.default_rng(100+s).permutation(len(F))%10; p=held(X,y,kk); L.append(ll(y,p)); Q.append(p)
    p=np.mean(Q,0); L=np.mean(L,0); base=L if nm=="flag" else base; m=(~F.off).to_numpy()
    print(nm,"loss %.4f, better by %.4f +- %.4f"%(L.mean(),(base-L).mean(),(base-L).std()/len(L)**.5),"OGLE tenths"," ".join(f"{g.p.mean():.2f}/{g.t.mean():.2f}" for _,g in pd.DataFrame(dict(p=p[m],t=y[m])).pipe(lambda d:d.groupby(pd.qcut(d.p.rank(method="first"),10,labels=False)))))
