import pandas as pd, numpy as np
v=pd.read_parquet('runs/sky/step3/public-v2.parquet'); f=v[v.part=='3a-flux']
u=f[(f.n_asassn>0)&(f.n_asassn<60)]; print('searched <60:',u[['source_id','n_asassn','answer','apart']].to_string())
r=f[f['apart'].isin(['no answer','no ASAS-SN answer'])]; print(pd.crosstab(r['apart'],[r.n_asassn.fillna(0)==0,r.n_asassn.fillna(0)<60]))
a=f[f.answer!='set apart']; print('answered <1000:',(a.n_asassn<1000).sum(),'<500',(a.n_asassn<500).sum(),'<200',(a.n_asassn<200).sum(), 'joint <1000',((a.n_asassn<1000)&(a.answer=='joint')).sum())
A=v[(v.part=='3a')&(v.answer=='witness')]; print('3a after-rule',((A.blend_excess>1.5)&(A.gaia_corr<.5)).sum(),len(A))
for s in ('dev_disk_f','north3f_dev','dev_bulge_f','dev_css_f','dev_out_f','test3f','north3f'): print(s,len(pd.read_parquet(f'runs/sky/step3f/{s}.parquet')),end='; ')
c=pd.read_csv('runs/sky/checks-1230/v1run/v2.csv.gz'); print('\ncsv',c.shape,v.shape,(c.source_id.values==v.sort_values('source_id').source_id.values).all(),np.nanmax(np.abs(c.set_index('source_id').epoch_error-v.set_index('source_id').epoch_error)))
o=pd.read_csv('runs/sky/checks-1230/v1run/data/errors-test.csv',dtype=str); print('3a errors ids',o.source_id.head(2).tolist() if 'source_id' in o else o.columns.tolist())
e=pd.read_csv('sky/review-page3f-1230-input/errors-test3f.csv'); t=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',usecols=['source_id','ogle_id','set']); m=e[e.source_id.notna()].merge(t[t['set']=='test3f'],on='ogle_id'); print('errors csv ids equal to true',(m.source_id_x.astype('int64')==m.source_id_y).sum(),'of',len(m))
T=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',usecols=['set','own_sn']); print(T.groupby('set').own_sn.quantile([.05,.5,.95]).unstack())
import glob
for k in ('atlas','asassn','ztf'): print(k,sum(len(pd.read_csv(x,sep='\t')) for x in glob.glob(f'runs/sky/step3f/others/solve3f-{k}-*.tsv')))
print('witness gt20',((a.answer=='witness')&(a.period>20)).sum(),((a.answer=='witness')&(a.period>40)).sum(),'crowd>90 witness',((a.answer=='witness')&(a.crowding>90)).sum(),((a.answer=='witness')&(a.crowding>80)).sum())
