"""Second part of the referee's alias check: BP and RP as a check free of G's noise (Gaia's period search used G only), and the doubtful stars.
A 4-harmonic curve is fitted to G at each period; then: how well does that curve, read at the BP and RP times, track the BP and RP magnitudes
(correlation, both bands together after scaling each by its own scatter)? Run from the repo root after alias_own.py."""
import glob, numpy as np, pandas as pd
A = pd.read_csv('runs/sky/deposit/ogle-daily-aliases.csv'); O = pd.read_csv('sky/review-page-1221/alias_own.csv')
D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('runs/sky/lc/alias/part-*.csv'))], ignore_index=True)
def band(d, b):
    t, f, e = d[f'{b}_obs_time'].to_numpy(float), d[f'{b}_flux'].to_numpy(float), d[f'{b}_flux_error'].to_numpy(float); ok = np.isfinite(t) & np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0); m = -2.5 * np.log10(f[ok]); return t[ok], m - np.median(m)
def X(t, f, K=4): return np.column_stack([np.ones(len(t))] + [h(2 * np.pi * k * f * t) for k in range(1, K + 1) for h in (np.cos, np.sin)])
def track(d, f):
    t, m = band(d, 'g'); c = np.linalg.lstsq(X(t, f), m, rcond=None)[0]; P, Y = [], []
    for b in ('bp', 'rp'):
        tb, mb = band(d, b)
        if len(tb) < 15: continue
        s = 1.4826 * np.median(np.abs(mb - np.median(mb))) or 1; P.append(X(tb, f) @ c); Y.append((mb - np.median(mb)) / s)
    if not P: return np.nan, 0
    P, Y = np.concatenate(P), np.clip(np.concatenate(Y), -6, 6); return np.corrcoef(P, Y)[0, 1], len(Y)
R = []
for r in A.itertuples():
    d = D[D.source_id == r.source_id]; cg, n = track(d, 1 / r.gaia_period); co, _ = track(d, 1 / r.ogle_period); R.append(dict(source_id=r.source_id, n_xp=n, xp_track_gaia=cg, xp_track_ogle=co))
R = pd.DataFrame(R); R.to_csv('sky/review-page-1221/alias_own2.csv', index=False); q = R[R.n_xp >= 30]; pd.set_option('display.width', 250)
print(len(q), 'stars with 30 or more BP+RP readings. Correlation of BP/RP with the G curve at each period:'); print(q[['xp_track_gaia', 'xp_track_ogle']].describe().round(3).to_string())
print('Gaia period tracks better:', (q.xp_track_gaia > q.xp_track_ogle).sum(), '; OGLE period better:', (q.xp_track_gaia < q.xp_track_ogle).sum(), '; OGLE better by 0.2 or more:', (q.xp_track_ogle - q.xp_track_gaia > .2).sum(), '; Gaia better by 0.2 or more:', (q.xp_track_gaia - q.xp_track_ogle > .2).sum())
print('expected error of a correlation of nothing with', int(q.n_xp.median()), 'readings:', round(1 / np.sqrt(q.n_xp.median()), 3), '; share of OGLE-period correlations above 2 such errors:', (q.xp_track_ogle > 2 / np.sqrt(q.n_xp)).mean().round(3), ', Gaia-period:', (q.xp_track_gaia > 2 / np.sqrt(q.n_xp)).mean().round(3))
M = O.drop(columns=['n_xp'], errors='ignore').merge(R, on='source_id').merge(A[['source_id', 'ogle_id', 'gaia_class', 'G', 'gaia_period', 'ogle_period']], on='source_id')
odd = M[(M.g_gaia_rank > .01) | (M.g_ogle_rank <= .01) | (M.g_best_n != 0) | (M.verdict != 'gaia') | (M.xp_track_ogle - M.xp_track_gaia > .2)]
print('\nstars worth a look (G fold at Gaia period not in the best 1% of meaningless ones, or OGLE period in the best 1%, or another n wins, or not "gaia" on the list, or BP/RP prefer OGLE by 0.2):', len(odd))
print(odd[['ogle_id', 'gaia_class', 'G', 'n_g', 'gaia_period', 'ogle_period', 'k', 'verdict', 'g_gaia', 'g_ogle', 'g_gaia_rank', 'g_ogle_rank', 'g_best_n', 'ogle_n', 'xp_track_gaia', 'xp_track_ogle', 'n_xp']].round(3).to_string(index=False))
print('\nby class:'); print(M.gaia_class.value_counts().to_string())
print('\nGaia period shorter than OGLE\'s:', (M.gaia_period < M.ogle_period).sum(), 'longer:', (M.gaia_period > M.ogle_period).sum()); print('periods near 1/2, 1/3 d etc: Gaia period quantiles', M.gaia_period.quantile([.01, .1, .5, .9, .99]).round(3).tolist(), 'OGLE', M.ogle_period.quantile([.01, .1, .5, .9, .99]).round(3).tolist())
