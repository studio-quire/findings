"""Odd rows a user would trip on. Run from runs/sky (Fable 5.2 review)."""
import numpy as np, pandas as pd
pd.set_option('display.width', 250)
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])]; c = ['source_id', 'answer', 'p_two', 'period', 'period_error', 'n_ztf', 'n_gaia', 'epoch_bjd_tdb', 'epoch_error', 'other_phase', 'depth', 'depth_other', 'ephemeris']
far = A[(A.epoch_bjd_tdb < 2456500) | (A.epoch_bjd_tdb > 2461000)]; print('epochs outside 2013.6-2025.9 (JD 2456500-2461000):', len(far), far.ephemeris.value_counts().to_dict(), 'p_two>0.9:', (far.p_two > .9).sum()); print(far[c].sort_values('epoch_bjd_tdb').head(6).to_string(index=False)); print(far[c].sort_values('epoch_bjd_tdb').tail(4).to_string(index=False))
print('epoch quantiles', A.epoch_bjd_tdb.quantile([.001, .01, .5, .99, .999]).round(1).to_dict())
e = A[(A.other_phase < .05) | (A.other_phase > .95)]; print('\nother eclipse within 0.05 cycle of the deeper:', len(e), e.ephemeris.value_counts().to_dict(), 'p_two>0.9', (e.p_two > .9).sum(), 'witness', (e.answer == 'witness').sum()); print(e[c].head(5).to_string(index=False))
d = A[A.depth > 2.5]; print('\ndepth over 2.5 mag:', len(d), d.ephemeris.value_counts().to_dict(), 'p_two>0.9', (d.p_two > .9).sum(), 'n_ztf<60', (d.n_ztf < 60).sum(), 'g_mag median', d.g_mag.median()); print(d[c].head(5).to_string(index=False))
d = A[(A.depth <= 0) | (A.depth_other <= 0)]; print('\na depth of zero or less:', len(d), d.ephemeris.value_counts().to_dict(), 'p_two>0.9', (d.p_two > .9).sum()); print(d[c].head(4).to_string(index=False))
d = A[A.epoch_error > .05 * A.period]; print('\nepoch error over a twentieth of a cycle though flagged ok:', ((A.epoch_error > .05 * A.period) & (A.ephemeris == 'ok')).sum()); print(d[d.ephemeris == 'ok'][c].to_string(index=False))
print('\nephemeris flag by route'); print(pd.crosstab(A.ephemeris, A.answer).to_string())
print('one dip unseen: depth_other null', A[A.ephemeris == 'one dip unseen'].depth_other.isna().mean(), '| epoch_other_error null by flag', A.groupby('ephemeris').epoch_other_error.apply(lambda s: s.isna().sum()).to_dict(), '| depth_other null by flag', A.groupby('ephemeris').depth_other.apply(lambda s: s.isna().sum()).to_dict())
