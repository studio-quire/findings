"""Should a 'support at half or double' term join the shape refit? Forms, cuts, pools left out, the top group. Seen rows
only. Opus 5.6, 2026-12-31."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
import step3g_shape as S, step3g_odds as Q
from step2_run import expit
fz=Q.load('step3g/odds.json'); dev=S.development(); Pall,_=S.pools(); P=Pall[~Pall.theirs]; F1=P[~P.agreeing]; F0=dev[0]
c=[x for x in S.COLS if x!='exact_truth']+['share','half','double','sigma2']
D=pd.concat([F0[c].assign(src='dev'),F1[c].assign(src=F1.set)],ignore_index=True)
def ll(h,y): h=np.clip(h,1e-4,1-1e-4); return -(y*np.log(h)+(1-y)*np.log(1-h))
hd=lambda d:(d.half+d.double).to_numpy(float)
FORMS={'base':lambda d:np.zeros((len(d),0)),**{f'flag>{t:g}':(lambda t:lambda d:np.c_[hd(d)>t])(t) for t in (1e-5,1e-4,1e-3,1e-2,.1)},
 'log(h+d)':lambda d:np.c_[np.log10(np.clip(hd(d),1e-6,1))],'half,double flags':lambda d:np.c_[d.half>1e-3,d.double>1e-3],
 'two-dip ok':lambda d:np.c_[(np.minimum(d.depth1,d.depth2)>.05)],'flag+log s2':lambda d:np.c_[hd(d)>1e-3,np.log(np.clip(d.sigma2,1e-3,.12))]}
def X(d,fm): x,p=S.X_shape(d); return np.c_[x,fm(d).astype(float)],fz['f'][7]*p
def held(d,fm,seed=5):
    x,o=X(d,fm); y=d.two.to_numpy(float); k=np.random.default_rng(seed).integers(0,10,len(d)); h=np.empty(len(d))
    for j in range(10): h[k==j]=np.minimum(expit(x[k==j]@S.fit_off(x[k!=j],y[k!=j],o[k!=j],Q.HOLD)+o[k==j]),.97)
    return h
print('sum share+half+double',(D.share+D.half+D.double).describe()[['min','50%','max']].round(4).to_dict(),'flag share by src',D.assign(u=hd(D)>1e-3).groupby('src').u.mean().round(3).to_dict())
dv=D[D.src=='dev']; yd=dv.two.to_numpy(float); b0=ll(held(dv,FORMS['base']),yd); H={}
for n,fm in FORMS.items():
    g=b0-ll(held(dv,fm),yd); out=[]
    for s in ('pool_disk','pool_clouds','pool_edge'):
        tr,te=D[D.src!=s],D[D.src==s]; r=[]
        for f2 in (FORMS['base'],fm):
            x,o=X(tr,f2); b=S.fit_off(x,tr.two.to_numpy(float),o,Q.HOLD); z,p=X(te,f2); r.append(np.minimum(expit(z@b+p),.97))
        y=te.two.to_numpy(float); q=ll(r[0],y)-ll(r[1],y); H[n,s]=(te,r[0],r[1],b); out.append(f'{s[5:]} {q.mean():+.4f}+-{q.std()/len(q)**.5:.4f}')
    print(f'{n:18s} dev {g.mean():+.4f}+-{g.std()/len(g)**.5:.4f} | left-out pools',' '.join(out),'| coef',b[13:].round(2))
print('\ntop group, pools left out, before and after the 1e-3 flag')
for s in ('pool_disk','pool_clouds','pool_edge'):
    te,a,b,_=H['flag>0.001',s]; y=te.two.to_numpy(float); u=hd(te)>1e-3
    for nm,h in (('before',a),('after',b)):
        t=h>=.9; print(s,nm,'n',t.sum(),'said',h[t].mean().round(3),'found',y[t].mean().round(3),'| flag on',(t&u).sum(),y[t&u].mean().round(3),'| off',(t&~u).sum(),y[t&~u].mean().round(3))
    n=(b>=.9)&(a<.9); print('   new',n.sum(),y[n].mean().round(3),'dropped',((a>=.9)&(b<.9)).sum(),y[(a>=.9)&(b<.9)].mean().round(3))
    r=te[u&(b>=.9)]; r2=te[~u&(b>=.9)]; print('   exactly right, flag on',r.right.mean().round(3),'off',r2.right.mean().round(3))
print('\nthe top group by form, pools left out (DR4-wrong answers): n, said, found two; said right, found right')
sm=lambda d:expit(Q.X_s(d)@np.asarray(fz['share']))
P2=P.set_index(P.source_id)
for n in ('base','flag>0.001','log(h+d)','half,double flags','flag+log s2'):
    for s in ('pool_disk','pool_clouds','pool_edge'):
        te,a,b,_=H[n,s]; t=b>=.9; y=te.two.to_numpy(float); full=F1[F1.set==s]; assert len(full)==len(te); r=(b*sm(full))[t]; new=t&(a<.9); dr=(a>=.9)&~t
        print(f'{n:18s} {s:12s} n {t.sum()} said {b[t].mean():.3f} found {y[t].mean():.3f} | right said {r.mean():.3f} found {te.right[t].mean():.3f} | new {new.sum()} {y[new].mean() if new.any() else np.nan:.3f} dropped {dr.sum()} {y[dr].mean() if dr.any() else np.nan:.3f}')
