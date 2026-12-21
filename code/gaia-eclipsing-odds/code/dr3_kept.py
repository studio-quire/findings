"""What became of DR3's eclipsing candidates in DR4's table? In OGLE's fields (25 arcsec inside a chip), cells outside the test part (any argument: all cells, since the tests were spent): how many are
kept, and how many of the kept and of the dropped OGLE lists. Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import glob, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import footprint as fp
from split import part
from truth26 import arcsec, listed, unit
D = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('eb_dr3/*.parquet'))], ignore_index=True); dt = -4.; c = np.cos(np.radians(D.dec)); ra, dec = (D.ra + D.pmra.fillna(0) * dt / 3.6e6 / c) % 360, D.dec + D.pmdec.fillna(0) * dt / 3.6e6; x = unit(ra, dec)
B = pd.concat([pd.read_parquet(f, columns=['source_id', 'dr3_frequency']) for f in sorted(glob.glob('eb_more/B*.parquet'))]); G = pd.concat([pd.read_csv(f, usecols=['source_id', 'ra', 'dec', 'phot_g_mean_mag']) for f in sorted(glob.glob('eb_gaia/*.csv'))]).merge(B, on='source_id'); G = G[G.dr3_frequency.notna() & G.ra.notna()]; d, i = cKDTree(unit(G.ra, G.dec)).query(x); near = arcsec(d) < 1.; same = near & (np.abs(G.dr3_frequency.to_numpy()[i] - D.frequency.to_numpy()) < 1e-6); D['kept'] = same      # the DR4 table star whose DR3 entry this is
print(len(D), 'DR3 candidates in the whole sky; in DR4\'s table too:', int(D.kept.sum()), f'({D.kept.mean():.3f}); table stars with a DR3 entry', len(G))
L = listed(); L = L[L.region.isin(['blg', 'gd'])]; D['listed'] = arcsec(cKDTree(unit(L.ra, L.dec)).query(x)[0]) < .5; F = np.load('ogle_fields/footprint.npz'); D['inside'], who = fp.cover(ra.to_numpy(), dec.to_numpy(), F); D['field'] = np.where(who >= 0, F['names'][who], ''); D = D[(D.inside > fp.INSIDE) & ~D.field.str.startswith(('LMC', 'SMC', 'MBR')) & ((part(D.source_id) != 'test') | (len(sys.argv) > 1))]; D['deep'] = D.field.isin(fp.deep_fields(pd.read_parquet('ogle_fields/listed.parquet')))
for k in (True, False): e = D[D.deep == k]; print('\ndeep fields' if k else '\nshallow fields', len(e), 'candidates, OGLE lists', f'{e.listed.mean():.3f}'); print(e.groupby('kept').listed.agg(['size', 'mean']).round(3).to_string()); print('by G, share kept and share listed of kept / dropped:', e.groupby(pd.cut(e.phot_g_mean_mag, [0, 16, 17, 18, 19, 21]), observed=True).apply(lambda v: (round(v.kept.mean(), 2), round(v.listed[v.kept].mean(), 2), round(v.listed[~v.kept].mean(), 2))).to_dict())
