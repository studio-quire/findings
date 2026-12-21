"""Stars whose period in OGLE's 2026 collection is one cycle a day off Gaia's (compared at two dips an orbit). A ground survey reads at the
same hour every night, so it can't well tell f from f + 1 a day; Gaia turns every six hours and has no such blind spot. So Gaia's own
readings can say who is right: a real period folds both surveys' data, an alias only the one it was found in.
Run from runs/sky: `python alias_check.py pick N` (ids of N of them, seed 5, to alias.ids; training and calibration cells only),
fetch their light curves with lightcurves.py into lc/alias, then `python alias_check.py read`; `read all` takes the former test cells and the Clouds too, once the tests are done. Rowen (Claude Opus 5.5), 2026-12-21."""
import sys
import numpy as np, pandas as pd
from load import load
DAY, YR = 1.0027379, 1 / 365.25

def aliases(L, times=(1,)):
    """Which listed stars sit one (sidereal) cycle a day apart in twice the frequency, to a tenth of a cycle a year, and not at a simple ratio.
    (Two and three a day occur too, 67 and 3 to 956 outside the test cells, against 1 by chance: `times`.)"""
    d = np.abs(2 * (1 / L.P - 1 / L.per)); return (L.rel == 'other') & np.any([(d - k * DAY).abs() < .1 * YR for k in times], axis=0)

def explained(a, f, K=6):
    """Share of the variance K harmonics at f explain, less a fair price for the number of terms; a constant for each band."""
    t, y, w, b = a[:, 0] - a[:, 0].mean(), a[:, 1], 1 / (a[:, 2] ** 2 + .01 ** 2), a[:, 3]; C = np.column_stack([(b == k).astype(float) for k in np.unique(b)]); H = np.column_stack([h(2 * np.pi * k * f * t) for k in range(1, K + 1) for h in (np.cos, np.sin)]); q = np.sqrt(w)
    def rss(X): c = np.linalg.lstsq(X * q[:, None], y * q, rcond=None)[0]; return np.sum(w * (y - X @ c) ** 2)
    n = len(y); r0, r1 = rss(C), rss(np.c_[C, H]); return 1 - (r1 / (n - C.shape[1] - 2 * K)) / (r0 / (n - C.shape[1]))

if __name__ == '__main__':
    every = sys.argv[-1] == 'all'; L = pd.read_parquet('labels.parquet'); L = L[L.listed & (every | ((L.part != 'test') & L.region.isin(['blg', 'gd'])))]; A = L[aliases(L, (1, 2, 3))]; close = A.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B'])
    if sys.argv[1] == 'pick':
        print(len(A), 'such stars outside the test cells;', int(close.sum()), 'close pairs; twice as fast by Gaia or by OGLE:', int((A.P < A.per).sum()), int((A.P > A.per).sum())); S = A.sample(int(sys.argv[2]), random_state=5); open('alias.ids', 'w').write('\n'.join(map(str, S.source_id)))
    else:
        D = load('lc/alias'); R = []
        for r in A[A.source_id.isin(D)].itertuples():
            a = D[r.source_id]; a = a[a[:, 3] == 0]; R.append(dict(source_id=r.source_id, id=r.id, cls=r.sample_classification, G=r.g_median, n=len(a), P_gaia=r.P, P_ogle=r.per, times=round(abs(2 * (1 / r.P - 1 / r.per)) / DAY), at_gaia=explained(a, 1 / r.P), at_ogle=explained(a, 1 / r.per), ogle_epochs=r.epochs))
        R = pd.DataFrame(R); R['verdict'] = np.select([R.at_gaia - R.at_ogle > .2, R.at_ogle - R.at_gaia > .2], ['gaia', 'ogle'], 'open'); R.to_csv('alias_check.csv', index=False); print(len(R), 'read of', len(A), '. Share of Gaia\'s G variance explained at Gaia\'s period and at OGLE\'s:'); print(R[['at_gaia', 'at_ogle']].describe().round(2).to_string()); print('by cycles a day apart:'); print(pd.crosstab(R.times, R.verdict).to_string()); print('open ones:'); print(R[R.verdict != 'gaia'][['id', 'cls', 'G', 'n', 'P_gaia', 'P_ogle', 'at_gaia', 'at_ogle']].round(3).head(20).to_string(index=False))
