"""A third test for step 2, in the right sky: stars to solve (outside OGLE's fields, Gaia's period probably wrong) for which TESS has a period. TESS watches from space for weeks on end, so no
daily alias can mislead it, and people looked at every star of these lists. Its weak sides: 21 arcsec pixels, periods printed or known to some 0.1 to 0.3%, and half the period where the two eclipses look alike.
  Kostov et al. 2025, ApJS 279, 50 (10,001 binaries, VizieR J/ApJS/279/50 tables 3 and 4); Prsa et al. 2022, ApJS 258, 16 (4,584, J/ApJS/258/16).
  python step2_tess.py get      the lists, to tess/
  python step2_tess.py          step2/tess.parquet: G 12.5 or fainter (ZTF saturates above), within 2 arcsec, TESS's period not within 0.5% of Gaia's, its half or its double, and not in step2/outside. All of them.
  python step2_tess.py table    step 1's table against the same lists: its stated odds and what TESS finds (matched.parquet), after its publication
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21, before any of these stars was searched."""
import subprocess, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from truth26 import arcsec, unit
URL = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-out.max=unlimited&-source='; TOL, NEAR, BRIGHT = .005, 2., 12.5
LISTS = {'kostov3': 'J/ApJS/279/50/table3&-out=TIC,RAJ2000,DEJ2000,Tmag,Per,T0-pri,Depth-pri,Dur-pri,Depth-sec,Phase,Sect,Comm', 'kostov4': 'J/ApJS/279/50/table4', 'prsa': 'J/ApJS/258/16/tess-ebs&-out=TIC,m_TIC,RAJ2000,DEJ2000,pmRA,pmDE,Tmag,BJD0,Per,e_Per,Morph,Dp-2g,Ds-2g,Sectors'}

def lists():
    """kostov3: binaries nobody had listed; kostov4: known ones whose published period they corrected (so chosen for wrong periods); prsa: found in the first two years, bright."""
    out = []
    for f in LISTS:
        A = pd.read_csv(f'tess/{f}.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True).rename(columns={'Per-TESS': 'Per'}); A = A[A.RAJ2000.str.strip().str.match(r'^\d', na=False)].copy(); A['list'] = f
        for c in ('RAJ2000', 'DEJ2000', 'Per'): A[c] = pd.to_numeric(A[c].str.strip(), errors='coerce')
        out.append(A[A.Per > 0][['TIC', 'RAJ2000', 'DEJ2000', 'Per', 'list']])
    return pd.concat(out, ignore_index=True).rename(columns={'Per': 'tess_period'})

def relation(found, known, tol=TOL):
    """The found period beside the known one: right, half, double or other, to a share tol."""
    r = np.asarray(known, float) / np.asarray(found, float); return np.select([np.abs(r - 1) < tol, np.abs(r / 2 - 1) < tol, np.abs(r * 2 - 1) < tol], ['right', 'half', 'double'], 'other')

def matched():
    A = lists(); T = pd.read_parquet('table-public.parquet'); T = T[T.ra.notna()].reset_index(drop=True); d, i = cKDTree(unit(T.ra, T.dec)).query(unit(A.RAJ2000, A.DEJ2000)); A['sep'] = arcsec(d); A['row'] = i
    M = A[A.sep < NEAR].sort_values(['list', 'sep']).reset_index(drop=True); M = pd.concat([M, T.iloc[M.row].reset_index(drop=True)], axis=1); M['tess_rel'] = relation(M.period, M.tess_period); return M

if __name__ == '__main__':
    if sys.argv[1:] == ['get']:
        for k, v in LISTS.items(): subprocess.check_call(['curl', '-s', '-m', '300', URL + v, '-o', f'tess/{k}.tsv'])
        sys.exit()
    M = matched()
    if sys.argv[1:] == ['table']: M.to_parquet('tess/matched.parquet', index=False); print(M.groupby('list').tess_rel.value_counts().unstack()); sys.exit()
    E = pd.read_parquet('step2/solve.parquet', columns=['source_id']); U = pd.read_parquet('step2/outside.parquet', columns=['source_id']); W = M.drop_duplicates('source_id'); W = W[W.source_id.isin(E.source_id)]; print(len(W), "of the stars to solve are in TESS's lists; Gaia's period beside TESS's:", W.tess_rel.value_counts().to_dict())
    X = W[(W.tess_rel == 'other') & (W.g_mag >= BRIGHT) & ~W.source_id.isin(U.source_id)].sample(frac=1, random_state=2216).drop(columns='row').reset_index(drop=True); X.to_parquet('step2/tess.parquet', index=False)
    print(len(X), 'drawn;', X.list.value_counts().to_dict(), X.gaia_class.value_counts().to_dict(), 'G', X.g_mag.quantile([0, .1, .5, .9, 1]).round(1).tolist(), 'periods', X.tess_period.quantile([0, .1, .5, .9, 1]).round(2).tolist())
