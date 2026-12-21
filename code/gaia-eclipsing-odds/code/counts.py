"""First check of step 1 (design-step1.md): do the OGLE paper's four counts come out of DR3's own table with my footprint and
radius? The paper (arXiv:2611.25024, 5.3): 1,095,756 DR3 candidates within the OGLE fields, 703,237 of them in the collection;
196,089 within the standard central fields, 93,709 in the collection. Only DR3 and OGLE here, nothing of DR4.
Run from runs/sky: `python counts.py`. Rowen (Claude Opus 5.5), 2026-12-20."""
import glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import footprint as fp
from truth26 import arcsec, listed, relation, unit

D = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('eb_dr3/*.parquet'))], ignore_index=True); dt = 2012.0 - 2016.0; c = np.cos(np.radians(D.dec)); ra, dec = (D.ra + D.pmra.fillna(0) * dt / 3.6e6 / c) % 360, D.dec + D.pmdec.fillna(0) * dt / 3.6e6
L = listed(); L = L[L.region.isin(['blg', 'gd'])].reset_index(drop=True); d, i = cKDTree(unit(L.ra, L.dec)).query(unit(ra, dec)); D['sep'] = arcsec(d); D['per'] = L.per.to_numpy()[i]; D['id'] = L.id.to_numpy()[i]
F = np.load('ogle_fields/footprint.npz'); D['inside'], who = fp.cover(ra.to_numpy(), dec.to_numpy(), F); D['field'] = np.where(who >= 0, F['names'][who], ''); D = D[~D.field.str.startswith(('LMC', 'SMC'))]
deep = fp.deep_fields(pd.read_parquet('ogle_fields/listed.parquet')); D['central'] = D.field.isin(deep); print(len(D), 'of DR3\'s entries outside the Clouds; OGLE binaries', len(L))
for name, m in (('all fields (paper: 1,095,756 and 703,237, 64.2%)', D.field != ''), ('central fields (paper: 196,089 and 93,709, 47.8%)', D.central)):
    d = D[m]; print('\n' + name)
    for edge in (-20, 0, 10, 25): e = d[d.inside > edge]; print(f'  more than {edge} arcsec inside a chip edge: {len(e)} candidates; in the collection within 0.5 arcsec {(e.sep < .5).sum()} ({100 * (e.sep < .5).mean():.1f}%), within 1 arcsec {(e.sep < 1).sum()}')
m = (D.sep < .5); r = relation(1 / D.frequency[m], D.per[m]); p = D.frequency[m] * D.per[m]; print('\nDR3 entries in the collection anywhere:', int(m.sum()), '; DR3 period within 1% of OGLE\'s (paper 84%):', ((1 / p - 1).abs() < .01).mean().round(4), '; with half and double (paper 89%):', (((1 / p - 1).abs() < .01) | ((1 / p - 2).abs() < .02) | ((1 / p - .5).abs() < .005)).mean().round(4), '; by a quarter cycle of drift:', (r == '1/1').mean().round(4))
n = D[D.central].groupby('field').size(); print('central fields:', D[D.central].field.nunique(), '; their candidates', n.describe().round(0).to_dict())
