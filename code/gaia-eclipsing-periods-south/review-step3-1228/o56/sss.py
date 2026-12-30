"""Catalina's southern ECLIPSING list (Drake et al. 2017, classes 5 Ecl and 6 EA; step 2's css/sss2017.tsv holds classes 1-3, which there are RR Lyrae) against the 14,955. Catalogue columns only.
Run from the repo root. Claude Opus 5.6, 2026-12-28."""
import sys, os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath('sky')); os.chdir('runs/sky')
from scipy.spatial import cKDTree
from truth26 import unit, arcsec
A = pd.read_csv(H + '/sss2017-ecl.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True); A = A[A.CRTS.str.match(r'^J\d', na=False)]; h = A.RAJ2000.str.split(expand=True).astype(float); d = A.DEJ2000.str.split(expand=True).astype(float).abs()
C = pd.DataFrame(dict(ra=15 * (h[0] + h[1] / 60 + h[2] / 3600), dec=-(d[0] + d[1] / 60 + d[2] / 3600), css_period=pd.to_numeric(A.Per), n=pd.to_numeric(A.N), cl=A.Cl.str.strip())).reset_index(drop=True); print(len(C), 'eclipsing')
T = pd.read_parquet('table-public.parquet'); T = T[T.ra.notna()].reset_index(drop=True); R = pd.read_parquet('rest/rest.parquet'); pil = set(int(x) for x in open('rest/rest.ids').read().split()[:600])
s, i = cKDTree(unit(T.ra, T.dec)).query(unit(C.ra, C.dec)); s = arcsec(s); X = pd.concat([C, T.iloc[i].drop(columns=['ra', 'dec']).reset_index(drop=True)], axis=1)[s < 2]; print('in the table within 2 arcsec', len(X))
f, f0 = 1 / X.period, 1 / X.css_period; near = lambda k: np.abs(f - f0 * k) < .25 / 1900; X['rel'] = np.select([near(1), near(2), near(.5)], ['right', 'half', 'double'], 'other')
W = X[X.source_id.isin(R.source_id)].drop_duplicates('source_id'); print('among the 14,955:', len(W)); print(pd.crosstab([W.cl, W.rel], pd.cut(W.g_mag, [0, 12.5, 14, 15, 16, 17, 18.5, 19.5, 30], right=False), margins=True).to_string())
V = W[W.rel == 'other']; print('Gaia wrong by Catalina', len(V), 'of them EA', int((V.cl == '6').sum()), 'in the pilot', int(V.source_id.isin(pil).sum()), 'periods', V.css_period.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), 'readings', V.n.median())
Z = X[X.source_id.isin(pd.read_parquet('step2/solve.parquet').source_id)].drop_duplicates('source_id'); print("among step 2's stars to solve:", len(Z), Z.rel.value_counts().to_dict())
