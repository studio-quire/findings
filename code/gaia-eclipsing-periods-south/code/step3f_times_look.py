"""3a-flux's eclipse times, a look after THE TEST of the errors (design-step3f.md, "Ephemerides", after the shown sets; the
page's "Errors and eclipse times" for the fainter part). Not a test and not a change to the table: its errors stay as the
rule left them. Both reviews of the page (Fable, Opus 5.6, 12-30) found the page's first advice ("1.6 times too small,
allow 4.5 errors") aimed at the wrong error: the comparison with OGLE-IV tests the eclipse time's own error, the period's
carried to OGLE's cycle and OGLE's own together, and carried forward within ASAS-SN the period's error holds. Opus 5.6's
reading, a floor on the eclipse time of 0.0011 of the period added in quadrature, and Fable's, that the shortfall grows
with crowding, are both printed here on the five OGLE sets (development's disk and bulge, the test, agree3f, bulge3f).
  python step3f_times_look.py          -> printed (kept as sky/logs3f/times-look.txt) and step3f/times-look.parquet
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys, json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_ephem as E3                   # chdir to runs/sky
FLOOR, SETS, END2027 = 0.0011, ('dev_disk_f', 'dev_bulge_f', 'test3f', 'agree3f', 'bulge3f'), 2461771.5
k = json.load(open('step3f/ephem-errors.json'))['k']
crowd = {}
for name in ('dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f', 'test3f-north3f', 'bulge3f', 'agree3f'):
    for part in ('', '-apart'):
        S = pd.read_parquet(f'step3f/scored-{name}{part}.parquet')
        for s, i, c in zip(S.set, S.source_id, S.crowd): crowd[(s, int(i))] = c
A = []
for n in SETS:
    R = pd.read_parquet(f'step3f/ogle-check-{n}.parquet'); R = R[R.status == 'ok'].copy(); R['source_id'] = R.source_id.astype('int64')
    R = R.merge(pd.read_parquet(f'step3f/ephem-{n}.parquet')[['source_id', 'e_epoch_error']], on='source_id', how='left'); R['set'] = n
    R['crowding'] = [crowd.get((n, i), np.nan) for i in R.source_id]; A.append(R)
A = pd.concat(A, ignore_index=True); A = A[A.z_T.notna() & A.dt_err_min.notna()].reset_index(drop=True)
assert A.crowding.notna().all() and A.e_epoch_error.notna().all()
te = E3.time_error(A.e_epoch_error, k) * 1440                 # the table's epoch_error, minutes
tc = np.abs(A.cycles * A.P_err) * 1440                        # my period's error carried to OGLE's cycle
to = np.sqrt(np.maximum(A.dt_err_min ** 2 - te ** 2 - tc ** 2, 0))     # OGLE-IV's own time error
fl = FLOOR * A.P * 1440; dt = np.abs(A.dt_min)
A = A.assign(epoch_error_min=te, carried_min=tc, ogle_min=to, floor_min=fl)


def say(lab, z):
    print(f'  {lab:38s} n {len(z):3d}, median |z| {np.median(z):.2f}, beyond 3 {np.mean(z > 3):5.1%}, within 2 / 3: {np.mean(z < 2):.0%} / {np.mean(z < 3):.0%}, nine in ten within {np.quantile(z, .9):.1f}')


print(f'{len(A)} stars of five OGLE sets with an eclipse-time z; k {k:.3f}; medians of each star\'s shares of the variance as stated: epoch',
      f'{np.median(te ** 2 / A.dt_err_min ** 2):.2f}, carried period {np.median(tc ** 2 / A.dt_err_min ** 2):.2f}, OGLE {np.median(to ** 2 / A.dt_err_min ** 2):.2f}; crowding median {A.crowding.median():.0f}%')
lo, hi = (A.crowding <= 50).to_numpy(), (A.crowding > 50).to_numpy()
for lab, z in (('as tested (all three errors)', dt / A.dt_err_min), ('mine alone (epoch and carried)', dt / np.hypot(te, tc)),
               ('epoch_error x 1.57', dt / np.sqrt((1.57 * te) ** 2 + tc ** 2 + to ** 2)), (f'a floor of {FLOOR} of the period', dt / np.sqrt(te ** 2 + fl ** 2 + tc ** 2 + to ** 2))):
    z = z.to_numpy(); print(lab); say('all', z); say('crowding 50% or under', z[lo]); say('crowding over 50%', z[hi])
    if 'floor' in lab: print('   by set:', {s: round(float(np.median(z[(A.set == s).to_numpy()])), 2) for s in SETS})
print('the floor itself on these stars, minutes: median', round(float(np.median(fl)), 1), '| their epoch_error median', round(float(np.median(te)), 1))
zr = (dt / np.sqrt(te ** 2 + fl ** 2 + tc ** 2)).to_numpy()      # the recipe alone, OGLE's own error not counted (Fable's second look)
print(f'the recipe alone (epoch_error with the floor, and the carried period; OGLE\'s error not counted):'); say('all', zr); say('crowding 50% or under', zr[lo]); say('crowding over 50%', zr[hi])
say('crowding over 80%', zr[(A.crowding > 80).to_numpy()])
for a, b in ((0, 1), (1, 3), (3, 8), (8, 20), (20, 100)):
    m = ((A.P >= a) & (A.P < b)).to_numpy(); say(f'period {a} to {b} days (recipe alone)', zr[m])
zp = np.abs(A.z_P.to_numpy()); print(f'periods: median |z| {np.median(zp):.2f}, beyond 3 {np.mean(zp > 3):.1%} (crowding over 50%: {np.mean(zp[hi] > 3):.1%}, 50% or under: {np.mean(zp[lo] > 3):.1%})')
t = np.abs(A.z_T[A.set == 'test3f'].to_numpy()); rng = np.random.default_rng(3106); b = np.array([np.median(rng.choice(t, len(t))) for _ in range(10000)])
print(f'the test alone: median |z| {np.median(t):.3f}; resampled 10,000 times (seed 3106): 95% from {np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f}, over 0.85 in {np.mean(b > .85):.0%}')
T = pd.read_parquet('step3/public-v2.parquet'); F = T[(T.part == '3a-flux') & T.answer.isin(['witness', 'joint'])]
f = FLOOR * F.period * 1440; print(f"the table's {len(F)} fainter answers: the floor a median {np.median(f):.1f} minutes (quartiles {np.quantile(f, .25):.1f} and {np.quantile(f, .75):.1f}), against epoch_error's {np.median(F.epoch_error * 1440):.1f};",
      f"periods a median {F.period.median():.1f} days, 8 or more {int((F.period >= 8).sum())}, 20 or more {int((F.period >= 20).sum())}, under a day {int((F.period < 1).sum())} (the 528: median {A.P.median():.1f}, 8 or more {int((A.P >= 8).sum())}, 20 or more {int((A.P >= 20).sum())});"
      f" crowding 50% or under {int((F.crowding <= 50).sum())}, over {int((F.crowding > 50).sum())}, median {F.crowding.median():.0f}%; as uncrowded as their median star (<= {F.crowding.median():.0f}%) among the 528: {int((A.crowding <= F.crowding.median()).sum())}")
O = F[F.ephemeris == 'ok']; n = np.round((END2027 - O.epoch_bjd_tdb) / O.period); car = np.abs(n * O.period_error) * 1440; ep = O.epoch_error * 1440; flo = FLOOR * O.period * 1440
s0, s1 = np.hypot(ep, car), np.sqrt(ep ** 2 + flo ** 2 + car ** 2)
print(f'ok ephemerides carried to the end of 2027: stated a median {np.median(s0):.1f} minutes (90% under {np.quantile(s0, .9):.1f}); with the floor {np.median(s1):.1f} (90% under {np.quantile(s1, .9):.1f});',
      f'the carried period a median {np.median(car ** 2 / s1 ** 2):.1%} of the variance with the floor')
A[['set', 'ogle_id', 'source_id', 'P', 'P_err', 'cycles', 'dt_min', 'dt_err_min', 'z_T', 'z_P', 'epoch_error_min', 'carried_min', 'ogle_min', 'floor_min', 'crowding', 'tail', 'route']].to_parquet('step3f/times-look.parquet', index=False)
