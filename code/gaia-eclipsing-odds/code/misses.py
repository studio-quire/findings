"""The stars OGLE leaves out in its deep fields: how many are binaries after all? ZTF can't say (too crowded and too low in its sky: it sees 6 of
13 listed binaries there), but OGLE's 2016 edition can, which no Gaia list touched:
  e16  its completeness, learned on confirmed DR3 stars (binaries for sure, and in 2016 nobody was pointed at them either): from S, its readings
       inside eclipse, period, amplitude, brightness, kind, and z, the odds a model blind to DR3 gives the star (train.blind);
       it may only rise with S, readings in eclipse, amplitude and z, and fall with faintness;
  r    of the new stars listed today, the share that was in the 2016 edition already: 99 of 100, so its search has hardly added any since, and
       m = 1 - e16 / r is the share of true binaries it misses;
  p    the share of binaries among new stars at given odds and kind: the average of (in the 2016 edition) / e16, as a logistic curve.
Training and calibration cells. Run from runs/sky before unlisted.py: `python misses.py`; writes models/e16.txt and models/deep.json.
Rowen (Claude Opus 5.5), 2026-12-21, after Fable's review."""
import json, os
import lightgbm as lgb, numpy as np, pandas as pd
from scipy.optimize import minimize
import train as tr

PRM = dict(objective='binary', learning_rate=.04, num_leaves=15, min_child_samples=200, lambda_l2=5., monotone_constraints=[1, 1, 0, 1, -1, 1, 0], verbosity=-1, seed=2, num_threads=8)

if __name__ == '__main__':
    L, X = tr.data(dr3=True); L['z'] = tr.sureness(X); L = L[tr.clear(L, 60, tr.READ) & (L.popb | L.popn).to_numpy() & L.deep.to_numpy() & ~L.not_kind.to_numpy()].reset_index(drop=True); F = tr.looks(L, L.z.to_numpy()); a = (L.D & L.listed).to_numpy(); y = L.old[a].to_numpy(float); q, n = tr.cv(F[a], y, L.cell[a].to_numpy(), PRM); g = lgb.train(PRM, lgb.Dataset(F[a], y), n); g.save_model('models/e16.txt'); L['e16'] = g.predict(F); L.loc[a, 'e16'] = q; N = L[~L.D]; T = N[N.listed]; r = float(T.old.mean())
    print(f'{a.sum()} confirmed DR3 stars of deep fields: {y.mean():.4f} were in the 2016 edition (completeness model: {n} trees, out-of-cell AUC {tr.auc(y, q):.3f}); {len(N)} new stars, {N.listed.mean():.4f} listed now, {N.old.mean():.4f} in 2016; r = {r:.4f}'); print('completeness, predicted out of cell against found, by tenths:', pd.DataFrame(dict(q=q, y=y)).groupby(pd.qcut(q, 8)).mean().round(3).to_numpy().tolist()); 
    N = N.assign(m=np.clip(1 - N.e16 / r, 0, .95)); print('\nshare of true binaries missed, mean over the new stars, by S and odds'); print(N.pivot_table(index=pd.cut(N.z, [-9, 0, 1, 2, 3, 4, 5, 10]), columns=pd.cut(N.S, [60, 90, 150, 300, 1e9]), values='m', observed=True).round(3).to_string())
    H = tr.deep_features(N, N.z.to_numpy()); t, e = (N.old / N.e16).to_numpy(), N.e16.to_numpy(); f = lambda b: (lambda q: -np.sum(e * (t * np.log(q) + (1 - t) * np.log(1 - q))) / 1000 + 1e-3 * np.sum(b[1:] ** 2))(np.clip(tr.expit(H @ b), 1e-6, 1 - 1e-6)); v = minimize(f, np.zeros(H.shape[1]), method='BFGS').x; N['p'] = tr.expit(H @ v); print('\nP(binary) = expit:', dict(zip(tr.DEEP, v.round(2).tolist()))); json.dump(dict(r=r, deep=v.tolist()), open('models/deep.json', 'w'))
    g = N.assign(t=t).groupby(['broad', pd.cut(N.z, [-9, 0, 1, 2, 3, 4, 5, 10])], observed=True).agg(n=('t', 'size'), by2016=('t', 'mean'), fitted=('p', 'mean'), listed=('listed', 'mean')); g['of those left out'] = (g.fitted - g.listed) / (1 - g.listed); print(g.round(3).to_string())
    w = (N.old / N.e16).to_numpy(); c = N.cell.to_numpy(); G = pd.DataFrame(dict(c=c, w=w, o=1.)).groupby('c').sum().to_numpy(); rng = np.random.default_rng(0); s = G[rng.integers(0, len(G), (400, len(G)))].sum(1); print(f'\nbinaries among the new stars of deep fields, by the 2016 edition: {w.mean():.4f} +/- {np.std(s[:, 0] / s[:, 1]):.4f} (listed now: {N.listed.mean():.4f}); calibration cells alone {w[(N.part == "calibrate").to_numpy()].mean():.4f}')
    pd.DataFrame(dict(source_id=N.source_id, w=w)).to_parquet('models/by2016.parquet', index=False)
