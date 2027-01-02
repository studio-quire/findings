"""Opus 5.6: does development hold stars south of -28, and which sky is the fresh bulge's for the refit?"""
import os,sys,numpy as np,pandas as pd
sys.path.insert(0,os.path.abspath('sky'))
import step3g_shape as S, step3g_odds as Q
d=pd.read_parquet('step3g/dev-rows-shape.parquet'); print(d.columns.tolist())
z=d[d.dec<-28]; print('dev rows south of -28:',len(z),'of',len(d),'| fit',int(z.fit.sum()),'of',int(d.fit.sum())); print(z.groupby(['sky','fit']).agg(n=('dec','size'),dmin=('dec','min'),dmax=('dec','max'),g=('g_mag','median'),g17=('g_mag',lambda x:(x>=17).sum()),b=('b',lambda x:x.abs().median()),two=('two','mean')).to_string())
print(d.groupby('sky').dec.describe().to_string())
print(z[['dec','b','g_mag','sky','fit','two','run','ra'] if 'run' in d else ['dec','b','g_mag','sky','fit','two']].sort_values('dec').head(30).to_string())
D=S.development(); print('S.development():',[ (len(x), float(x.dec.min()), int((x.dec<-28).sum())) if isinstance(x,pd.DataFrame) and 'dec' in x else type(x) for x in D])
P=S.pools()[0]; e=P[P.set=='pool_edge']; f=pd.read_parquet('step3g/fresh_bulge.parquet'); print('fresh bulge ra/dec',f.ra.quantile([0,.5,1]).tolist(),f.dec.quantile([0,.5,1]).tolist(),'G',f.g_mag.min())
box=(e.ra.between(f.ra.min(),f.ra.max())&e.dec.between(f.dec.min(),f.dec.max())); k=e.ogle_id.str.contains('BLG'); print('edge answers with a bulge id',k.sum(),'in the fresh bulge box',box.sum(),'DR4 wrong with bulge id',(k&~e.agreeing).sum())
d=pd.read_csv('step3g/tests3g.csv',low_memory=False).merge(pd.read_parquet('step3g/pool_edge.parquet')[['source_id','dec']],on='source_id')
x=d[d.answer.astype(bool)&d.ogle_id.str.contains('BLG')&(d.dec<=-28)]; print('edge answers in the bulge lists at -28 or south:',len(x),'DR4 wrong',(~x.agreeing.astype(bool)).sum())
