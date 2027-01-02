"""Opus 5.6: follow-ups: what part 5's rows hold for the 714, the northern 49, readings, development's sky, support."""
import os,numpy as np,pandas as pd
t=pd.read_parquet('step3/public-v3.parquet'); g=t[t.part=='gaia alone']; v2=pd.read_parquet('step3/public-v2.parquet'); T=pd.read_parquet('step3g/table.parquet')
for c in ('crowding','blend_excess','n_asassn'):
    z=g[g[c].notna()]; print(c,len(z),'all among the 714:',z.set_apart_before.notna().all(),'equal to v2',np.allclose(z[c],v2.set_index('source_id')[c].reindex(z.source_id)))
print(T.part.value_counts().to_dict()); print(T[T.part.isin(['north, in reach','bright north'])].groupby('part').agg(n=('dec','size'),g0=('g_mag','min'),g1=('g_mag','max'),d0=('dec','min')))
i=T[T.part=='north, in reach'][['g_mag','dec','answer','p_two']]; print(i.to_string())
x=T[T.apart.str.startswith('no period')]; print('none ng',sorted(x.ng.astype(int).tolist()),'answers min ng',T[T.answer].ng.min(), 'searched under 40',(T[~T.index.isin(x.index)].ng<40).sum(),'under 15',(T[~T.index.isin(x.index)].ng<15).sum())
h=g[g.set_apart_before.fillna('').str.contains('heavy blend')&(g.p_two>=.9)]; print(h[['g_mag','p_two','blend_excess','crowding','set_apart_before']].to_string())
print('the 714: answers',(g.set_apart_before.notna()&g.answer.eq('gaia alone')).sum(),'offered',(g.set_apart_before.notna()&(g.p_two>=.9)).sum(),'blend_excess>1.5 offered',((g.blend_excess>1.5)&(g.p_two>=.9)).sum())
# the earlier joint answers set apart as not ASAS-SN's period: no earlier period, so a user sees one now
for f in ('dev-rows-shape','dev-rows'):
    d=pd.read_parquet(f'step3g/{f}.parquet'); print(f,[c for c in d if c in('dec','b','set','fit','sky')],len(d)); 
    if 'dec' in d: print('  dec min',d.dec.min(),'fit',d[d.fit].dec.min() if 'fit' in d else '')
    if 'set' in d: print(d.groupby('set').size().to_dict())
# support, without and with, by band and sky incl. said
d=pd.read_csv('step3g/tests3g.csv',low_memory=False); A=d[d.answer.astype(bool)&(d.theirs!=True)].copy(); A['two']=A.two.astype(float); A['s']=(A.half+A.double)>1e-3
for tn in ('fresh','the test'):
    for lo,hi in ((0,.05),(.05,.15),(.15,.3),(.3,.5),(.5,.7),(.7,.9),(.9,1)):
        print(tn,lo,hi,' | '.join(f"{'s' if k else 'no'} {x.two.mean():.3f} of {len(x)} said {x.p_two.mean():.3f}" for k,x in A[(A.test==tn)&(A.p_two>=lo)&(A.p_two<hi)].groupby('s')))
