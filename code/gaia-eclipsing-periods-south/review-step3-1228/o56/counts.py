"""Catalogue counts behind the review: no light curve is opened. Run from the repo root. Claude Opus 5.6, 2026-12-28."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('sky')); os.chdir('runs/sky')
from scipy.spatial import cKDTree
from truth26 import unit, arcsec
from step2_draw2 import catalina
G = [0, 11, 12.5, 14, 15, 16, 17, 18.5, 19.5, 30]; cut = lambda s: pd.cut(s, G, right=False)
R = pd.read_parquet('rest/rest.parquet'); T = pd.read_parquet('table-public.parquet'); R = R.merge(T[['source_id', 'ra', 'period']], on='source_id', how='left'); print(R.part.value_counts().to_dict())
def gal(ra, dec):
    a, d, p = np.radians(ra), np.radians(dec), np.radians(27.12825); return np.degrees(np.arcsin(np.sin(d) * np.sin(p) + np.cos(d) * np.cos(p) * np.cos(a - np.radians(192.85948))))
south = R.part.str.contains('south'); S = R[south]; S = S.assign(b=np.abs(gal(S.ra, S.dec)))
print('\nsouth by G x |b|\n', pd.crosstab(cut(S.g_mag), pd.cut(S.b, [0, 5, 10, 15, 20, 90]), margins=True).to_string())
for lo, hi in ((12, 19.5), (12, 16), (16, 18.5), (18.5, 19.5)):
    u = S.g_mag.between(lo, hi); print('G', lo, hi, 'in all', int(u.sum()), 'in Catalina footprint (dec > -75, |b| over)', {k: int((u & (S.b > k) & (S.dec > -75)).sum()) for k in (10, 15, 20)})
A = R[(south & (R.g_mag < 16)) | (R.part.str.contains('bright'))]; print('\n3a', len(A), cut(A.g_mag).value_counts(sort=False).to_dict(), 'under 12.5:', round((A.g_mag < 12.5).mean(), 3), 'Gaia period over 20 d', round((A.period > 20).mean(), 3), 'mean p_other', round(A.p_other.mean(), 3))
C = catalina(); m = R[R.ra.notna()].reset_index(drop=True); d, i = cKDTree(unit(C.css_ra, C.css_dec)).query(unit(m.ra, m.dec)); X = pd.concat([m, C.iloc[i].reset_index(drop=True)], axis=1)[arcsec(d) < 2]
f, f0 = 1 / X.period, 1 / X.css_period; near = lambda k: np.abs(f - f0 * k) < .25 / 1900; X['rel'] = np.select([near(1), near(2), near(.5)], ['right', 'half', 'double'], 'other')
print('\nCatalina periods on the rest\n', pd.crosstab([X.part, X.rel], cut(X.g_mag)).to_string())
M = pd.read_parquet('tess/matched.parquet').drop_duplicates('source_id'); Y = R.merge(M[['source_id', 'tess_period', 'tess_rel', 'list']], on='source_id'); Y = Y[Y.tess_rel == 'other']; pil = set(int(x) for x in open('rest/rest.ids').read().split()[:600])
print('\nTESS other', len(Y), 'in the pilot', int(Y.source_id.isin(pil).sum()), '\n', pd.crosstab(Y.part, cut(Y.g_mag)).to_string(), '\nperiods', Y.tess_period.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), Y.list.value_counts().to_dict())
W = T[(T.p_binary > .9) & (T.p_other > .5) & (T.dec <= -28) & (T.sky == 'ogle') & T.ogle_id.notna()]; W = W.assign(reg=W.ogle_id.str.extract('-(GD|BLG|LMC|SMC)-')[0], good=W.ogle_relation.isin(['1/1', '1/2', '2/1'])); O = W[~W.good & (W.ogle_relation != 'alias')]
print('\nOGLE south, Gaia wrong\n', pd.crosstab(O.reg, cut(O.g_mag), margins=True).to_string()); print('OGLE south, Gaia right up to two (agree kind)\n', pd.crosstab(W[W.good].reg, cut(W[W.good].g_mag)).to_string())
D = O[(O.reg == 'GD') & (O.g_mag < 16)]; print('disk under 16, OGLE periods', D.ogle_period.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), 'over 20 d', round((D.ogle_period > 20).mean(), 3))
E = A.merge(pd.read_parquet('eb_core.parquet', columns=['source_id', 'derived_primary_ecl_depth']), on='source_id'); print('\n3a, Gaia-model depth\n', E.groupby(cut(E.g_mag), observed=True).derived_primary_ecl_depth.describe(percentiles=[.1, .5, .9]).round(3).to_string())
