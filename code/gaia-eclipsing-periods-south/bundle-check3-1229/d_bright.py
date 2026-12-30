"""Bundle check, part 4: under G 9; asassn_v3.py as published. Claude Opus 5.6"""
import pandas as pd
T=pd.read_csv('findings/code/gaia-eclipsing-periods-south/data/tests.csv',low_memory=False); P=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet')
print('table G<9',P[P.g_mag<9].answer.value_counts().to_dict()); print(P[(P.g_mag<9)&(P.answer=='joint')][['source_id','g_mag','n_asassn','p_two','asassn_agrees']].to_string())
b=T[(T.g_mag<9)&(T.route=='joint')]; print(b.groupby(['set','answer_3a_frozen','answer_3a']).right_up_to_two.agg(['size','sum'])); print(b[b.answer_3a_frozen][['set','source_id','g_mag','n_asassn','period','their_period','p_two_frozen','right_up_to_two','right','answer_3a']].to_string())
w=T[(T.g_mag<9)&(T.route=='witness')]; print('witness <9',w.groupby('set').right_up_to_two.agg(['size','sum']))
D=T[T.test=='development']; print('dev south of -28:',D[D.dec<-28].groupby('set').size().to_dict(),'of',D.groupby('set').size().to_dict())
O=T[T.set.isin(['test3','tess3','agree3','css3'])]; print('bright test witness',O[(O.g_mag<12.5)&(O.route=='witness')].groupby('set').right_up_to_two.agg(['size','sum']))
import numpy as np
try:
    S=set(pd.concat([pd.read_parquet(f'runs/sky/step2/{n}.parquet',columns=['source_id']) for n in ('known','test','outside','tess','css','agree')]).source_id); print('dev stars in step 2 sets',D.groupby('set').source_id.apply(lambda s:s.isin(S).sum()).to_dict())
except Exception as e: print(e)
