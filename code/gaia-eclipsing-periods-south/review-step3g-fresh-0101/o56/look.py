"""Opus 5.6's look at the scored fresh stars: the odds recomputed from odds-shape.json, the nine lines, the middle by sky,
q against the kinds, the support flag fitted without any fresh star, pool/fresh middles like for like. Run from the repo root."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
import step3g_shape as S, step3g_odds as Q
from step2_run import expit, logit
from scipy.optimize import brentq, minimize
R=pd.read_parquet('step3g/scored-fresh.parquet'); ap=pd.read_parquet('step3g/scored-fresh-apart.parquet'); O=Q.load('step3g/odds-shape.json'); fz=Q.load('step3g/odds.json')
SK=['fresh_disk','fresh_clouds','fresh_bulge']; pb=pd.concat([pd.read_parquet(f'step3g/{s}.parquet').assign(set=s) for s in SK])
def ll(p,y): p=np.clip(p,1e-6,1-1e-6); return -(y*np.log(p)+(1-y)*np.log(1-p))
# own odds, written out
def own(D):
    g=np.minimum(np.nan_to_num(D.g_mag-17),2.5); P=D.period; b=D.b
    cyc=lambda k:abs(1/P-k/D.dr4)*1900<.25
    import step2_run as s2
    F=s2.features(D); at=cyc(1.5)|cyc(3)|cyc(.75); lost=(1-10**(-.4*D.depth1.clip(0,20)))+(1-10**(-.4*D.depth2.clip(0,20)))
    X=np.c_[F,np.log(D.ng.clip(10,150)),g,at,(P>=.5)&(P<=1),D.g_mag>=19.5,np.log(D.sigma1.clip(.001,.12)),abs(D.gap-.5)>.02,lost>1.05].astype(float)
    f=np.minimum(expit(X@np.array(O['f'])+O['plane']*(b<10)),.97); p=D.p_other.clip(1e-4,1-1e-4)
    w=expit(O['w'][0]+O['w'][1]*logit(p)); lf=logit(np.clip(f,.01,.99))
    q=expit(logit(p)+np.log((1-w)/(1-O['a']))+O['h'][0]+O['h'][1]*np.maximum(lf,0)); return np.minimum(q*f+(1-q)*O['r'],.97)
print('own odds vs file, max diff',abs(own(R)-R.p_two).max())
tr=R.period/R.known; print('two recomputed agrees',(np.any([abs(tr*k-1)<.002 for k in (1,2,.5)],axis=0)==R.two).all())
C=R[~R.theirs].copy(); C['at']=Q.at_ratio(C); C['y']=C.two.astype(float)
for s in SK:
    c=C[C.set==s]; t=c[c.p_two>=.9]; print(s,len(c),'top',len(t),t.p_two.mean().round(4),t.y.mean().round(4),'right',t.p_right.mean().round(4),t.right.mean().round(4),'gain',(ll(c.p_two_frozen,c.y)-ll(c.p_two,c.y)).mean().round(4))
def off(p,y):
    l=logit(np.clip(p,.01,.99)); o=brentq(lambda c:(expit(l+c)-y).sum(),-9,9); q=expit(l+o); return f'{o:+.2f}+-{(q*(1-q)).sum()**-.5:.2f} (n {len(y)})'
def slope(p,y):
    l=logit(np.clip(p,.01,.99)); X=np.c_[np.ones(len(l)),l]; b=np.array([0.,1.])
    for _ in range(30): q=expit(X@b); H=X.T@(X*(q*(1-q))[:,None]); b=b+np.linalg.solve(H,X.T@(y-q))
    return f'level {b[0]:+.2f} slope {b[1]:.2f}+-{np.linalg.inv(H)[1,1]**.5:.2f}'
def band(p,y,lo,hi): m=(p>=lo)&(p<hi); return f'{lo}-{hi}: {m.sum()} {p[m].mean():.3f}/{y[m].mean():.3f} ({(y[m]-p[m]).sum()/np.sqrt((p[m]*(1-p[m])).sum()):+.1f})'
B=[(.15,.3),(.3,.5),(.5,.7),(.7,.9),(.9,1)]
print('\n== slopes'); 
for s in SK+['all']:
    c=C if s=='all' else C[C.set==s]; print(s,slope(c.p_two,c.y),'| DR4 wrong f:',slope(c[~c.agreeing].f,c[~c.agreeing].y))
print('\n== kinds: agreeing answers expected sum(1-q) and had, all and in said .15-.5')
for s in SK+['all']:
    c=C if s=='all' else C[C.set==s]; m=c[(c.p_two>=.15)&(c.p_two<.5)]; w=m[~m.agreeing]
    print(s,round((1-c.q).sum(),1),c.agreeing.sum(),'| lowmid',round((1-m.q).sum(),1),m.agreeing.sum(),'short by',round((m.p_two-m.y).sum(),1),'of which DR4-wrong f less found',round((w.f-w.y).sum(),1),'n',len(w))
print('\n== the support flag (half+double>1e-3) fitted on development and the pools only, applied to the fresh stars')
Pall,Pa=S.pools(); P=Pall[~Pall.theirs]; dv=pd.read_parquet('step3g/dev-rows-shape.parquet'); F0=dv[dv.fit]
c0=['two','margin','period','chi','ng','g_mag','b','dr4','gap','depth1','depth2','sigma1','half','double']
# the refit's rows are 'fit' rows plus whatever V.rows adds; take them from development() and join the supports
D0=S.development()[0]; F=pd.concat([D0[c0],P[~P.agreeing][c0]],ignore_index=True); print('fit rows',len(F),'design',O['n_f'])
hd=lambda d:(d.half+d.double).to_numpy(float)
forms={'shape':lambda d:np.zeros((len(d),0)),'+flag':lambda d:np.c_[hd(d)>1e-3].astype(float),'+logs':lambda d:np.c_[np.log10(np.clip(d.half,1e-12,1)),np.log10(np.clip(d.double,1e-12,1))]}
for src,tr in (('dev+pools',F),('dev only',D0[c0])):
  for n,fm in forms.items():
    x,pl=S.X_shape(tr); b=S.fit_off(np.c_[x,fm(tr)],tr.two.to_numpy(float),O['plane']*pl,Q.HOLD)
    x,pl=S.X_shape(C); f=np.minimum(expit(np.c_[x,fm(C)]@b+O['plane']*pl),.97); p=S.Q.odds(C,O,f=f)[0]; C['p'+n+src]=p
    d=ll(C.p_two,C.y)-ll(p,C.y); print('\n',src,n,'coef',b[13:].round(3),'gain over table',' '.join(f"{s[6:]} {d[C.set==s].mean():+.4f}+-{d[C.set==s].std()/(C.set==s).sum()**.5:.4f}" for s in SK),f'all {d.mean():+.4f}+-{d.std()/len(d)**.5:.4f}')
    for s in SK+['all']:
        m=np.ones(len(C),bool) if s=='all' else (C.set==s).to_numpy(); print('  ',s,' | '.join(band(p[m],C.y.to_numpy()[m],*z) for z in B),'|',band(p[m],C.y.to_numpy()[m],.15,.5))
    if n!='shape':
        r=S.Q.odds(C,O,f=f)[1]; t=p>=.9; a=C.p_two>=.9
        for s in SK:
            m=(C.set==s); print('   top',s,(t&m).sum(),'two',C.y[t&m].mean().round(3),'right said',r[t&m].mean().round(3),'found',C.right[t&m].mean().round(3),'| new',(t&~a&m).sum(),C.y[t&~a&m].mean().round(3),'dropped',(a&~t&m).sum(),C.y[a&~t&m].mean().round(3))
print('\n== by the flag, under the table odds')
u=hd(C)>1e-3; P['y']=P.two.astype(float); tp=S.odds(P,O)[0]; up=hd(P)>1e-3
for s in SK+['all']:
    m=np.ones(len(C),bool) if s=='all' else (C.set==s).to_numpy()
    for k in (False,True): z=m&(u==k); print(s,'support' if k else 'none   ',' | '.join(band(C.p_two.to_numpy()[z],C.y.to_numpy()[z],*q) for q in [(.05,.15)]+B),'| mid',off(C.p_two[z&(C.p_two>=.15)&(C.p_two<.9)],C.y[z&(C.p_two>=.15)&(C.p_two<.9)]),'| top right',C.right[z&(C.p_two>=.9)].mean().round(3),'said',C.p_right[z&(C.p_two>=.9)].mean().round(3))
print('pools (in sample)')
for s in ['pool_disk','pool_clouds','pool_edge']:
    for k in (False,True): z=(P.set==s).to_numpy()&(up==k); print(s,'support' if k else 'none   ',' | '.join(band(tp[z],P.y.to_numpy()[z],*q) for q in B))
print('\n== middle offsets, pools against fresh, like for like (table odds)')
P['p']=tp; C['p']=C.p_two; P['at']=Q.at_ratio(P); cat=pd.read_parquet('table-public.parquet'); cat=cat.set_index('source_id')
pcol='p_binary' if 'p_binary' in cat else None
pp=pd.concat([pd.read_parquet(f'step3g/{s}.parquet') for s in ('pool_disk','pool_clouds','pool_edge')]).set_index('source_id').p_binary
P['pbin']=P.source_id.map(pp); C['pbin']=C.source_id.map(pb.set_index('source_id').p_binary)
for D,s in ((P,'pool_disk'),(C,'fresh_disk'),(P,'pool_clouds'),(C,'fresh_clouds'),(P,'pool_edge'),(C,'fresh_bulge')):
    d=D[(D.set==s)&(D.p>=.15)&(D.p<.9)]; r32=d.at; g=lambda z:off(z.p,z.y) if len(z)>14 and 0<z.y.mean()<1 else f'n {len(z)}'
    print(s,'all',g(d),'| off ratio',g(d[~d['at']]),'at',g(d[d['at']]),'| DR4 3/2',g(d[abs(d.dr4/d.known/1.5-1)<.002]),'| other off-ratio',g(d[~d['at']&~(abs(d.dr4/d.known/1.5-1)<.002)]))
    print('     p_binary thirds',[f'{a:.3f}: '+g(x) for a,x in ((x.pbin.mean(),x) for _,x in d.groupby(pd.qcut(d.pbin,3)))])
print('\n== top, near misses'); t=C[(C.p_two>=.9)&~C.two]; print(((1/t.period-1/t.known)*1900).round(2).tolist()); print('all misses within 1%:',((C.period/C.known-1).abs()<.01)[~C.two].sum())
t=C[C.p_two>=.9]; z=(t.y-t.p_two).sum()/np.sqrt((t.p_two*(1-t.p_two)).sum()); print('top all z',z)
for s in SK: d=C[(C.set==s)]; print(s,'top share under ng 60:',(d.ng<60).mean().round(2),'top at ng<60',((d.p_two>=.9)&(d.ng<60)).sum(),d.y[(d.p_two>=.9)&(d.ng<60)].mean())
for s in ('pool_clouds','pool_disk','pool_edge'): print(s,'ng median',P[P.set==s].ng.median())
