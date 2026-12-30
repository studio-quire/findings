# the eclipse times against OGLE-IV, from the per-star files: what the stated error (mine alone) needs, and which part of it is short
import pandas as pd, numpy as np, json
M=json.load(open(R+'ephem-errors.json')); k,a=M['k'],M['a']; CL=20/86400
L=[]
for s in ('test3f','dev_disk_f','dev_bulge_f','agree3f','bulge3f'):
    o=pd.read_parquet(R+f'ogle-check-{s}.parquet'); o=o[o.status=='ok'].drop(columns='source_id'); i=pd.read_parquet(R+f'{s}.parquet')[['ogle_id','source_id']]; o=o.merge(i,on='ogle_id')
    e=pd.read_parquet(R+f'ephem-{s}.parquet'); d=o.merge(e[['source_id','e_epoch_error','e_period','e_period_error','e_cycles','e_depth','e_gap','e_span','e_chi']],on='source_id',how='left'); d['set']=s; L.append(d)
d=pd.concat(L,ignore_index=True); assert d.e_epoch_error.notna().all()
d['ep']=np.hypot(k*d.e_epoch_error,CL)*1440; d['pp']=(d.cycles*d.P_err).abs()*1440; d['mine']=np.hypot(d.ep.astype(float),d.pp.astype(float)); d['og']=np.sqrt((d.dt_err_min.astype(float)**2-d.mine**2).clip(lower=0)); d['dt']=d.dt_min.astype(float).abs(); d['z']=d.z_T.astype(float).abs()
def line(lab,x):
    r=x.dt/x.mine; print(f"{lab:22s} n={len(x)} |z| med {x.z.median():.2f} 90% {x.z.quantile(.9):.2f} in2 {(x.z<2).mean():.2f} in3 {(x.z<3).mean():.2f} | dt/mine alone med {r.median():.2f} 90% {r.quantile(.9):.2f} in2 {(r<2).mean():.2f} in3 {(r<3).mean():.2f} in4.5 {(r<4.5).mean():.2f} | min: ep {x.ep.median():.1f} pp {x.pp.median():.1f} og {x.og.median():.1f} dt {x.dt.median():.1f}")
for s in d['set'].unique(): line(s,d[d['set']==s])
line('all',d); line('all but test',d[d['set']!='test3f'])
nb=d[d['set'].isin(['test3f','dev_disk_f','agree3f'])]; line('disk sets',nb); line('bulge sets',d[~d.index.isin(nb.index)])
sh=d.pp**2/d.mine**2
for lo,hi in ((0,.1),(.1,.3),(.3,.5),(.5,.7),(.7,1.01)): line(f'period share {lo}-{hi}',d[(sh>=lo)&(sh<hi)])
for q in ('ep','og','P','e_depth','e_chi','g_mag'):
    b=pd.qcut(d[q].astype(float),4)
    for g,x in d.groupby(b,observed=True): line(f'{q} {g}',x)
for g,x in d.groupby('tail'): line(g,x)
# scale only my epoch part by f, or OGLE's too: which f makes median |z| .674 / covers
for f in (1,1.5,1.57,2,2.5,3):
    m=np.sqrt((f*d.ep)**2+d.pp**2+d.og**2); m2=np.sqrt((f*d.ep)**2+d.pp**2+(f*d.og)**2); print(f,'epoch only: med',(d.dt/m).median().round(2),'90%',(d.dt/m).quantile(.9).round(2),'| with OGLE too',(d.dt/m2).median().round(2),(d.dt/m2).quantile(.9).round(2))
for j in (0,2,4,6,8): m=np.sqrt(d.ep**2+d.pp**2+d.og**2+j**2); print('jitter',j,'min',(d.dt/m).median().round(2),(d.dt/m).quantile(.9).round(2))
rng=np.random.default_rng(1); z=d.z.values; print('bootstrap 90% pt of 90% quantile',np.quantile([np.quantile(rng.choice(z,len(z)),.9) for _ in range(2000)],[.025,.975]), 'median', np.quantile([np.median(rng.choice(z,len(z))) for _ in range(2000)],[.025,.975]))
t=d[d['set']=='test3f'].z.values; print('test median 95%',np.quantile([np.median(rng.choice(t,len(t))) for _ in range(4000)],[.025,.975]),'P(median>.85)',np.mean([np.median(rng.choice(t,len(t)))>.85 for _ in range(4000)]))
print('period z 90%',d.z_P.astype(float).abs().quantile(.9),'med',d.z_P.astype(float).abs().median(),'beyond3',(d.z_P.astype(float).abs()>3).mean())
