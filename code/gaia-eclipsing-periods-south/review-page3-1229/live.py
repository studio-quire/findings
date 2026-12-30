import numpy as np, pandas as pd
from scipy.stats import beta
S='runs/sky/step3/'
T=pd.read_parquet(S+'public.parquet'); A=T[T.answer.isin(['witness','joint'])]
n=A[A.test_set.isna()]; print('table non-test: witness share', (n.answer=='witness').mean(), '| witness gaia_ratio<1.3', (A[A.answer=='witness'].gaia_ratio<1.3).mean(), '| >40 d over .9:', ((A.period>40)&(A.p_two>.9)).sum())
Z=pd.concat([pd.read_parquet(S+f'scored-{x}.parquet') for x in ('test3-tess3','agree3','css3')]); Z=Z[(Z.set!='css3')|(Z.g_mag<16)]
print('tests outside bulge: answers', len(Z), 'witness share', (Z.route=='witness').mean(), '| excluding <200 joint', (Z[~((Z.route=='joint')&(Z.nz<200))].route=='witness').mean())
w=Z[Z.route=='witness']; m=w[w.ratio<1.3]; print('witness ratio<1.3 share', (w.ratio<1.3).mean(), 'right raw', int(m.two.sum()), len(m))
print('CP 8/17', beta.ppf(.025,8,10), beta.ppf(.975,9,9))
j=A[A.answer=='joint']; print('other err empty among answers', (A.epoch_other_bjd_tdb.notna()&A.epoch_other_error.isna()).sum())
