"""Opus 5.6: (1) is the better-fitting rerun's period the right one; (2) do the odds move where the period doesn't; (3) page counts."""
import os,sys,json
import numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.argv=["x"]
import io,contextlib
sys.path.insert(0,H)
with contextlib.redirect_stdout(io.StringIO()):
    import look as L
from look import S,X,F,T,M,ch,two,same
import step3g_shape as SH, step3g_odds as Q, step3g_table as TB

S["truth"]=S.known.astype(float)
def ok2(p,q):   # the tests' tolerance, up to two: a quarter cycle over 1,900 d
    p=np.asarray(p,float); q=np.asarray(q,float); r=np.zeros(len(p),bool)
    for m in(1,.5,2): r|=np.abs(1900/p-1900/(q*m))<.25
    return r
print("my tolerance against the scorer's `two`:",(ok2(S.period,S.truth)==S.two).mean())
S["b2"]=ok2(S.pbest,S.truth)
for lo,hi in((0,.15),(.15,.5),(.5,.9),(.9,1.01)):
    v=S[(S.p_two>=lo)&(S.p_two<hi)]; x=v[v.bet]; print(f"{lo}-{hi}: {len(x)} with a better rerun: table's period right {int(x.two.sum())}, rerun's {int(x.b2.sum())}; said {x.p_two.mean():.3f}")
    for nm,w in(("moved, a better one",v[(v.rs<3)&v.bet]),("moved, none better",v[(v.rs<3)&~v.bet]),("kept",v[v.rs==3])): print(f"     {nm}: {int(w.two.sum())}/{len(w)} = {w.two.mean():.3f} said {w.p_two.mean():.3f}")
C=np.stack([S[f"chi_{k}"] for k in range(4)],1)
print("all fresh answers: right as scored",S.two.sum(),"; run with the lowest chi2 of four",int(S.b2.sum()),"; of",len(S))
for k in(1,2,3): print(" run",k,"right",int(ok2(S[f"period_{k}"],S.truth).sum()))
# (2)
O=Q.load("step3g/odds-shape.json")
def re(D,k):
    d=D.copy()
    for c in("margin","chi","share","half","double"): d[c]=d[f"{c}_{k}"]
    return SH.odds(d,O)[0]
print("run 0 odds rebuilt, max diff",np.nanmax(np.abs(re(S,0)-S.p_two)))
def odds_moves(D,name):
    p0=D.p_two.to_numpy(float); use=p0>=.9; out=0; cross=np.zeros(len(D),bool); big=np.zeros(len(D),bool); up=np.zeros(len(D),bool); k3=(D.rs==3).to_numpy()
    for k in(1,2,3):
        p=re(D,k); s=same(D[f"period_{k}"].to_numpy(float),D.period.to_numpy(float))
        cross|=s&use&(p<.9); up|=s&~use&(p>=.9); big|=s&(np.abs(p-p0)>.1)
    print(name,"offered",use.sum(),"kept by all",(use&k3).sum(),"| offered, period kept in all three but odds under 0.9 in one+",(use&k3&cross).sum(),"| offered whose odds fall under .9 or period moves in one+",(use&(cross|~k3)).sum(),"| not offered, a rerun at the same period says >=.9",up.sum(),"| kept periods with odds moving >0.1",(big&k3).sum(),"of",k3.sum())
    return cross
cr=odds_moves(S,"fresh")
u=S[(S.p_two>=.9).to_numpy()&cr]; print(" those crossing: right",int(u.two.sum()),len(u))
Tc=T.drop(columns=["period","p_two","g_mag","use"]+[c for c in T.columns if c in X.columns and c not in("source_id","period","p_two","g_mag","use")]); 
Y=X.merge(Tc,on="source_id",suffixes=("","_t")); 
for c in("margin","chi","share","half","double"): pass
odds_moves(Y[Y.g_mag<17],"target bright"); odds_moves(Y[Y.g_mag>=17],"target faint (200 drawn)")
d=M[~ch&M.answer&M.answer_o&(M.g_mag<17)]; z=np.abs(d.p_two-d.p_two_o); print("bright, same period on both copies, odds moved by >.1:",int((z>.1).sum()),"of",len(d))
# offered now in the target bright set with better reruns
print(Y[Y.use&Y.bet][["source_id","g_mag","period","p_two","rs","rt","pbest","chi_0","cbest","dchi","margin"]].to_string())
# 3 page counts
P=pd.read_parquet("step3g/public.parquet"); a=P[P.answer=="gaia alone"]; u=a[a.p_two>=.9]
print("\npublic",len(P),len(a),len(u),P.apart.value_counts().to_dict()); print("cols",list(P.columns)); print("runs filled",a.runs_same.notna().sum())
V=pd.read_parquet("step3/public-v3.parquet"); print("v3",len(V),V.part.value_counts().to_dict(),"over .9",(V.p_two>.9).sum())
print("p_two sum w/ p_binary two",(u.p_two*u.p_binary).sum(),(u.p_right*u.p_binary).sum(),"non binaries",(1-a.p_binary).sum(),(1-u.p_binary).sum(),(1-V[V.part=='3a'][V.answer.isin(['witness','joint'])].p_binary).sum())
print("at_ratio",int(u.at_ratio.sum()),"over 8 d",int((u.period>8).sum()),">=19.5",int((u.g_mag>=19.5).sum()),"pool_edge",int((P.test_set=="pool_edge").sum()),"ans",int((a.test_set=="pool_edge").sum()),"offered",int((u.test_set=="pool_edge").sum()),"test stars offered",int(u.test_set.notna().sum()))
print("0.15-.5 listed",int(((a.p_two>=.15)&(a.p_two<.5)).sum()),"ng>150",int((a.n_gaia>150).sum()),"p_gaia mean",P.p_gaia_period_right.mean(),"n_gaia median",P.n_gaia.median(),"set_apart_before",int(P.set_apart_before.notna().sum()))
Ub=T[T.use]; off=Ub[(Ub.part=="faint north")|(Ub.part=="no position")|((Ub.part=="south")&(Ub.b>=10))]; print("Clouds-ruled",len(off),"plane",int(((Ub.part=="south")&(Ub.b<10)).sum()),Ub.part.value_counts().to_dict())
print("nearly .9",a[(a.p_two>.8995)&(a.p_two<.9005)].p_two.tolist())
l=pd.read_csv(os.path.join(L.ROOT,"findings/code/gaia-eclipsing-periods-south/data/lists3g.csv")); print("lists3g",l.shape,list(l.columns)[:30])
