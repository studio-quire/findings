import pandas as pd,numpy as np,datetime as D
t=pd.read_parquet('runs/sky/step3/public.parquet'); a=t[t.ephemeris.isin(['ok','one dip unseen'])]
t2=pd.read_parquet('runs/sky/step2/table.parquet'); a2=t2[t2.ephemeris.isin(['ok','one dip unseen'])]
for lab,d in (('2027-01-01',D.date(2027,1,1)),('2028-01-01',D.date(2028,1,1))):
  jd=(d-D.date(2000,1,1)).days+2451544.5
  for n_,x in (('step3',a),('step2',a2)):
    n=np.round((jd-x.epoch_bjd_tdb)/x.period); e=np.hypot(x.epoch_error,n*x.period_error)*1440
    print(n_,lab,jd,{r:e[x.answer==r].quantile([.5,.9]).round(1).tolist() for r in('witness','joint')})
