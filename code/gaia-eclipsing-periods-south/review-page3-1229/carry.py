import numpy as np, pandas as pd
T=pd.read_parquet('runs/sky/step3/public.parquet'); A=T[T.answer.isin(['witness','joint'])&T.epoch_bjd_tdb.notna()]
for name,tt in (('2027-01-01',2461406.5),('2027-07-01',2461587.5),('2028-01-01',2461771.5),('2030-01-01',2462502.5)):
    n=(tt-A.epoch_bjd_tdb)/A.period; e=np.hypot(A.epoch_error, n*A.period_error)*1440
    print(name,{a:(round(e[A.answer==a].median(),1),round(e[A.answer==a].quantile(.9),1)) for a in ('witness','joint')})
# what if one uses unrounded? find date giving witness median 14
for tt in np.arange(2460000.5,2462600,50):
    n=(tt-A.epoch_bjd_tdb)/A.period; e=np.hypot(A.epoch_error, n*A.period_error)*1440
    m=e[A.answer=='witness'].median()
    if abs(m-14)<.4: print(tt, round(m,2), round(e[A.answer=='witness'].quantile(.9),1), round(e[A.answer=='joint'].median(),1), round(e[A.answer=='joint'].quantile(.9),1))
x=T[T.epoch_bjd_tdb>2461500]; print(x[['source_id','answer','period','epoch_bjd_tdb','epoch_error','ephemeris','p_two','n_asassn']])
print(T[T.ephemeris.isin(['poor','no dip seen'])][['source_id','answer','period','epoch_bjd_tdb','epoch_error','period_error','ephemeris','p_two']])
