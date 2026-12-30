"""Step 3a's public table: every star of solve3a (the south under G 16 and the north brighter than G 12.5, 2,816), with step
2's columns where they apply and ASAS-SN's where ZTF's were (design-step3.md, "The tests read, with both reviews" for the
answers and odds, "Ephemerides" for the errors and times; step2_table.py is the pattern).
- The answers are step3_table.published's: 3a's (`witness`, `joint`) with the post-test odds; the stars listed apart (no
  ASAS-SN answer, heavy blends without Gaia's yes, `joint` on under 200 visits) are part 5's, Gaia's readings alone or
  nearly, and get no period here: `answer` says `set apart` and `apart` why.
- Errors under step3_ephem's model (`step3/ephem-errors.json`) times the test's factors (`step3/ready-ephem-test3.txt`:
  both 1); the period given is the ephemeris fit's where that worked (it moves the scored one by well under a cycle).
- As step 2's: an eclipse time outside the readings, or unknown to a twentieth of a cycle, is `poor`; one eclipse fitted
  as two (`one_dip_a_cycle`) empties the other eclipse's columns; `near_day` within 0.3% of 1, 2 or 3 days.
- New beside step 2's: `crowding` (V3's share of the aperture's flux from other stars, %), `blend_excess` (V3's catalogue g
  less the measured g, mag), `asassn_agrees` (a `joint` answer is ASAS-SN's own period, half or double, within 0.5%:
  shown on the page, not used in the odds), `test_set` (the test set a star was also drawn into: tess3, css3, agree3).
- A star set apart keeps only what says why (visits, crowding, blend excess): no ASAS-SN period and no Gaia verdict.
- An answer with one dip a cycle has p_right at most half its p_two (after the tests: the orbit or half of it, and the samples disagree on how often).
  python step3_public.py gaps      -> step3/gaps.parquet (a share job: reads every star's readings)
  python step3_public.py build     -> step3/public.parquet, and a count
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-29."""
import os, sys, json, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
from step2_gaps import longest_gap
from step2_ephem_check import scaled, GOOD

CURVES = 'asassn/v3'
TESTS = ('tess3', 'css3', 'agree3')


def gaps():
    import newp as N
    from asassn_read import read as read_asassn
    from step3_run import gaia_for
    T = pd.read_parquet('step3/table.parquet'); T = T[T.a3]; G, _ = gaia_for(list(T.source_id)); rows = []
    print(time.strftime('%m-%d %H:%M'), len(T), 'answers; Gaia curves for', len(G), flush=True)
    for k, r in enumerate(T[['source_id', 'period']].itertuples(index=False)):
        f = f'{CURVES}/{r.source_id}.csv'; z = read_asassn(f)[0] if os.path.exists(f) else None
        a = N.join(G.get(r.source_id), z); t = a[:, 0]; zt = a[:, 3] >= 10
        rows.append(dict(source_id=r.source_id, gap_asassn=longest_gap(t[zt], r.period), gap_both=longest_gap(t, r.period), n_asassn_used=int(zt.sum()), n_gaia_used=int((~zt).sum()),
                         t_first=float(t.min()) + 2455197.5, t_last=float(t.max()) + 2455197.5))
        if k % 500 == 499: print(k + 1, flush=True)
    D = pd.DataFrame(rows); D.to_parquet('step3/gaps.parquet', index=False)
    q = lambda v: np.round(np.quantile(v, [.5, .9, .99]), 3).tolist()
    print(time.strftime('%m-%d %H:%M'), 'done. longest gap in the cycle, quantiles .5 .9 .99: ASAS-SN alone', q(D.gap_asassn), '| with Gaia', q(D.gap_both))
    for c in (.05, .1, .2): print(f'  ASAS-SN leaves a gap over {c}: {int((D.gap_asassn > c).sum())}; of those, Gaia leaves one over {c} too: {int(((D.gap_asassn > c) & (D.gap_both > c)).sum())}')


def build():
    from step3_test import crowding
    from step3_ephem import time_error
    S = pd.read_parquet('step3/solve3a.parquet')[['source_id', 'p_binary', 'p_other']]
    S = S.merge(pd.read_parquet('table-public.parquet', columns=['source_id', 'ra', 'dec', 'g_mag', 'period']).rename(columns=dict(period='gaia_period')), on='source_id', how='left')
    S = S[['source_id', 'ra', 'dec', 'g_mag', 'gaia_period', 'p_binary', 'p_other']]
    T = pd.read_parquet('step3/table.parquet'); a3 = T.a3.to_numpy()
    for c in ('period', 'p_two', 'p_right'): T.loc[~a3, c] = np.nan
    T['agrees'] = np.where(a3 & (T.route == 'joint').to_numpy(), T.agrees, np.nan)
    T['answer'] = np.where(a3, T.route, np.where(T.route.isin(['witness', 'joint']), 'set apart', "can't say"))
    T['apart'] = T.apart.replace('', np.nan)
    M = json.load(open('step3/ephem-errors.json')); f = json.load(open('step3/ready-ephem-test3.txt')); fP, fT = f['periods']['factor'], f['times']['factor']
    E = pd.read_parquet('step3/ephem-solve3a.parquet'); F = E[['source_id', 'e_flag']]; E = E[E.e_flag.isin(GOOD) & E.source_id.isin(T.source_id[a3])].copy(); Tspan = E.e_cycles * E.e_period
    E['period_error'] = fP * scaled(E.e_period, E.e_period_error, Tspan, M['k'], M['a']); E['epoch_error'] = fT * time_error(E.e_epoch_error, M['k']); E['epoch2_error'] = fT * time_error(E.e_epoch2_error, M['k'])
    D = S.merge(T[['source_id', 'answer', 'apart', 'period', 'p_two', 'p_right', 'ztf_period', 'agrees', 'word', 'ratio', 'liked', 'nz', 'ng', 'a_excess', 'sigma1', 'sigma2']], on='source_id', how='left')
    D = D.merge(E[['source_id', 'e_period', 'period_error', 'e_epoch', 'epoch_error', 'e_epoch_corr', 'e_epoch2', 'epoch2_error', 'e_gap', 'e_gap_error', 'e_depth', 'e_depth2', 'e_alike']], on='source_id', how='left')
    D = D.merge(F[F.source_id.isin(T.source_id[a3])], on='source_id', how='left')
    D['period'] = np.where(D.e_period.notna(), D.e_period, D.period); D = D.drop(columns='e_period')
    apart = (D.answer != 'witness') & (D.answer != 'joint')      # set apart: nothing in the row that reads as an answer (Opus 5.6's page review, B7)
    D.loc[apart, ['ztf_period', 'word', 'ratio', 'liked']] = np.nan
    D = D.rename(columns=dict(ztf_period='asassn_period', agrees='asassn_agrees', word='gaia_says', ratio='gaia_ratio', liked='gaia_rival', nz='n_asassn', ng='n_gaia', a_excess='blend_excess',
                              e_epoch='epoch_bjd_tdb', e_epoch_corr='epoch_period_corr', e_epoch2='epoch_other_bjd_tdb', epoch2_error='epoch_other_error', e_gap='other_phase',
                              e_gap_error='other_phase_error', e_depth='depth', e_depth2='depth_other', e_alike='depths_alike', e_flag='ephemeris'))
    D['crowding'] = [crowding(s) for s in D.source_id]
    G = pd.read_parquet('step3/gaps.parquet')[['source_id', 'gap_asassn', 'gap_both', 't_first', 't_last']]; D = D.merge(G, on='source_id', how='left')
    off = D.epoch_bjd_tdb.notna() & ((D.epoch_bjd_tdb < D.t_first) | (D.epoch_bjd_tdb > D.t_last) | (D.epoch_error > D.period / 20)) & D.ephemeris.isin(['ok', 'one dip unseen'])
    D.loc[off, 'ephemeris'] = 'poor'; D = D.drop(columns=['t_first', 't_last'])
    sep = np.minimum(D.other_phase, 1 - D.other_phase)
    D['one_dip_a_cycle'] = np.where(D.other_phase.notna(), (sep < .05) | (sep < 2 * (D.sigma1 + D.sigma2)), np.nan); one = D.one_dip_a_cycle == 1
    D.loc[one, ['epoch_other_bjd_tdb', 'epoch_other_error', 'other_phase', 'other_phase_error', 'depth_other']] = np.nan; D['depths_alike'] = D.depths_alike.astype(object); D.loc[one, 'depths_alike'] = None
    D['one_dip_a_cycle'] = D.one_dip_a_cycle.map({1.: True, 0.: False}); D = D.drop(columns=['sigma1', 'sigma2'])
    # after the tests (Opus 5.6's page review, A2; chosen after looking): a `witness` answer with one dip a cycle is the orbit or half of it about equally often
    # (exactly right in the tests outside the bulge 12 of 31, in development outside it 19 of 20, in all 37 of 71), so its p_right is half its p_two
    # the same holds for the four `joint` ones at the cap (Fable's second look; `joint` one-dip answers were exactly right 3 of 6 in the tests, 4 of 6 in development);
    # the `joint` ones below the cap already have less (p_two x 8/17)
    od = D.answer.isin(['witness', 'joint']) & (D.one_dip_a_cycle == True); D.loc[od, 'p_right'] = np.minimum(D.loc[od, 'p_right'], D.loc[od, 'p_two'] / 2)
    D['near_day'] = np.where(D.period.notna(), np.any([np.abs(D.period / d - 1) < .003 for d in (1, 2, 3)], axis=0), np.nan); D['near_day'] = D.near_day.map({1.: True, 0.: False})
    D['asassn_agrees'] = D.asassn_agrees.map({1.: True, 0.: False, True: True, False: False})
    for b in ('depths_alike', 'one_dip_a_cycle', 'near_day', 'asassn_agrees'): D[b] = D[b].astype('boolean')
    t = {}
    for n in TESTS:
        for s in pd.read_parquet(f'step3/{n}.parquet').source_id: t.setdefault(int(s), n)
    D['test_set'] = D.source_id.map(t)
    return D


if __name__ == '__main__':
    if sys.argv[1] == 'gaps': gaps(); sys.exit()
    D = build(); D.to_parquet('step3/public.parquet', index=False)
    print(len(D), 'stars;', D.answer.value_counts().to_dict(), '| apart:', D.apart.value_counts().to_dict())
    a = D[D.answer.isin(['witness', 'joint'])]
    print('answered:', len(a), '| p_two over 0.9:', int((a.p_two > .9).sum()), '| mean p_two', round(float(a.p_two.mean()), 3), '| with an error:', int(a.period_error.notna().sum()),
          '| ephemeris', a.ephemeris.value_counts(dropna=False).to_dict(), '| test stars', D.test_set.value_counts().to_dict())
