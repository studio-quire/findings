import os, sys
import numpy as np, pandas as pd
ROOT = sys.argv[1]; sys.path.insert(0, os.path.join(ROOT, 'sky'))
import step3_found as F   # chdirs to runs/sky
pd.set_option('display.width', 250)
T = pd.read_parquet('step3/public.parquet')
O = F.sources()
print('O cols', list(O.columns), len(O)); print(O.list.value_counts().to_dict())
C = pd.read_parquet('step3/css3.parquet'); print('css3 cols', list(C.columns), len(C))
pc = [c for c in C.columns if 'period' in c.lower() or c.lower().startswith('p')]; print(pc)
A = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9) & T.test_set.isna()]
M = O.merge(T[['source_id', 'period', 'dec', 'g_mag', 'answer', 'test_set', 'p_two', 'gaia_period']].rename(columns={'period': 'found'}), on='source_id')
def up2(a, b, tol=.002): return np.any([np.abs(a / (b * k) - 1) < tol for k in (.5, 1, 2)], axis=0)
M['two'] = up2(M.period.values, M.found.values)
m = M[M.source_id.isin(A.source_id)]
print('\nATLAS rows by dec (non-test over .9): min dec', m[m.list == 'atlas'].dec.min(), '| south of -28:', (m[m.list == 'atlas'].dec < -28).sum(), 'classed south', ((m.source == 'atlas: a class') & (m.dec < -28)).sum())
print('ZTF rows', (O.list == 'ztf').sum())
own = m[m.own]; print('stars with a period of some survey\'s own (not DR3, not VSX-DR3, not ATLAS dubious):', own.source_id.nunique(), 'of', len(A), '| not ASAS-SN own either:', m[m.own & ~m.asassn_own].source_id.nunique())
v = m[m.source == 'vsx: another survey']
print('\nVSX other: stars', v.source_id.nunique(), 'two', v.groupby('source_id').two.any().sum())
bad = v[~v.source_id.isin(v[v.two].source_id)]
print(bad[['source_id', 'name', 'type', 'period', 'found', 'gaia_period', 'answer', 'g_mag', 'dec', 'p_two']].assign(ratio=lambda d: d.found / d.period).round(4).to_string())
print('\nVSX-other names prefix counts:'); print(v.name.fillna('').str.extract(r'^([A-Za-z\-]+)')[0].value_counts().head(15).to_dict())
# the Catalina control
ids = set(C.source_id) if 'source_id' in C else set()
print('\ncss3 in table:', T.source_id.isin(ids).sum())
vc = M[(M.list == 'vsx') & M.source_id.isin(ids)]
print('css3 stars with a VSX period:', vc.source_id.nunique())
if pc:
    for c in pc:
        try:
            x = vc.merge(C[['source_id', c]], on='source_id'); ok = (np.abs(x.period / x[c] - 1) < .002)
            print(' VSX period == css', c, ':', x[ok].source_id.nunique(), 'stars; names', x[ok].name.str.slice(0, 4).value_counts().to_dict())
        except Exception as e: print(c, e)
