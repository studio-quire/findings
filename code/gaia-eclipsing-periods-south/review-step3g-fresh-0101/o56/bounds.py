"""Exact one-sided 95% lower bounds on the top groups, q against the kinds, disk offset against p_binary. Opus 5.6."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np, pandas as pd
from scipy.stats import beta
import step3g_odds as Q, step3g_shape as S
from step2_run import expit
R=pd.read_parquet('step3g/scored-fresh.parquet'); C=R[~R.theirs]; t=C[C.p_two>=.9]; lb=lambda k,n:beta.ppf(.05,k,n-k+1)
for s,g in list(t.groupby('set'))+[('all',t),('all ng<60',t[t.ng<60]),('all at ratio',t[Q.at_ratio(t)])]:
    print(s,len(g),'two',int(g.two.sum()),round(g.two.mean(),4),'lower',round(lb(g.two.sum(),len(g)),3),'| right',round(g.right.mean(),4),'lower',round(lb(g.right.sum(),len(g)),3))
print('q: agreeing had',C.agreeing.sum(),'expected',(1-C.q).sum(),'z',(C.agreeing.sum()-(1-C.q).sum())/np.sqrt((C.q*(1-C.q)).sum()))
P=S.pools()[0]; P=P[~P.theirs]; O=Q.load('step3g/odds-shape.json'); P=P.assign(p_two=S.odds(P,O)[0])
pb=pd.concat([pd.read_parquet(f'step3g/{s}.parquet')[['source_id','p_binary']] for s in ('pool_disk','pool_clouds','fresh_disk','fresh_clouds')]).drop_duplicates('source_id').set_index('source_id').p_binary
for a,b in (('pool_disk','fresh_disk'),('pool_clouds','fresh_clouds')):
  for nm,sets in ((a+' alone',[a]),(a+'+'+b,[a,b])):
    D=pd.concat([P[P.set==a],C[C.set==b]]); D=D[D.set.isin(sets)&(D.p_two>=.15)&(D.p_two<.9)]; x=D.source_id.map(pb).to_numpy(float); F=(D.set==b).to_numpy(float); y=D.two.to_numpy(float); l=Q.lf(D.p_two.to_numpy())
    for lab,X in (('p_binary',np.c_[np.ones(len(D)),(x-.9)*10]),)+((('p_binary + fresh',np.c_[np.ones(len(D)),(x-.9)*10,F]),) if len(sets)>1 else ()):
        c=np.zeros(X.shape[1])
        for _ in range(30): q=expit(l+X@c); H=X.T@(X*(q*(1-q))[:,None]); c=c+np.linalg.solve(H,X.T@(y-q))
        print(nm,lab,'logit at 0.9, per 0.1'+(', fresh' if X.shape[1]>2 else ''),c.round(2),'+-',np.sqrt(np.diag(np.linalg.inv(H))).round(2))
T=pd.read_parquet('step3g/target.parquet'); print('target without position',T.ra.isna().sum(),len(T))
