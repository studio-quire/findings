"""Bundle check: rebuild of the second version, edge pool's plane half, stars with no period, 0.01 floor on the fresh stars. Claude Opus 5.6."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
P=print; B='findings/code/gaia-eclipsing-periods-south/'
t=pd.read_parquet('runs/sky/deposit3/gaia-dr4-eclipsing-periods-south.parquet'); v=pd.read_parquet('runs/sky/step3/public-v2.parquet').sort_values('source_id').reset_index(drop=True)
# rebuild v2 as check.py says
g=t[t.set_apart_before.notna()].copy(); s=g.set_apart_before.str.split(': ',n=1,expand=True); g['part']=s[0]; g['apart']=s[1]; g['answer']='set apart'
for c in ('period','p_two','p_right'): g[c]=np.nan
g['near_day']=pd.NA; g.loc[g.test_set=='pool_edge','test_set']=None
r=pd.concat([t[t.part!='gaia alone'],g]).sort_values('source_id').reset_index(drop=True)[v.columns]; P('rebuilt',len(r),len(v),(r.source_id==v.source_id).all())
for c in v.columns:
    a,b=r[c],v[c]; eq=(a.isna()&b.isna())|(a.astype(object).where(a.notna(),None)==b.astype(object).where(b.notna(),None)); n=int((~eq.fillna(False).astype(bool)).sum())
    if n: P('differs',c,n,dict(zip(a[~eq].head(4),b[~eq].head(4))), v.apart[~eq].value_counts().to_dict())
G=t[t.part=='gaia alone']; z=G[G.set_apart_before=='3a-flux: no answer']; P("'no answer' before: n_gaia now",z.n_gaia.describe().to_dict())
n=G[G.apart=='no period from the search']; P('no period: n_gaia>=40:',int((n.n_gaia>=40).sum()),n[n.n_gaia>=40][['source_id','g_mag','n_gaia']].to_string()); A=G[G.answer=='gaia alone']; P('answers with n_gaia<40',int((A.n_gaia<40).sum()),A.n_gaia.min())
x=pd.read_csv(B+'data/tests3g.csv'); e=x[(x.set=='pool_edge')&x.answer&~x.theirs].copy(); e['pre']=e.ogle_id.str.extract(r'OGLE-([A-Z]+)'); P(e.pre.value_counts().to_dict())
def mid(z):
    m=z[(z.p_two>=.15)&(z.p_two<.9)]; l=np.log(m.p_two/(1-m.p_two)); c=brentq(lambda c:(1/(1+np.exp(-l-c))).sum()-m.two.sum(),-5,5); p=1/(1+np.exp(-l-c)); k=z[(z.p_two>=.15)&(z.p_two<.5)]; return len(z),len(m),round(c,2),round((p*(1-p)).sum()**-.5,2),int(k.two.sum()),len(k),round(k.p_two.mean(),3)
for k,z in e.groupby('pre'): P(k,mid(z),'top',int(z.two[z.p_two>=.9].sum()),int((z.p_two>=.9).sum()))
P('plane',mid(e[~e.pre.isin(['LMC','SMC'])]))
pp=pd.read_parquet('runs/sky/step3g/scored-pool_disk-pool_clouds-pool_edge.parquet'); bb=pp.set_index('source_id').b if 'b' in pp else None
if bb is not None:
    e['b']=e.source_id.map(bb); P('|b|<10 of all 361',mid(e[e.b.abs()<10]))
inT=e.source_id.isin(G.source_id); P('edge answers in the third part',int(inT.sum()),'plane, in the part',mid(e[inT&~e.pre.isin(['LMC','SMC'])]),'edge stars in the part',int(x[x.set=='pool_edge'].source_id.isin(G.source_id).sum()))
P('agreeing/dr4same differing rows'); near=lambda p,q,tol:np.abs(1/p-1/q)*1900<tol
d=x[x.period.notna()]; own=np.any([near(d.period,d.dr4*r,.25) for r in (1,2,.5)],0); P('dr4same differ, quarter cycle',int((own!=d.dr4same).sum())); own2=np.any([np.abs(d.period/(d.dr4*r)-1)<2e-3 for r in (1,2,.5)],0); P('  0.2%',int((own2!=d.dr4same).sum()),d[own!=d.dr4same][['set','dr4','period','known','dr4same','answer','two']].head(25).to_string())
P('answers with the period within 0.2% of Gaia or half/double in the table',int(np.any([np.abs(A.period/(A.gaia_period*r)-1)<2e-3 for r in (1,2,.5)],0).sum()))
