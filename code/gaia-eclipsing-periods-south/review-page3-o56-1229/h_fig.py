import sys,os; sys.path.insert(0,'sky'); os.chdir('runs/sky')
import numpy as np,pandas as pd, newp as N
from asassn_read import read
from step3_run import gaia_for
T=pd.read_parquet('step3/public.parquet'); T=T[T.answer.isin(['witness','joint'])&(T.p_two>.9)&(T.n_gaia>0)&T.epoch_bjd_tdb.notna()]
p=T.sample(8,random_state=2296).sort_values('period'); G,_=gaia_for(list(p.source_id))
for r in p.itertuples():
  a=N.join(G[r.source_id],read(f'asassn/v3/{r.source_id}.csv')[0]); z=a[:,3]>=10; g=a[:,3]==0
  lo,hi=np.nanpercentile(a[z,1],[1,99.5]); h=hi-lo; b=hi+.15*h; t=lo-.15*h
  ph=((a[:,0]+2455197.5-r.epoch_bjd_tdb)/r.period+.5)%1-.5
  print(r.source_id,r.answer,'P',round(r.period,3),'Gaia',round(r.gaia_period,4),'ratio',round(r.period/r.gaia_period,4),'depths',round(r.depth,2),round(r.depth_other,2),'axis to',round(b,2),'cut below: asassn',(a[z,1]>b).sum(),'gaia',(a[g,1]>b).sum(),'above',(a[:,1][z]<t).sum(),'asassn visits within .02 of deeper',(z&(abs(ph)<.02)).sum(),'n',z.sum())
