"""Does the found orbit's own shape (gap between eclipses, light lost) explain the off-disk shortfall?
f's frozen form plus shape terms, fitted on DEVELOPMENT ONLY, looked at on the scored pools. A diagnosis made after the
test, not a test and not the design's refit (no pool star enters any fit). Opus 5.6, 2026-12-31."""
import sys; sys.path.insert(0,'sky'); sys.path.insert(0,'sky/review-step3gtests-1231/o56')
from look import *
O=load('runs/sky/step3g/odds.json')
def shape(D):
    ecc=(D.gap-.5).abs().to_numpy()>.02
    lost=sum(1-10**(-.4*np.clip(D[c].to_numpy(float),0,20)) for c in ('depth1','depth2'))
    return ecc,lost
for D in (V,J): D['ecc'],D['lost']=shape(D); D['imp']=D.lost>1.05
V['fh']=V.f_held
W=J[~J.agreeing].copy()
print('fitting check, max |f| difference from frozen', np.abs(fitted(X_f(V),V.two.to_numpy(float),HOLD)-np.array(O['f'])).max())
print('\nDEV, held-out f, not at ratio, by shape'); v=V[~V.at_ratio]
print(tab(v,['sky','ecc','imp'],said='fh')); print(tab(v[v.fh.between(.3,.85)],['sky','ecc','imp'],said='fh'))
print('\nPOOLS'); w=W[~W['at']]; print(tab(w,['set','ecc','imp'],said='f')); print(tab(w[w.f.between(.3,.85)],['set','ecc','imp'],said='f'))
print('share ecc / imp among non-ratio f .3-.85: dev',v[v.fh.between(.3,.85)].groupby('sky')[['ecc','imp']].mean().round(3).to_dict(),'pools',w[w.f.between(.3,.85)].groupby('set')[['ecc','imp']].mean().round(3).to_dict())
T={'frozen':lambda D:np.zeros((len(D),0)),'ecc':lambda D:np.c_[D.ecc],'imp':lambda D:np.c_[D.imp],'ecc+imp':lambda D:np.c_[D.ecc,D.imp],
   'ecc*at+imp':lambda D:np.c_[D.ecc&~at_ratio(D),D.imp&~at_ratio(D)]}
rng=np.random.default_rng(1); fold=rng.integers(0,10,len(V)); y=V.two.to_numpy(float)
def ll(p,y): p=np.clip(p,1e-4,1-1e-4); return -(y*np.log(p)+(1-y)*np.log(1-p))
base=None
for nm,t in T.items():
    X=np.c_[X_f(V),t(V).astype(float)]; h=np.zeros(len(V))
    for k in range(10): b=fitted(X[fold!=k],y[fold!=k],HOLD); h[fold==k]=np.minimum(expit(X[fold==k]@b),CAP_TWO)
    b=fitted(X,y,HOLD); L=ll(h,y); base=L if base is None else base; d=base-L
    f=np.minimum(expit(np.c_[X_f(J),t(J).astype(float)]@b),CAP_TWO); two,_,_,_=odds(J,O,f); K=J.assign(p_two=two,fn=f)
    print(f'\n### {nm}: added {b[10:].round(2)}  dev ten-fold gain {d.mean():.4f} +- {d.std()/len(d)**.5:.4f};  pools log-loss {ll(two,J.two.to_numpy(float)).mean():.4f}')
    K['fifth']=pd.qcut(K.p_two.rank(method='first'),5,labels=False)+1; print(tab(K,'fifth')); 
    for s,g in K.groupby('set'): print(s, 'all said %.3f found %.3f'%(g.p_two.mean(),g.two.mean()),'| said .422-.758:', tab(g.assign(z_=pd.cut(g.p_two,[.422,.758])),'z_').values.round(3).tolist(),'| >=.9',tab(g[g.p_two>=.9].assign(z_=1),'z_').values.tolist())
