import numpy as np, pandas as pd
S='runs/sky/step3/'
T=pd.read_parquet(S+'public.parquet'); A=T[T.answer.isin(['witness','joint'])]
print('n_asassn median: all', T.n_asassn.median(), 'with >=60', T[T.n_asassn>=60].n_asassn.median(), 'answers', A.n_asassn.median())
for lo,hi in ((20,40),(40,1e9),(20,1e9)): x=A[(A.period>lo)&(A.period<=hi)]; print(lo,hi,len(x),x.answer.value_counts().to_dict(),'| witness by asassn_period>=20:', ((A.answer=='witness')&(A.asassn_period>=20)).sum())
print('period max', A.period.max(), A.period.min(), '| >60:', (A.period>60).sum())
print('under a day by route', A[A.period<1].answer.value_counts().to_dict())
print('eccentric share among timed', ((A.other_phase-.5).abs()>.02).sum(), A.other_phase.notna().sum(), '| by 0.05:', ((A.other_phase-.5).abs()>.05).sum())
# OGLE test with OGLE's errors unscaled (k=1 on OGLE's side) - sensitivity
O=pd.read_parquet(S+'ogle-check-test3.parquet'); k=2.105; a=1.49e-3
q=lambda z:(len(z), round(np.nanmedian(np.abs(z)),2), round(np.nanmean(np.abs(z)>2)*100,1), round(np.nanmean(np.abs(z)>3)*100,1))
# back out OGLE fit error: Poe^2 = (k*fit)^2 + (a P^2/span)^2
fl=(a*O.P_ogle_data**2/O.span_ogle); fit=np.sqrt(np.clip(O.P_ogle_data_err**2-fl**2,0,None))/k
z1=(O.P_ogle_data-O.P)/np.hypot(O.P_err, np.hypot(fit,fl)); z2=(O.P_ogle_data-O.P)/np.hypot(O.P_err, fit)
print('periods as run', q(O.z_P), '| OGLE k=1 with floor', q(z1), '| OGLE k=1 no floor', q(z2), '| floor share of OGLE var median', np.median(fl**2/O.P_ogle_data_err**2))
G=pd.read_parquet('sky/review-page3-1229/gap.parquet')
print('joint in table below cap that differ: mean p_two', A[(A.answer=='joint')&(A.p_two<.97-1e-9)&~A.asassn_agrees.astype('boolean').fillna(False)].p_two.mean(), 'agree', A[(A.answer=='joint')&(A.p_two<.97-1e-9)&A.asassn_agrees.fillna(False)].p_two.mean())
print('set-apart with asassn_period:', T[T.answer=='set apart'].groupby('apart').asassn_period.apply(lambda s: s.notna().sum()).to_dict())
print('test stars: table rows with test_set and joint', A[A.test_set.notna()].answer.value_counts().to_dict())
