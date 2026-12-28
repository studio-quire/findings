"""Second look at the revised page, Claude Fable 5.2, 2026-12-27. Run from runs/sky. Light: reads the table and the small step2 files only."""
import numpy as np, pandas as pd
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])].copy(); print(len(T), len(A))
G = pd.read_parquet('step2/gaps.parquet'); A = A.merge(G, on='source_id', how='left', suffixes=('', '_g'))
SETS = ('solve', 'outside', 'tess', 'css')
E = pd.concat([pd.read_parquet(f'step2/ephem-{n}.parquet') for n in SETS], ignore_index=True).drop_duplicates('source_id')
R = pd.concat([pd.read_parquet(f'step2/run-{n}.parquet') for n in SETS], ignore_index=True).drop_duplicates('source_id')
A = A.merge(E[['source_id', 'e_flag', 'e_gap', 'e_epoch', 'e_epoch_error']], on='source_id', how='left').merge(R[['source_id', 'sigma1', 'sigma2']], on='source_id', how='left')

print('\n(a) the carried-forward date: JD 2462502.5 is', pd.Timestamp('2000-01-01') + pd.Timedelta(days=2462502.5 - 2451544.5))
e = A[A.epoch_error.notna() & A.period_error.notna() & A.ephemeris.isin(['ok', 'one dip unseen'])]
for name, jd in (('2028-01-01 (the end of 2027)', 2461771.5), ('2027-07-01', 2461587.5), ('2030-01-01 (the code)', 2462502.5)):
    n = np.round((jd - e.epoch_bjd_tdb) / e.period); sm = np.sqrt(e.epoch_error ** 2 + (n * e.period_error) ** 2) * 1440
    print('  ', name, {r: (round(float(np.median(sm[e.answer == r])), 1), round(float(np.quantile(sm[e.answer == r], .9)), 1)) for r in ('witness', 'joint')})

print('\n(b) poor:', (A.ephemeris == 'poor').sum(), '| the fit\'s own flag poor:', (A.e_flag == 'poor').sum())
new = A[(A.ephemeris == 'poor') & (A.e_flag != 'poor')]; out = (new.epoch_bjd_tdb < new.t_first) | (new.epoch_bjd_tdb > new.t_last); big = new.epoch_error > new.period / 20
print('   made poor by the table:', len(new), '| outside the readings', int(out.sum()), new[out].answer.value_counts().to_dict(), '| error over a twentieth only', int((big & ~out).sum()), '| was', new.e_flag.value_counts().to_dict())
old = A[A.e_flag == 'poor']; print('   the fit\'s own poor that are outside the readings too:', int(((old.epoch_bjd_tdb < old.t_first) | (old.epoch_bjd_tdb > old.t_last)).sum()))
allout = A[A.epoch_bjd_tdb.notna() & ((A.epoch_bjd_tdb < A.t_first) | (A.epoch_bjd_tdb > A.t_last))]; print('   all with a time outside the readings:', len(allout), allout.answer.value_counts().to_dict(), allout.ephemeris.value_counts().to_dict(), '| over 0.9:', int((allout.p_two > .9).sum()))
yrs = (allout.epoch_bjd_tdb - 2451544.5) / 365.25 + 2000; print('   their years:', np.round(np.quantile(yrs, [0, .1, .5, .9, 1]), 1), '| how far outside, days, median', float(np.median(np.maximum(allout.t_first - allout.epoch_bjd_tdb, allout.epoch_bjd_tdb - allout.t_last))))
mid = (A.t_first + A.t_last) / 2; off = (A.epoch_bjd_tdb - mid).abs() / (A.t_last - A.t_first); ok = A.ephemeris.isin(['ok', 'one dip unseen'])
print('   still ok or one dip unseen, the time further than 0.25, 0.4 of the span from the readings\' middle:', int((ok & (off > .25)).sum()), int((ok & (off > .4)).sum()), 'of', int(ok.sum()))
print('   |corr| over 0.1 by flag:', A[A.epoch_period_corr.abs() > .1].ephemeris.value_counts().to_dict())

print('\n(c) one_dip_a_cycle:', (A.one_dip_a_cycle == True).sum()); one = A[A.one_dip_a_cycle == True].copy(); sep = np.minimum(one.e_gap, 1 - one.e_gap); ss = one.sigma1 + one.sigma2
print('   by 0.05 of a cycle:', int((sep < .05).sum()), '| by the widths only:', int((sep >= .05).sum()), '| their separations:', np.round(np.quantile(sep[sep >= .05], [0, .25, .5, .75, 1]), 3) if (sep >= .05).any() else None)
print('   sigma1 + sigma2 over the table, quantiles:', np.round(np.nanquantile(A.sigma1 + A.sigma2, [.5, .9, .99, 1]), 3))
w = one[sep >= .05]; print('   the widths-only ones: route', w.answer.value_counts().to_dict(), '| over 0.9', int((w.p_two > .9).sum()), '| separation over 0.2:', int((sep[sep >= .05] > .2).sum()), '| over 0.4:', int((sep[sep >= .05] > .4).sum()))
print('   separation of the two bells in units of the stated time error (flagged, with an ephemeris): quantiles', np.round(np.nanquantile((sep * one.period / one.epoch_error), [.1, .5, .9]), 1), '| in minutes', np.round(np.nanquantile(sep * one.period * 1440, [.1, .5, .9]), 0))
print('   flagged: ephemeris', one.ephemeris.value_counts().to_dict())
print('   not flagged but other_phase empty/nan with ephemeris ok:', int(((A.one_dip_a_cycle != True) & A.other_phase.isna() & (A.ephemeris == 'ok')).sum()), '| one_dip_a_cycle null among answers:', int(A.one_dip_a_cycle.isna().sum()))

print('\n(d) piles near d days, within 0.3%, against the five bands of that width either side')
jz = A[(A.answer == 'joint') & A.ztf_period.notna()]; jn = A[(A.answer == 'joint') & A.ztf_period.isna()]; wz = A[A.answer == 'witness']
def pile(v, d): x = np.abs(np.log(v.period / d)); w = np.log(1.003); return int((x < w).sum()), int(((x >= w) & (x < 6 * w)).sum()) / 5
for d in (1 / 4, 1 / 3, .5, 2 / 3, 1, 1.5, 2, 3, 4, 5, 6):
    print(f'   {d:.3f} d: joint with a ZTF search {pile(jz, d)} | joint without {pile(jn, d)} | witness {pile(wz, d)}')
sid = 0.99727; print('   the same at sidereal days (0.99727):', [(k, pile(jz, k * sid)) for k in (.5, 1, 2, 3)])
nd = A[A.near_day == True]; print('   near_day:', len(nd), nd.answer.value_counts().to_dict(), '| joint without a ZTF search', int(((nd.answer == 'joint') & nd.ztf_period.isna()).sum()), '| over 0.9:', int((nd.p_two > .9).sum()), '| joint with a ZTF search over 0.9', int(((nd.answer == 'joint') & nd.ztf_period.notna() & (nd.p_two > .9)).sum()))
wg = A[(A.answer == 'witness') & (A.gap_ztf > .1)]; print('   witness with gap_ztf over 0.1:', len(wg), '| near_day', int((wg.near_day == True).sum()), '| within 0.3% of any whole day to 10:', int(np.any([np.abs(wg.period / d - 1) < .003 for d in range(1, 11)], axis=0).sum()), '| within 1%:', int(np.any([np.abs(wg.period / d - 1) < .01 for d in range(1, 11)], axis=0).sum()))
x = A[(A.period - 3.989).abs() < .002]; print(x[['source_id', 'answer', 'period', 'near_day', 'gap_ztf', 'gap_both', 'found_in', 'p_two']].to_string())

print('\n(e) ZTF readings under 60:', int((A.n_ztf < 60).sum()), '| none', int((A.n_ztf == 0).sum()), '| 1 to 59', int(((A.n_ztf > 0) & (A.n_ztf < 60)).sum()), '| of the under 60, ZTF readings in the joint search (n_ztf_used > 0):', int(((A.n_ztf < 60) & (A.n_ztf_used > 0)).sum()), '| 20 to 59:', int(((A.n_ztf >= 20) & (A.n_ztf < 60)).sum()))
print('   no ztf_period but 60 or more:', int((A.ztf_period.isna() & (A.n_ztf >= 60)).sum()), '| of them ZTF used in the joint search:', int((A.ztf_period.isna() & (A.n_ztf >= 60) & (A.n_ztf_used > 0)).sum()))
print('\n(f) depth over 2.5:', int((A.depth > 2.5).sum()), '| joint over 0.9 (not at cap)', int(((A.answer == 'joint') & (A.p_two > .9) & (A.p_two < .9699)).sum()), '| joint at the cap', int(((A.answer == 'joint') & (A.p_two >= .9699)).sum()))
print('   gaia_rival over 1, witness:', int(((A.answer == 'witness') & (A.gaia_rival > 1)).sum()))
