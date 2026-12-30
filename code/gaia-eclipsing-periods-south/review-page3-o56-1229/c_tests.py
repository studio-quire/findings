import pandas as pd,numpy as np
from scipy.stats import beta
R='runs/sky/step3/'
F=pd.concat([pd.read_parquet(R+f'scored-{n}.parquet').assign(src=n) for n in('test3-tess3','agree3','css3','bulge3')],ignore_index=True)
print(F.columns.tolist())
F=F[(F.set!='css3')|(F.g_mag<16)]
r=F.period/F.known
# own scoring: phase drift < 1/4 cycle over 1900 d
def m(P,K): return abs(1/P-1/K)*1900<.25+1900*5e-7/K**2*0
F['my2']=m(F.period,F.known)|m(F.period,2*F.known)|m(F.period,F.known/2)
F['my1']=m(F.period,F.known)
print(F.groupby(['set','route']).agg(n=('my2','size'),my2=('my2','sum'),my1=('my1','sum'),two=('two','sum')).to_string())
o=F[F.set!='bulge3']; w=o[o.route=='witness']; print('outside bulge witness',len(w),w.my2.sum())
print('crowd>50',(w.crowd>50).sum(),w.my2[w.crowd>50].sum(),'crowding incl bulge',(F[(F.route=='witness')].crowd>50).sum())
print('CI',beta.ppf([.025,.975],[491,492],[9,8]))
z=w.ztf_period>=20; print('>20d',z.sum(),w.my2[z].sum(),'>40 (asassn)',(w.ztf_period>40).sum(),(w.period>40).sum(),'<1',(w.period<1).sum(), 'set',w[w.period<1].set.value_counts().to_dict())
print('G range witness',w.g_mag.min(),w.g_mag.max(),'by G<9',(w.g_mag<9).sum())
ra,de=np.radians(w.ra),np.radians(w.dec) if 'ra' in w else (None,None)
