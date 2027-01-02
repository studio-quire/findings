"""Second look at draft 2: marker and set checks (catalogue columns and file names only), and whether the saved shape odds
are what the code gives. Opus 5.6, 2026-12-31."""
import sys,os; sys.path.insert(0,os.path.abspath('sky'))
import numpy as np,pandas as pd, step3g_shape as S, step3g_odds as Q
F={k:pd.read_parquet(f'step3g/fresh_{k}.parquet') for k in ('disk','clouds','bulge')}
for k,d in F.items(): print(k,len(d),'|b|<10',(np.abs(Q.lat(d.ra,d.dec))<10).mean().round(3),'G',d.g_mag.median(),'ogle readings on disk',np.mean([os.path.exists(f'ogle_lc/{i}.npy') or os.path.exists(f'ogle_lc3/{i}.npy') for i in d.ogle_id]).round(3),'ids match',set(d.source_id)=={int(l) for l in open(f'step3g/fresh_{k}.ids')},'stale gaia rows',os.path.exists(f'step3/gaia-fresh_{k}.parquet'))
al=pd.concat(F.values()); print('unique',al.source_id.is_unique,'order same',set(al.source_id)=={int(l) for l in open('step3g/fresh_order.ids')},'marker',os.path.exists('step3g/ogle-fresh.txt'),os.path.exists('step3g/fresh-inputs.txt'))
Pall,Pa=S.pools(); P=Pall[~Pall.theirs].reset_index(drop=True); O=S.refit(*S.all_rows(S.development(),P,Pa),Q.load('step3g/odds.json')); J=Q.load('step3g/odds-shape.json')
print('odds-shape.json reproduces:',max(np.abs(np.subtract(O['f'],J['f'])).max(),np.abs(np.subtract(O['h'],J['h'])).max(),abs(O['a']-J['a'])))
T=pd.read_parquet('step3g/target.parquet'); b=np.abs(Q.lat(T.ra,T.dec)); m=T['part'].astype(str)
print(pd.crosstab(m,np.where(np.isnan(b),'no position',np.where(b<10,'plane','off'))))
