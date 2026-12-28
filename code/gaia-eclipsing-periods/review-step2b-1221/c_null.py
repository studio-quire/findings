"""Review 2b: (1) does mistake() survive a star whose ZTF readings are many but in objects too small to join? (2) OGLE's own readings between meaningless periods: how often do they 'prefer' one
wrong period to three others by more than 50 or 10? Development stars only (the 87 disagreements, whose OGLE curves are on disk). Run from runs/sky with PYTHONPATH=../../sky."""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from multiprocessing import Pool
import numpy as np, pandas as pd
import newp as N, step2_test as T

def null(j):
    i, oid, known, seed = j; a = np.load(f'ogle_lc/{oid}.npy')[:, :3].astype(float)
    if len(a) < 40: return []
    a[:, 0] += 2450000 if a[0, 0] < 100000 else 0; own = np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2], np.zeros(len(a)), np.full(len(a), 2)]; p = N.pack(N.join(None, own)); r = np.random.default_rng(seed); out = []
    for k in range(3):
        A, B = known * np.exp(r.uniform(np.log(1.23), np.log(1.42), 2) * r.choice([-1, 1], 2)) * np.array([1., r.choice([1.13, 1 / 1.13, 2.63, 1 / 2.63, 5.3, 1 / 5.3])])       # both away from every simple ratio of the truth and of each other
        if not (.2 < A < 60 and .2 < B < 60): continue
        out.append(dict(source_id=i, n=len(p['w']), span=p['span'], known=known, A=A, B=B, lead=T.lead(p, B, A)[0], true_lead=T.lead(p, known, A)[0] if k == 0 else np.nan))
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'crash':
        r = np.random.default_rng(1); z = np.concatenate([np.c_[2458300 + np.sort(r.uniform(0, 1500, 15)), r.normal(0, .03, 15), np.full(15, .03), np.full(15, o), np.full(15, o % 2)] for o in range(4)]); g = np.concatenate([np.c_[np.sort(r.uniform(1700, 3700, 40)), r.normal(0, .01, 40), np.full(40, .01), np.full(40, b)] for b in range(3)])
        print('raw', len(z), 'joined', len(N.join(None, z)))
        try: print(T.mistake((1, 2.5, 3.7, z, g, None, 0.)))
        except Exception as e: print('mistake() raises:', repr(e)[:300])
        z = np.concatenate([np.c_[2458300 + np.sort(r.uniform(0, 1500, n)), r.normal(0, .03, n), np.full(n, .03), np.full(n, o), np.full(n, o % 2)] for o, n in ((0, 22), (1, 19), (2, 19))]); print('raw', len(z), 'joined', len(N.join(None, z)))
        try: print(T.mistake((1, 2.5, 3.7, z, g, None, 0.)))
        except Exception as e: print('mistake() raises:', repr(e)[:300])
        sys.exit()
    S = pd.read_parquet('step2/scored-known.parquet'); W = S[~S.two & (S.own < -30)]; J = [(r.source_id, r.ogle_id, r.known, k) for k, r in enumerate(W.itertuples())]
    with Pool(3) as p: R = pd.DataFrame([x for v in p.map(null, J, chunksize=2) for x in v])
    R.to_parquet('review-step2b/c_null.parquet', index=False); L = R.lead
    print(len(R), 'draws on', R.source_id.nunique(), "stars where OGLE's readings back OGLE's period; lead of one meaningless period over three others:"); print('quantiles', L.quantile([.01, .05, .25, .5, .75, .95, .99]).round(1).tolist()); print('over 50:', round((L > 50).mean(), 3), ' over 10:', round((L > 10).mean(), 3), ' within +-10:', round((L.abs() <= 10).mean(), 3), ' under -10:', round((L < -10).mean(), 3), ' under -50:', round((L < -50).mean(), 3))
    print('by readings:'); print(R.groupby(pd.cut(R.n, [0, 150, 400, 1000, 1e5])).lead.agg(['size', lambda v: (v > 50).mean(), lambda v: (v.abs() <= 10).mean(), 'median']).round(3).to_string())
    t = R.true_lead.dropna(); print("the true period over the same meaningless three:", t.quantile([0, .05, .25, .5]).round(1).tolist(), ' under 50:', int((t < 50).sum()), 'of', len(t))
