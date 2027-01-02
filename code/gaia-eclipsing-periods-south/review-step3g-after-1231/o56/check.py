"""Review of the shape refit and its fresh test, before the freeze. Opus 5.6, 2026-12-31. Seen rows only (development and
the scored pools); no fresh star's readings or answer is touched. Run from the repo root."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
import step3g_shape as S, step3g_odds as Q, step3g_test as T
from step2_run import expit
fz=Q.load('step3g/odds.json'); dev=S.development(); Pall,Pa=S.pools(); P=Pall[~Pall.theirs].reset_index(drop=True); O=Q.load('step3g/odds-shape.json')
P=P.merge(pd.read_parquet('table-public.parquet',columns=['source_id','p_binary']),on='source_id',how='left')
F0=dev[0]; F1=P[~P.agreeing].copy()
print('== 1. is eclipse 1 the deeper one?')
for n,d in (('dev',F0),('pools',F1)): print(n,'depth2>depth1:',round((d.depth2>d.depth1).mean(),3),'| sigma1 within clip floor',(d.sigma1<=.001).mean().round(3),'cap',(d.sigma1>=.12).mean().round(3))
def cols(D,kind):
    X,pl=S.X_shape(D); X=X.copy(); deep2=(D.depth2>D.depth1).to_numpy(); s1,s2=D.sigma1.to_numpy(float),D.sigma2.to_numpy(float)
    sd=np.where(deep2,s2,s1); clip=lambda s:np.log(np.clip(s,*S.SIG))
    if kind=='deeper': X[:,10]=clip(sd)
    if kind=='both': X=np.c_[X,clip(s2)]
    if kind=='max': X[:,10]=clip(np.maximum(s1,s2))
    if kind=='at*long': X=np.c_[X,X[:,7]*(D.period.to_numpy(float)>8)]
    if kind=='at*ecc': X=np.c_[X,X[:,7]*X[:,11]]
    if kind=='at*sig': X=np.c_[X,X[:,7]*(X[:,10]-np.log(.01))]
    return X,pl
def held(D,kind,seed=5):
    X,pl=cols(D,kind); y=D.two.to_numpy(float); off=fz['f'][7]*pl; k=np.random.default_rng(seed).integers(0,10,len(D)); h=np.empty(len(D))
    for j in range(10): b=S.fit_off(X[k!=j],y[k!=j],off[k!=j],Q.HOLD); h[k==j]=np.minimum(expit(X[k==j]@b+off[k==j]),.97)
    return h,S.fit_off(X,y,off,Q.HOLD)
def ll(h,y): h=np.clip(h,1e-4,1-1e-4); return -(y*np.log(h)+(1-y)*np.log(1-h))
need=[c for c in S.COLS if c!='exact_truth']+['sigma2']; A=pd.concat([F0[need],F1[need]],ignore_index=True)
for nm,D in (('dev',F0),('dev+pools',A)):
    y=D.two.to_numpy(float); base=ll(held(D,'base')[0],y)
    print('==',nm,'ten-fold, base',base.mean().round(4))
    for k in ('deeper','max','both','at*long','at*ecc','at*sig'):
        h,b=held(D,k); d=base-ll(h,y); print(f'  {k:8s} gain {d.mean():+.4f} +- {d.std()/len(d)**.5:.4f}  coefs {b[10:].round(2)}')
h,_=held(A,'base'); h2,_=held(A,'at*long'); A['h']=h; A['h2']=h2; A['at']=Q.at_ratio(A); A['src']=['dev']*len(F0)+F1.set.tolist()
print('== 2. f at 0.9 or more, at the ratio over 8 d, held out'); t=A[(A.h>=.9)&A['at']&(A.period>8)]
print(t.groupby('src').agg(n=('two','size'),said=('h','mean'),found=('two','mean')).round(3)); print('all',len(t),t.h.mean().round(3),t.two.mean().round(3)); t=A[(A.h2>=.9)&A['at']&(A.period>8)]; print('with at*long term',len(t),t.h2.mean().round(3),t.two.mean().round(3))
two,right,f,q=S.odds(P,O); P=P.assign(p_two=two,p_right=right,at=Q.at_ratio(P))
print('== 3. top group by p_binary (shape refit, in the fit)'); P['pb']=pd.cut(P.p_binary,[.89,.92,.95,.98,1])
g=P.assign(top=P.p_two>=.9).groupby(['set','pb'],observed=True); print(g.agg(n=('top','size'),topshare=('top','mean')).round(3).T.to_string())
t=P[P.p_two>=.9]; print(t.groupby(['set','pb'],observed=True).agg(n=('two','size'),said=('p_two','mean'),two=('two','mean'),saidr=('p_right','mean'),right=('right','mean')).round(3))
print('== 4. power: how often each judged line fails when the true odds are off'); rng=np.random.default_rng(9); N=4000
ans=.87
for sky,pool,stars,psize in (('fresh_disk','pool_disk',1369,1646),('fresh_clouds','pool_clouds',732,1387)):
    K=P[P.set==pool]; low=K[K.p_binary<.92]; n=round(len(K)/psize*stars); nt=int(round(n*(low.p_two>=.9).mean())); n0=int(round(n*(K.p_two>=.9).mean())); tp=K[K.p_two>=.9]; tr=low[low.p_two>=.9]
    print(sky,'expected top: all p_binary',n0,'| from p_binary<0.92',nt)
    a,ar=tp.p_two.to_numpy(),tp.p_right.to_numpy()
    for off in (0,-.25,-.5,-.75,-1.,-1.5):
        f1=f3=0
        m=0
        for _ in range(N):
            i=rng.integers(0,len(a),nt); u=rng.random(nt); pt=expit(Q.lf(a[i])+off); m+=pt.mean(); y=u<pt; yr=u<ar[i]*pt/a[i]
            f1+=T.short(a[i],y,int(y.sum()),nt); f3+=T.short(ar[i],yr,int(yr.sum()),nt)
        print(f'   logit offset {off:+.2f}: true {m/N:.3f} fails (1\') {f1/N:.3f} (3\') {f3/N:.3f}')
