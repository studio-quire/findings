"""The neighbour the page names, and the figure's third star. Run from runs/sky."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])].reset_index(drop=True)
P = pd.read_parquet('table-public.parquet'); print([c for c in P.columns][:30])
gm = 'g_mag' if 'g_mag' in P.columns else None
P = P[P.ra.notna() & P.dec.notna()].reset_index(drop=True)
xyz = lambda R: np.c_[np.cos(np.radians(R.dec)) * np.cos(np.radians(R.ra)), np.cos(np.radians(R.dec)) * np.sin(np.radians(R.ra)), np.sin(np.radians(R.dec))]
X, Y = xyz(A), xyz(P); L = cKDTree(Y).query_ball_point(X, 2 * np.sin(np.radians(20 / 3600) / 2)); n = 0
for i, js in enumerate(L):
    for j in js:
        if P.source_id[j] == A.source_id[i]: continue
        n += 1; r = P.period[j] / A.period[i]
        for m in (.5, 1, 2):
            if abs(r / m - 1) < .01:
                sep = np.degrees(np.arccos(np.clip(X[i] @ Y[j], -1, 1))) * 3600
                print(A.source_id[i], A.answer[i], 'found', round(A.period[i], 5), 'G', A.g_mag[i], '| neighbour', P.source_id[j], 'period', round(P.period[j], 5), 'ratio', round(r, 5), 'sep', round(sep, 2), 'G', P[gm][j] if gm else '?', '| in the table too:', bool((T.source_id == P.source_id[j]).any()), '| gaia_says', A.gaia_says[i], 'p_two', A.p_two[i], 'span cycles ~', round(2400 / A.period[i]))
print('pairs', n)
