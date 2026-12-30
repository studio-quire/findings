"""Catalogue columns and id lists only: no light curve is opened."""
import pandas as pd, numpy as np, glob, os
S='runs/sky/step3/'; ids={}
for n in ['test3','bulge3','tess3','agree3','css3','solve3a','dev_disk','dev_tess','dev_bulge','dev_bright']:
    ids[n]={int(l) for l in open(S+n+'.ids') if l.strip()}
    K=pd.read_parquet(S+n+'.parquet'); print(n,len(ids[n]),len(K),'dup ids',int(K.source_id.duplicated().sum()),[c for c in K.columns if c in('truth','ogle_period','tess_period','css_period','ogle_id','g_mag','ra','dec')], 'G<12.5:',int((K.g_mag<12.5).sum()),'G<10:',int((K.g_mag<10).sum()),'G<16:',int((K.g_mag<16).sum()))
    if n=='agree3': print('   truth',K.truth.value_counts().to_dict())
names=list(ids)
for i,a in enumerate(names):
    for b in names[i+1:]:
        k=len(ids[a]&ids[b])
        if k: print('overlap',a,b,k)
for f in glob.glob('runs/sky/lc/*/missing.txt'):
    m={int(x) for x in open(f).read().split() if x.strip().isdigit()}; print(f,len(m),{n:len(m&v) for n,v in ids.items() if len(m&v)})
done=set()
for f in glob.glob('runs/sky/lc/*/done.txt'): done|={int(x) for x in open(f).read().split() if x.strip().isdigit()}
u='runs/sky/asassn/v3/unmatched.txt'
if os.path.exists(u):
    m={int(l.split()[0]) for l in open(u)}; print('unmatched',len(m),{n:len(m&v) for n,v in ids.items() if len(m&v)})
have={os.path.basename(f)[:-5] for f in glob.glob('runs/sky/asassn/v3/*.json')}; print('json records on disk',len(have),{n:sum(str(i) in have for i in v) for n,v in ids.items()})
T=pd.read_parquet('runs/sky/table-public.parquet',columns=['source_id','ra','dec'])
for n in ['test3','tess3','agree3','css3','solve3a']:
    k=T[T.source_id.isin(ids[n])]; print(n,'no position',int(k.ra.isna().sum()),'not in table',len(ids[n])-len(k))
