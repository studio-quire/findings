import pandas as pd,numpy as np
from scipy.stats import beta
R='runs/sky/step3/'
def load(ns): return pd.concat([pd.read_parquet(R+f'scored-{n}.parquet') for n in ns],ignore_index=True)
F=load(['test3-tess3','agree3','css3','bulge3']); F=F[(F.set!='css3')|(F.g_mag<16)]; D=load(['dev_disk-dev_tess-dev_bulge-dev_bright'])
E=pd.concat([pd.read_parquet(R+f'ephem-{n}.parquet') for n in('test3','tess3','agree3','css3','bulge3','dev_disk','dev_tess','dev_bulge','dev_bright')]).drop_duplicates('source_id')[['source_id','e_gap']]
for lab,X in(('tests',F),('dev',D)):
  X=X.merge(E,on='source_id',how='left'); s=np.minimum(X.e_gap,1-X.e_gap); X['one']=(s<.05)|(s<2*(X.sigma1+X.sigma2)); X=X[(X.route=='witness')|(X.nz>=200)]
  print(lab,X.groupby(['route','one']).agg(n=('two','size'),two=('two','sum'),right=('right','sum'),said=('p_right','mean')).to_string()); print(X[X.one].groupby(['set','route']).agg(n=('two','size'),two=('two','sum'),right=('right','sum'),said=('p_right','mean')).to_string())
  Y=X[X.one&~X.set.str.contains('bulge')&(X.route=='witness')]; k,n=int(Y.right.sum()),len(Y); print(' outside bulge witness one-dip exactly right',k,'of',n,beta.ppf([.025,.975],[k,k+1],[n-k+1,n-k]),'answer half the truth:',(abs(Y.period/Y.known-.5)<.002).sum())
  Z=X[(X.route=='witness')&~X.set.str.contains('bulge')]; print(' witness ratio<1.3 raw',(Z.ratio<1.3).sum(),Z[Z.ratio<1.3].two.sum(),' <1.2',(Z.ratio<1.2).sum(),Z[Z.ratio<1.2].two.sum())
t=pd.read_parquet(R+'public.parquet'); a=t[t.answer!='set apart']; o=a[a.one_dip_a_cycle==True]; print('table one-dip p_right by route'); print(o.groupby('answer').p_right.describe().round(3).to_string())
w=F[(F.route=='witness')&(F.set=='test3')]; print('test3 witness right raw',w.right.sum(),len(w),w.right.mean(),'excused out',w[~w.theirs].right.mean(),len(w[~w.theirs]))
