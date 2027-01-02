"""Bundle check, the third part's numbers from the published table alone. Claude Opus 5.6, 2027-01-02.
  runs/venv-sky/Scripts/python.exe -I sky/bundle-check3g-0101/a_table.py  (from the repo root)"""
import numpy as np, pandas as pd, hashlib, gzip, io
D='runs/sky/deposit3/gaia-dr4-eclipsing-periods-south'
B='findings/code/gaia-eclipsing-periods-south/'
t=pd.read_parquet(D+'.parquet'); v=pd.read_parquet('runs/sky/step3/public-v2.parquet'); t3=pd.read_parquet('runs/sky/step3/public-v3.parquet')
P=print
P('rows',len(t),'dups',t.source_id.duplicated().sum(),'sorted',t.source_id.is_monotonic_increasing)
P(t.part.value_counts().to_dict(), pd.crosstab(t.part,t.answer).to_dict('index'))
for f in ('.parquet','.csv.gz'): P(f,hashlib.sha256(open(D+f,'rb').read()).hexdigest())
P(open(B+'table.sha256').read())
P('deposit vs public-v3 equal (sorted):'); 
try: pd.testing.assert_frame_equal(t,t3.sort_values('source_id').reset_index(drop=True)[t.columns],check_dtype=False); P('  yes')
except AssertionError as e: P('  NO',str(e)[:300])
# v2 answered rows unchanged
k=v[v.answer!='set apart'].sort_values('source_id').reset_index(drop=True); m=t[t.part!='gaia alone'].reset_index(drop=True)
P('first two parts rows',len(k),len(m))
try: pd.testing.assert_frame_equal(m[v.columns],k,check_dtype=False,check_exact=True); P('  v2 answered rows identical')
except AssertionError as e: P('  NO',str(e)[:300])
newc=[c for c in t.columns if c not in v.columns]; P('new columns',newc,'non-null in first two parts',m[newc].notna().sum().to_dict())
g=t[t.part=='gaia alone'].copy(); w=v[v.answer=='set apart'].set_index('source_id'); h=g[g.set_apart_before.notna()].set_index('source_id')
P('v2 set apart',len(w),'same ids',set(w.index)==set(h.index)); h=h.loc[w.index]
P('reason agrees',((w.part+': '+w.apart)==h.set_apart_before).all(), {c: bool(((w[c]==h[c])|(w[c].isna()&h[c].isna())).all()) for c in ('n_asassn','crowding','blend_excess','test_set','ra','dec','g_mag','gaia_period','p_binary','p_other','n_gaia')})
ng=h.n_gaia!=w.n_gaia; P('  n_gaia differs for',int(ng.sum()),'v2 zero:',int((w.n_gaia[ng]==0).sum()), 'v2 nan',int(w.n_gaia[ng].isna().sum()))
P('test_set changed', pd.crosstab(w.test_set.fillna('-'),h.test_set.fillna('-')).to_dict('index'))
P('v2 set-apart rows: non-null columns beyond the carried:',{c:int(w[c].notna().sum()) for c in w.columns if w[c].notna().any()})
P('n_asassn/crowding in gaia alone outside 714:',int(g[g.set_apart_before.isna()][['n_asassn','crowding','blend_excess']].notna().sum().sum()))
P('\n== third part'); a=g[g.answer=='gaia alone']; o=a[a.p_two>.9]
def where(x):
    return np.select([x.dec.isna(),x.dec<-28,x.g_mag>=19.5],['nopos','south','faintN'],'otherN')
g['w']=where(g); a=g[g.answer=='gaia alone']; o=a[a.p_two>.9]
P(pd.crosstab(g.w,g.answer)); P('offered',len(o),o.w.value_counts().to_dict(),'>=.9',int((a.p_two>=.9).sum()),'>=.89995',int((a.p_two>=.89995).sum()))
s=g[g.w=='south']; P('south under G17',int((s.g_mag<17).sum())); n=g[g.w=='otherN']; P('other N: <12.5',int((n.g_mag<12.5).sum()),'rest',n[n.g_mag>=12.5].g_mag.tolist()); P('faintN min g',g[g.w=='faintN'].g_mag.min(),'position NaN but g?',g[g.w=='nopos'].g_mag.notna().sum())
P('median n_gaia all',g.n_gaia.median(),'answers',a.n_gaia.median()); P(g.apart.value_counts().to_dict())
x=g[g.apart.fillna('').str.startswith('Gaia')]; P('p_gaia mean',x.p_gaia_period_right.mean(),'nonnull',g.p_gaia_period_right.notna().sum())
P('expected two/right offered',(o.p_binary*o.p_two).sum(),(o.p_binary*o.p_right).sum(),'candidates',len(a)-len(o)); P('not binaries',(1-a.p_binary).sum(),(1-o.p_binary).sum())
P('0.15-.5',int(a.p_two.between(.15,.5,inclusive='left').sum()),'ng>150',int((a.n_gaia>150).sum()),'>=150',int((a.n_gaia>=150).sum()))
# own at_ratio: quarter cycle over 1900 d
def near(p,q,T=1900): return np.abs(1/p-1/q)*T<.25
ar=np.any([near(a.period,a.gaia_period*r) for r in (2/3,1/3,4/3)],0); P('at_ratio mine',ar.sum(),'agree',int((ar==a.at_ratio.astype(bool)).sum()),len(a),'offered',int(o.at_ratio.sum()))
P('offered >8d',int((o.period>8).sum()),'G>=19.5',int((o.g_mag>=19.5).sum()))
P('test_set',g.test_set.value_counts(dropna=False).to_dict(),'offered',o.test_set.value_counts(dropna=False).to_dict(), 'set apart before answered',int(a.set_apart_before.notna().sum()))
from math import pi
ra,de=np.radians(g.ra),np.radians(g.dec); b=np.degrees(np.arcsin(np.sin(de)*np.sin(np.radians(27.12825))+np.cos(de)*np.cos(np.radians(27.12825))*np.cos(ra-np.radians(192.85948)))); g['b']=b
o=g.loc[o.index]
P('verdict groups (south |b|<10; the rest south, faintN, nopos; otherN):', pd.crosstab(o.w,np.abs(o.b)<10).to_dict('index'))
r=a.runs_same.astype(int); ro=o.runs_same.astype(int)
P('runs: all3',(r==3).sum(),(r==3).mean(),'two3',(a.runs_two==3).sum(),'| offered all3',(ro==3).sum(),(ro==3).mean(),'two3',int((o.runs_two==3).sum()),'none',(ro==0).sum(),'| under3',(r<3).sum(),(ro<3).sum(),(ro<3).mean(),'| fits',int(a.rerun_fits_better.sum()),int(o.rerun_fits_better.sum()))
P('runs_two>=runs_same',bool((a.runs_two>=a.runs_same).all()),'null where set apart',g[g.answer=='set apart'][['runs_same','runs_two','rerun_fits_better','period','p_two','share_half','at_ratio']].notna().sum().to_dict())
P('no ephemeris cols in third part',a[['period_error','epoch_bjd_tdb','epoch_error','ephemeris','asassn_period','gaia_says']].notna().sum().sum())
P('Gaia-same among answers', int(np.any([near(a.period,a.gaia_period*q) for q in (1,2,.5)],0).sum()))
P('snippet: sure',int((t.p_two>.9).sum()),'kept',int(((t.p_two>.9)&((t.part!='gaia alone')|(t.runs_same==3))).sum()),'timed',t[(t.p_two>.9)&(t.ephemeris=='ok')].part.value_counts().to_dict())
e=t[t.epoch_other_bjd_tdb.notna()&t.epoch_other_error.isna()]; P('epoch_other error empty',e.part.value_counts().to_dict())
P('periods third part range',a.period.min(),a.period.max(), 'near_day offered',int(o.near_day.sum()))
P('\n== CSV vs Parquet'); c=pd.read_csv(D+'.csv.gz',dtype=str,keep_default_na=False); P(len(c),list(c.columns)==list(t.columns))
for col in t.columns:
    p=t[col]; q=c[col]; em=(q==''); bad=int((em!=p.isna()).sum())
    if p.dtype==object or str(p.dtype).startswith('str'): d=int((q[~em]!=p[~em].astype(str)).sum()); P(f'{col:22s} empties differ {bad} text differ {d}')
    elif col=='source_id': P(col,'differ',int((q.astype('int64')!=p).sum()))
    else:
        qq=pd.to_numeric(q[~em]).astype(float).to_numpy(); pp=p[~em].astype(float).to_numpy(); ad=np.abs(qq-pp); nz=pp!=0
        P(f'{col:22s} empties differ {bad} max abs {ad.max():.3g} max rel {np.max(ad[nz]/np.abs(pp[nz])) if nz.any() else 0:.3g} e.g. {q[~em].iloc[0]}')
P('at 0.9000 in CSV but under .9:',int(((pd.to_numeric(c.p_two)>=.9)&(t.p_two<.9)).sum()),'CSV >.9',int((pd.to_numeric(c.p_two)[t.part=="gaia alone"]>.9).sum()))
