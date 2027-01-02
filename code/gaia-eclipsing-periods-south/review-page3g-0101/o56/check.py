"""Opus 5.6: the page's third-part numbers, recomputed from the table and the tests' stars."""
import os,json,numpy as np,pandas as pd
t=pd.read_parquet('step3/public-v3.parquet'); g=t[t.part=='gaia alone']; T=pd.read_parquet('step3g/table.parquet')
a=g[g.answer=='gaia alone']; top=a[a.p_two>=.9]
print('rows',len(t),len(g),'answers',len(a),'top >=.9',len(top),'>.9',(a.p_two>.9).sum(),'whole table >.9',(t.p_two>.9).sum())
print('p_two in .895-.905',((a.p_two>.895)&(a.p_two<.905)).sum(),'max',a.p_two.max())
print('apart',g.apart.value_counts().to_dict(),'| set_apart_before',g.set_apart_before.value_counts().to_dict())
print('before & offered',top.set_apart_before.value_counts().to_dict())
s=g[g.dec<-28]; print('south',len(s),'under G17',(s.g_mag<17).sum(),'no g',s.g_mag.isna().sum()); n=g[g.dec>=-28]
print('north',len(n),'faint',(n.g_mag>=19.5).sum(),'brighter',(n.g_mag<19.5).sum(),'no position',g.dec.isna().sum())
print('n_gaia median: all',g.n_gaia.median(),'answers',a.n_gaia.median(),'quartiles',a.n_gaia.quantile([.1,.25,.75,.9]).tolist())
x=T[T.apart.str.startswith('no period')]; print('no period: nz',x.nz.describe().to_dict(),'ng',x.ng.describe().to_dict(),'min nz of searched',T[T.route=='joint'].nz.min())
print('p_binary x p_two: all',(a.p_binary*a.p_two).sum(),'top',(top.p_binary*top.p_two).sum(),'exact',(top.p_binary*top.p_right).sum(),'not binaries',(1-a.p_binary).sum(),(1-top.p_binary).sum())
print('p_gaia_period_right mean',g.p_gaia_period_right.mean(),g.p_gaia_period_right.notna().sum())
b=T.set_index('source_id').b.reindex(top.source_id).abs()
print('top |b|<10',(b<10).sum(),'>=10',(b>=10).sum(),'none',b.isna().sum(),'; southern plane',((b.values<10)&(top.dec.values<-28)).sum(),'southern off plane',((b.values>=10)&(top.dec.values<-28)).sum())
print('top at ratio',top.at_ratio.sum(),'over 8d',(top.period>8).sum(),'edge',(top.test_set=='pool_edge').sum(),'n<60',(top.n_gaia<60).sum(),'near_day',top.near_day.sum())
r=top.period/top.gaia_period; print('ratio recomputed',sum((abs(r/q-1)<.002) for q in (2/3,1/3,4/3)).sum())
print('empty columns in part 3',[c for c in g if g[c].isna().all()])
d=pd.read_csv('step3g/tests3g.csv',low_memory=False); d['dr4wrong']=~d.agreeing.astype(bool)
d['ex']=(d.test.eq('the test')&d.ogle_id.eq('OGLE-GD-ECL-441330'))|(d.ogle_id.eq('OGLE-GD-ECL-143218'))
A=d[d.answer.astype(bool)&~d.ex].copy(); A['two']=A.two.astype(float); F=A[A.test=='fresh'];P=A[A.test=='the test']
print('theirs',d.theirs.value_counts(dropna=False).to_dict(),len(F),len(P))
for nm,D in (('fresh',F),('pools',P)):
    o=D[(D.p_two>=.9)&(D.period>8)]; rr=o.period/o.dr4; at=sum((abs(rr/q-1)<.002) for q in (2/3,1/3,4/3)).astype(bool)
    print(nm,'top over 8d',o.two.sum(),len(o),o.two.mean(),'said',o.p_two.mean(),'| at ratio',o.two[at].sum(),at.sum(),'| off',o.two[~at].sum(),(~at).sum())
    z=D[(D.p_two>=.9)&~D.dr4wrong]; print('  top on DR4-right stars',len(z),z.two.sum())
    z=D[D.period>16]; print('  over 16 d',len(z),z.p_two.mean(),z.two.mean(),' <.5d',(D.period<.5).sum(),D[D.period<.5].p_two.mean(),D[D.period<.5].two.mean())
def auc(D):
    k=D.p_two.rank(); n1=D.two.sum(); n0=len(D)-n1; return (k[D.two==1].sum()-n1*(n1+1)/2)/(n1*n0)
def off(D):
    l=np.log(D.p_two/(1-D.p_two)); c=0
    for _ in range(50):
        p=1/(1+np.exp(-(l+c))); c+=(D.two-p).sum()/(p*(1-p)).sum()
    return c
bands=[0,.05,.15,.3,.5,.7,.9]
for nm,D in [('fresh all',F)]+[(s,F[F.set==s]) for s in F.set.unique()]+[(s,P[P.set==s]) for s in P.set.unique()]:
    m=D[D.p_two<.9]; q=D[(D.p_two>=.15)&(D.p_two<.5)]; h=D[(D.p_two>=.5)&(D.p_two<.9)]; lo=D[D.p_two<.15]
    f=lambda z:f'{len(z)} {z.p_two.mean():.3f}/{z.two.mean():.3f} ({(z.two.sum()-z.p_two.sum())/np.sqrt((z.p_two*(1-z.p_two)).sum()):+.1f})'
    print(nm,'AUC<.9',round(auc(m),3),'.15-.9',round(auc(m[m.p_two>=.15]),3),'| <.15',f(lo),'| .15-.5',f(q),'| .5-.9',f(h),'| <.9',f(m),'| by band',[round(m[(m.p_two>=x)&(m.p_two<y)].two.mean(),3) for x,y in zip(bands,bands[1:])])
s=d[(d.dr4same.astype(bool))]; T2=pd.concat([pd.read_parquet('step3g/scored-fresh-apart.parquet')])
T2['ok']=T2.agreeing.astype(float)
print(T2.groupby('set')[['p_dr4_right','ok']].agg(['mean','size']),T2[['p_dr4_right','ok']].mean().to_dict())
# the answer shapes on the pools, under the odds first scored
Q=P.copy(); Q['lost']=(1-10**(-.4*Q.depth1))+(1-10**(-.4*Q.depth2))
for nm,m in (('narrow sigma1<.005',Q.sigma1<.005),('sigma1 < .01',Q.sigma1<.01),('off half',abs(Q.gap-.5)>.02),('light>1.05',Q.lost>1.05)):
    z=Q[m]; print(nm,len(z),'said (first odds)',round(z.p_two_frozen.mean(),3),'found',round(z.two.mean(),3),z.groupby('set').size().div(Q.groupby('set').size()).round(3).to_dict())
print('fresh DR4 wrong two',F[F.dr4wrong].two.mean(),F.dr4wrong.sum(),'DR4 right',(~F.dr4wrong).sum(),'expected by odds n/a')
v2=pd.read_parquet('step3/public-v2.parquet'); print('v2 columns lost for the 714:',{c:int(v2[v2.source_id.isin(g.source_id)][c].notna().sum()) for c in ('crowding','blend_excess','n_asassn')},'in v3',{c:int(g[c].notna().sum()) for c in ('crowding','blend_excess','n_asassn')})
