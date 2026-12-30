import pandas as pd, numpy as np, json
pd.set_option('display.width',250); pd.set_option('display.max_columns',50); pd.set_option('display.max_rows',200)
t=pd.read_parquet(R+'step3/public-v2.parquet'); f=t[t.part=='3a-flux']; a=f[f.answer!='set apart']
print(t.columns.tolist()); print(len(f),len(a),a.answer.value_counts().to_dict(),f['apart'].value_counts().to_dict())
print('G split',(f.g_mag<16.5).sum(),(f.g_mag>=16.5).sum(), 'dec max',f.dec.max(), 'g',f.g_mag.min(),f.g_mag.max())

ra,de=np.radians(f.ra.values),np.radians(f.dec.values); ng,na=np.radians(27.12825),np.radians(192.85948); b=np.abs(np.degrees(np.arcsin(np.sin(de)*np.sin(ng)+np.cos(de)*np.cos(ng)*np.cos(ra-na)))); an=(f.answer!='set apart').values
print('b<5',an[b<5].sum(),(b<5).sum(),'beyond',an[b>=5].sum(),(b>=5).sum(), 'median |b| of solve',np.median(b))
c=f.n_asassn.fillna(0)>0; print('curve',c.sum(), 'of set-apart no-answer without',((f.apart.isin(['no answer','no ASAS-SN answer']))&~c).sum(), 'n_asassn min/quantiles of answered',a.n_asassn.quantile([0,.01,.1,.5]).tolist(), 'searched',f[c].n_asassn.quantile([0,.01,.05,.1,.5]).tolist())
print('under 1000 visits among searched',(f[c].n_asassn<1000).sum(),'under 60',(f[c].n_asassn<60).sum())
# timed snippet over v2
yr=2461771.5+0  # 2028-01-01 = JD 2461771.5
def carry(d,k=1,kp=1):
    n=np.round((yr-d.epoch_bjd_tdb)/d.period); return np.hypot(k*d.epoch_error,kp*n*d.period_error)*1440, np.abs(n)*d.period_error*1440
s=t[(t.p_two>.9)&(t.ephemeris=='ok')]
for lab,d in (('all v2',s),('3a',s[s.part=='3a']),('flux',s[s.part=='3a-flux'])):
    for r in ('witness','joint'):
        e,p=carry(d[d.answer==r]); print(lab,r,len(e),'median',e.median().round(1),'90%',e.quantile(.9).round(1),'under16',(e<16.3).mean().round(2))
d=s[s.part=='3a-flux']; e,p=carry(d); print('flux all',e.median(),e.quantile(.9),'period part share of variance median',(p**2/e**2).median(),(p**2/e**2).quantile([.1,.25]).tolist())
for k in (1.57,4.5): e2,_=carry(d,k); print('epoch x',k,'->',e2.median(), 'ratio median',(e2/e).median(), 'ratio 90%',(e2/e).quantile(.9))
for now in (2461405,2461405+365):
    n=np.round((now-d.epoch_bjd_tdb)/d.period); pp=np.abs(n)*d.period_error*1440; ee=d.epoch_error*1440; print(now,'period part median',pp.median(),'epoch',ee.median(),'share',(pp**2/(pp**2+ee**2)).median())
for c in ('one_dip_a_cycle','near_day'): print(c,t.groupby('part')[c].sum().to_dict())
x=t[t.answer!='set apart']; print('other error empty', x[x.epoch_other_bjd_tdb.notna()&x.epoch_other_error.isna()].groupby('part').size().to_dict(),'ecc',x[(x.other_phase-.5).abs()>.02].groupby('part').size().to_dict(),'crowd50',x[x.crowding>50].groupby('part').size().to_dict())
print('gaia_corr<.5 &be>1.5',((a.blend_excess>1.5)&(a.gaia_corr<.5)&(a.answer=='witness')).sum(),'be>1.5',(a.blend_excess>1.5).sum(),a.gaia_corr[a.answer=='witness'].min(), a.gaia_says.value_counts().to_dict())
z=f[f.answer=='set apart']; print('set-apart nonnull',z.notna().sum().to_dict())
z=t[(t.part=='3a')&(t.answer=='set apart')]; print('3a set-apart nonnull',z.notna().sum().to_dict())
print('exp',(a.p_binary*a.p_two).sum(),(a.p_binary*a.p_right).sum(),(1-a.p_binary).sum()); print('inside01',(a.gaia_inside<=1).sum(), 'depth<0',(a.depth<=0).sum(),(a.depth_other<=0).sum())
for q in ('depth','depth_other'): print(q,a[q].describe().round(3).to_dict())
print(a.epoch_error.mul(1440).quantile([.05,.25,.5,.75,.95]).tolist(),(a.period_error/a.period).median(), 'period>20',(a.period>20).sum(),(a.period>40).sum(),(a.period<1).sum(),'>20 witness',((a.period>20)&(a.answer=='witness')).sum())
print('p_right low',a.p_right.describe().to_dict())
# rows of css3f tests
print(a[a.test_set.notna()][['source_id','period','test_set']])
