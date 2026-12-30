"""Is Gaia's epoch photometry as ASAS-SN's V3 serves it the same as ESA's? Two pilot stars, fluxes and times only. Claude Opus 5.6."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('sky')); import glob; from load import part
A = pd.concat([part(f) for f in sorted(glob.glob('runs/sky/lc/rest/part-*.csv'))])
for i in (5276773184666029952, 5841874813632873216):
    v = pd.read_csv(f'runs/sky/asassn/o56-1228/extra/gaia-{i}.csv', comment='#'); e = A[A.source_id == i]
    for b in ('g', 'bp', 'rp'):
        x = e[[f'{b}_obs_time', f'{b}_flux', f'{b}_flux_error']].dropna().sort_values(f'{b}_obs_time'); y = v[[f'obs_time_tcb_{b}', f'{b}_flux', f'{b}_flux_err', f'{b}_flux_err_raw']].dropna(subset=[f'{b}_flux']).sort_values(f'obs_time_tcb_{b}')
        n = len(x), len(y); m = pd.merge_asof(y, x.rename(columns={f'{b}_flux': 'ef', f'{b}_flux_error': 'ee', f'{b}_obs_time': 'et'}), left_on=f'obs_time_tcb_{b}', right_on='et', direction='nearest', tolerance=1e-4)
        print(i, b, 'readings ESA, V3', n, 'matched', int(m.ef.notna().sum()), 'largest flux difference', float(np.nanmax(np.abs(m[f'{b}_flux'] / m.ef - 1))), 'error V3/ESA median: err', round(float((m[f'{b}_flux_err'] / m.ee).median()), 3), 'raw', round(float((m[f'{b}_flux_err_raw'] / m.ee).median()), 3))
