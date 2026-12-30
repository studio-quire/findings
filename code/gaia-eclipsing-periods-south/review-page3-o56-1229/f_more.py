import pandas as pd,numpy as np
R='runs/sky/step3/'
t=pd.read_parquet(R+'public.parquet'); a=t[t.answer!='set apart'].copy()
one=a[a.one_dip_a_cycle==True]; print('one dip: >.9',(one.p_two>.9).sum(),one.answer.value_counts().to_dict(),'mean p_right',one.p_right.mean(), (one.p_right>.8).sum())
F=pd.concat([pd.read_parquet(R+f'scored-{n}.parquet').assign(src=n) for n in('test3-tess3','agree3','css3','bulge3')],ignore_index=True); F=F[(F.set!='css3')|(F.g_mag<16)]
sep=np.minimum(F.gap,1-F.gap); F['one']=(sep<.05)|(sep<2*(F.sigma1+F.sigma2)); w=F[(F.route=='witness')]
F['rel']=np.select([abs(F.period/F.known-1)<3e-3,abs(F.period/F.known-2)<6e-3,abs(F.period/F.known-.5)<2e-3],['same','twice','half'],'other')
print(F[F.a3==True].groupby(['one','rel']).size().unstack(fill_value=0) if 'a3' in F else ''); 
for s,g in F[F.one].groupby('set'): print(s,g.rel.value_counts().to_dict(), 'said right',g.p_right.mean())
al=a[a.depths_alike==True]; print('alike',len(al))
# exactly right: period doubled where depths alike & sep .5?
print('near_day periods',a[a.near_day==True][['period','answer','p_two','gaia_says','asassn_agrees']].to_string())
f=a[a.ephemeris=='one dip unseen']; print('one dip unseen',f.answer.value_counts().to_dict(),f.p_right.mean(),f.depth_other.isna().sum())
print('depth<0 other',a[a.depth_other<=0][['depth','depth_other','answer']]); print('other_phase err nan yet other epoch given',(a.epoch_other_bjd_tdb.notna()&a.epoch_other_error.isna()).sum())
m=a[a.epoch_other_error.isna()&a.epoch_other_bjd_tdb.notna()]; print(' of these depth_other median',m.depth_other.median(),'p_right',m.p_right.mean(),m.answer.value_counts().to_dict())
x=a.depth_other/a.depth; print('period_error/P max',(a.period_error/a.period).max(), 'epoch err > P/20',(a.epoch_error>a.period/20).sum())
# magnitudes
e=(a.other_phase-.5).abs()>.02; print('eccentric in table',e.sum(),'of',a.other_phase.notna().sum(), 'significant',(e&((a.other_phase-.5).abs()>3*a.other_phase_error)).sum())
# set apart rows
s=t[t.answer=='set apart']; print('set apart asassn_period given',s.groupby('apart').asassn_period.agg(lambda v:v.notna().sum()).to_dict(),'gap',s.gap_both.notna().sum()); T=pd.read_parquet(R+'table.parquet'); u=T[~T.a3]; print(u.groupby('apart').nz.describe().round(0).to_string())
print('no-ASASSN: visits 0',(u[u.apart=='no ASAS-SN answer'].nz==0).sum())
h=a.blend_excess; g=pd.read_parquet(R+'table.parquet')[['source_id','a_med_g','a_cat_g','a_excess']].merge(t[['source_id','g_mag','apart']]); x=g.g_mag-g.a_med_g; print('vs Gaia G >1.5: heavy blends',(x[g.apart=='heavy blend, no yes']>1.5).sum(),'of',(g.apart=='heavy blend, no yes').sum(), 'G-measured g quant',x[g.apart=='heavy blend, no yes'].quantile([.1,.5,.9]).round(2).tolist(),'cat g - G there',(g.a_cat_g-g.g_mag)[g.apart=='heavy blend, no yes'].quantile([.1,.5,.9]).round(2).tolist())
print('excess flux share at 1.5:',1-10**(-.6)); print('blend>1.5 witness',(a.blend_excess>1.5).sum())
E=pd.read_parquet(R+'ephem-solve3a.parquet'); print('span med',(E[E.source_id.isin(a.source_id)].e_span/365.25).median()); 
print('all 2816: south G<16',(t.g_mag.max()), t[t.dec<-28].g_mag.min(), t[t.dec>=-28].g_mag.max())
p=pd.read_parquet('runs/sky/table-public.parquet',columns=['p_binary','p_other']); print(len(p),((p.p_binary>.9)&(p.p_other>.5)).sum())
