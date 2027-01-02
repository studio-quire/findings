"""First look at the scored rows, before reading Rowen's section. Opus 5.6, 2026-12-31."""
import sys; sys.path.insert(0,'sky')
import numpy as np, pandas as pd
from step3g_odds import *
pd.set_option('display.width',200)
D=pd.read_parquet('runs/sky/step3g/scored-pool_disk-pool_clouds-pool_edge.parquet')
V=pd.read_parquet('runs/sky/step3g/dev-rows.parquet')
D['excused']=(~D.two)&(D.own_n>=40)&(D.lead>50)
D['south']=D.dec; D['cloud']=np.where(D.ra<40,'smc','lmc')
D['at']=at_ratio(D); D['mid']=mid(D)
J=D[~D.excused].copy()
def tab(d,by,obs='two',said='p_two'):
    g=d.groupby(by,observed=True); t=g.agg(n=(obs,'size'),said=(said,'mean'),found=(obs,'mean'))
    t['se']=g.apply(lambda e:np.sqrt((e[said]*(1-e[said])).sum())/len(e)); t['z']=(t.found-t.said)/t.se; return t.round(3)
if __name__=='__main__':
    J['oct']=pd.qcut(J.p_two,5,labels=False,duplicates='drop')
    J['pole']=J['set']
    print(tab(J,['oct','set']))
    W=J[~J.agreeing]; W=W.assign(fb=pd.cut(W.f,[0,.15,.4,.75,.92,1]))
    print('DR4 wrong, f:'); print(tab(W,['fb','set'],said='f'))
    W['pb']=pd.cut(W.period,[0,.5,1,2,4,8,16,1e4]); W['tb']=pd.cut(W.known,[0,.5,1,2,4,8,16,1e4])
    print(tab(W[~W['at']],['set','pb'],said='f'))
    for s,g in W.groupby('set'): print(s,'truth period q',g.known.quantile([.1,.25,.5,.75,.9]).round(2).tolist(), 'ng',g.ng.quantile([.1,.5,.9]).tolist(),'margin',g.margin.quantile([.1,.5,.9]).round(2).tolist(),'chi',g.chi.quantile([.1,.5,.9]).round(2).tolist())
    print('dev ogle truth',V[V.sky=='ogle'].truth.quantile([.1,.25,.5,.75,.9]).round(2).tolist())
    for nm,c in [('mb',pd.cut(W.margin,[0,1.5,3,6,12,25,50,1e9])),('cb',pd.cut(W.chi,[0,1,1.2,1.5,2,3,9e9])),('gb',pd.cut(W.g_mag,[0,16,17,18,18.5,19,19.5,21])),('db',pd.cut(W[['depth1','depth2']].max(axis=1),[0,.1,.2,.3,.5,.8,9])),('ngb',pd.cut(W.ng,[0,50,60,70,80,100,999]))]:
        W[nm]=c; print(tab(W[~W['at']],['set',nm],said='f'))
