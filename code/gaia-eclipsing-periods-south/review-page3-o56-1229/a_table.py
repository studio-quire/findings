import pandas as pd, numpy as np
t=pd.read_parquet(R+'public.parquet'); print(t.dtypes.to_string()); print(len(t), t.source_id.is_unique)
print(t.answer.value_counts(), t.apart.value_counts())
print('south', (t.dec<-28).sum(), 'bright', (t.dec>=-28).sum())
a=t[t.answer!='set apart'].copy()
print('south/bright answered',(a.dec<-28).sum(),(a.dec>=-28).sum(),'G<12.5',(a.g_mag<12.5).sum())
s=t[t.answer=='set apart']; print('noASAS under G9',((s.apart=='no ASAS-SN answer')&(s.g_mag<9)).sum()); print('answers under G9', (a.g_mag<9).sum(), a[a.g_mag<9].answer.value_counts().to_dict())
print('period NaN for apart:',s.period.isna().all(), s[['p_two','p_right','asassn_period','gaia_says']].notna().sum().to_dict())
sure=a[a.p_two>.9]; print('sure',len(sure),sure.answer.value_counts().to_dict(),'cap',(np.isclose(a.p_two,.97)&(a.answer=='joint')).sum(), 'timed', sure.ephemeris.isin(['ok','one dip unseen']).sum())
j=a[a.answer=='joint']; print('joint p_two between .9 and .97',((j.p_two>.9)&(j.p_two<.97-1e-9)).sum(),'under .97',(j.p_two<.97-1e-9).sum(), 'of which not agree',((j.p_two<.97-1e-9)&(j.asassn_agrees==False)).sum())
print(pd.crosstab([np.isclose(j.p_two,.97)],[j.asassn_agrees.fillna(False)])); 
for m,g in j.groupby([np.isclose(j.p_two,.97),j.asassn_agrees]): print(m,len(g),'gaia_says',g.gaia_says.value_counts().to_dict())
print('p_right joint over cap/below',j.p_right[np.isclose(j.p_two,.97)].describe().round(3).to_dict())
print('expected',(a.p_binary*a.p_two).sum(),(a.p_binary*a.p_right).sum(),'nonbinary',(1-a.p_binary).sum())
G=pd.cut(a.g_mag,[0,12.5,14,15,16],right=False)
ra,de=np.radians(a.ra.values),np.radians(a.dec.values); gp,gr=np.radians(27.12825),np.radians(192.85948)
b=np.abs(np.degrees(np.arcsin(np.sin(de)*np.sin(gp)+np.cos(de)*np.cos(gp)*np.cos(ra-gr)))); B=pd.cut(b,[0,10,30,91],right=False)
print(a.groupby([G,B],observed=True).p_two.agg(['size','mean']))
# relation
q=a.period/a.gaia_period; w=2e-3
rel=pd.Series('none',index=a.index)
from fractions import Fraction
rat=sorted({Fraction(n,m) for n in range(1,7) for m in range(1,7)}-{Fraction(1),Fraction(2),Fraction(1,2),Fraction(2,3),Fraction(3,2)})
for f in rat: rel[abs(q/float(f)-1)<w]='other'
for n,f in (('same',1),('twice',2),('half',.5),('2/3',2/3),('3/2',1.5)): rel[abs(q/f-1)<w]=n
print(pd.crosstab(rel,a.p_two>.9,margins=True)); print('2/3 & half etc', 1-a.p_other.mean())
print('periods q',a.period.quantile([.1,.5,.9]).tolist(),(a.period>20).sum(),(a.period>40).sum(),(a.period<1).sum(),(t.gaia_period<1).mean(),(a.gaia_period<1).mean(), 'max',a.period.max())
print('n_asassn median', t.n_asassn.median(), a.n_asassn.median(), a.n_asassn.min(), 'crowd',a.crowding.median(),(a.crowding>50).sum())
print('one dip',a.one_dip_a_cycle.sum(),'ephem',a.ephemeris.value_counts(dropna=False).to_dict(), 'near day', a.near_day.sum())
print('perr',(a.period_error/a.period).median(),'epoch err min',(a.epoch_error*1440).quantile([.25,.5,.75]).tolist(),'corr',a.epoch_period_corr.abs().median(),a.epoch_period_corr.abs().max())
T=2461772.0 # 2028-01-01
n=np.round((T-a.epoch_bjd_tdb)/a.period); e=np.hypot(a.epoch_error,n*a.period_error)*1440
for r in ('witness','joint'): x=e[(a.answer==r)&(a.p_two>.9)&a.ephemeris.isin(['ok','one dip unseen'])]; y=e[a.answer==r]; print(r,x.quantile([.5,.9]).round(1).tolist(),y.quantile([.5,.9]).round(1).tolist())
rel5=e/1440/a.period; print('carried err > .05 cycle',(rel5>.05).sum(),'>.1',(rel5>.1).sum())
print('test_set',t.test_set.value_counts().to_dict(),'sure non-test',sure.test_set.isna().sum())
print('depth<=0',(a.depth<=0).sum(),(a.depth_other<=0).sum(),'depth>5',(a.depth>3).sum(), 'other depth deeper',(a.depth_other>a.depth).sum())
print('eccentric share',((a.other_phase-.5).abs()>.02).sum(), a.other_phase.notna().sum())
print('nulls\n',a.isna().sum().to_string())
print(t.p_binary.min(),t.p_other.min()); print(a.blend_excess.describe(),(a.blend_excess>1.5).sum())
print('dup positions/period: same period within .01% & within 5 arcmin')
from scipy.spatial import cKDTree
V=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]; T_=cKDTree(V)
for x,y in T_.query_pairs(np.radians(1/6)):
  p,o=a.period.iloc[x],a.period.iloc[y]
  if min(abs(p/o/f-1) for f in (1,2,.5))<3e-4: print(a.source_id.iloc[x],a.source_id.iloc[y],p,o,np.degrees(np.linalg.norm(V[x]-V[y]))*3600,a.answer.iloc[x],a.answer.iloc[y])
