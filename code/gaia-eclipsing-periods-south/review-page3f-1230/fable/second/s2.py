"""Second look: small counts the page added. public-v2 and tests3f.csv."""
import numpy as np, pandas as pd
T = pd.read_parquet('runs/sky/step3/public-v2.parquet'); F = T[T.part == '3a-flux']; A = F[F.answer.isin(['witness', 'joint'])]; A1 = T[(T.part == '3a') & T.answer.isin(['witness', 'joint'])]
print('fainter: one dip', int(A.one_dip_a_cycle.sum()), 'empty other error', int(A.epoch_other_error.isna().sum()), '| first', int(A1.one_dip_a_cycle.sum()), int(A1.epoch_other_error.isna().sum()))
print('set apart', F[F.answer == 'set apart'].apart.value_counts().to_dict())
S = F[F.answer == 'set apart']; na = S[S.apart.isin(['no ASAS-SN answer', 'no answer'])]
print('134:', len(na), 'n_asassn>=60', (na.n_asassn >= 60).sum(), '==0', (na.n_asassn == 0).sum(), 'n_gaia==0 among no answer', (S[S.apart == 'no answer'].n_gaia == 0).sum(), 'n_gaia isna', S[S.apart == 'no answer'].n_gaia.isna().sum())
print('stars n_asassn>=60', (F.n_asassn >= 60).sum(), '>0', (F.n_asassn > 0).sum(), 'under 1000 among >=60', ((F.n_asassn >= 60) & (F.n_asassn < 1000)).sum(), 'median', F[F.n_asassn >= 60].n_asassn.median(), '846/1310', 846 / 1310)
w = A[A.answer == 'witness']; print('witness >20d', (w.period > 20).sum(), 'answers >40', (A.period > 40).sum(), 'max', A.period.max().round(1), 'under a day', (A.period < 1).sum(), 'witness<1', (w.period < 1).sum())
print('gaia_ratio<1.3 share', (w.gaia_ratio < 1.3).mean().round(3), 'heavy blends witness', (w.blend_excess > 1.5).sum(), 'min corr', w[w.blend_excess > 1.5].gaia_corr.min())
print('test_set', F.test_set.value_counts().to_dict())
for lab, m in (('<=50', A.crowding <= 50), ('>50', A.crowding > 50), ('>80', A.crowding > 80)): print('answers crowding', lab, int(m.sum()))
t = pd.read_csv('sky/review-page3f-1230-input/tests3f.csv', dtype={'source_id': str})
J = t[t.set.isin(['test3f', 'north3f'])]; wj = J[(J.kind == 'witness') & J.answer_frozen]
for a, b in ((0, 20), (20, 50), (50, 80), (80, 101)):
    m = (wj.crowding >= a) & (wj.crowding < b); print(f'[{a},{b})', int(wj[m].right_up_to_two.sum()), 'of', int(m.sum()))
print('exactly at 20/50/80:', {v: int((wj.crowding == v).sum()) for v in (20, 50, 80)})
t3 = t[t.set == 'test3f']; print('test3f rows', len(t3), 'answers', int(t3.answer_frozen.sum()), 'witness', int(((t3.kind == 'witness') & t3.answer_frozen).sum()), 'n_asassn>=60', (t3.n_asassn >= 60).sum())
print(t.set.value_counts().to_dict())
