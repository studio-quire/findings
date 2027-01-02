import os,numpy as np,pandas as pd
from scipy.stats import beta
d=pd.read_csv('step3g/tests3g.csv',low_memory=False); A=d[d.answer.astype(bool)&(d.theirs!=True)].copy(); A['two']=A.two.astype(float); P=A[A.test=='the test']; F=A[A.test=='fresh']
print('first test, right less expected, in answers')
for s,x in P.groupby('set'):
    t=x[x.p_two_frozen>=.9]; m=x[(x.p_two_frozen>=.422)&(x.p_two_frozen<=.758)]; q=x[x.g_mag>=19.5]
    print(s,*(f'{n}: {y.two.sum()-y.p_two_frozen.sum():+.1f} of {len(y)}' for n,y in (('all',x),('top',t),('said .422-.758',m),('G19.5+',q))))
def lo(k,n): return beta.ppf(.05,k,n-k+1)
print('bounds',[round(lo(*z),3) for z in ((315,319),(105,111),(120,122),(540,552))])
t=F[F.p_two>=.9]; print('top right 540?',t.two.sum(),len(t),'in the two skies but the Clouds',t[t.set!='fresh_clouds'].two.agg(['sum','size']).tolist())
e=P[(P.set=='pool_edge')&P.ogle_id.str.contains('BLG')]; print('edge bulge answers',len(e),'G>=17',(e.g_mag>=17).sum(),'DR4 wrong',(~e.agreeing.astype(bool)).sum())
T=pd.read_parquet('step3g/table.parquet'); g=T[T.answer&(T.p_two>=.9)]; pl=g[(g.b.abs()<10)&(g.part=='south')]
print('offered by the sky whose verdict they rest on: southern plane',len(pl),'; Clouds',len(g[((g.b.abs()>=10)&(g.part=='south'))|g.part.isin(['faint north','no position'])]),'; brighter north',g.part.isin(['bright north','north, in reach']).sum())
m=T[T.answer&(T.p_two>=.15)&(T.p_two<.5)]; print('table answers said .15-.5',len(m),'| <.15',(T.answer&(T.p_two<.15)).sum(),'| .5-.9',(T.answer&(T.p_two>=.5)&(T.p_two<.9)).sum(),'| .15-.5 in the southern plane',((m.b.abs()<10)&(m.part=='south')).sum())
pool=pd.concat([pd.read_parquet(f'step3g/{s}.parquet')[['source_id','p_binary']] for s in ('pool_disk','pool_clouds','pool_edge','fresh_disk','fresh_clouds','fresh_bulge')]); print(pool.p_binary.min(),pool.p_binary.max())
