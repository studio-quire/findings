"""Own rebuild of part 5's development numbers (Opus 5.6). Only the raw search columns, truths and the table are read; none of step3g_*.py is used."""
import os,numpy as np,pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","runs","sky")); pd.set_option("display.width",200)
from scipy.optimize import minimize
from scipy.special import expit
lgt=lambda p:np.log(p/(1-p))
def glat(ra,dec):
    r,d=np.radians(ra),np.radians(dec); a,b=np.radians(192.85948),np.radians(27.12825)
    return np.abs(np.degrees(np.arcsin(np.sin(d)*np.sin(b)+np.cos(d)*np.cos(b)*np.cos(r-a))))
def fit(X,y,s=2.,w=None):
    w=np.ones(len(y)) if w is None else w
    pen=np.r_[0,np.full(X.shape[1]-1,1/s**2)]
    def f(b): z=X@b; return np.sum(w*(np.logaddexp(0,z)-y*z))+.5*np.sum(pen*b*b), X.T@(w*(expit(z)-y))+pen*b
    return minimize(f,np.zeros(X.shape[1]),jac=True,method="BFGS",options=dict(gtol=1e-6,maxiter=2000)).x
T=pd.read_parquet("table-public.parquet",columns=["source_id","ra","dec","g_mag","period","p_other","p_binary","ogle_period","ogle_id","ogle_relation"]).set_index("source_id")
near=lambda p,q,t: np.abs(p/q-1)<t
def build():
    out=[]
    for s,n in (("test","test"),("known","known"),("agree","agree"),("otc","outside-tess-css")):
        g=pd.read_parquet(f"step3/gaia-g5_s2{s}.parquet"); k=pd.read_parquet(f"step2/scored-{n}.parquet",columns=["source_id","known","theirs","set"])
        k=k.drop_duplicates("source_id"); g=g.merge(k,on="source_id",how="inner"); g["S"]=g["set"] if s=="otc" else s; out.append(g)
    for s in ("disk","bulge","tess","bright"):
        g=pd.read_parquet(f"step3/gaia-dev_{s}.parquet"); d=pd.read_parquet(f"step3/dev_{s}.parquet").set_index("source_id")
        g["known"]=g.source_id.map(d.tess_period if "tess_period" in d else T.ogle_period); g["theirs"]=False; g["S"]="dev_"+s; out.append(g)
    D=pd.concat(out,ignore_index=True); D=D[D.known>0].drop_duplicates("source_id").reset_index(drop=True)
    for c in ("ra","dec","g_mag","p_other"): D[c]=D.source_id.map(T[c])
    D["dr4"]=D.source_id.map(T.period); D["b"]=glat(D.ra,D.dec); D["off"]=D.S.isin(["outside","tess","css","dev_tess","dev_bright"])
    df=lambda k:np.abs(1/D.period-k/D.known)*1900<.25
    D["right"]=df(1); D["two"]=df(1)|df(2)|df(.5)
    D["same"]=near(D.period,D.dr4,.002)|near(D.period,D.dr4/2,.002)|near(D.period,D.dr4*2,.002)   # up to two
    D["ok4"]=near(D.dr4,D.known,.002)|near(D.dr4*2,D.known,.002)|near(D.dr4/2,D.known,.002)
    return D[D.route=="joint"].copy()
def XA(D): return np.column_stack([np.ones(len(D)),np.log(D.margin.clip(1,2000)),D.period>8,D.chi>3,D.period<.5]).astype(float)
def XB(D,cap=2.5): return np.column_stack([XA(D),np.log(D.ng.clip(10,400)),np.minimum(D.g_mag-17,cap),D.b<10]).astype(float)
def XS(D): return np.column_stack([np.ones(len(D)),lgt(D.share.clip(.3,.999)),np.minimum(D.depth1/D.depth1_error,D.depth2/D.depth2_error)>4]).astype(float)
def ll(y,p): p=np.clip(p,1e-6,1-1e-6); return -(y*np.log(p)+(1-y)*np.log(1-p))
def held(X,y,k):
    p=np.zeros(len(y))
    for i in np.unique(k): p[k==i]=np.minimum(expit(X[k==i]@fit(X[k!=i],y[k!=i])),.97)
    return p
D=build(); F=D[~D.same&~D.ok4&~D.theirs.astype(bool)].copy(); A=D[D.S=="agree"]; R=A[~A.same].copy()
if __name__=="__main__":
    print("answers",len(D),"fitting rows",len(F),"agree",len(A),"R",len(R))
    y=F.two.to_numpy(float); XFa,XFb=XA(F),XB(F); d=[]
    for s in range(12):
        k=np.random.default_rng(100+s).permutation(len(F))%10; a,b=held(XFa,y,k),held(XFb,y,k); d.append((ll(y,a)-ll(y,b)))
        if s==0: F["f"]=b
    d=np.array(d).mean(0); print("A less B log-loss %.4f, star-by-star SE %.4f"%(d.mean(),d.std()/len(d)**.5), "loss B",ll(y,F.f).mean())
    for nm,m in (("OGLE",~F.off),("off",F.off)): print("  ",nm,round(d[m].mean(),4),round(d[m].std()/m.sum()**.5,4))
    print("B fit coefficients",fit(XFb,y).round(3))
    # transfer: fit in one sky, judge in the other; leave one set out
    for nm,m in (("fit OGLE judge off",F.off),("fit off judge OGLE",~F.off)):
        for f,X in (("A",XFa),("B",XFb)):
            p=np.minimum(expit(X[m]@fit(X[~m],y[~m])),.97); print("  ",nm,f,"loss %.4f said %.3f found %.3f"%(ll(y[m],p).mean(),p.mean(),y[m].mean()),"top n %d said %.3f found %.3f"%((p>=.9).sum(),p[p>=.9].mean(),y[m][p>=.9].mean()))
    # extrapolation in G: fit on G under 18.3, judge past 18.8 (the target sits past the faintest development star)
    m=(F.g_mag>18.8).to_numpy(); t=(F.g_mag<18.1).to_numpy()
    for cap in (1.1,2.5):
        p=np.minimum(expit(XB(F,cap)[m]@fit(XB(F,cap)[t],y[t])),.97); print("   fit G<18.1, judge >18.8, G cap",17+cap,"n",m.sum(),"said %.3f found %.3f"%(p.mean(),y[m].mean()),"top",(p>=.9).sum(),"%.3f %.3f"%(p[p>=.9].mean(),y[m][p>=.9].mean()))
    print(F.assign(g=pd.cut(F.g_mag,[0,14,16,17,18,18.5,19,19.25,19.5])).groupby("g",observed=True).agg(n=("two","size"),f=("f","mean"),two=("two","mean")).round(3).T.to_string())
    print(F[~F.off].assign(ngb=pd.cut(F.ng,[0,50,60,70,80,100,2000])).groupby("ngb",observed=True).agg(n=("two","size"),f=("f","mean"),two=("two","mean")).round(3).T.to_string())
    # the mixture's pieces
    a=A.same.mean(); W4=D[~D.ok4&(D.S!="agree")]; w=W4.same.mean(); r=R.two.mean(); print("a %.4f w %.4f of %d r %.4f right %.4f"%(a,w,len(W4),r,R.right.mean()), "agree set: DR4 right by 0.2%%: %d of %d"%(A.ok4.sum(),len(A)))
    g=lambda V,c,bins:V.assign(k=pd.cut(V[c],bins)).groupby("k",observed=True).same.agg(["size","mean"]).round(3).T.to_string()
    print("a by G\n",g(A,"g_mag",[0,16,17,18,19,19.5]),"\na by ng\n",g(A,"ng",[0,50,60,70,80,2000]),"\na by p\n",g(A,"p_other",[.5,.6,.7,.8,.9,1]),"\nw by p\n",g(W4,"p_other",[.5,.7,.9,.97,1]))
    o=D[D.ok4&(D.S!="agree")]; print("DR4 right in other sets (by 0.2%):",o.groupby("S").same.agg(["size","mean"]).round(3).to_dict("index"),"G median",o.g_mag.median())
    F.loc[:,"L"]=lgt(F.f.clip(.01,.99)); R["f"]=np.minimum(expit(XB(R)@fit(XFb,y)),.97); R["L"]=lgt(R.f.clip(.01,.99)); W=F[~F.off]
    print("R: f vs p_other rank corr %.3f (n %d); f mean %.3f"%(R.f.corr(R.p_other,method="spearman"),len(R),R.f.mean()), "W: %.3f"%W.f.corr(W.p_other,method="spearman"))
    yy=np.r_[np.ones(len(W)),np.zeros(len(R))]; L=np.r_[W.L,R.L]; X=lambda c,k=0: np.column_stack([np.ones(len(L)),np.maximum(L-k,0) if c=="hinge" else L]) if c!="flat" else np.ones((len(L),1))
    h=fit(X("hinge"),yy); print("h: level %.3f slope %.3f"%(h[0]-np.log(len(W)/len(R)),h[1]))
    ks=[np.random.default_rng(500+s).permutation(len(yy))%10 for s in range(20)]
    for c,k in (("flat",0),("line",0),("hinge",-1),("hinge",0),("hinge",.7),("hinge",1.4)):
        x=X(c,k); q=[]
        for kk in ks[:20]:
            p=np.zeros(len(yy))
            for i in range(10): p[kk==i]=expit(x[kk==i]@fit(x[kk!=i],yy[kk!=i]))
            q.append(ll(yy,p))
        q=np.mean(q,0); base=q if c=="flat" else base; print("  h shape",c,k,"loss %.5f, better than flat by %.5f +- %.5f"%(q.mean(),(base-q).mean(),(base-q).std()/len(q)**.5))
    rng=np.random.default_rng(7); B=[]
    for _ in range(300):
        i,j=rng.integers(len(W),size=len(W)),rng.integers(len(R),size=len(R)); l=np.maximum(np.r_[W.L.to_numpy()[i],R.L.to_numpy()[j]],0)
        hh=fit(np.column_stack([np.ones(len(l)),l]),yy); aa=rng.binomial(len(A),a)/len(A); hh[0]-=np.log(len(W)/len(R))
        def P(p,f): q=expit(lgt(p)+np.log((1-w)/(1-aa))+hh[0]+hh[1]*max(lgt(f),0)); return q*f+(1-q)*r
        B.append([hh[0],hh[1],aa,P(.55,.7),P(.55,.95),P(.86,.7),P(.86,.95),P(.86,.4)])
    print("bootstrap 5-50-95%: h0,h1,a,P(.55,.7),P(.55,.95),P(.86,.7),P(.86,.95),P(.86,.4)\n",np.percentile(B,[5,50,95],0).round(3))
    F.to_parquet(os.path.join(os.path.dirname(os.path.abspath(__file__)),"F.parquet")); R.to_parquet(os.path.join(os.path.dirname(os.path.abspath(__file__)),"R.parquet"))
