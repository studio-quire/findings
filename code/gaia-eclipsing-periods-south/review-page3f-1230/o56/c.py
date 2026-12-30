import pandas as pd, numpy as np
from scipy.optimize import minimize
d=pd.read_parquet('sky/review-page3f-1230/o56/times.parquet').dropna(subset=['z']); d['P']=d.P.astype(float); d['Pm']=d.P*1440
d=d[np.isfinite(d.og)]; sh=d.pp**2/d.mine**2; yrs=(d.cycles.astype(float).abs()*d.P/365.25)
def L(lab,x,s=None):
    z=x.dt/(s if s is not None else np.sqrt(x.mine**2+x.og**2)); print(f'{lab:30s} n={len(x)} med {z.median():.2f} 90% {z.quantile(.9):.2f} in2 {(z<2).mean():.2f} in3 {(z<3).mean():.2f}')
for lo,hi in ((.7,.8),(.8,.9),(.9,.97),(.97,1.01)): x=d[(sh>=lo)&(sh<hi)]; L(f'share {lo}-{hi} dt {x.dt.median():.1f} P {x.P.median():.1f} yrs {yrs[x.index].median():.1f}',x)
for lo,hi in ((0,.5),(.5,1),(1,2),(2,3),(3,5),(5,12)): x=d[(yrs>=lo)&(yrs<hi)]; L(f'carried {lo}-{hi} y',x)
q=d.dt/d.Pm; print('dt in cycles: median',q.median(),'90%',q.quantile(.9))
# robust: Student-ish via median and also core likelihood trimmed; choose the scale giving median .674
from scipy.optimize import brentq
base=d.ep**2+d.pp**2+d.og**2
med=lambda v:(d.dt/np.sqrt(v)).median()-.674
j=brentq(lambda j:med(base+(j*d.Pm)**2),0,.02); m=brentq(lambda j:med(base+j**2),0,60); f=brentq(lambda f:med((f*d.ep)**2+d.pp**2+d.og**2),.5,9); a=1.06/.674
print('phase jitter',j,'cycles; minutes jitter',m,'; epoch factor alone',f)
V=dict(asis=base,all_x157=base*a*a,phase=base+(j*d.Pm)**2,minutes=base+m*m,epochx=(f*d.ep)**2+d.pp**2+d.og**2)
for k,v in V.items():
    s=np.sqrt(v); L(k,d,s); print('    by set med/90%:',{g:(round((x.dt/s[x.index]).median(),2),round((x.dt/s[x.index]).quantile(.9),2)) for g,x in d.groupby('set')},'by P quartile:',[(round((x.dt/s[x.index]).median(),2),round((x.dt/s[x.index]).quantile(.9),2)) for _,x in d.groupby(pd.qcut(d.P,4),observed=True)])
    # to 2028 on the table
t=pd.read_parquet('runs/sky/step3/public-v2.parquet'); t=t[(t.part=='3a-flux')&(t.ephemeris=='ok')]
n=np.round((2461771.5-t.epoch_bjd_tdb)/t.period).abs(); e=t.epoch_error*1440; p=n*t.period_error*1440; P=t.period*1440
for k,v in dict(asis=e**2+p**2,phase=e**2+p**2+(j*P)**2,minutes=e**2+p**2+m*m,epochx=(f*e)**2+p**2,x157=(e**2+p**2)*a*a).items(): s=np.sqrt(v); print('to end 2027',k,round(s.median(),1),round(s.quantile(.9),1),'| at the epoch',k,round(np.sqrt(v-p**2).median() if k!='x157' else e.median()*a,1))
rng=np.random.default_rng(1); z=d.z.values; b=[rng.choice(z,len(z)) for _ in range(2000)]; print('pooled 90% point CI',np.quantile([np.quantile(x,.9) for x in b],[.025,.975]),'median CI',np.quantile([np.median(x) for x in b],[.025,.975]))
print('period z when |pp| dominates; z_P by set',d.groupby('set').z_P.apply(lambda x:(round(x.astype(float).abs().median(),2),round(x.astype(float).abs().quantile(.9),2))).to_dict())
print('signed z medians',d.groupby('set').z_T.apply(lambda x:round(x.astype(float).median(),2)).to_dict(), 'dt medians',d.groupby('set').dt_min.apply(lambda x:round(x.astype(float).median(),2)).to_dict())
mx=d[d['set']!='test3f'].z; from scipy.stats import mannwhitneyu; print('test vs others',mannwhitneyu(d[d['set']=='test3f'].z,mx))
# ASAS halves: how much of the carried variance is the period part (k,a)
E=[]
for s in ('dev_disk_f','north3f_dev','dev_bulge_f','dev_css_f','dev_out_f'): E.append(pd.read_parquet(f'runs/sky/step3f/ephem-{s}.parquet'))
h=pd.concat(E).dropna(subset=['h1_F','h2_F','h1_T','h2_T']); k,a0=1.062,3.05e-3; PA=1/h.h1_F; nn=np.round((h.h2_T-h.h1_T)/PA); sF=np.sqrt((k*h.h1_sF)**2+(a0/h.h1_span)**2); pv=(nn*sF*PA**2)**2; tv=(k*h.h1_sT)**2+(k*h.h2_sT)**2; print('halves carry: period share of variance median',(pv/(pv+tv)).median())
