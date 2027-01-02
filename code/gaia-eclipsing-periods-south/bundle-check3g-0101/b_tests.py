"""Bundle check, the third part's tests and the fresh stars' stability, from data/tests3g.csv and data/stability3g-fresh.csv. Claude Opus 5.6, 2027-01-02."""
import numpy as np, pandas as pd
from scipy.stats import beta
B='findings/code/gaia-eclipsing-periods-south/data/'; P=print
x=pd.read_csv(B+'tests3g.csv',dtype={'source_id':'int64'}); P(len(x),x.groupby(['test','set']).size().to_dict()); P(x.dtypes.to_dict())
P('dups',x.source_id.duplicated().sum())
for c in ('answer','dr4same','two','right','theirs','agreeing'): x[c]=x[c].map({True:1,False:0,'True':1,'False':0,1:1,0:0})
# truth rechecked
def near(p,q): return np.abs(1/p-1/q)*1900<.25+.01
a=x[x.answer==1]; tw=np.any([near(a.period,a.known*r) for r in (1,2,.5)],0); P('two: mine against the file (quarter cycle over 1900 d): differ',int((tw!=(a.two==1)).sum()),' right differ',int((near(a.period,a.known)!=(a.right==1)).sum()))
q=a[(tw!=(a.two==1))|(near(a.period,a.known)!=(a.right==1))]; P(q[['set','period','known','two','right']].assign(r=q.period/q.known).to_string())
ag=np.any([near(x.dr4,x.known*r) for r in (1,2,.5)],0); P('agreeing differ (all stars)',int((ag!=(x.agreeing==1)).sum()))
ds=np.any([near(x.period,x.dr4*r) for r in (1,2,.5)],0); P('dr4same differ',int((ds!=(x.dr4same==1)).sum()))
def se(p,n): return np.sqrt((p*(1-p)).sum())/n
def fifth(d,col):
    r=d[col].rank(method='min'); e=r.quantile([.2,.4,.6,.8]).to_numpy(); return np.searchsorted(e,r,side='left')
def fif(d,col):
    f=fifth(d,col); return [(int((f==i).sum()),round(d[col][f==i].mean(),3),round(d.two[f==i].mean(),3)) for i in range(5)]
for T,col,old in (('the test','p_two_frozen',None),('fresh','p_two','p_two_frozen')):
    y=x[x.test==T]; an=y[y.answer==1]; k=an[an.theirs!=1]; pr=col.replace('two','right')
    P('\n==',T,len(y),'answers',len(an),'agreeing among answers',int(an.agreeing.sum()),'set apart as own',int(y.dr4same.sum()),'none',int((y.route=='none').sum()),'excused',int((an.theirs==1).sum()), an[an.theirs==1][['set',col]].values.tolist())
    for n,d in [*k.groupby('set'),('all',k)]:
        t=d[d[col]>=.9]; f=d[d.g_mag>=19.5]; s=t.two.sum(); N=len(t)
        P(n,len(d),'| top',int(s),N,round(t[col].mean(),4),'lower95',round(beta.ppf(.05,s,N-s+1),3),'| exactly',int(t.right.sum()),round(t.right.mean(),4),round(t[pr].mean(),4),'| faint',int(f.two.sum()),len(f),round(f[col].mean(),4),round(f.two.mean(),4),'faint top',int(t[t.g_mag>=19.5].two.sum()),int((t.g_mag>=19.5).sum()),'| right less said',round(d.two.sum()-d[col].sum(),1),'| fifths',fif(d,col))
        r=near(t.period,t.dr4*2/3)|near(t.period,t.dr4/3)|near(t.period,t.dr4*4/3); L=t.period>8
        P('    at ratio',int(t[r].two.sum()),int(r.sum()),'off',int(t[~r].two.sum()),int((~r).sum()),'| >8d',int(t[L].two.sum()),int(L.sum()),'at/off',int(t[L&r].two.sum()),int((L&r).sum()),int(t[L&~r].two.sum()),int((L&~r).sum()))
        if old:
            ll=lambda p:-(d.two*np.log(p)+(1-d.two)*np.log(1-p)); df=ll(d[old].clip(1e-6,1-1e-6))-ll(d[col].clip(1e-6,1-1e-6)); P('    logloss diff',round(df.mean(),4),'+-',round(df.std()/len(d)**.5,4),'| agreeing',int(d.agreeing.sum()),'expected',round((1-d.q).sum(),1),'| wrong-star answers',int((d.agreeing==0).sum()),round(d.two[d.agreeing==0].mean(),4))
            z=d[(d[col]>=.15)&(d[col]<.5)]; sd=se(z[col],len(z)); P('    .15-.5',len(z),round(z[col].mean(),3),round(z.two.mean(),3),'short by se',round((z[col].mean()-z.two.mean())/sd,1))
    sb=y[y.dr4same==1]; P('set apart own: P Gaia right said (1-q?)', [(n,len(d),round((1-d.q).mean(),3),round(d.agreeing.mean(),3)) for n,d in [*sb.groupby('set'),('all',sb)]])
bands=[0,.05,.15,.3,.5,.7,.9,1.01]
F=x[(x.test=='fresh')&(x.answer==1)&(x.theirs!=1)].copy(); Q=x[(x.test=='the test')&(x.answer==1)&(x.theirs!=1)].copy()
for n,d in [*F.groupby('set'),('all fresh',F)]: P(n,[(len(z),round(z.p_two.mean(),3),round(z.two.mean(),3)) for _,z in d.groupby(pd.cut(d.p_two,bands,right=False))])
for n,d in (('fresh',F),('pools',Q)):
    s=(d.half+d.double)>1e-3; P(n,'support no|yes',[(len(z[~s[z.index]]),round(z[~s[z.index]].two.mean(),3),len(z[s[z.index]]),round(z[s[z.index]].two.mean(),3)) for _,z in d.groupby(pd.cut(d.p_two,bands,right=False))])
top=Q[Q.p_two>=.9]; L=top.period>8; r=near(top.period,top.dr4*2/3)|near(top.period,top.dr4/3)|near(top.period,top.dr4*4/3); P('pools under table odds: top',int(top.two.sum()),len(top),'>8d',int(top[L].two.sum()),int(L.sum()),'at',int(top[L&r].two.sum()),int((L&r).sum()),'off',int(top[L&~r].two.sum()),int((L&~r).sum()))
# AUC below 0.9, and among no-support .05-.3
def auc(d): r=d.p_two.rank(); n1=d.two.sum(); n0=len(d)-n1; return (r[d.two==1].sum()-n1*(n1+1)/2)/(n1*n0)
for n,d in [*F.groupby('set'),*Q.groupby('set')]: P('AUC below .9',n,round(auc(d[d.p_two<.9]),3))
z=F[(F.half+F.double<=1e-3)&F.p_two.between(.05,.3)]; P('AUC nosupport .05-.3',round(auc(z),3))
# edge pool misses with too thin own readings
m=x[(x.test=='the test')&(x.answer==1)&(x.two==0)]; P('misses by set',m.groupby('set').agg(n=('two','size'),own_lt40=('own_n',lambda v:(v<40).sum()),lead_nan=('lead',lambda v:v.isna().sum()),amb=('lead',lambda v:(v.abs()<10).sum())).to_dict('index'))
# logit offsets, middle
def off(d):
    from scipy.optimize import brentq
    l=np.log(d.p_two/(1-d.p_two)); f=lambda c:(1/(1+np.exp(-l-c))).sum()-d.two.sum(); c=brentq(f,-5,5); p=1/(1+np.exp(-l-c)); return round(c,2),round((p*(1-p)).sum()**-.5,2),len(d)
b_=lambda d:np.degrees(np.arcsin(0))
for n,d in [*F.groupby('set'),*Q.groupby('set')]: P('middle offset .15-.9',n,off(d[(d.p_two>=.15)&(d.p_two<.9)]))
P('\n== stability'); S=pd.read_csv(B+'stability3g-fresh.csv',dtype={'source_id':'int64'}); P(len(S),S.source_id.duplicated().sum(),set(S.source_id)==set(x[x.test=='fresh'].source_id))
D=F.merge(S,on='source_id',how='left',validate='1:1'); eq=lambda p,q,t:np.abs(p/q-1)<t
P('run0=scored',int((eq(D.period_0,D.period,1e-4)&(D.route_0=='joint')).sum()),len(D))
up=lambda p,q,t=2e-3: eq(p,q,t)|eq(p,2*q,t)|eq(2*p,q,t)
J=[D[f'route_{k}']=='joint' for k in range(4)]
D['rs']=sum((J[k]&eq(D[f'period_{k}'],D.period,1e-3)).astype(int) for k in (1,2,3)); D['rt']=sum((J[k]&up(D[f'period_{k}'],D.period)).astype(int) for k in (1,2,3))
C=np.stack([np.where(J[k]&D[f'chi_{k}'].notna(),D[f'chi_{k}'],1e9) for k in range(4)],1); b=C.argmin(1); i=np.arange(len(D)); pb=np.stack([D[f'period_{k}'] for k in range(4)],1)[i,b]; D['fb']=(b>0)&~up(pb,D.period)&((D.chi_0-C[i,b])*(D.n_0-10)/C[i,b]>3); D['pb']=pb
def show(z,c='two'): return f"{int(z[c].sum())}/{len(z)} {z[c].mean():.3f} (said {z['p_'+('two' if c=='two' else 'right')].mean():.3f})"
bd=pd.cut(D.p_two,bands,right=False)
for n,z in D.groupby(bd): P(n,'3:',show(z[z.rs==3]),'| 1-2:',show(z[z.rs.between(1,2)]),'| 0:',show(z[z.rs==0]))
t=D[D.p_two>=.9]; P('top kept',show(t[t.rs==3]),show(t[t.rs==3],'right'),'moved',show(t[t.rs<3]),show(t[t.rs<3],'right'),'none',show(t[t.rs==0]))
known=D.known
def truth(p): return near(p,known)|near(p,2*known)|near(p,known/2)
P('reruns own periods right up to two on the top',[int((J[k]&truth(D[f'period_{k}']))[t.index].sum()) for k in range(4)])
z=D[D.p_two.between(.15,.5,inclusive='left')]; P('.15-.5 kept',show(z[z.rs==3]),'moved',show(z[z.rs<3]), 'share moved',(z.rs<3).mean())
z=D[D.p_two.between(.05,.5,inclusive='left')]; P('.05-.5 none kept',show(z[z.rs==0]))
P('fits better',int(D.fb.sum()))
for lo,hi in ((0,.15),(.15,.5),(.5,.9),(.9,1.01)):
    z=D[D.p_two.between(lo,hi,inclusive='left')]; P(lo,hi,'fb',show(z[z.fb]),'| moved',show(z[~z.fb&(z.rs<3)]),'| kept',show(z[~z.fb&(z.rs==3)]))
z=D[(D.p_two>=.15)&D.fb]; P('fb over .15',len(z),int(z.two.sum()),'better fit right',int(truth(D.pb)[z.index].sum()), 'kept-by-all with fb',int((D.fb&(D.rs==3)).sum()))
import numpy.linalg as la
def logit(X,y):
    be=np.zeros(X.shape[1])
    for _ in range(50): p=1/(1+np.exp(-X@be)); H=(X*(p*(1-p))[:,None]).T@X; be+=la.solve(H,X.T@(y-p))
    return be,np.sqrt(np.diag(la.inv(H)))
L=np.log(D.p_two.clip(1e-4)/(1-D.p_two.clip(1e-4))); be,s=logit(np.c_[np.ones(len(D)),L,D.rs==3].astype(float),D.two.to_numpy(float)); P('logit fit',be.round(3),s.round(3))
P('of offered: moved',int((t.rs<3).sum()), 'kept',int((t.rs==3).sum()))
# 3a's sample
V=pd.read_parquet('runs/sky/step3/public-v2.parquet').set_index('source_id')
import os
for f,part in (('stability3a.csv','3a'),('stability3f.csv','3a-flux')):
    if not os.path.exists(B+f): P(f,'not in yet'); continue
    S=pd.read_csv(B+f,dtype={'source_id':'int64'}).set_index('source_id'); W=V.loc[S.index]; P('\n',f,len(S),S.index.duplicated().sum(),(W.part==part).all(),W.answer.value_counts().to_dict())
    s=np.stack([(eq(S[f'period_{k}'],W.period,1e-3)) for k in range(4)],1); u=np.stack([up(S[f'period_{k}'],W.period) for k in range(4)],1); wi=(W.answer=='witness').to_numpy()
    P('all four',s.all(1).sum(),'two',u.all(1).sum(),'| witness',wi.sum(),s.all(1)[wi].sum(),u.all(1)[wi].sum(),'| joint',(~wi).sum(),s.all(1)[~wi].sum(),u.all(1)[~wi].sum(),'| run0 differs',(~s[:,0]).sum())
    q=~s.all(1); P(S[q].assign(ans=W.answer[q],pub=W.period[q],p_two=W.p_two[q]).to_string()); P('polish: max rel diff, run0 vs published',np.nanmax(np.abs(S.period_0/W.period-1)[s[:,0]]), 'route changes',int(sum((S[f'route_{k}']!=W.answer) for k in range(4)).gt(0).sum()))
