"""Who is right where Gaia's period and OGLE's disagree, read from OGLE's own light curves (ogle_fold.py fetched them: 400 stars of the
training and calibration cells). Replaces that script's first reading, which gave each period 12 harmonics of its own: at a factor of 2
the shorter one then follows twice the detail, and wins or loses by that alone. Here both get the same finest detail (harmonics up to
one frequency), each frequency may move by a quarter cycle over Gaia's span (its error grows over OGLE's 15 years), and the score is
on readings left out, whole weeks at a time, so more terms buy nothing by themselves.
  factor of 2: the longer period contains the shorter, so the question is whether alternate eclipses differ: do the odd harmonics of the
               longer one predict left-out readings? If so the longer is right; if not, the light curve can't tell, and doesn't say.
Run from runs/sky: `python fold_read.py [workers]`. Rowen (Claude Opus 5.5), 2026-12-21."""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from multiprocessing import Pool
import numpy as np, pandas as pd
from ogle_fold import curve
SLACK = .25 / 1900

def harmonics(t, f, ks): a = 2 * np.pi * f * t[:, None] * np.asarray(ks)[None]; return np.c_[np.cos(a), np.sin(a)]
def left_out(t, y, w, fold, X):
    """Share of the variance of left-out weeks that a weighted fit (with a little ridge) to the others predicts; and its error over the folds."""
    X = np.c_[np.ones(len(t)), X]; r = np.empty(len(y))
    for k in range(10):
        a, b = fold != k, fold == k
        if not b.any(): continue
        Xa = X[a] * w[a, None]; G = Xa.T @ X[a]; G[np.diag_indices_from(G)] += 1e-3 * np.trace(G) / len(G); c = np.linalg.solve(G, Xa.T @ y[a]); r[b] = y[b] - X[b] @ c
    m = np.average(y, weights=w); g = [(np.sum((w * r * r)[fold == k]), np.sum((w * (y - m) ** 2)[fold == k])) for k in range(10) if (fold == k).any()]; g = np.array(g); s = 1 - g[:, 0].sum() / g[:, 1].sum(); j = [1 - (g[:, 0].sum() - u) / (g[:, 1].sum() - v) for u, v in g]; return s, np.sqrt((len(g) - 1) / len(g) * np.sum((np.array(j) - np.mean(j)) ** 2))

def refine(t, y, w, f, K):
    """The best frequency within the slack, on all readings, for a shape of K harmonics."""
    n = int(np.ceil(2 * SLACK * np.ptp(t) * K / .15)) | 1; best = (-1, f)
    for g in np.linspace(f - SLACK, f + SLACK, min(n, 801)):
        X = np.c_[np.ones(len(t)), harmonics(t, g, range(1, K + 1))]; q = np.sqrt(w); c = np.linalg.lstsq(X * q[:, None], y * q, rcond=None)[0]; s = -np.sum(w * (y - X @ c) ** 2)
        if best[0] == -1 or s > best[0]: best = (s, g)
    return best[1]

def read(r):
    a = curve(r['id']); a = a[a[:, 2] < .3]
    if len(a) < 40: return None
    if len(a) > 2500: a = a[np.sort(np.random.default_rng(0).choice(len(a), 2500, replace=False))]
    t, y, w = a[:, 0] - a[:, 0].mean(), a[:, 1], 1 / (a[:, 2] ** 2 + .01 ** 2); wk = (a[:, 0] // 7).astype(int); u, i = np.unique(wk, return_inverse=True); fold = np.random.default_rng(1).permutation(len(u))[i] % 10
    fg, fo = 1 / r['P'], 1 / r['per']; out = dict(r, n=len(a)); top = max(2, min(12, len(a) // 25)); short = max(fg, fo)     # harmonics of the shorter period; the longer gets as many as reach the same frequency
    if r['what'] in ('1/2', '2/1'):
        fl = min(fg, fo); base = refine(t, y, w, 2 * fl, top) / 2; even = [2 * k for k in range(1, top + 1)]; odd = [2 * k - 1 for k in range(1, top + 1)]; best = None
        for m in range(1, top + 1):
            s0, _ = left_out(t, y, w, fold, harmonics(t, base, even)); s1, e1 = left_out(t, y, w, fold, harmonics(t, base, even + odd[:m])); best = (s1 - s0, s0, s1, m) if best is None or s1 - s0 > best[0] else best
        # the same gain at frequencies that mean nothing: odd terms shifted off by a few cycles over the span
        nul = []
        for d in (3.3, 5.7, 8.1, 11.9, -3.3, -5.7, -8.1, -11.9, 15.3, -15.3): X0 = harmonics(t, base, even); nul.append(max(left_out(t, y, w, fold, np.c_[X0, harmonics(t, base + d / np.ptp(t), odd[:m])])[0] - best[1] for m in range(1, top + 1)))
        out.update(short=best[1], long=best[2], gain=best[0], null=max(nul), odd_terms=best[3])
    else:
        for name, f in (('gaia', fg), ('ogle', fo)):
            Kmax = int(np.clip(round(top * short / f), 2, len(a) // 12)); best = None
            for K in sorted({2, 3, 4, 6, 8, 12, 16, 24, 32, Kmax}):
                if K > Kmax: break
                g = refine(t, y, w, f, min(K, 6)); s, e = left_out(t, y, w, fold, harmonics(t, g, range(1, K + 1))); best = (s, e, K) if best is None or s > best[0] else best
            out.update({name: best[0], name + '_err': best[1], name + '_K': best[2]})
    return out

if __name__ == '__main__':
    R = pd.read_parquet('ogle_fold.parquet')[['source_id', 'id', 'cls', 'what', 'close', 'P', 'per']]; from alias_check import DAY, YR
    R['daily'] = (R.what == 'other') & ((np.abs(2 * (1 / R.P - 1 / R.per)) - DAY).abs() < .1 * YR)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as p: S = pd.DataFrame([x for x in p.imap_unordered(read, R.to_dict('records'), 4) if x])
    S.to_parquet('fold_read.parquet', index=False); two = S.what.isin(['1/2', '2/1']); S['says'] = ''
    S.loc[two, 'says'] = np.where((S.gain > 1.5 * S.null.clip(lower=0) + .004)[two], np.where((S.what == '1/2')[two], 'ogle (eclipses alternate)', 'gaia (eclipses alternate)'), 'can\'t tell')
    d, e = S.gaia - S.ogle, np.hypot(S.gaia_err, S.ogle_err); S.loc[~two, 'says'] = np.select([(d > .05)[~two], (d < -.05)[~two]], ['gaia', 'ogle'], 'neither'); S.to_parquet('fold_read.parquet', index=False)
    print(pd.crosstab([S.what, S.close, S.daily], S.says).to_string())
