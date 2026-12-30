"""Power of 3a's tests, truth stars ASAS-SN could use that step 2 has already spent, and what a short ATLAS span would cost and give. Scored stars and catalogue columns only. Run from the repo root. Claude Opus 5.6."""
import numpy as np, pandas as pd
from scipy.stats import binom
S = 'runs/sky/step2/'
T = pd.read_parquet('runs/sky/table-public.parquet'); W = T[(T.p_binary > .9) & (T.p_other > .5) & (T.sky == 'ogle') & T.ogle_id.notna() & ~T.ogle_relation.isin(['1/1', '1/2', '2/1', 'alias']) & (T.dec > -28) & (T.g_mag < 16)]
used = {n: set(pd.read_parquet(S + n + '.parquet').source_id) for n in ('known', 'test')}; print('north of -28, G < 16, OGLE knows and Gaia has wrong:', len(W), 'disk', int(W.ogle_id.str.contains('-GD-').sum()), 'known', int(W.source_id.isin(used['known']).sum()), 'test', int(W.source_id.isin(used['test']).sum()), 'under 12.5', int((W.g_mag < 12.5).sum()))
for n in ('outside', 'tess', 'css'): d = pd.read_parquet(S + n + '.parquet'); print(n, len(d), 'G<16:', int((d.g_mag < 16).sum()))
for n, w in ((283, .70), (142, .85)): print('set', n, 'witness about', round(n * w))
for n in (198, 120, 318):
    need = int(np.ceil(.97 * n)); print('witness n', n, {q: round(float(binom.cdf(need - 1, n, q)), 3) for q in (.94, .95, .96, .97, .98, .99)}, '= chance of failing the 97% mark at that truth')
D = pd.concat([pd.read_parquet(S + f'scored-{n}.parquet').assign(s=n) for n in ('test', 'outside-tess-css', 'agree')], ignore_index=True); D = D[~D.theirs]
print('\nstep 2: by ZTF readings (1 a night, mostly)'); print(D.groupby(['s', pd.cut(D.nz, [-1, 59, 100, 150, 250, 400, 800, 1e5])], observed=True).agg(n=('two', 'size'), witness=('route', lambda r: (r == 'witness').mean()), two=('two', 'mean'), right=('right', 'mean'), sure=('p_two', lambda p: (p > .9).mean())).round(2).to_string())
A = pd.read_csv('runs/sky/atlas/pilot-summary.csv'); print('\nATLAS: seconds a row, full span: median', round((A.run_s / A.rows).median(), 3), '10-90%', (A.run_s / A.rows).quantile([.1, .9]).round(3).tolist(), 'r', round(np.corrcoef(A.rows, A.run_s)[0, 1], 2), '\n30-day tasks that returned rows:'); 
s = pd.read_csv('runs/sky/atlas/pilot-30d-default/timing.csv'); s['run'] = (pd.to_datetime(s.finished) - pd.to_datetime(s.started)).dt.total_seconds(); s = s.merge(A[['source_id', 'rows', 'run_s']], on='source_id', suffixes=('', '_full')); print(s[['source_id', 'rows', 'run', 'rows_full', 'run_s']].to_string())
S_ = A[(A.G >= 16) & (A.G < 18.5)]; print('G 16-18.5 pilot', len(S_), 'mean min', round(S_.run_s.mean() / 60, 1), 'median', round(S_.run_s.median() / 60, 1), 'x 5191 =', round(5191 * S_.run_s.mean() / 3600), 'slot-h by mean,', round(5191 * S_.run_s.median() / 3600), 'by median; all 24 mean', round(A.run_s.mean() / 60, 1))
