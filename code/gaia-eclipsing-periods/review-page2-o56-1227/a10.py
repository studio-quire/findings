import pandas as pd,numpy as np
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])];S=A[A.p_two>.9];x=lambda D:np.minimum(D.other_phase,1-D.other_phase)<.05
print('sure:',S.ephemeris.value_counts().to_dict(),'joint in sure by flag',S[S.answer=='joint'].ephemeris.value_counts().to_dict())
print('near-1d joint: list'); z=A[(A.answer=='joint')&A.ztf_period.notna()&(np.abs(A.period-1)<.003)];print(z[['source_id','period','ztf_period','p_two','gaia_says','gap_ztf','gap_both','depth','depth_other']].round(4).to_string())
e=(A.epoch_bjd_tdb<2456800)|(A.epoch_bjd_tdb>2461100);print('epoch far, ok or one dip:',A[e].ephemeris.value_counts().to_dict(),'min max yr',(A.epoch_bjd_tdb.min()-2451545)/365.25+2000,(A.epoch_bjd_tdb.max()-2451545)/365.25+2000)
c=(2461771.5-A.epoch_bjd_tdb)/A.period;q=np.hypot(A.epoch_error,c*A.period_error)*1440
for w,g in (('witness',A.answer=='witness'),('joint',A.answer=='joint')):print(w,'minutes at 2027.98 .5 .9',q[g].quantile([.5,.9]).round(0).tolist())
print('JD 2461771.5 =',(2461771.5-2451545)/365.25+2000)
