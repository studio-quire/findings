import numpy as np, pandas as pd
S='runs/sky/step3/'
def load(n):
    a=pd.read_parquet(S+f'scored-{n}.parquet'); return a
Z=pd.concat([load(n) for n in ('test3-tess3','agree3','css3','bulge3')],ignore_index=True)
Z['theirs']=Z.theirs.fillna(False).astype(bool)
w=Z[(Z.route=='witness')&((Z.set!='css3')|(Z.g_mag<16))]
for nm,x in (('judged',w[w.set.isin(['test3','tess3'])]),('four outside bulge',w[w.set!='bulge3']),('all five',w)):
    for col in ('period','ztf_period'):
        for lim in (20,40): 
            y=x[x[col]>=lim]; print(nm,col,'>=',lim,len(y),'right raw',int(y.two.sum()),'excused',int(y.theirs.sum()), y.groupby('set').size().to_dict())
t3=w[w.set=='test3']; k=t3[~t3.theirs]; print('test3 witness kept: said',k.p_right.mean(),'found',k.right.mean(),int(k.right.sum()),len(k),'| raw said',t3.p_right.mean(),'found',t3.right.mean())
print('known period max among test3/tess3 witness', w[w.set.isin(['test3','tess3'])].known.max(), 'test: answers period>40 anywhere', (Z[Z.set!='bulge3'].period>40).sum())
