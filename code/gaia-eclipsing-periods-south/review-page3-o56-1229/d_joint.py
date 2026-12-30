import pandas as pd,numpy as np
R='runs/sky/step3/'
F=pd.concat([pd.read_parquet(R+f'scored-{n}.parquet').assign(src=n) for n in('test3-tess3','agree3','css3')],ignore_index=True); F=F[(F.set!='css3')|(F.g_mag<16)]
def pb(p,k):
  d=np.array([1.]); 
  for x in p: d=np.convolve(d,[1-x,x])
  return d[:k+1].sum()
J=F[F.route=='joint']; q=J[J.set.isin(['test3','tess3'])]
print('45:',len(q),q.p_two.sum(),q.two.sum(),pb(q.p_two,int(q.two.sum())),'|',q.p_right.sum(),q.right.sum(),pb(q.p_right,int(q.right.sum())))
rat=J.period/J.ztf_period; J=J.assign(ag=(abs(rat-1)<.005)|(abs(rat-.5)<.0025)|(abs(rat-2)<.01),cap=J.p_two>=.97-1e-9)
K=J[J.nz>=200]; print(len(J),len(K))
print(K.groupby('cap').agg(n=('two','size'),said=('p_two','mean'),two=('two','sum'),right=('right','sum'),sr=('p_right','mean')))
print(K.groupby(['cap','ag']).agg(n=('two','size'),said=('p_two','mean'),two=('two','sum'),right=('right','sum')))
B=K[~K.cap].copy(); print(B[['set','g_mag','p_two','two','right','ag','word','period','known']].sort_values('p_two').to_string())
t=pd.read_parquet(R+'public.parquet'); j=t[t.answer=='joint']; c=j.p_two>=.97-1e-9
bins=[0,.2,.5,.8,.9,.96,.98]
print('table joint p_two hist',np.histogram(j.p_two,bins)[0],'tests',np.histogram(K.p_two,bins)[0], [K.two[(K.p_two>=a)&(K.p_two<b)].sum() for a,b in zip(bins,bins[1:])])
print('table mean below cap',j.p_two[~c].mean(),'table disagree',(~j.asassn_agrees.astype(bool)).sum(),'expect right up2 among disagree',j.p_two[~j.asassn_agrees.astype(bool)].sum())
D=pd.read_parquet(R+'scored-dev_disk-dev_tess-dev_bulge-dev_bright.parquet'); D=D[(D.route=='joint')&(D.set!='dev_bulge')&(D.nz>=200)]
print(D.set.value_counts().to_dict()); x=D.period/D.ztf_period; D=D.assign(ag=(abs(x-1)<.005)|(abs(x-.5)<.0025)|(abs(x-2)<.01),cap=D.p_two>=.97-1e-9)
print(D.groupby(['cap','ag']).agg(n=('two','size'),said=('p_two','mean'),two=('two','sum'),right=('right','sum')))
a=t[t.answer!='set apart']; w=a[a.answer=='witness']
print('periods >60',(a.period>60).sum(),'asassn>60',(a.asassn_period>60).sum(),'witness>40',(w.period>40).sum(),'joint>40',((a.period>40)&(a.answer=='joint')).sum(),'witness >60',(w.period>60).sum())
print('p_two>.9 & >40d',((a.period>40)&(a.p_two>.9)).sum()); h=np.histogram(a.period,np.arange(20,104,4)); print(list(zip(h[1],h[0]))); 
for lo,hi in ((0,1),(1,2),(2,5),(5,10),(10,20),(20,40),(40,60),(60,200)):
  m=(a.period>=lo)&(a.period<hi); T=(F.period>=lo)&(F.period<hi); print(lo,hi,'table',m.sum(),'witness share',round((a[m].answer=='witness').mean(),2),'tests',T.sum(),round((F[T].route=='witness').mean(),2))
print('witness share table non-test',(a[a.test_set.isna()].answer=='witness').mean(),'tests',(F.route=='witness').mean(), F.groupby('set').route.apply(lambda s:(s=='witness').mean()).to_dict())
print('gaia ratio median witness table/tests',w.gaia_ratio.median(),F[F.route=='witness'].ratio.median(), (w.gaia_ratio<1.3).mean(),(F[F.route=='witness'].ratio<1.3).mean())
print('gaia_rival>1 among witness',(w.gaia_rival>1).sum(),'tests',(F[F.route=='witness'].liked>1).sum(),F[(F.route=='witness')&(F.liked>1)].two.mean())
print('min dip count: gap', (a.gap_asassn>.1).sum(),(a.gap_both>.1).sum())
W=F[F.route=='witness']; W=W[W.set.isin(['test3','tess3','agree3','css3'])]; print('off plane 10',(W.b.abs()>=10).sum(),W[W.b.abs()>=10].two.sum())
b=F[(F.set=='tess3')&(F.g_mag<12.5)]; A=pd.read_parquet(R+'scored-test3-tess3-apart.parquet'); print('bright',len(b),b.groupby('route').two.agg(['size','sum']).to_dict(),'after 200 cut',((b.route=='joint')&(b.nz<200)).sum(), 'G<9 answers', b[b.g_mag<9][['route','two','nz','g_mag']].to_string())
s=pd.read_parquet(R+'tess3.parquet'); print(s.columns.tolist(),(s.g_mag<12.5).sum(),len(s))
