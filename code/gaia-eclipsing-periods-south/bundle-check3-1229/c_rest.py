"""Bundle check, part 3: what the published files can't settle, from the unpublished ones. Claude Opus 5.6"""
import pandas as pd, numpy as np, glob, os
B='findings/code/gaia-eclipsing-periods-south/data/'; R='runs/sky/step3/'
T=pd.read_csv(B+'tests.csv',dtype={'source_id':'int64'},low_memory=False)
for n in ('dev_bulge','dev_bright','dev_disk','dev_tess'):
    f=R+n+'.parquet'
    for g in (f,R+f'run-{n}.parquet'):
        if os.path.exists(g):
            X=pd.read_parquet(g); m=X[~X.source_id.isin(T[T.set==n].source_id)]; print(g,len(X),'not in tests.csv',len(m)); 
            if len(m): print(m.iloc[:,:14].to_string()); print(T[T.source_id.isin(m.source_id)][['set','source_id']])
D=T[T.set=='dev_bright']; print('dev_bright G quantiles',D.g_mag.sort_values().head(12).tolist())
dv=T[T.test=='development']; print('dev, ASAS-SN period >=20 by route'); print(dv[dv.asassn_period>=20].groupby(['set','route']).right_up_to_two.agg(['size','sum']))
P=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet'); J=P[(P.answer=='joint')&(P.p_two>=.97-1e-9)]; print('cap p_right low',J.sort_values('p_right')[['source_id','period','p_two','p_right','one_dip_a_cycle']].head(8).to_string(),(J.p_right<.8).sum(),(J.p_right<.85).sum()); print(J.p_right.quantile([.05,.25,.5,.75]).tolist())
X=pd.read_parquet(R+'run-test3.parquet'); print(list(X.columns))
rr=[]
for n in ('test3','tess3','agree3','css3'):
    X=pd.read_parquet(R+f'run-{n}.parquet'); X['set']=n; rr.append(X)
X=pd.concat(rr); w=T[(T.route=='witness')&T.set.isin(['test3','tess3','agree3','css3'])&((T.set!='css3')|(T.g_mag<16))]; c=[k for k in X.columns if 'ratio' in k.lower() or k.startswith('w_') or 'gaia' in k.lower()]; print('candidates',c)
m=w.merge(X[['set','source_id']+c],on=['set','source_id'],how='left')
for k in c:
    if m[k].dtype.kind=='f': print(k,m[k].describe().round(3).to_dict(),'<1.3',(m[k]<1.3).sum(),len(m),(m[k]<1.3).mean(),'right',m[m[k]<1.3].right_up_to_two.sum())
t=pd.read_parquet('runs/sky/table-public.parquet',columns=['p_binary','p_other']); print('first page',len(t),((t.p_binary>.9)&(t.p_other>.5)).sum())
E=P[P.epoch_bjd_tdb.notna()]; print('unseen',E[E.ephemeris=='one dip unseen'][['depth','depth_other','one_dip_a_cycle']].isna().sum().to_dict(),(E[E.ephemeris=='one dip unseen'].one_dip_a_cycle==True).sum(),'depth_other empty not one-dip not unseen',(E.depth_other.isna()&(E.one_dip_a_cycle!=True)&(E.ephemeris!='one dip unseen')).sum())
L=pd.read_csv(B+'lists.csv',dtype={'source_id':'int64'}); print('lists dup',L[L.duplicated(keep=False)].to_string())
a=T[T.apart_frozen.fillna('').str.startswith('no')]; print(a.groupby('set').agg(n=('right','size'),said=('p_two_frozen','mean'),found=('right_up_to_two','mean')))
