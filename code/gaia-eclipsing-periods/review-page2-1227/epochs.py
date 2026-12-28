"""Do the table's eclipse times land on eclipses in ZTF's raw readings? 400 random answers with an ephemeris. And oddities in the columns. Run from runs/sky (Fable 5.2 review)."""
import numpy as np, pandas as pd, os
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])]
print('|epoch_period_corr| > 0.1:', (A.epoch_period_corr.abs() > .1).sum(), '> 0.3:', (A.epoch_period_corr.abs() > .3).sum(), 'max', A.epoch_period_corr.abs().max())
print('depth > 1.5 mag:', (A.depth > 1.5).sum(), '> 2.5:', (A.depth > 2.5).sum(), '| depth<=0:', (A.depth <= 0).sum(), 'depth_other<=0:', (A.depth_other <= 0).sum(), '| depth < 0.02:', (A.depth < .02).sum())
print('period_error/period quantiles', (A.period_error / A.period).quantile([.01, .5, .99, 1]).to_dict(), '| epoch_error (min) quantiles', (A.epoch_error * 1440).quantile([.01, .5, .9, .99, 1]).round(2).to_dict())
print('epoch_error > 0.05 P:', (A.epoch_error > .05 * A.period).sum(), 'by flag', A[A.epoch_error > .05 * A.period].ephemeris.value_counts().to_dict())
print('other_phase quantiles', A.other_phase.quantile([0, .01, .25, .5, .75, .99, 1]).round(3).to_dict(), '| |other_phase-0.5|<0.01:', ((A.other_phase - .5).abs() < .01).mean())
print('epoch year range (JD):', A.epoch_bjd_tdb.min(), A.epoch_bjd_tdb.max(), '| gaia_ratio<1.1 among witness:', ((A.answer == 'witness') & (A.gaia_ratio < 1.1)).sum(), '| gaia_rival>1 witness:', ((A.answer == 'witness') & (A.gaia_rival > 1)).sum(), 'joint', ((A.answer == 'joint') & (A.gaia_rival > 1)).sum(), '| gaia_says yes with ratio<1.1', ((A.gaia_says == 'yes') & (A.gaia_ratio < 1.1)).sum(), '| no with ratio>=1.1', ((A.gaia_says == 'no') & (A.gaia_ratio >= 1.1)).sum())
print('period vs ztf_period for witness: same 0.2%', (np.abs(A.period / A.ztf_period - 1) < .002)[A.answer == 'witness'].mean(), 'twice', (np.abs(A.period / A.ztf_period - 2) < .004)[A.answer == 'witness'].mean(), 'half', (np.abs(A.period / A.ztf_period - .5) < .001)[A.answer == 'witness'].mean())
print('sorted by source_id:', T.source_id.is_monotonic_increasing, '| duplicated ids', T.source_id.duplicated().sum())
S = A[(A.ephemeris == 'ok') & (A.depth > .15) & (A.n_ztf >= 300)].sample(400, random_state=7); rows = []
for r in S.itertuples():
    f = f'ztf/{r.source_id}.npz'
    if not os.path.exists(f): continue
    a = np.load(f)['a']; t, m = a[:, 0], a[:, 1]
    if np.nanmedian(t) < 2400000: t = t + (2400000.5 if np.nanmedian(t) > 40000 else 2455197.5)
    ph1 = ((t - r.epoch_bjd_tdb) / r.period + .5) % 1 - .5; ph2 = ((t - r.epoch_other_bjd_tdb) / r.period + .5) % 1 - .5
    w = .008; i1, i2 = np.abs(ph1) < w, np.abs(ph2) < w; out = (np.abs(ph1) > .1) & (np.abs(ph2) > .1)
    rows.append(dict(n1=i1.sum(), n2=i2.sum(), d1=np.median(m[i1]) - np.median(m[out]) if i1.sum() >= 3 else np.nan, d2=np.median(m[i2]) - np.median(m[out]) if i2.sum() >= 3 else np.nan, depth=r.depth, depth2=r.depth_other, tmed=np.nanmedian(t)))
R = pd.DataFrame(rows); print('time scale of npz (median JD):', R.tmed.median())
ok = R.d1.notna(); print(len(R), 'stars; with 3+ ZTF readings within 0.008 cycle of the deeper eclipse time:', ok.sum(), '| dimmer there by more than a third of the stated depth:', (R.d1[ok] > R.depth[ok] / 3).mean(), '| median dimming / stated depth', (R.d1[ok] / R.depth[ok]).median())
ok2 = R.d2.notna() & (R.depth2 > .1); print('other eclipse (stated depth > 0.1):', ok2.sum(), '| dimmer by more than a third of its depth:', (R.d2[ok2] > R.depth2[ok2] / 3).mean(), '| median ratio', (R.d2[ok2] / R.depth2[ok2]).median())
