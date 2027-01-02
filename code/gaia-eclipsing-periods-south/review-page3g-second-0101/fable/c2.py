import pandas as pd, numpy as np, os
os.chdir('runs/sky')
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
T=pd.read_parquet('step3g/table.parquet'); B=pd.read_parquet('step3g/table-0101-before-rerun.parquet'); R=pd.read_parquet('step3/gaia-rerun.parquet')
def same(a,b,tol=1e-3): return np.abs(a/b-1)<tol
def two(a,b,tol=5e-3):
    r=a/b; return (np.abs(r-1)<tol)|(np.abs(r-2)<tol)|(np.abs(r-.5)<tol)
T=T.set_index('source_id'); B=B.set_index('source_id').loc[T.index]; R=R.set_index('source_id')
print('== A. the rerun')
print('run', T.run.value_counts().to_dict(), 'before', B.run.value_counts().to_dict())
print('rerun readings', R.readings.value_counts().to_dict())
re=T.index[T.run=='rerun']; print('all G<17 or before-ng0 replaced:', set(re)==set(B.index[(B.g_mag<17)|(B.ng==0)]), len(re))
print('table rerun rows equal rerun file period:', (T.loc[re,'period'].fillna(-1).values==R.loc[re,'period'].fillna(-1).values).all())
stale=B.index[B.ng==0]; print('stale', len(stale), 'G range', T.loc[stale,'g_mag'].min(), T.loc[stale,'g_mag'].max(), 'n now', T.loc[stale,'n'].min(), T.loc[stale,'n'].max(), 'ng now', T.loc[stale,'ng'].min(), T.loc[stale,'ng'].max())
print(' stale now: answers', int(T.loc[stale,'answer'].fillna(False).astype(bool).sum()), 'over .9', int((T.loc[stale,'p_two']>.9).sum()), 'apart', T.loc[stale,'apart'].value_counts(dropna=False).to_dict())
br=[i for i in re if i not in set(stale)]
pb,pt=B.loc[br,'period'],T.loc[br,'period']
both=pb.notna()&pt.notna()
ch=~same(pb,pt)&both
print(' bright non-stale', len(br),'; period both', int(both.sum()), 'changed', int(ch.sum()), 'of those up to two', int((ch&two(pb,pt)).sum()), '; route changed', int((B.loc[br,'route']!=T.loc[br,'route']).sum()), '; nan mismatch', int((pb.isna()!=pt.isna()).sum()))
print(' n (readings) changed among bright:', int((B.loc[br,'n']!=T.loc[br,'n']).sum()), ' ng changed', int((B.loc[br,'ng']!=T.loc[br,'ng']).sum()))
ob=(B.loc[br,'p_two']>.9)&B.loc[br,'answer'].fillna(False).astype(bool); ot=(T.loc[br,'p_two']>.9)&T.loc[br,'answer'].fillna(False).astype(bool)
print(' offered among bright: before', int(ob.sum()), 'after', int(ot.sum()), 'left', int((ob&~ot).sum()), 'entered', int((~ob&ot).sum()), '; offered both & period changed', int((ob&ot&ch).sum()))
print(' answers among bright: before', int(B.loc[br,'answer'].fillna(False).astype(bool).sum()), 'after', int(T.loc[br,'answer'].fillna(False).astype(bool).sum()))
print(' mean p_two of answers before/after', B.loc[br,'p_two'].mean(), T.loc[br,'p_two'].mean())
rest=[i for i in T.index if i not in set(re)]
print(' rows not rerun unchanged:', (B.loc[rest,'period'].fillna(-1).values==T.loc[rest,'period'].fillna(-1).values).all(), (B.loc[rest,'p_two'].fillna(-1).values==T.loc[rest,'p_two'].fillna(-1).values).all())
print('== counts'); ans=T.answer.fillna(False).astype(bool)
print('answers', ans.sum(), 'over .9', (ans&(T.p_two>.9)).sum(), '>= .9', (ans&(T.p_two>=.9)).sum(), 'round4==.9', (ans&(T.p_two.round(4)==.9)).sum(), T.apart.value_counts().to_dict())
hi=ans&(T.p_two>.9)
print('0.15-0.5:', (ans&(T.p_two>=.15)&(T.p_two<.5)).sum(), ' others', (ans&~hi).sum())
print('ng>150 answers', (ans&(T.ng>150)).sum(), '>=150', (ans&(T.ng>=150)).sum(), 'hi', (hi&(T.ng>=150)).sum())
print('G<17 answers', (ans&(T.g_mag<17)).sum(), 'hi', (hi&(T.g_mag<17)).sum(), 'median ng', T.ng[T.ng>0].median(), T.ng.median())
print('hi over 8d', (hi&(T.period>8)).sum(), 'hi G>=19.5', (hi&(T.g_mag>=19.5)).sum())
P=pd.read_parquet('step3/public-v3.parquet'); g=P[P.part=='gaia alone'].set_index('source_id')
print('public third part', len(g), g.answer.value_counts().to_dict(), g.apart.value_counts().to_dict())
ga=g[g.answer=='gaia alone']; h=ga[ga.p_two>.9]
print('hi', len(h), 'at_ratio', int(h.at_ratio.sum()), 'expected two', (h.p_two*h.p_binary).sum(), 'right', (h.p_right*h.p_binary).sum(), 'not binaries all', ((1-ga.p_binary)).sum(), 'hi', (1-h.p_binary).sum())
south=h.dec< -28; north=h.dec>=-28; nopos=h.dec.isna()
print('hi south', south.sum(), 'north faint >=19.5', (north&(h.g_mag>=19.5)).sum(), 'north other', (north&(h.g_mag<19.5)).sum(), 'nopos', nopos.sum())
print('test_set', g.test_set.value_counts().to_dict(), 'edge hi', (h.test_set=='pool_edge').sum())
print('runs_same', ga.runs_same.value_counts(dropna=False).sort_index().to_dict()); print('runs_same hi', h.runs_same.value_counts(dropna=False).sort_index().to_dict()); print('runs_two hi', h.runs_two.value_counts(dropna=False).sort_index().to_dict())
print('runs_same on non-answers:', g[g.answer!='gaia alone'].runs_same.notna().sum())
print('n_gaia of no-period rows', sorted(g[g.apart=='no period from the search'].n_gaia.tolist()))
print('set_apart_before', g.set_apart_before.notna().sum())
# public period == table period
print('public period equals table', np.allclose(ga.period.values, T.loc[ga.index,'period'].values, rtol=1e-6))
# edge pool vs test's run
E=pd.read_parquet('step3/gaia-pool_edge.parquet').set_index('source_id')
ed=g.index[g.test_set=='pool_edge']
pe,pt2=E.loc[ed,'period'],T.loc[ed,'period']; print('edge 365: both nan-equal & same', int(((pe.isna()&pt2.isna())|(pe==pt2)).sum()), 'before', int(((pe.isna()&B.loc[ed,'period'].isna())|(pe==B.loc[ed,'period'])).sum()))
S=pd.read_parquet('step3g/tests3g.csv') if False else pd.read_csv('step3g/tests3g.csv')
print(S.columns.tolist()[:40])
