import pandas as pd, numpy as np
pd.set_option('display.width',250)
T=pd.read_parquet('runs/sky/step3/public.parquet'); T=T[T.answer.isin(['witness','joint'])&(T.p_two>.9)&(T.n_gaia>0)&T.epoch_bjd_tdb.notna()]
print(len(T)); p=T.sample(8,random_state=2296).sort_values('period'); p['ratio']=p.period/p.gaia_period
print(p[['source_id','g_mag','dec','gaia_period','period','ratio','p_two','answer','asassn_agrees','ephemeris','other_phase','depth','depth_other','one_dip_a_cycle','test_set']].to_string(index=False))
