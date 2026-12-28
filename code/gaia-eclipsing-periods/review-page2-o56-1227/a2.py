import pandas as pd, numpy as np, json, sys
sys.path.insert(0,'../../sky')
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
from step2_run import odds
O=json.load(open('step2/odds-test.json')); print(O, json.load(open('step2/odds.json')))
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])].copy()
S={k:pd.read_parquet(f'step2/scored-{k}.parquet') for k in ('test','outside-tess-css','agree')}
def wil(k,n):
    z=1.96;p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return f'{c-h:.2f}-{c+h:.2f}'
for k,D in S.items():
    D['q'],D['qr']=odds(D,O); C=D[~D.theirs]; J=C[C.route=='joint']; print('\n==',k,'joint',len(J),'ztf search',J.ztf_period.notna().sum())
    for nm,s in (('all',J),('with ZTF search',J[J.ztf_period.notna()]),('without',J[J.ztf_period.isna()])):
        g=s.groupby(pd.cut(s.q,[0,.25,.5,.75,.9,.9699,1]),observed=True).agg(n=('two','size'),said=('q','mean'),k=('two','sum'));g['found']=g.k/g.n;g['ci']=[wil(a,b) for a,b in zip(g.k,g.n)];print(nm);print(g.round(3).to_string())
        b=s[s.q<.9699]; print('  below cap',len(b),b.q.mean().round(3),b.two.sum(),round(b.two.mean(),3),wil(b.two.sum(),len(b)))
    W=C[C.route=='witness'];print('witness raw/excused',D[D.route=='witness'].two.agg(['size','sum']).tolist(),W.two.agg(['size','sum']).tolist(), 'over .9 all', C[C.q>.9].two.agg(['size','mean']).tolist(), C[C.q>.9].q.mean())
J=A[A.answer=='joint'];b=J[J.p_two<.9699]
print('table joint below cap',len(b),'sum said',b.p_two.sum(),'w/ ztf search',b.ztf_period.notna().sum(),b[b.ztf_period.notna()].p_two.mean(),'dist',np.histogram(b[b.ztf_period.notna()].p_two,[0,.25,.5,.75,.9,.97])[0])
print('joint in sure by cap', (J.p_two>.9).sum(), ((J.p_two>.9)&(J.p_two<.9699)).sum())
a=A[(A.answer=='witness')]; print('witness rival>1',(a.gaia_rival>1).sum(),(a.gaia_rival>1).mean())
# anomalies
print('\nephem anomalies')
span=(A.epoch_bjd_tdb<2456800)|(A.epoch_bjd_tdb>2461100)
print('epoch outside 2014.4-2026:',span.sum(),A[span].ephemeris.value_counts().to_dict());print(A[span][['source_id','answer','period','period_error','p_two','epoch_bjd_tdb','epoch_error','epoch_period_corr','ephemeris','n_ztf']].to_string())
for c in('depth','depth_other'): print(c,'<0',(A[c]<0).sum(),A[A[c]<0].ephemeris.value_counts().to_dict(),A[A[c]<0].answer.value_counts().to_dict(), 'depth 3sig neg?')
print('depth<.02',(A.depth<.02).sum(),'depth_other>depth',(A.depth_other>A.depth).sum())
f=np.minimum(A.other_phase,1-A.other_phase); 
for x in (.005,.02,.05): print('other eclipse within',x,(f<x).sum(),((f<x)&(A.answer=='witness')).sum(), ((f<x)&(A.p_two>.9)).sum())
print('other error missing', A.epoch_other_error.isna().groupby(A.ephemeris).sum().to_dict(),'depth_other missing',A.depth_other.isna().groupby(A.ephemeris).sum().to_dict())
print('depths_alike',A.depths_alike.value_counts(dropna=False).to_dict())
print('period err > .1 cyc/yr? P rel err big', (A.period_error/A.period>1e-3).sum())
print('eph by route',pd.crosstab(A.ephemeris,A.answer))
print('period >60',(A.period>60).sum(),'witness>20',((A.answer=='witness')&(A.period>20)).sum(), ((A.period>60)&(A.p_two>.9)).sum())
