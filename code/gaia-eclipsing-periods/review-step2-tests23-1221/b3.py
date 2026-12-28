"""Second test, joint: answers at the 0.97 cap against the rest (the thirds split the tied cap by row order). Fable 5.2, 12-21."""
import json, numpy as np, pandas as pd
from step2_run import odds
O = json.load(open('step2/odds-test.json')); D = pd.read_parquet('step2/scored-outside-tess-css.parquet'); D['p2t'], _ = odds(D, O)
j = D[(D.route == 'joint') & ~D.theirs]
for q in ('p_two', 'p2t'):
    cap = j[q] > .9695; print(q, 'at cap', int(cap.sum()), int(j[cap].two.sum()), round(j[cap].two.mean(), 3), '| below', int((~cap).sum()), 'said', round(j[~cap][q].mean(), 3), 'right', int(j[~cap].two.sum()), round(j[~cap].two.mean(), 3))
    print('  cap misses:', j[cap & ~j.two][['set', 'period', 'known', 'nz', 'word', 'g_mag']].round(3).values.tolist())
    b = j[~cap]; z = b.nz.fillna(0) >= 60; print('  below cap, with ZTF search', int(z.sum()), round(b[z][q].mean(), 3), round(b[z].two.mean(), 3), ' cap with ZTF', int((cap & (j.nz.fillna(0) >= 60)).sum()))
    # middle third under best and worst tie order
    n3 = 45; low = j[~cap].sort_values(q); mid_low = low.iloc[n3:]; k = n3 - len(mid_low); miss = int((~j[cap].two).sum()); print('  middle third: non-cap', len(mid_low), 'right', int(mid_low.two.sum()), '+', k, 'cap; found between', round((mid_low.two.sum() + k - min(miss, k)) / n3, 3), 'and', round((mid_low.two.sum() + k) / n3, 3), 'said', round((mid_low[q].sum() + .97 * k) / n3, 3))
A = pd.read_parquet('step2/scored-agree.parquet'); print('agree: joint nz<60', int((A[A.route == 'joint'].nz.fillna(0) < 60).sum()), 'of', int((A.route == 'joint').sum()), '; witness exact', int(A[A.route == 'witness'].right.sum()), 'joint exact', int(A[A.route == 'joint'].right.sum()), 'joint two', int(A[A.route == 'joint'].two.sum()))
