"""Second script: two-parameter recalibration, development's lower middle held out, the lower middle like for like by p_binary,
paired flag effect, where `two` differs from my recomputation, the top over 8 d. Opus 5.6."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
import step3g_shape as S, step3g_odds as Q
from step2_run import expit, logit
R=pd.read_parquet('step3g/scored-fresh.parquet'); O=Q.load('step3g/odds-shape.json'); fz=Q.load('step3g/odds.json'); C=R[~R.theirs].copy(); C['y']=C.two.astype(float); C['p']=C.p_two
tr=R.period/R.known; mine=np.any([abs(tr*k-1)<.002 for k in (1,2,.5)],axis=0); x=R[mine!=R.two.astype(bool)]; print('two differs on',len(x)); print(x[['set','period','known','two','right','ratio','word_','detail']].head(8).to_string())
def lg(l,y):
    X=np.c_[np.ones(len(l)),l]; b=np.array([0.,1.])
    for _ in range(40): q=expit(X@b); b=b+np.linalg.solve(X.T@(X*(q*(1-q))[:,None]),X.T@(y-q))
    return b
L=lambda p:logit(np.clip(p,.005,.995))
E=[0,.05,.15,.3,.5,.7,.9,1.01]
def bands(p,y,by): return ' | '.join(f'{lo}-{hi}: {m.sum()} {p[m].mean():.3f}/{y[m].mean():.3f} ({(y[m]-p[m]).sum()/np.sqrt((p[m]*(1-p[m])).sum()):+.1f})' for lo,hi in zip(E,E[1:]) for m in [(by>=lo)&(by<hi)] if m.any())
p=C.p.to_numpy(); y=C.y.to_numpy(); b=lg(L(p),y); print('pooled recal',b.round(2)); print(bands(expit(b[0]+b[1]*L(p)),y,p))
z=np.zeros(len(C))
for s in C.set.unique(): m=(C.set==s).to_numpy(); b=lg(L(p[m]),y[m]); z[m]=expit(b[0]+b[1]*L(p[m]))
print('each sky recalibrated (level, slope), same bands'); print(bands(z,y,p))
# development held out under the shape form fitted on dev+pools (ten folds)
D0=S.development()[0].reset_index(drop=True); Pall,Pa=S.pools(); P=Pall[~Pall.theirs].reset_index(drop=True); F1=P[~P.agreeing]
c=['two','margin','period','chi','ng','g_mag','b','dr4','gap','depth1','depth2','sigma1','half','double']
A=pd.concat([D0[c].assign(src='dev '+D0.sky.astype(str)),F1[c].assign(src=F1.set)],ignore_index=True); X,pl=S.X_shape(A); yy=A.two.to_numpy(float); k=np.random.default_rng(4).integers(0,10,len(A)); h=np.zeros(len(A))
for j in range(10): h[k==j]=np.minimum(expit(X[k==j]@S.fit_off(X[k!=j],yy[k!=j],O['plane']*pl[k!=j],Q.HOLD)+O['plane']*pl[k==j]),.97)
print('\nheld-out f, DR4-wrong, by source'); 
for s in sorted(A.src.unique()): m=(A.src==s).to_numpy(); print(s,m.sum(),bands(h[m],yy[m],h[m]))
W=C[~C.agreeing]; print('fresh DR4 wrong, f:',bands(W.f.to_numpy(),W.y.to_numpy(),W.f.to_numpy()))
# support splits in dev+pools, held out, f .15-.5 and .9+
sup=(A.half+A.double)>1e-3; usw=(W.half+W.double)>1e-3
for lo,hi in ((.15,.5),(.5,.9),(.9,1)):
  for s in ('dev ogle','pool_disk','pool_clouds','pool_edge'):
    print(lo,hi,s,' '.join(f"{'sup' if u else 'none'} {m.sum()} {h[m].mean():.3f}/{yy[m].mean():.3f}" for u in (False,True) for m in [((A.src==s)&(sup==u)&(h>=lo)&(h<hi)).to_numpy()] if m.any()))
  print(lo,hi,'fresh',' '.join(f"{'sup' if u else 'none'} {m.sum()} {W.f[m].mean():.3f}/{W.y[m].mean():.3f}" for u in (False,True) for m in [(usw==u)&(W.f>=lo)&(W.f<hi)]))
t=C[(C.p>=.9)&(C.period>8)&~Q.at_ratio(C)]; from scipy.stats import poisson; print('over 8 d off ratio',len(t),'expected misses',(1-t.p).sum(),'had',(1-t.y).sum())
print('lower middle said .15-.5: support shares',((C.half+C.double)>1e-3)[(C.p>=.15)&(C.p<.5)].mean())
rng=np.random.default_rng(1)
