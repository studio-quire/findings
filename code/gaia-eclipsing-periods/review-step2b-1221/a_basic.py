"""Review 2b: light checks on development stars and on structure. Run from runs/sky with PYTHONPATH=../../sky."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd
pd.set_option('display.width', 250)
S = pd.read_parquet('step2/scored-known.parquet'); K = pd.read_parquet('step2/known.parquet')
S = S.merge(K[['source_id', 'g_mag', 'gaia_class']], on='source_id')
W = S[~S.two].copy(); W['ratio_'] = W.period / W.known
print('== all disagreements'); print(W.sort_values(['route', 'own'])[['ogle_id', 'route', 'period', 'known', 'ratio_', 'p_two', 'own', 'ztf', 'said', 'theirs', 'why', 'nz', 'ztf_n', 'g_mag']].round(3).to_string(index=False))
print('\n== (ii) without the own-readings guard would excuse:', int(((W.ztf > 50) & (W.said == 'ynnn')).sum()), '; of them own < -10:', int(((W.ztf > 50) & (W.said == 'ynnn') & (W.own < -10)).sum()), '; own NaN', int(((W.ztf > 50) & (W.said == 'ynnn') & W.own.isna()).sum()))
for t in (10, 25, 50, 100, 200): print('own >', t, int((W.own > t).sum()), ' by route', W[W.own > t].route.value_counts().to_dict())
for t in (25, 50, 100, 150, 300): print('ztf >', t, 'and ynnn and own>=-10:', int(((W.ztf > t) & (W.said == 'ynnn') & ~(W.own < -10)).sum()))
print('own in (-50, 50) by route:', W[(W.own > -50) & (W.own < 50)].route.value_counts().to_dict(), ' own<-50:', W[W.own < -50].route.value_counts().to_dict())
print('\n== structure (ids only)')
ids = {n: pd.read_parquet(f'step2/{n}.parquet', columns=['source_id']).source_id for n in ('known', 'test', 'outside', 'tess', 'solve', 'sure')}
for n, v in ids.items(): print(n, len(v), 'unique', v.nunique())
for a in ids:
    for b in ids:
        if a < b: print(a, b, 'shared', int(ids[a].isin(ids[b]).sum()))
print('\n== ZTF files of the development stars: raw >= 60 but joined < 40')
import newp as N
bad = []
for i in K.source_id:
    f = f'ztf/{i}.npz'
    if not os.path.exists(f): continue
    z = np.load(f)['a']
    if len(z) >= 60:
        a = N.join(None, z)
        if len(a) < 40: bad.append((i, len(z), len(a), len(np.unique(z[:, 3]))))
print(len(bad), bad[:20])
R = pd.read_parquet('step2/run-known.parquet'); print('routes', R.route.value_counts().to_dict(), ' nz==0:', int((R.nz == 0).sum()), ' 0<nz<60:', int(((R.nz > 0) & (R.nz < 60)).sum()), ' nz>=60 & ztf_period nan:', int(((R.nz >= 60) & R.ztf_period.isna()).sum()))
print('\n== calibration of the development stars in splits (stated, found by OGLE, n), theirs left out')
C = S[~S.theirs].copy(); C['seen'] = np.minimum(C.depth1 / C.depth1_error, C.depth2 / C.depth2_error) > 4; C['seen_scaled'] = np.minimum(C.depth1 / C.depth1_error, C.depth2 / C.depth2_error) / np.sqrt(np.maximum(C.chi, 1)) > 4
def show(by, name): print('\nby', name); print(C.groupby(['route', by], observed=True).agg(n=('two', 'size'), said_two=('p_two', 'mean'), two=('two', 'mean'), said_right=('p_right', 'mean'), right=('right', 'mean')).round(3).to_string())
show(pd.cut(C.g_mag, [12.5, 15, 16, 17, 18, 20]), 'G'); show(pd.cut(C.chi, [0, 1, 1.5, 3, 100]), 'chi'); show('seen', 'both dips seen'); show(C.nz >= 60, 'ZTF searched'); show(pd.cut(C.period, [0, .5, 1, 2, 5, 10, 20, 60]), 'period')
print('\nseen vs seen with errors widened by sqrt(chi):'); print(pd.crosstab(C.seen, C.seen_scaled))
print('\nwitness: liked > 1'); w = C[C.route == 'witness']; print(w.groupby(w.liked > 1).agg(n=('two', 'size'), two=('two', 'mean'), right=('right', 'mean')).round(3))
print('\n== G of the sets'); E = pd.read_parquet('step2/solve.parquet', columns=['g_mag', 'gaia_class', 'dec']); E = E[E.g_mag >= 12.5]
print('solve G quantiles', E.g_mag.quantile([.05, .1, .25, .5, .75, .9, .95]).round(2).tolist(), ' share fainter than 15:', round((E.g_mag > 15).mean(), 3), ' than 16.1:', round((E.g_mag > 16.1).mean(), 3), ' than 17:', round((E.g_mag > 17).mean(), 3))
print('known G quantiles', K.g_mag.quantile([.05, .1, .25, .5, .75, .9, .95]).round(2).tolist())
print('solve classes', E.gaia_class.value_counts(normalize=True).round(3).to_dict()); print('known classes', K.gaia_class.value_counts(normalize=True).round(3).to_dict())
print('\n== ogle_relation among wanted stars in OGLE sky')
from step2_draw import wanted
T = pd.read_parquet('table-public.parquet'); Wn = wanted(T); O = Wn[(Wn.sky == 'ogle') & Wn.ogle_id.notna()]; print(O.ogle_relation.value_counts(dropna=False).to_dict())
