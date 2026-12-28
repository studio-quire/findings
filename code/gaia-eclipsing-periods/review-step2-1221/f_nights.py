"""nights() joins every reading less than ten minutes after the one before it, so a whole night's continuous run (ZTF's plane survey: hours) becomes one reading at its mean time.
Here: the same search with runs cut at ten minutes from their first reading, on development stars with much of their data in such runs. Old answer from step2/known-ztf.pkl."""
import sys, time; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
from multiprocessing import Pool
def nights2(a, step=.007):
    a = a[np.lexsort((a[:, 0], a[:, 3]))]; k = np.zeros(len(a), int); j = 0; t0 = a[0, 0]; g0 = a[0, 3]
    for i in range(1, len(a)):
        if a[i, 3] != g0 or a[i, 0] - t0 > step: j += 1; t0 = a[i, 0]; g0 = a[i, 3]
        k[i] = j
    w = 1 / a[:, 2] ** 2; W = np.bincount(k, w); n = np.bincount(k)
    return np.c_[np.bincount(k, w * a[:, 0]) / W, np.bincount(k, w * a[:, 1]) / W, np.sqrt(np.maximum(1 / W, (np.bincount(k, a[:, 2]) / n) ** 2 / np.minimum(n, 3))), a[np.r_[0, np.flatnonzero(np.diff(k)) + 1]][:, 3:]]
def one(i):
    t = time.time(); N.nights = nights2; a = N.join(None, ztf(i))
    try: return i, N.solve(a), time.time() - t
    except Exception as e: return i, repr(e), 0.
if __name__ == '__main__':
    K = known(); R = cands(); P = K2.prior(); Z = pd.read_parquet(f'{OUT}/chains.parquet').set_index('source_id'); Z['frac'] = Z.readings_in_them / Z.n; ids = [i for i in Z.index[(Z.frac > .2)] if isinstance(R.get(i), dict)]; n = int(sys.argv[1]); rng = np.random.default_rng(7); ids = sorted(rng.choice(ids, min(n, len(ids)), replace=False).tolist()); print(len(ids), 'stars', flush=True)
    with Pool(4) as p: out = p.map(one, ids, chunksize=1)
    pickle.dump({i: s for i, s, _ in out}, open(f'{OUT}/nights-fixed.pkl', 'wb')); rows = []
    for i, S, dt in out:
        if not isinstance(S, dict): print(i, S); continue
        a, b = N.choose(R[i], P), N.choose(S, P); o = K.ogle_period[i]; rows.append(dict(source_id=i, ogle=o, frac=Z.frac[i], n_old=a['n'], n_new=b['n'], rel_old=K2.rel(a['freq'], o), rel_new=K2.rel(b['freq'], o), m_old=a['margin'], m_new=b['margin'], sec=dt))
    D = pd.DataFrame(rows); D.to_parquet(f'{OUT}/nights-fixed.parquet'); pd.set_option('display.width', 250); two = lambda r: r.isin(['1/1', '1/2', '2/1']); print('seconds a star', D.sec.median().round(1)); print('up to two: old', two(D.rel_old).sum(), 'new', two(D.rel_new).sum(), 'of', len(D), '; exactly: old', (D.rel_old == '1/1').sum(), 'new', (D.rel_new == '1/1').sum()); print('margin>20: old', (D.m_old > 20).sum(), 'new', (D.m_new > 20).sum()); print(pd.crosstab(D.rel_old, D.rel_new)); print(D[(D.rel_old != D.rel_new) | (np.abs(np.log(np.clip(D.m_new, 1, None) / np.clip(D.m_old, 1, None))) > .7)].round(2).to_string())
    print('by OGLE period under 1 d:'); s = D[D.ogle < 1]; print(len(s), 'old two', two(s.rel_old).sum(), 'new two', two(s.rel_new).sum(), 'median margin old', round(float(s.m_old.median()), 1), 'new', round(float(s.m_new.median()), 1))
