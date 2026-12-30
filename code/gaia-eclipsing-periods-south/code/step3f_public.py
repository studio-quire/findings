"""3a-flux's rows of step 3's public table (design-step3f.md; step3_public.py is the pattern and its columns are the same),
and the table's next version: 3a's 2,816 rows and these together, with `part` (3a or 3a-flux), Gaia's correlation
(`gaia_corr`, beside `gaia_ratio`: design-step3f.md > "The tests read, with both reviews") and Gaia's readings inside the
dips (`gaia_inside`: where it is 0 or 1 the depth is ASAS-SN's, for a blend a lower limit; design > "What each star gets").
- The answers and odds are step3f_table.published's: rule (ii), the after-test rule, the frozen odds with the one-dip cap
  from the run's own columns. The stars set apart get no period and no Gaia verdict; `apart` says why.
- Errors under step3f_ephem's model (`step3f/ephem-errors.json`) times the test's factors (`step3f/ready-ephem-test3f.txt`);
  the period given is the ephemeris fit's where that worked (it moves the scored one by well under a cycle).
- As 3a's: an eclipse time outside the readings, or unknown to a twentieth of a cycle, is `poor`; one eclipse fitted as
  two (`one_dip_a_cycle`, from the ephemeris) empties the other eclipse's columns, and such an answer has p_right at most
  half its p_two, as the page's column says (the scorer's own one-dip test, on the run's columns, is applied as well);
  `near_day` within 0.3% of 1, 2 or 3 days.
- `test_set`: css3f's six are stars to solve, run with the others by the same frozen path.
  python step3f_public.py gaps     -> step3f/gaps.parquet (a share job: reads every answer's readings, flux reader)
  python step3f_public.py build    -> step3f/public.parquet, and a count
  python step3f_public.py combine  -> step3/public-v2.parquet: 3a's rows as published, then these
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys, json, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
from step2_gaps import longest_gap
from step2_ephem_check import scaled, GOOD

CURVES = 'asassn/v3'
TESTS = ('css3f',)


def gaps():
    import newp as N
    from asassn_flux import read as read_flux
    from step3_run import gaia_for
    T = pd.read_parquet('step3f/table.parquet'); T = T[T.a3f]; G, _ = gaia_for(list(T.source_id)); rows = []
    print(time.strftime('%m-%d %H:%M'), len(T), 'answers; Gaia curves for', len(G), flush=True)
    for k, r in enumerate(T[['source_id', 'period']].itertuples(index=False)):
        f = f'{CURVES}/{r.source_id}.csv'; z = read_flux(f)[0] if os.path.exists(f) else None
        a = N.join(G.get(r.source_id), z); t = a[:, 0]; zt = a[:, 3] >= 10
        rows.append(dict(source_id=r.source_id, gap_asassn=longest_gap(t[zt], r.period), gap_both=longest_gap(t, r.period), n_asassn_used=int(zt.sum()), n_gaia_used=int((~zt).sum()),
                         t_first=float(t.min()) + 2455197.5, t_last=float(t.max()) + 2455197.5))
        if k % 500 == 499: print(k + 1, flush=True)
    D = pd.DataFrame(rows); D.to_parquet('step3f/gaps.parquet', index=False)
    q = lambda v: np.round(np.quantile(v, [.5, .9, .99]), 3).tolist()
    print(time.strftime('%m-%d %H:%M'), 'done. longest gap in the cycle, quantiles .5 .9 .99: ASAS-SN alone', q(D.gap_asassn), '| with Gaia', q(D.gap_both))


def build():
    from step3_test import crowding
    from step3_ephem import time_error
    S = pd.read_parquet('step3f/solve3f.parquet')[['source_id', 'p_binary', 'p_other']]
    S = S.merge(pd.read_parquet('table-public.parquet', columns=['source_id', 'ra', 'dec', 'g_mag', 'period']).rename(columns=dict(period='gaia_period')), on='source_id', how='left')
    S = S[['source_id', 'ra', 'dec', 'g_mag', 'gaia_period', 'p_binary', 'p_other']]
    T = pd.read_parquet('step3f/table.parquet'); a3 = T.a3f.to_numpy()
    for c in ('period', 'p_two', 'p_right'): T.loc[~a3, c] = np.nan
    T['agrees'] = np.where(a3 & (T.route == 'joint').to_numpy(), T.agrees, np.nan)
    T['answer'] = np.where(a3, T.route, 'set apart')
    T['apart'] = T.apart.replace('', np.nan)
    M = json.load(open('step3f/ephem-errors.json')); f = json.load(open('step3f/ready-ephem-test3f.txt')); fP, fT = f['periods']['factor'], f['times']['factor']
    E = pd.read_parquet('step3f/ephem-solve3f.parquet'); F = E[['source_id', 'e_flag']]; E = E[E.e_flag.isin(GOOD) & E.source_id.isin(T.source_id[a3])].copy(); Tspan = E.e_cycles * E.e_period
    E['period_error'] = fP * scaled(E.e_period, E.e_period_error, Tspan, M['k'], M['a']); E['epoch_error'] = fT * time_error(E.e_epoch_error, M['k']); E['epoch2_error'] = fT * time_error(E.e_epoch2_error, M['k'])
    D = S.merge(T[['source_id', 'answer', 'apart', 'period', 'p_two', 'p_right', 'ztf_period', 'agrees', 'word', 'ratio', 'corr', 'liked', 'inside', 'nz', 'ng', 'a_excess', 'sigma1', 'sigma2']], on='source_id', how='left')
    D = D.merge(E[['source_id', 'e_period', 'period_error', 'e_epoch', 'epoch_error', 'e_epoch_corr', 'e_epoch2', 'epoch2_error', 'e_gap', 'e_gap_error', 'e_depth', 'e_depth2', 'e_alike']], on='source_id', how='left')
    D = D.merge(F[F.source_id.isin(T.source_id[a3])], on='source_id', how='left')
    D['period'] = np.where(D.e_period.notna(), D.e_period, D.period); D = D.drop(columns='e_period')
    apart = (D.answer != 'witness') & (D.answer != 'joint')
    D.loc[apart, ['ztf_period', 'word', 'ratio', 'corr', 'liked', 'inside']] = np.nan
    D = D.rename(columns=dict(ztf_period='asassn_period', agrees='asassn_agrees', word='gaia_says', ratio='gaia_ratio', corr='gaia_corr', liked='gaia_rival', inside='gaia_inside', nz='n_asassn', ng='n_gaia', a_excess='blend_excess',
                              e_epoch='epoch_bjd_tdb', e_epoch_corr='epoch_period_corr', e_epoch2='epoch_other_bjd_tdb', epoch2_error='epoch_other_error', e_gap='other_phase',
                              e_gap_error='other_phase_error', e_depth='depth', e_depth2='depth_other', e_alike='depths_alike', e_flag='ephemeris'))
    D['crowding'] = [crowding(s) for s in D.source_id]
    G = pd.read_parquet('step3f/gaps.parquet')[['source_id', 'gap_asassn', 'gap_both', 't_first', 't_last']]; D = D.merge(G, on='source_id', how='left')
    off = D.epoch_bjd_tdb.notna() & ((D.epoch_bjd_tdb < D.t_first) | (D.epoch_bjd_tdb > D.t_last) | (D.epoch_error > D.period / 20)) & D.ephemeris.isin(['ok', 'one dip unseen'])
    D.loc[off, 'ephemeris'] = 'poor'; D = D.drop(columns=['t_first', 't_last'])
    sep = np.minimum(D.other_phase, 1 - D.other_phase)
    D['one_dip_a_cycle'] = np.where(D.other_phase.notna(), (sep < .05) | (sep < 2 * (D.sigma1 + D.sigma2)), np.nan); one = D.one_dip_a_cycle == 1
    D.loc[one, ['epoch_other_bjd_tdb', 'epoch_other_error', 'other_phase', 'other_phase_error', 'depth_other']] = np.nan; D['depths_alike'] = D.depths_alike.astype(object); D.loc[one, 'depths_alike'] = None
    D['one_dip_a_cycle'] = D.one_dip_a_cycle.map({1.: True, 0.: False}); D = D.drop(columns=['sigma1', 'sigma2'])
    od = D.answer.isin(['witness', 'joint']) & (D.one_dip_a_cycle == True)
    capped = od & (D.p_right > D.p_two / 2 + 1e-12)
    print('one dip a cycle by the ephemeris:', int(od.sum()), 'answers;', int(capped.sum()), 'of them not already capped by the run\'s own test, now capped')
    D.loc[od, 'p_right'] = np.minimum(D.loc[od, 'p_right'], D.loc[od, 'p_two'] / 2)
    D['near_day'] = np.where(D.period.notna(), np.any([np.abs(D.period / d - 1) < .003 for d in (1, 2, 3)], axis=0), np.nan); D['near_day'] = D.near_day.map({1.: True, 0.: False})
    D['asassn_agrees'] = D.asassn_agrees.map({1.: True, 0.: False, True: True, False: False})
    for b in ('depths_alike', 'one_dip_a_cycle', 'near_day', 'asassn_agrees'): D[b] = D[b].astype('boolean')
    t = {}
    for n in TESTS:
        for s in pd.read_parquet(f'step3f/{n}.parquet').source_id: t.setdefault(int(s), n)
    D['test_set'] = D.source_id.map(t)
    return D


def combine():
    """3a's rows exactly as published (step3/public.parquet), with `part`, `gaia_corr` and `gaia_inside` added, then 3a-flux's."""
    A = pd.read_parquet('step3/public.parquet'); B = pd.read_parquet('step3f/public.parquet')
    C = pd.read_parquet('step3/table.parquet', columns=['source_id', 'corr', 'inside']); A = A.merge(C, on='source_id', how='left').rename(columns={'corr': 'gaia_corr', 'inside': 'gaia_inside'})
    A.loc[~A.answer.isin(['witness', 'joint']), ['gaia_corr', 'gaia_inside']] = np.nan
    cols = [c for c in A.columns if c not in ('gaia_corr', 'gaia_inside')]
    cols.insert(cols.index('gaia_ratio') + 1, 'gaia_corr'); cols.insert(cols.index('gaia_rival') + 1, 'gaia_inside')
    cols = ['source_id', 'part'] + [c for c in cols if c != 'source_id']
    A['part'], B['part'] = '3a', '3a-flux'
    assert set(B.columns) == set(cols), (set(B.columns) ^ set(cols))
    D = pd.concat([A[cols], B[cols]], ignore_index=True)
    P = pd.read_parquet('step3/public.parquet'); same = D[D.part == '3a'].drop(columns=['part', 'gaia_corr', 'gaia_inside']).reset_index(drop=True)
    pd.testing.assert_frame_equal(same[P.columns], P.reset_index(drop=True), check_dtype=False)
    assert not D.source_id.duplicated().any()
    D.to_parquet('step3/public-v2.parquet', index=False)
    print('step3/public-v2.parquet:', len(D), 'stars;', D.groupby('part').answer.value_counts().unstack(fill_value=0).to_dict('index'), "| 3a's rows as published")
    return D


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'gaps': gaps()
    elif cmd == 'combine': combine()
    elif cmd == 'build':
        D = build(); D.to_parquet('step3f/public.parquet', index=False)
        print(len(D), 'stars;', D.answer.value_counts().to_dict(), '| apart:', D.apart.value_counts().to_dict())
        a = D[D.answer.isin(['witness', 'joint'])]
        print('answered:', len(a), '| p_two over 0.9:', int((a.p_two > .9).sum()), '| mean p_right', round(float(a.p_right.mean()), 3), '| with an error:', int(a.period_error.notna().sum()),
              '| ephemeris', a.ephemeris.value_counts(dropna=False).to_dict(), '| test stars', D.test_set.value_counts().to_dict())
