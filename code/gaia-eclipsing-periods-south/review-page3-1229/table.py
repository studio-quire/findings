"""Fable's recomputation of the page's numbers from public.parquet (own code). Run from repo root."""
import numpy as np, pandas as pd
from fractions import Fraction
pd.set_option('display.width',250); pd.set_option('display.max_columns',80)
T=pd.read_parquet('runs/sky/step3/public.parquet')
print(len(T), T.answer.value_counts().to_dict(), T.apart.value_counts().to_dict())
T['south']=T.dec< -28
print('south/north totals', T.south.sum(), (~T.south).sum(), '| south G>=16:', (T.south&(T.g_mag>=16)).sum(), '| north G>=12.5:', ((~T.south)&(T.g_mag>=12.5)).sum())
ans=T.answer.isin(['witness','joint']); A=T[ans].copy()
print('answered south', (A.south).sum(), 'north', (~A.south).sum())
na=T[T.apart=='no ASAS-SN answer']; print('no ASAS-SN answer:', len(na), 'G<9:', (na.g_mag<9).sum(), 'n_asassn desc', na.n_asassn.describe().to_dict())
hb=T[T.apart=='heavy blend, no yes']; print('heavy blends: blend_excess min', hb.blend_excess.min(), 'gaia_says', hb.gaia_says.value_counts().to_dict())
few=T[T.apart=='joint on under 200 visits']; print('few: n_asassn range', few.n_asassn.min(), few.n_asassn.max(), 'g', few.g_mag.round(1).tolist())
print('set-apart rows with any period/odds non-null:', T[~ans][['period','p_two','p_right','period_error','epoch_bjd_tdb','asassn_agrees','ephemeris']].notna().sum().to_dict())
print('set-apart: asassn_period non-null', T[~ans].asassn_period.notna().sum(), 'gaia_says', T[~ans].gaia_says.value_counts(dropna=False).to_dict())
print('p_two>0.9', (A.p_two>.9).sum(), round((A.p_two>.9).mean(),4), A[A.p_two>.9].answer.value_counts().to_dict(), 'joint at cap', ((A.answer=='joint')&(A.p_two>=.97-1e-9)).sum())
print('witness p_two unique', A[A.answer=='witness'].p_two.unique()[:5], 'joint p_two range', A[A.answer=='joint'].p_two.min(), A[A.answer=='joint'].p_two.max())
print('expected right up to two', (A.p_binary*A.p_two).sum(), 'exactly', (A.p_binary*A.p_right).sum(), '| not weighting', A.p_two.sum(), A.p_right.sum())
print('not binaries', (1-A.p_binary).sum(), (1-A.p_binary).mean())
j=A[A.answer=='joint']; print('joint', len(j), 'agrees', j.asassn_agrees.sum(), 'under cap', (j.p_two<.97-1e-9).sum(), 'of them disagree', ((j.p_two<.97-1e-9)&~j.asassn_agrees.astype(bool)).sum(), 'p_two in (0.9,0.97):', ((j.p_two>.9)&(j.p_two<.97-1e-9)).sum())
print('joint below cap: p_right/p_two unique', np.unique(np.round((j.p_right/j.p_two)[j.p_two<.97-1e-9],4))[:5], '8/17=',8/17)
print('joint at the cap: agrees?', j[j.p_two>=.97-1e-9].asassn_agrees.value_counts().to_dict(), ' p_right desc', j[j.p_two>=.97-1e-9].p_right.describe().round(3).to_dict())
print('witness p_right desc', A[A.answer=='witness'].p_right.describe().round(3).to_dict())
print('bright answers G<12.5', (A.g_mag<12.5).sum())
print('period q', np.quantile(A.period,[.1,.5,.9]).round(2), '<1', (A.period<1).sum(), '>20', (A.period>20).sum(), '>40', (A.period>40).sum(), 'Gaia<1 of all', (T.gaia_period<1).mean(), 'of answers', (A.gaia_period<1).mean())
print('crowding median', A.crowding.median(), '>50', (A.crowding>50).sum(), 'one dip', A.one_dip_a_cycle.fillna(False).sum(), 'near day', A.near_day.fillna(False).sum())
print('ephemeris', A.ephemeris.value_counts(dropna=False).to_dict(), 'period_error notna', A.period_error.notna().sum(), 'epoch notna', A.epoch_bjd_tdb.notna().sum(), 'epoch_error notna', A.epoch_error.notna().sum())
print('corr |r| median, max', A.epoch_period_corr.abs().median(), A.epoch_period_corr.abs().max())
print('rel period error median', (A.period_error/A.period).median(), '| epoch err min: med, q', (A.epoch_error*1440).median(), (A.epoch_error*1440).quantile([.25,.75]).round(2).tolist())
# relation to Gaia's period
r=(A.period/A.gaia_period).to_numpy(); lr=np.log(r); TOL=.002
def near(x): return np.abs(lr-np.log(x))<TOL
rel=np.full(len(A),'none',object)
others=sorted({Fraction(n,m) for n in range(1,7) for m in range(1,7)}-{Fraction(1),Fraction(2),Fraction(1,2),Fraction(2,3),Fraction(3,2)})
m=np.any([near(float(x)) for x in others],axis=0); rel[m]='n/m'
for x,l in ((1.5,'3/2'),(2/3,'2/3'),(.5,'half'),(2,'twice'),(1,'own')): rel[near(x)]=l
A['rel']=rel; s=A.p_two>.9
print(pd.DataFrame(dict(all=A.rel.value_counts(), over=A[s].rel.value_counts())))
print('up to two share', A.rel.isin(['own','twice','half']).mean(), 'mean 1-p_other', (1-A.p_other).mean())
for sh in (-.01,-.006,.006,.01): print('shifted', sh, int(np.any([np.abs(lr-np.log(float(x))-np.log(1+sh))<TOL for x in others],axis=0).sum()))
# a day off: |1/P - 1/Pg| or doubles = integer cycles/day
for mult in (1,2):
    d=np.abs(mult/A.period - mult/A.gaia_period)/1.0027379; k=np.round(d); print('day alias f x',mult,': within 0.0003 c/d of nonzero integer:', int(((k>0)&(np.abs(d-k)<0.0003)&(A.rel=='none')).sum()))
# carried to end of 2027
tend=2461771.5  # 2028-01-01 0h UTC
for tname,tt in (('end 2027',tend),('mid 2027',tend-184)):
    n=(tt-A.epoch_bjd_tdb)/A.period; e=np.hypot(A.epoch_error, n*A.period_error)*1440
    for a in ('witness','joint'):
        v=e[(A.answer==a)&A.ephemeris.isin(['ok','one dip unseen'])].dropna(); print(tname,a,len(v),'median',round(v.median(),1),'q90',round(v.quantile(.9),1), '| all with error: median', round(e[A.answer==a].dropna().median(),1), round(e[A.answer==a].dropna().quantile(.9),1))
print('epoch range (yr)', ((A.epoch_bjd_tdb-2451545)/365.25+2000).describe().round(2).to_dict())
# cells
ra,de=np.radians(A.ra.values),np.radians(A.dec.values); rp,dp=np.radians(192.85948),np.radians(27.12825)
b=np.degrees(np.arcsin(np.sin(de)*np.sin(dp)+np.cos(de)*np.cos(dp)*np.cos(ra-rp)))
A['G']=pd.cut(A.g_mag,[0,12.5,14,15,16],right=False); A['lat']=pd.cut(np.abs(b),[0,10,30,91],right=False)
print(A.groupby(['G','lat'],observed=False).p_two.agg(['size','mean']).round(3).T.to_string())
print('g_mag max', T.g_mag.max(), 'answers g range', A.g_mag.min(), A.g_mag.max(), '| dec range south', T[T.south].dec.max(), 'north min', T[~T.south].dec.min())
print('test_set', T.test_set.value_counts().to_dict(), 'answered', A.test_set.value_counts().to_dict(), '| over 0.9 not test', (s&A.test_set.isna()).sum())
print('gaia_says by answer'); print(pd.crosstab(T.answer,T.gaia_says.fillna('NA')))
print('n_asassn of answers: median', A.n_asassn.median(), 'min joint', j.n_asassn.min(), 'min witness', A[A.answer=="witness"].n_asassn.min(), '| n_gaia median', A.n_gaia.median(), 'min', A.n_gaia.min())
print('other err empty where?', A.epoch_other_bjd_tdb.notna().sum(), A.epoch_other_error.notna().sum(), '| depth<=0', (A.depth<=0).sum(), (A.depth_other<=0).sum(), '| depths_alike', A.depths_alike.sum())
print('period vs asassn_period for witness: up to two?', (lambda q: ((np.abs(q-1)<.005)|(np.abs(q-.5)<.0025)|(np.abs(q-2)<.01)).mean())((A[A.answer=='witness'].period/A[A.answer=='witness'].asassn_period).to_numpy()))
print('dtypes'); print(T.dtypes.to_string())
print(T.isna().sum().to_string())
