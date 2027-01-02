"""Fable, fourth pass (A1, A2): the 55 stars with no period, and the edge pool's stars as the test's run and the table's run searched them.
  runs/venv-sky/Scripts/python.exe -I sky/review-page3g-0101/fable/checks4.py > sky/review-page3g-0101/fable/checks4.txt"""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = os.path.join(ROOT, 'runs', 'sky'); pd.set_option('display.width', 280)
T = pd.read_parquet(os.path.join(R, 'step3', 'public-v3.parquet')); G = T[T.part == 'gaia alone']
n = G[G.apart == 'no period from the search']
print('the 55: n_gaia', sorted(n.n_gaia.astype(int).tolist()))
print(n.assign(zero=n.n_gaia == 0).groupby(n.set_apart_before.fillna('-')).zero.agg(['size', 'sum']).to_string())
a = pd.read_parquet(os.path.join(R, 'step3', 'gaia-pool_edge.parquet')); b = pd.read_parquet(os.path.join(R, 'step3', 'gaia-restg.parquet'))
z = n[n.n_gaia == 0]
print('\nof the 21 with n_gaia 0, in the edge pool:', z.source_id.isin(a.source_id).sum())
print('the test\'s run:\n', a[a.source_id.isin(z.source_id)][['source_id', 'ng', 'n', 'route', 'period']].to_string())
print('the table\'s run:\n', b[b.source_id.isin(z.source_id) & b.source_id.isin(a.source_id)][['source_id', 'ng', 'n', 'route', 'period']].to_string())
C = pd.read_csv(os.path.join(R, 'step3g', 'tests3g.csv'))
print(C[C.source_id.isin(z.source_id)][['source_id', 'set', 'ng', 'answer', 'dr4same', 'period', 'known', 'two', 'p_two']].to_string())

m = a.merge(b, on='source_id', suffixes=('_p', '_r')).merge(T[['source_id', 'g_mag', 'part', 'set_apart_before']], on='source_id')
print('\nedge pool stars in both runs:', len(m), '; same count of readings:', (m.ng_p == m.ng_r).sum())
m = m[m.ng_p == m.ng_r]
m['period_differs'] = ~np.isclose(m.period_p, m.period_r, rtol=1e-6, equal_nan=True); m['fit_differs'] = ~np.isclose(m.drop_p, m.drop_r, rtol=1e-9, equal_nan=True)
print(m.groupby('part')[['period_differs', 'fit_differs']].agg(['size', 'sum']).to_string())
print(m.groupby(pd.cut(m.g_mag, [0, 16, 17, 18, 19, 30]), observed=True)[['period_differs', 'fit_differs']].agg(['size', 'sum']).to_string())
print(m[m.set_apart_before.notna()][['period_differs', 'fit_differs']].agg(['size', 'sum']).to_string())
print(m[m.period_differs][['source_id', 'g_mag', 'part', 'ng_p', 'n_p', 'n_r', 'period_p', 'period_r', 'margin_p', 'margin_r']].round(4).to_string())
