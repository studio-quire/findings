"""Folds of named test stars: ASAS-SN (binned by visit), Gaia, OGLE I (if any), at found and listed periods, same t0."""
import sys, os
sys.path.insert(0, os.path.abspath('sky')); OUT=os.path.abspath('sky/review-step3tests-1228/o56')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np, pandas as pd
A=pd.read_parquet(OUT+'/all.parquet'); os.chdir('runs/sky')
from asassn_read import read
from step3_run import gaia_for
name=sys.argv[1]; ids=[int(x) for x in sys.argv[2].split(',')]; extra=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
G,_=gaia_for(ids); K=pd.concat([pd.read_parquet(f'step3/{n}.parquet') for n in ('test3','bulge3','agree3')]).drop_duplicates('source_id').set_index('source_id')
f,ax=plt.subplots(len(ids),6,figsize=(24,2.7*len(ids)),squeeze=False)
def pan(a,t,y,c,P,t0,ti):
    ph=((t-t0)/P+.25)%1; a.scatter(ph,y,s=4,c=c,alpha=.45,lw=0); b=(ph*60).astype(int)
    if len(y)>250: a.plot((np.arange(60)+.5)/60,[np.median(y[b==i]) if (b==i).sum()>2 else np.nan for i in range(60)],'k-',lw=1)
    if len(y): l=np.nanpercentile(y,[.5,99.7]); a.set_ylim(l[1]+.04,l[0]-.04)
    a.set_title(ti,fontsize=8); a.tick_params(labelsize=6)
for r,(i,row) in enumerate(zip(ids,ax)):
    d=A[A.source_id==i].iloc[0]; z=read(f'asassn/v3/{i}.csv')[0]; g=G[i]
    z=z[z[:,2]<.3]
    o=None; oid=K.ogle_id.get(i) if i in K.index else None
    if isinstance(oid,str) and os.path.exists(f'ogle_lc/{oid}.npy'):
        o=np.load(f'ogle_lc/{oid}.npy')[:,:3]; o[:,0]+=2450000 if o[0,0]<1e5 else 0
    Ks=extra[r] if extra else d.known
    for k,(P,l) in enumerate(((d.period,'found'),(Ks,'listed' if not extra else 'alt'))):
        pan(row[k],z[:,0]-2455197.5,z[:,1],plt.get_cmap('tab10')(z[:,3].astype(int)%10),P,d.t0,f"{i} {d['set']} {d.route} {l} {P:.4f} ASAS-SN alone {d.ztf_period:.4f}")
        pan(row[2+k],g[:,0],g[:,1],np.array(['tab:gray','tab:blue','tab:red'])[g[:,3].astype(int)],P,d.t0,f"Gaia {l} x{d.period/d.known:.4f} exc {d.a_excess:.2f} crowd {d.crowd}")
        if o is not None: pan(row[4+k],o[:,0]-2455197.5,o[:,1]-np.median(o[:,1]),'k',P,d.t0,f"OGLE {l} n{len(o)}")
plt.tight_layout(); plt.savefig(f'{OUT}/fold-{name}.png',dpi=60); print(name)
