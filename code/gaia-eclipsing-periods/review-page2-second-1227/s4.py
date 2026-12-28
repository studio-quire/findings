"""Do the eclipse times of one-eclipse-a-cycle answers miss by more than their errors? The errors' test's stars (ogle-check-test.parquet). Run from runs/sky."""
import numpy as np, pandas as pd
C = pd.read_parquet('step2/ogle-check-test.parquet'); K = pd.read_parquet('step2/test.parquet'); print([c for c in K.columns if 'ogle' in c or c == 'source_id'])
E = pd.read_parquet('step2/ephem-test.parquet'); R = pd.read_parquet('step2/run-test.parquet')
C = C.merge(K[['source_id', 'ogle_id']], on='ogle_id', how='left'); print(len(C), 'matched', int(C.source_id.notna().sum()))
M = C.merge(E[['source_id', 'e_gap', 'e_flag', 'e_epoch_error', 'e_period']], on='source_id', how='left').merge(R[['source_id', 'sigma1', 'sigma2']], on='source_id', how='left')
sep = np.minimum(M.e_gap, 1 - M.e_gap); M['one'] = (sep < .05) | (sep < 2 * (M.sigma1 + M.sigma2)); M['sepmin'] = sep * M.e_period * 1440
for name, m in (('one eclipse a cycle', M[M.one]), ('the rest', M[~M.one])):
    z = m.z_T.abs(); print(f'{name}: {len(m)} stars | times: median |z| {z.median():.2f}, beyond 3: {int((z > 3).sum())} | median miss {m.dt_min.abs().median():.1f} min | periods beyond 3: {int((m.z_P.abs() > 3).sum())}')
print(M[M.one][['source_id', 'route', 'sepmin', 'dt_min', 'dt_err_min', 'z_T', 'z_P']].round(2).to_string())
