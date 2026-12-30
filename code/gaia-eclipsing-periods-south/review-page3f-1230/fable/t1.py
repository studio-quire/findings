import pandas as pd, numpy as np, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
t=pd.read_parquet('runs/sky/step3/public-v2.parquet')
print(t.shape); print(list(t.columns)); print(t.part.value_counts())
f=t[t.part=='3a-flux']; a=t[t.part=='3a']
print(f.answer.value_counts()); print(f.apart.value_counts(dropna=False))
print('gmag',f.g_mag.min(),f.g_mag.max(),(f.g_mag<16.5).sum(),(f.g_mag>=16.5).sum(), 'dec max',f.dec.max())
ans=f[f.answer!='set apart']
print('n ans',len(ans),'exp two',(ans.p_binary*ans.p_two).sum(),'exp right',(ans.p_binary*ans.p_right).sum())
print(ans.groupby('answer')[['p_two','p_right']].describe().T)
print('asassn_agrees among joint',ans[ans.answer=='joint'].asassn_agrees.value_counts(dropna=False))
print('n_asassn of set apart',f[f.answer=='set apart'].groupby('apart').n_asassn.describe())
sa=f[f.apart.isin(['no ASAS-SN answer','no answer'])]
print('of 134, n_asassn<60 or nan',((sa.n_asassn<60)|sa.n_asassn.isna()).sum(), sa.n_asassn.isna().sum())
print('n_asassn min among answers',ans.n_asassn.min(), 'all rows with n>=60',(f.n_asassn>=60).sum())
# yield
cur=f[(f.n_asassn>=60)]
print('with curve',len(cur),'answered',(cur.answer!='set apart').sum())
for lo,hi in [(-1,20),(20,50),(50,80),(80,101)]:
    s=cur[(cur.crowding>=lo)&(cur.crowding<hi)]; print(lo,hi,len(s),(s.answer!='set apart').mean().round(3))
    s=f[(f.crowding>=lo)&(f.crowding<hi)]; print('  all rows',len(s),(s.answer!='set apart').mean().round(3))
print('crowding nan',f.crowding.isna().sum())
# galactic lat
ra=np.radians(f.ra.values); de=np.radians(f.dec.values); ag=np.radians(192.85948); dg=np.radians(27.12825)
b=np.degrees(np.arcsin(np.sin(de)*np.sin(dg)+np.cos(de)*np.cos(dg)*np.cos(ra-ag)))
print('n_asassn quantiles, rows with curve',f.n_asassn[f.n_asassn>=60].quantile([0,.01,.05,.1,.5]).to_dict(), (f.n_asassn[f.n_asassn>=60]<1000).sum())
m=np.abs(b)<5
print('|b|<5',m.sum(),(f.answer[m]!='set apart').sum(),' beyond',(~m).sum(),(f.answer[~m]!='set apart').sum())
print('crowding>50 among answers',(ans.crowding>50).sum(),'gaia_inside<=1',(ans.gaia_inside<=1).sum())
print(ans.ephemeris.value_counts(dropna=False))
e=ans[ans.ephemeris.notna()&(ans.ephemeris!='no dip seen')]
print('period err ppm med',(e.period_error/e.period).median()*1e6,'epoch err min',(e.epoch_error*1440).describe())
ok=ans[ans.ephemeris=='ok']
# carry to end 2027: BJD 2461771.5 approx (2028-01-01 = 2461772)
T=2461771.5
n=(T-ok.epoch_bjd_tdb)/ok.period
s=np.sqrt(ok.epoch_error**2+(n*ok.period_error)**2)*1440
print('carried',s.median(),s.quantile(.9))
print('one_dip',ans.one_dip_a_cycle.sum(), 'heavy blend weak yes', ((f.blend_excess>1.5)&(f.gaia_corr<0.5)&(f.gaia_says=='yes')).sum())
# whole table
A=t[t.answer!='set apart']
print('total answers',len(A),'3a',(a.answer!='set apart').sum())
print('3a p_two>.9',((a.answer!='set apart')&(a.p_two>.9)).sum(),' v2 all p_two>.9',(A.p_two>.9).sum(), 'timed all',((A.p_two>.9)&(A.ephemeris=='ok')).sum())
print('G<12.5 answers',(A.g_mag<12.5).sum())
print('one_dip all',A.one_dip_a_cycle.sum(),'  3a',a.one_dip_a_cycle.sum())
print('eccentric all', ((A.other_phase-0.5).abs()>0.02).sum(), A.other_phase.notna().sum())
print('epoch_other_error empty w/ epoch_other', (A.epoch_other_bjd_tdb.notna()&A.epoch_other_error.isna()).sum(), (a.epoch_other_bjd_tdb.notna()&a.epoch_other_error.isna()&(a.answer!='set apart')).sum())
print('crowd>50 all',(A.crowding>50).sum(),'median crowding',A.crowding.median(), a[a.answer!='set apart'].crowding.median())
print('not binaries: 3a',((1-a.p_binary)[a.answer!='set apart']).sum(),'flux',(1-ans.p_binary).sum())
print('test_set',t.groupby('part').test_set.value_counts(dropna=False))
print('joint<.97 all',((A.answer=='joint')&(A.p_two<0.97)).sum(), 'flux joint p_two',ans[ans.answer=='joint'].p_two.unique())
print('periods flux',ans.period.describe(), (ans.period>20).sum(),(ans.period>40).sum(),(ans.period<1).sum(),(ans.period>60).sum())
print('near_day flux',ans.near_day.sum())
print(ans[['gaia_corr','gaia_ratio','blend_excess']].describe())
print('columns empty for set apart flux:', f[f.answer=='set apart'].notna().sum().to_dict())
