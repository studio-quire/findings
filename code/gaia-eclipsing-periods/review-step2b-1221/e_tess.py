"""Review 2b: how close TESS's listed periods are to Gaia's where step 1 trusts Gaia's (p_other < 0.5, so none of these stars can be in step2/tess.parquet): is 0.5% the right width? Run from runs/sky."""
import numpy as np, pandas as pd
M = pd.read_parquet('tess/matched.parquet'); M = M[(M.p_other < .5) & (M.p_right > .9) & (M.g_mag >= 12.5)]; r = M.tess_period / M.period
k = np.select([(r - 1).abs() < .03, (r * 2 - 1).abs() < .03, (r / 2 - 1).abs() < .03], [1., 2., .5], np.nan); d = (r * k - 1).abs(); M = M.assign(d=d)[np.isfinite(k)]
print(len(M), "stars with Gaia's period trusted and TESS's within 3% of it, its half or double")
print(M.groupby('list').d.agg(n='size', median='median', within_01=lambda v: (v < .001).mean(), within_03=lambda v: (v < .003).mean(), within_05=lambda v: (v < .005).mean(), within_1=lambda v: (v < .01).mean()).round(4).to_string())
print(M.groupby(pd.cut(M.period, [0, 1, 2, 5, 10, 100]), observed=True).d.agg(n='size', median='median', within_05=lambda v: (v < .005).mean(), within_1=lambda v: (v < .01).mean()).round(4).to_string())
