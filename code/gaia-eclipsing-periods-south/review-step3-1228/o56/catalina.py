"""How many of the 14,955 have a Catalina period (Drake 2014 north, 2017 south)? Catalogue columns only. Claude Opus 5.6, 2026-12-28."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('sky')); os.chdir('runs/sky')
from scipy.spatial import cKDTree
from truth26 import unit, arcsec
from step2_draw2 import catalina
C = catalina(); print(C.groupby('css_list').css_dec.describe().round(2).to_string()); print(C.css_dec.head(3).tolist(), C.css_ra.head(3).tolist())
T = pd.read_parquet('table-public.parquet'); T = T[T.ra.notna()].reset_index(drop=True); R = pd.read_parquet('rest/rest.parquet')
d, i = cKDTree(unit(T.ra, T.dec)).query(unit(C.css_ra, C.css_dec)); s = arcsec(d); print('Catalina stars with a table star within 1,2,3,5 arcsec', {k: int((s < k).sum()) for k in (1, 2, 3, 5)})
for l in ('css2014', 'sss2017'): print(l, {k: int(((s < k) & (C.css_list == l)).sum()) for k in (1, 2, 3, 5)}, 'of', int((C.css_list == l).sum()))
X = pd.concat([C.reset_index(drop=True), T.iloc[i].reset_index(drop=True)], axis=1); X['sep'] = s; X = X[X.sep < 3]; f, f0 = 1 / X.period, 1 / X.css_period; near = lambda k: np.abs(f - f0 * k) < .25 / 1900
X['rel'] = np.select([near(1), near(2), near(.5)], ['right', 'half', 'double'], 'other'); W = X[(X.p_binary > .9) & (X.p_other > .5)]; print(W.groupby(['css_list', W.dec < -28, W.source_id.isin(R.source_id), 'rel']).size().to_string())
V = W[W.source_id.isin(R.source_id) & (W.rel == 'other')]; print(pd.crosstab(V.css_class, pd.cut(V.g_mag, [0, 12.5, 14, 15, 16, 17, 18.5, 19.5, 30], right=False)).to_string()); print(V.css_period.describe())
