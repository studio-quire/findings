"""f (not q) with shape flags by pool; the top group's misses and how firmly OGLE's own readings back OGLE. Opus 5.6."""
import sys; sys.path.insert(0,'sky'); sys.path.insert(0,'sky/review-step3gtests-1231/o56')
from look import *
def sh(D):
    lost=sum(1-10**(-.4*np.clip(D[c].to_numpy(float),0,20)) for c in ('depth1','depth2')); return np.c_[(D.gap-.5).abs()>.02,lost>1.05].astype(float)
b=fitted(np.c_[X_f(V),sh(V)],V.two.to_numpy(float),HOLD); J['fn']=np.minimum(expit(np.c_[X_f(J),sh(J)]@b),CAP_TWO)
W=J[~J.agreeing]; print('coefficients',b.round(3)); print('DR4-wrong f'); print(W.groupby('set')[['f','fn','two']].mean().round(3)); print('logit offset needed per pool, frozen f and shape f')
for s,g in list(W.groupby('set'))+[('all',W)]:
    r=[]
    for c in ('f','fn'):
        x=lf(g[c]); o=0.
        for _ in range(30): p=expit(x+o); o+=(g.two-p).sum()/(p*(1-p)).sum()
        r.append((round(o,2),round((p*(1-p)).sum()**-.5,2)))
    print(s,r)
V['ecc'],V['imp']=sh(V).T.astype(bool); v=V[V.at_ratio&(V.f_held>=.9)]; print('dev at ratio, held-out f>=.9, by gap'); print(tab(v,['sky','ecc'],said='f_held'))
j=J[J['at']&(J.p_two>=.9)].copy(); j['ecc']=sh(j)[:,0]>0; print('pools'); print(tab(j,['set','ecc']))
T=J[(J.p_two>=.9)&~J.two]; print('top misses',len(T),T.groupby('set').size().to_dict(),'own_n<40',(T.own_n<40).sum())
T=T.assign(ecc=sh(T)[:,0],r=T.period/T.known)
print(T.sort_values('lead',ascending=False)[['ogle_id','agreeing','at','ecc','g_mag','period','known','r','dr4','p_two','lead','own_n']].round(4).to_string())
