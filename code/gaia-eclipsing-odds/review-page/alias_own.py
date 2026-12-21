"""Referee's own look at the 1,352 daily aliases, from the raw epoch photometry (own reader, own statistic). Run from the repo root.
For each star: a string-length statistic (Lafler-Kinman; no model, no harmonics) of the G readings folded at Gaia's and at OGLE's period, each ranked
against 300 meaningless frequencies nearby; the same for BP and RP together (which Gaia's period search did not use); the spectral window of Gaia's G
times at multiples of half a sidereal cycle a day; and a contest among f_gaia + n x 0.5013690 /d, n = -6..6, in G and in BP+RP."""
import glob, numpy as np, pandas as pd
SID = 1.0027379
A = pd.read_csv('runs/sky/deposit/ogle-daily-aliases.csv'); print(len(A), A.verdict.value_counts().to_dict(), A.cycles_a_day_apart.value_counts().to_dict())
D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('runs/sky/lc/alias/part-*.csv'))], ignore_index=True); print('rows', len(D), 'id dtype', D.source_id.dtype, 'stars', D.source_id.nunique(), 'dup transits', D.duplicated(['source_id', 'transit_id']).sum())
D = D.drop_duplicates(['source_id', 'transit_id'])
def band(d, b):
    t, f, e = d[f'{b}_obs_time'].to_numpy(float), d[f'{b}_flux'].to_numpy(float), d[f'{b}_flux_error'].to_numpy(float); ok = np.isfinite(t) & np.isfinite(f) & (f > 0) & np.isfinite(e) & (e > 0); m = -2.5 * np.log10(f[ok]); return t[ok], m - np.median(m)
def lk(t, m, f):
    """Lafler-Kinman theta for an array of frequencies: small when the fold is smooth; about 2 for noise."""
    ph = (t[None, :] * np.atleast_1d(f)[:, None]) % 1; o = np.argsort(ph, axis=1); y = m[o]; d = np.diff(np.concatenate([y, y[:, :1]], axis=1), axis=1); return (d ** 2).sum(1) / ((m - m.mean()) ** 2).sum()
rng = np.random.default_rng(11); R = []
for r in A.itertuples():
    d = D[D.source_id == r.source_id]
    if not len(d): R.append(dict(source_id=r.source_id)); continue
    fg, fo = 1 / r.gaia_period, 1 / r.ogle_period; t, m = band(d, 'g'); out = dict(source_id=r.source_id, n_g=len(t), k=r.cycles_a_day_apart, verdict=r.verdict)
    # the relation itself, recomputed
    out['off_cyc_yr'] = (abs(2 * (fg - fo)) - r.cycles_a_day_apart * SID) * 365.25
    for name, (tt, mm) in dict(g=(t, m), xp=tuple(np.concatenate(x) for x in zip(band(d, 'bp'), band(d, 'rp')))).items():
        if len(tt) < 20: continue
        out['n_' + name] = len(tt)
        for who, f in (('gaia', fg), ('ogle', fo)):
            null = lk(tt, mm, f * rng.uniform(.8, 1.2, 300)); th = lk(tt, mm, f)[0]; out[f'{name}_{who}'] = th; out[f'{name}_{who}_rank'] = (null < th).mean(); out[f'{name}_{who}_z'] = (th - null.mean()) / null.std()
        fam = lk(tt, mm, fg + np.arange(-6, 7) * SID / 2); fam[fg + np.arange(-6, 7) * SID / 2 <= 0] = np.inf; out[name + '_best_n'] = int(np.argmin(fam)) - 6
    out['ogle_n'] = int(round((fo - fg) / (SID / 2)))
    for j in (1, 2, 3, 4, 6, 8): out[f'win{j}'] = abs(np.exp(2j * np.pi * j * SID / 2 * t).sum()) / len(t)      # amplitude of the spectral window at j half sidereal cycles a day
    R.append(out)
R = pd.DataFrame(R); R.to_csv('sky/review-page-1221/alias_own.csv', index=False); pd.set_option('display.width', 250)
print('stars without a light curve:', R.n_g.isna().sum()); R = R[R.n_g.notna()]
print('relation off by (cycles a year):'); print(R.off_cyc_yr.describe().round(3).to_string())
print('\nG readings per star:', R.n_g.describe().round(0).to_dict())
for name in ('g', 'xp'):
    q = R[R[name + '_gaia'].notna()]; print(f'\n== {name}: {len(q)} stars. theta at Gaia period / OGLE period, medians:', q[name + '_gaia'].median().round(2), q[name + '_ogle'].median().round(2))
    print(' rank among 300 meaningless frequencies (share of them smoother): median at Gaia', q[name + '_gaia_rank'].median(), ' at OGLE', q[name + '_ogle_rank'].median())
    print(' Gaia period beats all 300:', (q[name + '_gaia_rank'] == 0).sum(), '; in the best 1%:', (q[name + '_gaia_rank'] <= .01).sum(), '; OGLE period in the best 1%:', (q[name + '_ogle_rank'] <= .01).sum(), '; in the best 5%:', (q[name + '_ogle_rank'] <= .05).sum(), '(chance: ', round(.05 * len(q)), ')')
    print(' OGLE period smoother than Gaia period:', (q[name + '_ogle'] < q[name + '_gaia']).sum())
    print(' distribution of the OGLE period\'s rank (should be flat if it is no better than a meaningless one):', np.histogram(q[name + '_ogle_rank'], bins=10, range=(0, 1))[0].tolist())
    print(' contest among f_gaia + n/2 sidereal: n = 0 wins in', (q[name + '_best_n'] == 0).sum(), '; OGLE\'s n wins in', (q[name + '_best_n'] == q.ogle_n).sum(), '; another in', ((q[name + '_best_n'] != 0) & (q[name + '_best_n'] != q.ogle_n)).sum())
print('\nspectral window amplitude of the G times at j half sidereal cycles a day (1 = cannot tell apart):'); print(R[[f'win{j}' for j in (1, 2, 3, 4, 6, 8)]].describe().round(3).to_string())
# the doubtful stars are listed by alias_own2.py
