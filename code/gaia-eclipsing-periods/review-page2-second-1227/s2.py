"""Narrow piles at whole sidereal days (the one witness answer known wrong is at 3.9893 d = 4.0002 sidereal days). Run from runs/sky."""
import numpy as np, pandas as pd
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint'])]; S = 0.9972696
jz = A[(A.answer == 'joint') & A.ztf_period.notna()]; wz = A[A.answer == 'witness']
def pile(v, d, tol): x = np.abs(np.log(v.period / d)); w = np.log(1 + tol); return int((x < w).sum()), round(int(((x >= w) & (x < 11 * w)).sum()) / 10, 1)
for tol in (.0005, .001):
    print(f'within {tol:.2%} of k sidereal days (count, mean of the ten bands of that width either side)')
    for k in (.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 8):
        print(f'   k={k}: witness {pile(wz, k * S, tol)} | joint with a ZTF search {pile(jz, k * S, tol)}')
tot = lambda v, tol, ks: (sum(pile(v, k * S, tol)[0] for k in ks), round(sum(pile(v, k * S, tol)[1] for k in ks), 1))
for tol in (.0005, .001): print(f'summed over k = 1 to 8, {tol:.2%}: witness', tot(wz, tol, range(1, 9)), '| k = 2 to 8:', tot(wz, tol, range(2, 9)), '| joint with ZTF', tot(jz, tol, range(1, 9)))
w = wz[np.any([np.abs(wz.period / (k * S) - 1) < .001 for k in range(1, 9)], axis=0)]
print('witness within 0.1% of 1 to 8 sidereal days:', len(w), '| gap_ztf over 0.1:', int((w.gap_ztf > .1).sum()), '| over 0.05:', int((w.gap_ztf > .05).sum()), '| near_day:', int((w.near_day == True).sum()), '| gaia_rival over 1:', int((w.gaia_rival > 1).sum()), 'of all witness', round(float((wz.gaia_rival > 1).mean()), 3))
print('all witness: gap_ztf over 0.05:', round(float((wz.gap_ztf > .05).mean()), 4))
