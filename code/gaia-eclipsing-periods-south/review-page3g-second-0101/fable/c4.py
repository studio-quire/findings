import pandas as pd, numpy as np, os
os.chdir('runs/sky')
T=pd.read_parquet('step3g/table.parquet'); ans=T.answer.fillna(False).astype(bool); h=T[ans&(T.p_two>.9)]
south=h.dec< -28; north=h.dec>=-28; nopos=h.dec.isna()
fn=north&(h.g_mag.round(2)>=19.5) if False else north&(h.g_mag>=19.5)
print('hi', len(h), 'south in plane', int((south&(h.b.abs()<10)).sum()), 'south off', int((south&(h.b.abs()>=10)).sum()), 'north', int(north.sum()), 'nopos', int(nopos.sum()))
print(T.groupby('part' if 'part' in T else 'sky').size())
print(h.groupby('part').size() if 'part' in h else '')
print(h.groupby('part').apply(lambda d: pd.Series(dict(n=len(d), inplane=(d.b.abs()<10).sum()))))
# 3a stability: second look at 'run 0 is the published period'
