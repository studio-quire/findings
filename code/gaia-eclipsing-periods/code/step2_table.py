"""Step 2's table (design-step2.md, "What it makes" and "Ephemerides"): every star to solve, north of -28, G 12.5 to 19.5, outside OGLE's fields (27,906), with the period found, its odds and,
for observers, its error and an eclipse time; "can't say" (empty) where there's no answer. The odds are the ones the first test's stars gave (odds-test.json, as the rule fixed before the
second test says); the errors are the fit's under the error model (ephem-errors.json) times whatever the ephemerides' test found (ready-ephem-test.txt); gap_ztf and gap_both from
step2_gaps.py once it has run on the table (it reads the table's periods, so: step2_table.py, step2_gaps.py, step2_table.py).
  python step2_table.py          -> step2/table.parquet, and a count of what is in it so far
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step2_run import odds, BRIGHT
from step2_ephem_check import scaled, time_error, GOOD

SETS = ('solve', 'outside', 'tess', 'css')        # the second test's stars are stars to solve too, run by the same frozen path


def build():
    S = pd.read_parquet('step2/solve.parquet'); S = S[S.g_mag >= BRIGHT][['source_id', 'ra', 'dec', 'g_mag', 'period', 'p_binary', 'p_other']].rename(columns=dict(period='gaia_period'))
    R = pd.concat([pd.read_parquet(f'step2/run-{n}.parquet').assign(found_in=n) for n in SETS if os.path.exists(f'step2/run-{n}.parquet')], ignore_index=True).drop_duplicates('source_id')
    E = pd.concat([pd.read_parquet(f'step2/ephem-{n}.parquet') for n in SETS if os.path.exists(f'step2/ephem-{n}.parquet')], ignore_index=True).drop_duplicates('source_id')
    R = R[R.source_id.isin(S.source_id)]; ans = R.route.isin(['witness', 'joint']); p_two, p_right = odds(R, json.load(open('step2/odds-test.json')))
    R = R.assign(p_two=np.where(ans, p_two, np.nan), p_right=np.where(ans, p_right, np.nan))
    M = json.load(open('step2/ephem-errors.json')); f = json.load(open('ready-ephem-test.txt')) if os.path.exists('ready-ephem-test.txt') else None
    fP, fT = (f['periods']['factor'], f['times']['factor']) if f else (np.nan, np.nan)      # no test yet: errors left empty rather than given untested
    F = E[['source_id', 'e_flag']]; E = E[E.e_flag.isin(GOOD)].copy(); T = E.e_cycles * E.e_period      # every star's flag; errors and times only where the ephemeris is usable
    E['period_error'] = fP * scaled(E.e_period, E.e_period_error, T, M['k'], M['a']); E['epoch_error'] = fT * time_error(E.e_epoch_error, M['k']); E['epoch2_error'] = fT * time_error(E.e_epoch2_error, M['k'])
    D = S.merge(R[['source_id', 'found_in', 'nz', 'ng', 'route', 'period', 'p_two', 'p_right', 'ztf_period', 'word', 'ratio', 'liked']], on='source_id', how='left')
    D = D.merge(E[['source_id', 'e_period', 'period_error', 'e_epoch', 'epoch_error', 'e_epoch_corr', 'e_epoch2', 'epoch2_error', 'e_gap', 'e_gap_error', 'e_depth', 'e_depth2', 'e_alike']], on='source_id', how='left').merge(F, on='source_id', how='left')
    # the period given is the polished one (it moves the scored one by well under a cycle over the span); where the ephemeris failed, the scored one, without an error
    D['period'] = np.where(D.e_period.notna(), D.e_period, D.period); D = D.drop(columns='e_period')
    D = D.rename(columns=dict(nz='n_ztf', ng='n_gaia', word='gaia_says', ratio='gaia_ratio', liked='gaia_rival', e_epoch='epoch_bjd_tdb', e_epoch_corr='epoch_period_corr', e_epoch2='epoch_other_bjd_tdb',
                              epoch2_error='epoch_other_error', e_gap='other_phase', e_gap_error='other_phase_error', e_depth='depth', e_depth2='depth_other', e_alike='depths_alike', e_flag='ephemeris'))
    if os.path.exists('step2/gaps.parquet'):      # how much of the cycle the readings cover (step2_gaps.py; design-step2.md, "What could go wrong", fixed 12-27 23:07)
        D = D.merge(pd.read_parquet('step2/gaps.parquet')[['source_id', 'gap_ztf', 'gap_both', 't_first', 't_last']], on='source_id', how='left')
        # an eclipse time outside the readings comes from a cycle choice that ran away (both reviews of 12-27): poor, as is a time unknown to a twentieth of a cycle
        off = D.epoch_bjd_tdb.notna() & ((D.epoch_bjd_tdb < D.t_first) | (D.epoch_bjd_tdb > D.t_last) | (D.epoch_error > D.period / 20)) & D.ephemeris.isin(['ok', 'one dip unseen'])
        D.loc[off, 'ephemeris'] = 'poor'; D = D.drop(columns=['t_first', 't_last'])
    # one eclipse fitted as two (Opus 5.6's review of 12-27): the other dip closer than 0.05 of a cycle, or than twice the two widths; then the other eclipse's columns describe nothing
    W = R[['source_id', 'sigma1', 'sigma2']]; D = D.merge(W, on='source_id', how='left'); sep = np.minimum(D.other_phase, 1 - D.other_phase)
    D['one_dip_a_cycle'] = np.where(D.other_phase.notna(), (sep < .05) | (sep < 2 * (D.sigma1 + D.sigma2)), np.nan); one = D.one_dip_a_cycle == 1
    D.loc[one, ['epoch_other_bjd_tdb', 'epoch_other_error', 'other_phase', 'other_phase_error', 'depth_other']] = np.nan; D['depths_alike'] = D.depths_alike.astype(object); D.loc[one, 'depths_alike'] = None
    D['one_dip_a_cycle'] = D.one_dip_a_cycle.map({1.: True, 0.: False}); D = D.drop(columns=['sigma1', 'sigma2'])
    # near a whole day (the design's flag; the review's 0.3%): joint answers with a ZTF search pile up within 0.3% of 1, 2 and 3 days
    D['near_day'] = np.where(D.period.notna(), np.any([np.abs(D.period / d - 1) < .003 for d in (1, 2, 3)], axis=0), np.nan); D['near_day'] = D.near_day.map({1.: True, 0.: False})
    for b in ('depths_alike', 'one_dip_a_cycle', 'near_day'): D[b] = D[b].astype('boolean')      # true, false or empty
    D['answer'] = np.where(D.route.isin(['witness', 'joint']), D.route, np.where(D.route.notna(), "can't say", 'not yet run'))
    return D.drop(columns='route')


if __name__ == '__main__':
    D = build(); D.to_parquet('step2/table.parquet', index=False)
    print(len(D), 'stars to solve;', D.answer.value_counts().to_dict()); a = D[D.answer.isin(['witness', 'joint'])]
    print('answered:', len(a), '| said right up to two, mean', round(float(a.p_two.mean()), 3), '| said right, mean', round(float(a.p_right.mean()), 3), '| with an error:', int(a.period_error.notna().sum()))
