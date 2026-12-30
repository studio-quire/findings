import pandas as pd, numpy as np
from scipy import stats
pd.set_option('display.width',250)
D=pd.read_csv('sky/review-page3f-1230/fable/pooled-times.csv')
T=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',dtype={'source_id':str})
D=D.merge(T[['ogle_id','set','crowding','blend_excess','own_sn','b']],on=['ogle_id','set'],how='left')
rng=np.random.default_rng(2)
def boot(z,f=np.median): return np.round(np.quantile([f(rng.choice(z,len(z))) for _ in range(3000)],[.025,.975]),2)
print('spearman |z| vs crowding',stats.spearmanr(D.az,D.crowding), ' within test3f',stats.spearmanr(D[D.set=='test3f'].az,D[D.set=='test3f'].crowding))
for lab,m in [('crowd<=50',D.crowding<=50),('crowd>50',D.crowding>50),('crowd<=20',D.crowding<=20),('crowd>80',D.crowding>80)]:
    z=D[m].az.values; print(lab,len(z),'med',round(np.median(z),2),boot(z),'factor',round(np.median(z)/.6745,2),'q90',round(np.quantile(z,.9),2),boot(z,lambda x:np.quantile(x,.9)),'>3',round((z>3).mean(),3),'cover 2,3',round((z<2).mean(),2),round((z<3).mean(),2))
    for s,g in D[m].groupby('set'): print('     ',s,len(g),round(g.az.median(),2),round((g.az>3).mean(),2))
# reweight to the table's mix
t=pd.read_parquet('runs/sky/step3/public-v2.parquet'); f=t[(t.part=='3a-flux')&(t.answer!='set apart')]
bins=[-1,20,50,80,101]; mix=pd.cut(f.crowding,bins).value_counts(normalize=True).sort_index(); print(mix.round(3).to_dict(), pd.cut(f.crowding,bins).value_counts().sort_index().to_dict())
D['band']=pd.cut(D.crowding,bins); n=D.band.value_counts().sort_index(); w=D.band.map(mix/n).astype(float).values
o=np.argsort(D.az.values); cw=np.cumsum(w[o]); z=D.az.values[o]
for qq in [.5,.9]: print('reweighted quantile',qq,round(z[np.searchsorted(cw,qq)],2))
print('reweighted >3',round(w[D.az.values>3].sum(),3),'>2',round(w[D.az.values>2].sum(),3))
# periods by same split
for lab,m in [('crowd<=50',D.crowding<=50),('crowd>50',D.crowding>50)]:
    z=D[m].z_P.abs().values; print('periods',lab,len(z),'med',round(np.median(z),2),'>2',round((z>2).mean(),3),'>3',round((z>3).mean(),3))
# test3f only split
g=D[D.set=='test3f']
for lab,m in [('crowd<=50',g.crowding<=50),('crowd>50',g.crowding>50)]:
    z=g[m].az.values; print('test3f',lab,len(z),round(np.median(z),2),'>3',round((z>3).mean(),3),'q90',round(np.quantile(z,.9),2))
# ---- 3a 'timed' numbers with and without flux rows
A=t[(t.answer!='set apart')&(t.p_two>.9)&(t.ephemeris=='ok')]
Tend=2461771.5
for part in ['3a','3a-flux','both']:
    for ans in ['witness','joint']:
        g=A[(A.answer==ans)&((A.part==part)|(part=='both'))]; n=(Tend-g.epoch_bjd_tdb)/g.period; s=np.sqrt(g.epoch_error**2+(n*g.period_error)**2)*1440
        print(part,ans,len(g),round(s.median(),1),round(s.quantile(.9),1))
a=t[(t.part=='3a')&(t.answer!='set apart')]
print('3a: one dip',a.one_dip_a_cycle.sum(),'ecc',((a.other_phase-.5).abs()>.02).sum(),a.other_phase.notna().sum(),'crowd>50',(a.crowding>50).sum(),'P>20 witness',((a.period>20)&(a.answer=='witness')).sum(),'joint<.97',((a.answer=='joint')&(a.p_two<.97)).sum(),'agrees false of them',((a.answer=='joint')&(a.p_two<.97)&(a.asassn_agrees==False)).sum())
A2=t[t.answer!='set apart']
print('v2 whole: epoch_other_error empty where other time given',(A2.epoch_other_bjd_tdb.notna()&A2.epoch_other_error.isna()).sum(),'by part',A2[A2.epoch_other_bjd_tdb.notna()&A2.epoch_other_error.isna()].part.value_counts().to_dict())
print('max period',A2.period.max(),A2.period.min(), 'flux gaia_inside<=1',f[f.gaia_inside<=1][['answer','crowding','depth']].to_dict('records'))
print('3a rows gaia_corr, gaia_inside present?',t[t.part=='3a'][['gaia_corr','gaia_inside']].notna().sum().to_dict(), 'apart 3a',t[t.part=='3a'].apart.value_counts().to_dict())
print('flux witness with blend>1.5',((f.answer=='witness')&(f.blend_excess>1.5)).sum(), f[(f.answer=='witness')&(f.blend_excess>1.5)].gaia_corr.round(2).tolist(),'joint blend>1.5',((f.answer=='joint')&(f.blend_excess>1.5)).sum())
print('flux witness gaia_corr<0.6', f[(f.answer=='witness')&(f.gaia_corr<0.6)][['gaia_corr','gaia_ratio','blend_excess','crowding']].round(2).to_dict('records'))
print('flux witness gaia_ratio<1.3 share',((f.answer=='witness')&(f.gaia_ratio<1.3)).sum()/ (f.answer=='witness').sum())
