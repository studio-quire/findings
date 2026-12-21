"""The published table looked at through TESS, after its tests and its publication (12-21): two published lists of eclipsing binaries that neither the model nor its tests had used.
  Prsa et al. 2022, ApJS 258, 16 (4,584 binaries of TESS's first two years, bright; VizieR J/ApJS/258/16)
  Kostov et al. 2025, ApJS 279, 50 (10,001, each looked at by people; J/ApJS/279/50): table 3, 7,936 that nobody had listed; table 4, 2,065 known ones whose published period they put right, so chosen for wrong periods: shown apart
TESS watches from space for weeks on end: no daily alias, and nothing in common with OGLE or ZTF. Its weak sides: pixels of 21 arcsec; periods less sharp than Gaia's (of the pairs that agree, 99% do to 0.09% in Prsa's list and 0.22% in Kostov's); few periods over two weeks; half the period where
the two eclipses look alike. So a star agrees here if TESS's period is within 0.5% of Gaia's, its half or its double (a first look with the table's own rule, a quarter of a cycle in 1,900 days, had counted TESS's
rounding as disagreement; this tolerance was set after seeing that). Since these stars are binaries, it's the odds of the period given a binary that are compared: 1 - p_other, and p_right.
  python tess_check.py get      the lists, to tess/
  python tess_check.py match    the table's stars within 2 arcsec of one of them, to tess/check.csv (half a minute)
  python tess_check.py          the numbers of the page
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import subprocess, sys
import numpy as np, pandas as pd
URL = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-out.max=unlimited&-source='; TOL, NEAR = .005, 2.
LISTS = {'kostov3': 'J/ApJS/279/50/table3&-out=TIC,RAJ2000,DEJ2000,Tmag,Per,Depth-pri,Depth-sec,Phase', 'kostov4': 'J/ApJS/279/50/table4', 'prsa': 'J/ApJS/258/16/tess-ebs&-out=TIC,m_TIC,RAJ2000,DEJ2000,Tmag,Per'}

def lists():
    out = []
    for f in LISTS:
        A = pd.read_csv(f'tess/{f}.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True).rename(columns={'Per-TESS': 'Per'}); A = A[A.RAJ2000.str.strip().str.match(r'^\d', na=False)].copy(); A['list'] = f
        for c in ('RAJ2000', 'DEJ2000', 'Per'): A[c] = pd.to_numeric(A[c].str.strip(), errors='coerce')
        A['second'] = np.where(A['Depth-sec'].str.strip().fillna('') != '', 'yes', 'no') if 'Depth-sec' in A else ''; out.append(A[A.Per > 0][['TIC', 'RAJ2000', 'DEJ2000', 'Per', 'list', 'second']])
    return pd.concat(out, ignore_index=True).rename(columns={'Per': 'tess_period'})

def relation(P, tess):
    """Gaia's period beside TESS's: 1/1, 1/2 (Gaia has half), 2/1 (Gaia has twice, TESS half) or other."""
    r = P / tess; return np.select([np.abs(r - 1) < TOL, np.abs(r * 2 - 1) < TOL, np.abs(r / 2 - 1) < TOL], ['1/1', '1/2', '2/1'], 'other')

def match():
    from scipy.spatial import cKDTree
    from truth26 import arcsec, unit
    A = lists(); T = pd.read_parquet('table-public.parquet'); T = T[T.ra.notna()].reset_index(drop=True); d, i = cKDTree(unit(T.ra, T.dec)).query(unit(A.RAJ2000, A.DEJ2000)); A['sep'] = arcsec(d); A['row'] = i; print(len(A), 'entries in the lists;', int((A.sep < NEAR).sum()), 'within 2 arcsec of a table star')
    M = A[A.sep < NEAR].sort_values(['list', 'sep']).reset_index(drop=True); M = pd.concat([M, T.iloc[M.row].reset_index(drop=True)], axis=1); M['gaia_of_tess'] = relation(M.period, M.tess_period)
    M['list'] = M.list.map(dict(prsa='Prsa 2022', kostov3='Kostov 2025 new', kostov4='Kostov 2025 known')); M['TIC'] = M.TIC.astype(int); M['sep'] = M.sep.round(2); M[['source_id', 'list', 'TIC', 'sep', 'tess_period', 'gaia_of_tess', 'second', 'period', 'g_mag', 'dec', 'gaia_class', 'in_dr3', 'sky', 'p_binary', 'p_right', 'p_half', 'p_other', 'p_good', 'p_good2', 'ogle_id', 'ogle_period', 'ogle_relation']].to_csv('tess/check.csv', index=False)

def row(name, v):
    if len(v) == 0: return
    s, f = v.said.mean(), v.two.mean(); e = np.sqrt(np.sum(v.said * (1 - v.said))) / len(v); print(f'  {name:30s} {len(v):5d} stars   up to two: said {s:.1%}, found {f:.1%} (+/- {e:.1%})   as listed: said {v.p_right.mean():.1%}, found {v.right.mean():.1%}; TESS has half {v.halved.mean():.1%}' + ('   <- off by 5 points and 2 errors' if abs(f - s) > .05 and abs(f - s) > 2 * e else ''))

if __name__ == '__main__':
    if sys.argv[1:] == ['get']: [subprocess.check_call(['curl', '-s', '-m', '300', URL + v, '-o', f'tess/{k}.tsv']) for k, v in LISTS.items()]; sys.exit()
    if sys.argv[1:] == ['match']: match(); sys.exit()
    M = pd.read_csv('tess/check.csv', dtype={'ogle_id': str, 'ogle_relation': str}); M['two'] = M.gaia_of_tess != 'other'; M['right'] = M.gaia_of_tess == '1/1'; M['halved'] = M.gaia_of_tess == '2/1'; M['said'] = 1 - M.p_other
    E = M[M.sky == 'else']; K = E[E.list == 'Kostov 2025 known'].drop_duplicates('source_id'); A = E[E.list != 'Kostov 2025 known'].drop_duplicates('source_id')
    print("Outside OGLE's fields, Prsa's list and Kostov's new binaries:"); row('all', A); row("in DR3's list", A[A.in_dr3]); row('new in DR4', A[~A.in_dr3]); row('north of -28', A[A.dec >= -28]); row('south of -28', A[A.dec < -28]); row('south of -28, new in DR4', A[(A.dec < -28) & ~A.in_dr3]); row('brighter than G 12', A[A.g_mag < 12]); row('G 12 to 14', A[A.g_mag.between(12, 14, inclusive='left')]); row('G 14 or fainter', A[A.g_mag >= 14])
    print(' by the stated odds of being right up to a factor of two'); [row(f'{a:.0%} to {b:.0%}', A[(A.said >= a) & (A.said < b + (b == 1))]) for a, b in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, .97), (.97, .99), (.99, 1))]
    print(' by the listed period, days'); [row(f'{a} to {b}', A[(A.period >= a) & (A.period < b)]) for a, b in ((0, .5), (.5, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 10000))]
    print(' by class'); [row(c, v) for c, v in A.groupby('gaia_class')]
    print("Kostov's known binaries, taken into that list for a wrong published period:"); row('all', K)
    g = A[A.p_good > .9]; print(f"The clean list (p_good over 0.9): {len(g)} stars, of which the odds expect {g.p_other.sum():.1f} to be off by more than two; TESS disagrees by more than a factor of two in {(~g.two).sum()} ({(~g.two).mean():.2%}), has half of Gaia's period in {g.halved.sum()}, twice in {(g.two & ~g.right & ~g.halved).sum()}")
    s = M[M.p_right > .99].drop_duplicates('source_id'); h = s[s.halved]; o = h[h.ogle_id.notna()]; print(f"Period against half, all of the sky: where p_right is over 0.99 ({len(s)} stars) TESS's lists have half of Gaia's period in {len(h)}; OGLE lists {len(o)} of these and has Gaia's period in {(o.ogle_relation == '1/1').sum()}"); n = M[M.list == 'Kostov 2025 new']; q = n[(n.p_right > .99) & n.halved]; print(f"  Kostov's new binaries say whether a second eclipse is seen at their period: in {(q.second == 'yes').sum()} of the {len(q)} of these, against {(n[n.right].second == 'yes').mean():.0%} where the periods agree and {(n[n.halved & (n.p_right <= .99)].second == 'yes').mean():.0%} of the other {(n.halved & (n.p_right <= .99)).sum()} with half of Gaia's period")
    O = M[M.ogle_period.notna()].drop_duplicates('source_id'); r = relation(O.ogle_period, O.tess_period); print(f"TESS against OGLE, {len(O)} stars in both: the same period {np.sum(r == '1/1')}, TESS half {np.sum(r == '2/1')}, TESS twice {np.sum(r == '1/2')}, something else {np.sum(r == 'other')}")
    share = lambda v, t: np.minimum.reduce([np.abs(v.period / v.tess_period * k - 1) for k in (1, 2, .5)]) < t; strict = np.logical_or.reduce([np.abs(1 / A.period - k / A.tess_period) < .25 / 1900 for k in (1, 2, .5)])
    print('The tolerance: ' + '; '.join(f"at {t:.1%} {share(A, t).mean():.1%} agree and {(~share(A[A.p_good > .9], t)).sum()} of the clean list don't" for t in (.001, .002, .003, .005, .01)) + f'; by the table\'s own rule (a quarter of a cycle in 1,900 days) {strict.mean():.1%} agree'); print(f'Brighter than G 16: {(A.g_mag < 16).mean():.1%} of these stars')
    w = A[~A.two]; g = np.random.default_rng(0); print(f"Agreement by accident: a wrong Gaia period meets another star's TESS period in {np.mean([np.mean(relation(w.period.to_numpy(), g.choice(A.tess_period.to_numpy(), len(w))) != 'other') for _ in range(300)]):.1%}")
