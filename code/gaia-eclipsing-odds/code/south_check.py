"""The far south, where none of the six tests reached (declination under -28 outside OGLE's fields: 340,900 table stars), looked at through ASAS-SN's
list of variable stars (Jayasinghe et al.; VizieR II/366), which nothing in the table has used. After the fact, not a seventh test: written 12-21 08:34,
before the list was downloaded, so that what's compared is fixed first.
What ASAS-SN can say: it lists bright variables (V about 11 to 17) of the whole sky with a type and a period, found from its own readings. Its pixels are
8 arcsec, so in crowded sky its star may be a neighbour; it has wrong periods of its own. So its word is taken relative to the north, where ZTF
has judged the table: the question is whether the south differs from the north, not whether either is perfect.
  1. Among its eclipsing binaries (types EA, EB, EW) within 1 arcsec of a table star outside OGLE's fields: the share whose listed Gaia period agrees, exactly or up
     to a factor of two, against what the table says (p_right, 1 - p_other), north and south, by bins of the stated odds, by class, for DR3's stars and new ones.
  2. Whether the correction of p_binary outside OGLE's fields holds in the south too: among table stars of equal G, class and stated p_good2, does ASAS-SN list the
     same share north and south? (Its depth and cadence are about even over the sky; the bands of declination are shown so that this can be seen.)
The south would worry me if in 1 it fell short of the north by over 5 points and 3 errors overall or in a bin of stated odds with 200 stars; if so the page says so.
Run from runs/sky: `python south_check.py get`, then `python south_check.py`. Rowen (Claude Opus 5.5), 2026-12-21."""
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from truth26 import SPAN, arcsec, unit
URL = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=II/366/catv2021&-out.max=unlimited&-out=ASASSN-V,RAJ2000,DEJ2000,Vmag,Amp,Per,Type,Prob,GaiaDR3,Disc,Ref'      # saved as asassn/catv2021.tsv
NEAR = 2.; BROAD = ['0GE', '1GE', '2G-B', '2G-C', '2GE-B']

def asassn():
    """Its eclipsing binaries with a period, and the step of the period's last printed digit (five figures)."""
    A = pd.read_csv('asassn/catv2021.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True); A = A[A.RAJ2000.str.strip().str.match(r'^\d', na=False)]; A['type'] = A.Type.str.strip(); A = A[A.type.isin(['EA', 'EB', 'EW'])].copy()
    for c in ('RAJ2000', 'DEJ2000', 'Vmag', 'Per'): A[c] = pd.to_numeric(A[c].str.strip(), errors='coerce')
    A = A[A.Per > 0].reset_index(drop=True); A['step'] = 10. ** (np.floor(np.log10(A.Per)) - 4); return A

def agree(P, per, step):
    """'right', 'half', 'double' or 'other': a quarter cycle over Gaia's span as everywhere here, plus the rounding of the other list's period."""
    f, f0 = 1 / P, 1 / per; slack = f0 ** 2 * step / 2; out = np.full(len(P), 'other', dtype=object)
    for name, k in (('double', .5), ('half', 2.), ('right', 1.)): out[np.abs(f - f0 * k) < .25 / SPAN + slack * k] = name
    return out

if __name__ == '__main__':
    A = asassn(); T = pd.read_parquet('table-public.parquet'); T = T[(T.sky == 'else') & T.ra.notna()].reset_index(drop=True); d, i = cKDTree(unit(T.ra, T.dec)).query(unit(A.RAJ2000, A.DEJ2000)); A['sep'] = arcsec(d); A['row'] = i
    print(len(A), "eclipsing binaries in ASAS-SN's list; within 1, 2, 3, 5 arcsec of a table star outside OGLE's fields:", [int((A.sep < s).sum()) for s in (1, 2, 3, 5)])
    M = A[A.sep < NEAR].sort_values('sep').drop_duplicates('row').reset_index(drop=True); M = pd.concat([M, T.iloc[M.row].reset_index(drop=True)], axis=1); M['rel'] = agree(M.period.to_numpy(), M.Per.to_numpy(), M.step.to_numpy()); M['right'] = (M.rel == 'right').astype(float); M['two'] = (M.rel != 'other').astype(float); M['ptwo'] = 1 - M.p_other; M['south'] = M.dec < -28; M['kind'] = np.where(M.gaia_class.isin(BROAD), 'broad', 'narrow')
    print(len(M), 'matched;', int(M.south.sum()), 'south of -28; G', M.g_mag.quantile([.05, .5, .95]).round(1).tolist())
    def row(v, p, y): n = len(v); return pd.Series(dict(n=n, said=v[p].mean(), found=v[y].mean(), diff=v[y].mean() - v[p].mean(), err=np.sqrt(max(v[y].mean() * (1 - v[y].mean()), .25 / n) / n)))
    worry = []
    for p, y, name in (('p_right', 'right', 'the listed period is right'), ('ptwo', 'two', 'right up to a factor of two')):
        print(f'\n===== {name}: said and found (by ASAS-SN), north and south')
        for by, g in (('all', np.zeros(len(M), int)), ('in DR3', M.in_dr3), ('kind', M.kind), ('ASAS-SN type', M.type), ('stated odds', pd.cut(M[p], [0, .1, .3, .5, .7, .9, .98, 1.001], right=False)), ('period', pd.cut(M.period, [0, .5, 1, 2, 5, 10, 1e5])), ('G', pd.cut(M.g_mag, [0, 12, 13, 14, 15, 16, 22]))):
            R = M.groupby([np.asarray(g.astype(str)) if by != 'all' else g, 'south']).apply(lambda v: row(v, p, y), include_groups=False).unstack(); W = pd.DataFrame({'north n': R['n'][False], 'said ': R['said'][False], 'found ': R['found'][False], 'south n': R['n'][True], 'said': R['said'][True], 'found': R['found'][True], 'south - north': R['diff'][True] - R['diff'][False], 'err': np.hypot(R['err'][True], R['err'][False])}); print('\nby', by); print(W.round(3).to_string())
            if by in ('all', 'stated odds'): worry += [(name, by, k, round(r['south - north'], 3), round(r['err'], 3)) for k, r in W.iterrows() if r['south n'] >= 200 and r['south - north'] < -.05 and r['south - north'] < -3 * r['err']]
    print('\nwhere the south falls short of the north by the rule at the top:', worry or 'nowhere')
    T['listed'] = False; T.loc[M.row, 'listed'] = True; B = T[(T.g_mag > 12) & (T.g_mag < 15)].copy(); B['kind'] = np.where(B.gaia_class.isin(BROAD), 'broad', 'narrow'); B['band'] = pd.cut(B.dec, [-90, -60, -28, 0, 30, 90]); B['odds'] = pd.cut(B.p_good2, [0, .1, .5, .9, .98, 1.001], right=False); print("\n===== share of the table's stars (G 12 to 15) that ASAS-SN lists as eclipsing binaries, by declination"); g = B.groupby(['kind', 'odds', 'band'], observed=True).listed.agg(['size', 'mean']); print((g['mean'].round(3).astype(str) + ' (' + g['size'].astype(str) + ')').unstack().to_string())
    M[['source_id', 'ASASSN-V', 'type', 'Per', 'period', 'rel', 'p_right', 'ptwo', 'dec', 'g_mag', 'gaia_class', 'in_dr3', 'sep']].to_parquet('south_check.parquet', index=False)
    # ASAS-SN's own errors, by OGLE's periods: stars of OGLE's bulge and disk fields that all three list, Gaia's period being OGLE's
    F = pd.read_parquet('table-public.parquet'); F = F[(F.sky == 'ogle') & F.ogle_id.notna() & F.ra.notna()].reset_index(drop=True); d, i = cKDTree(unit(F.ra, F.dec)).query(unit(A.RAJ2000, A.DEJ2000)); N = A[arcsec(d) < NEAR].reset_index(drop=True); N = pd.concat([N, F.iloc[i[arcsec(d) < NEAR]].reset_index(drop=True)], axis=1); N = N[N.ogle_relation == '1/1']; N['rel'] = agree(N.period.to_numpy(), N.Per.to_numpy(), N.step.to_numpy())
    print("\n===== ASAS-SN's own errors: stars whose period in Gaia is OGLE's; ASAS-SN's says Gaia's is right, half, double or neither"); print(pd.crosstab(N.type, N.rel, normalize='index', margins=True).round(3).to_string()); print(N.type.value_counts().to_dict(), '; those the table gives p_right over 0.98:', int((N.p_right > .98).sum()), 'of which agree', round((N.rel[N.p_right > .98] == 'right').mean(), 3))
    print('\noutside OGLE, p_right over 0.98, by type:'); print(pd.crosstab(M.type[M.p_right > .98], M.rel[M.p_right > .98], normalize='index', margins=True).round(3).to_string())
