import sys, os
sys.path.insert(0, os.path.abspath('sky')); OUT=os.path.abspath('sky/review-step3tests-1228/o56')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np, pandas as pd
A=pd.read_parquet(OUT+'/all.parquet'); os.chdir('runs/sky')
from asassn_read import read
from step3_run import gaia_for
ids=[952062548646693760,1925168925213987968,4930629881808500096,1711780385715815168]; G,_=gaia_for(ids)
f,ax=plt.subplots(4,4,figsize=(20,14))
for row,i in zip(ax,ids):
    d=A[A.source_id==i].iloc[0]; z=read(f'asassn/v3/{i}.csv')[0]; g=G[i]; g=g[g[:,3]==0]
    for k,P in enumerate((d.period,d.known)):
        a=row[k]; a.plot(((z[:,0]-2455197.5-d.t0)/P+.25)%1,z[:,1],'k.',ms=3); a.set_ylim(max(np.percentile(z[:,1],99.9),.1),-.1); a.set_title(f'{i} ASAS {P:.4f}')
        a=row[2+k]; s=a.scatter(((g[:,0]-d.t0)/P+.25)%1,g[:,1],c=g[:,0],s=22,cmap='viridis'); a.set_ylim(max(g[:,1])+.02,-.1); a.set_title(f'Gaia G {P:.4f}')
    lo=g[g[:,1]>.03]; print(i,'found',d.period,'listed',d.known); print(np.c_[lo[:,0],lo[:,1],((lo[:,0]-d.t0)/d.period+.25)%1,((lo[:,0]-d.t0)/d.known+.25)%1].round(3)[:30])
    z0=z[z[:,1]>5*np.median(abs(z[:,1]))+.02]; print(' ASAS low',np.c_[z0[:,0]-2455197.5,z0[:,1],((z0[:,0]-2455197.5-d.t0)/d.period+.25)%1,((z0[:,0]-2455197.5-d.t0)/d.known+.25)%1].round(3)[:25])
plt.tight_layout(); plt.savefig(OUT+'/zoom.png',dpi=60)
