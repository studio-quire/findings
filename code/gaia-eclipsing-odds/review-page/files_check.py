"""Referee: the CSV against the Parquet, borderline roundings on the page, and which stars got out-of-cell odds. Run from the repo root."""
import pandas as pd, numpy as np
t = pd.read_parquet('runs/sky/deposit/gaia-dr4-eclipsing-odds.parquet'); c = pd.read_csv('runs/sky/deposit/gaia-dr4-eclipsing-odds.csv.gz', dtype={'ogle_id': str, 'ogle_relation': str, 'gaia_class': str, 'sky': str})
print('csv rows', len(c), 'columns same order:', list(c.columns) == list(t.columns)); print('csv dtypes', c.dtypes.to_dict())
print('ids equal', (c.source_id.to_numpy() == t.source_id.to_numpy()).all())
for col in t.columns:
    a, b = t[col], c[col]
    if a.dtype.kind == 'f': print(col, 'max abs diff', np.nanmax(np.abs(a.to_numpy(float) - b.to_numpy(float))), 'nan pattern same', (a.isna().to_numpy() == b.isna().to_numpy()).all())
    elif col in ('in_dr3', 'known'): print(col, 'csv values', sorted(b.unique().tolist())[:4], 'agree', (a.to_numpy().astype(int) == b.astype(int).to_numpy()).all())
    elif col != 'source_id': print(col, 'agree', (a.fillna('').to_numpy() == b.fillna('').to_numpy()).all())
print('\nborderline roundings (Parquet):'); g = lambda m: t[m][['p_binary', 'p_good', 'p_good2']].mean().round(5).to_dict(); new = ~t.in_dr3
print('2GE-Z', g(t.gaia_class == '2GE-Z')); print('2G-X,Y', g(t.gaia_class.isin(['2G-X', '2G-Y']))); print('0GE,1GE,2G-C', g(t.gaia_class.isin(['0GE', '1GE', '2G-C'])))
print('new 5-10 d', g(new & (t.period > 5) & (t.period <= 10))); print('new over 50 d', g(new & (t.period > 50))); print('new all', g(new)); print('2G-A', g(t.gaia_class == '2G-A')); print('all', g(t.period > 0))
print('same from the CSV: 2GE-Z', c[c.gaia_class == '2GE-Z'].p_binary.mean().round(5), '; new 5-10 d good2', c[(c.in_dr3 == 0) & (c.period > 5) & (c.period <= 10)].p_good2.mean().round(5), '; new over 50 d good', c[(c.in_dr3 == 0) & (c.period > 50)].p_good.mean().round(5))
try:
    own = pd.read_parquet('runs/sky/models/public-own.parquet'); s = t.set_index('source_id').sky; print('\nstars with out-of-cell odds:', len(own), '; their sky:', s.loc[own.source_id].value_counts().to_dict(), '; table sky counts', s.value_counts().to_dict())
except Exception as e: print('own:', e)
