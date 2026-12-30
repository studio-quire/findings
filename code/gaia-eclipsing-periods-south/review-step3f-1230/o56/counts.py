"""Catalogue columns only: the test's sky beside the stars to solve, Gaia readings, how 3a's answers split by brightness, the 18th
magnitude of V3's list, and the binomials.   Claude Opus 5.6."""
import path3f as P, pandas as pd, numpy as np
from scipy.stats import binom
from step3_test import latitude
T=pd.read_parquet('table-public.parquet'); print([c for c in T.columns]); T=T.set_index('source_id')
for s in ('dev_disk_f','test3f','bulge3f','agree3f','solve3f'):
    ids=[int(x) for x in open(f'step3f/{s}.ids')]; X=T.reindex(ids); b=np.abs(latitude(X.ra,X.dec)); per=X['period'] if 'period' in X else None
    print(s,len(X),'|b| quartiles',np.percentile(b,[25,50,75]).round(1),'over 5 deg',round((b>5).mean(),2),'over 10',round((b>10).mean(),2),'G',X.g_mag.median().round(2))
for n,m in ((180,.97),(150,.97),(120,.97),(100,.97)):
    k=int(np.ceil(m*n-1e-9)); print(n,'witness: need',k,{p:round(float(1-binom.cdf(k-1,n,p)),3) for p in (.99,.98,.97,.96,.95,.93)})
D=[]
for s in ('test3','bulge3','tess3','agree3','css3','dev_disk','dev_tess','dev_bulge','solve3a'):
    X=pd.read_parquet(f'step3/run-{s}.parquet'); X['set']=s; D.append(X)
D=pd.concat(D,ignore_index=True); D['G']=T.g_mag.reindex(D.source_id).to_numpy(); D['a3']=P.S3.answer3(D); D['band']=pd.cut(D.G,[0,12.5,14,15,15.5,16.01])
S=D[D.set=='solve3a']; print('3a, stars to solve, share by route'); print(pd.crosstab(S.band,S.route,normalize='index').round(3))
pd.crosstab(D.set,D.route).pipe(print)
from step2_known import rel
X=D[D.set.isin(['dev_disk','test3'])&(D.route=='witness')].copy(); known=pd.concat([pd.read_parquet(f'step3/{s}.parquet') for s in ('dev_disk','test3')]).drop_duplicates('source_id').set_index('source_id').ogle_period
X['two']=[rel(1/p,k) in('1/1','1/2','2/1') for p,k in zip(X.period,known.reindex(X.source_id))]; print('witness up to two by Gaia ratio'); print(X.groupby(pd.cut(X.ratio,[1.1,1.2,1.35,1.6,2,9])).two.agg(['size','sum']))
R=pd.read_parquet('rest/rest.parquet'); print('rest', R.groupby('part').size().to_dict())

print("off-plane truth in the north, G 16-17")
for f in ('css','outside','tess','known','test','agree','sure'):
    X=pd.read_parquet(f'step2/{f}.parquet'); X=X.drop(columns=[c for c in ('ra','dec','g_mag') if c in X]).join(T[['ra','dec','g_mag']],on='source_id'); b=np.abs(latitude(X.ra,X.dec)); u=(X.g_mag>=16)&(X.g_mag<17); print(f,len(X),'at 16-17',int(u.sum()),'of them |b|>5',int((u&(b>5)).sum()),'>10',int((u&(b>10)).sum()),'dec<0 and >10',int((u&(b>10)&(X.dec<0)).sum()),[c for c in X.columns if 'per' in c])
X=pd.read_parquet('step2/run-solve.parquet'); X=X.join(T[['ra','dec','g_mag','period']].rename(columns=dict(period='gaia_period')),on='source_id'); b=np.abs(latitude(X.ra,X.dec)); w=X.route=='witness'; m=(X.g_mag>=16)&(X.g_mag<17)&w; wrong=np.array([rel(1/a,c) not in('1/1','1/2','2/1') if np.isfinite(a) and np.isfinite(c) else False for a,c in zip(X.period,X.gaia_period)]); same=np.abs(X.period/X.ztf_period-1)<1e-3
print('step 2 solve, witness, G 16-17:',int(m.sum()),'Gaia listed wrong',int((m&wrong).sum()),'|b|>5',int((m&wrong&(b>5)).sum()),'|b|>10',int((m&wrong&(b>10)).sum()),'and dec -28..0',int((m&wrong&(b>10)&(X.dec<0)).sum()),"and ZTF alone gave the same period",int((m&wrong&(b>10)&(X.dec<0)&same).sum()))
