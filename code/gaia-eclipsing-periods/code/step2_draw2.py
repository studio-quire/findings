"""Two more test sets for step 2, after Fable's second review (review-step2b-1221.md) found what the others leave out; drawn 2026-12-21 11:03, before any of these stars was searched.
  css     Stars to solve (outside OGLE's fields) that the Catalina surveys list as binaries (types EW, EA, beta Lyrae: Drake et al. 2014, ApJS 213, 9 and 2017, MNRAS 469, 3688) with a period that is neither Gaia's nor half nor twice it:
          faint ones outside the plane, which no other set has. Their people looked at every star. From Arizona and Australia, one place each, so with daily aliases of their own. Not in `outside` or `tess`. At most 450.
  agree   Stars like the ones to solve, in OGLE's fields, for which OGLE says that Gaia's period was right after all, or half or twice the right one: about 15% of the stars to solve must be of this kind (their p_other averages 0.85), and
          `known` and `test` leave them out by the way they were drawn. 300 of them, seed 2217.
Run from runs/sky: python step2_draw2.py. Rowen (Claude Opus 5.5)."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from step2_draw import wanted
from truth26 import SPAN, arcsec, unit
BRIGHT = 12.5

def catalina():
    out = []
    for f in ('css2014', 'sss2017'):
        A = pd.read_csv(f'css/{f}.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True); A = A[A.CRTS.str.match(r'^J\d', na=False)].copy(); h = A.RAJ2000.str.split(expand=True).astype(float); d = A.DEJ2000.str.split(expand=True); s = np.where(A.DEJ2000.str.strip().str.startswith('-'), -1., 1.); d = d.astype(float).abs()
        out.append(pd.DataFrame(dict(css_id=A.CRTS.str.strip(), css_ra=15 * (h[0] + h[1] / 60 + h[2] / 3600), css_dec=s * (d[0] + d[1] / 60 + d[2] / 3600), css_vmag=pd.to_numeric(A['<Vmag>'], errors='coerce'), css_period=pd.to_numeric(A.Per, errors='coerce'), css_class=A.Cl.str.strip().map({'1': 'EW', '2': 'EA', '3': 'EB'}), css_list=f)))
    A = pd.concat(out, ignore_index=True); return A[A.css_period > 0].reset_index(drop=True)

if __name__ == '__main__':
    E = pd.read_parquet('step2/solve.parquet'); E = E[E.g_mag >= BRIGHT]; taken = pd.concat([pd.read_parquet(f'step2/{t}.parquet').source_id for t in ('outside', 'tess')]); A = catalina(); print(len(A), 'binaries with a period in the Catalina lists', A.css_class.value_counts().to_dict())
    d, i = cKDTree(unit(A.css_ra, A.css_dec)).query(unit(E.ra, E.dec)); C = pd.concat([E.reset_index(drop=True), A.iloc[i].reset_index(drop=True)], axis=1); C['sep'] = arcsec(d); print('stars to solve with one within 1, 2, 3, 5 arcsec:', [int((C.sep < s).sum()) for s in (1, 2, 3, 5)]); C = C[C.sep < 2]
    f, f0 = 1 / C.period, 1 / C.css_period; near = lambda k: np.abs(f - f0 * k) < .25 / SPAN; C['css_rel'] = np.select([near(1), near(2), near(.5)], ['right', 'half', 'double'], 'other'); print("Gaia's period beside Catalina's:", C.css_rel.value_counts().to_dict())
    X = C[(C.css_rel == 'other') & ~C.source_id.isin(taken)]; X = X.sample(min(450, len(X)), random_state=2218).reset_index(drop=True); X.to_parquet('step2/css.parquet', index=False); q = lambda v, r=2: v.quantile([0, .1, .5, .9, 1]).round(r).tolist(); print(len(X), 'drawn;', X.css_class.value_counts().to_dict(), X.gaia_class.value_counts().to_dict(), 'G', q(X.g_mag, 1), 'periods', q(X.css_period), 'galactic latitude aside')
    W = wanted(pd.read_parquet('table-public.parquet')); W = W[(W.g_mag >= BRIGHT) & (W.sky == 'ogle') & W.ogle_relation.isin(['1/1', '1/2', '2/1'])]; Y = W.sample(300, random_state=2217).reset_index(drop=True); Y.to_parquet('step2/agree.parquet', index=False); print(len(W), "wanted stars whose Gaia period OGLE bears out up to two;", len(Y), 'drawn;', Y.ogle_relation.value_counts().to_dict(), 'G', q(Y.g_mag, 1), 'periods', q(Y.ogle_period))
