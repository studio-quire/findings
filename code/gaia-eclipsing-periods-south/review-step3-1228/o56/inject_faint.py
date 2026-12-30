"""(inject.py at g 16.6 to 17.6, every reading as flux only.) ASAS-SN through step 2's frozen search: made-up binaries at made-up brightness on the pilot curves' real times, limits and errors (the real fluxes are thrown away, so nothing real is searched).
Asks what the design's `detected` = 1 cut does: (a) as designed, magnitudes of detected readings; (b) every quality-0 reading as -1.0857 (f / median - 1). Run from the repo root: inject.py N. Claude Opus 5.6."""
import os, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ['NUMBA_NUM_THREADS'] = '1'
import numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('sky')); import newp as N
sys.path.insert(0, os.path.abspath('sky')); os.chdir('runs/sky'); from step2_known import prior, rel
R = prior(); os.chdir('../..'); F = ['5916721147124835456', '5954396187932496000', '5841874813632873216', '5197545984538566272']; C = {}
for i in F:
    d = pd.read_csv(f'runs/sky/asassn/pilot/{i}.csv', comment='#'); d = d[d.quality == 0]; C[i] = d.assign(g=pd.factorize(d.camera + d.band)[0], lim=10 ** ((16.4 - d.limit) / 2.5))
r = np.random.default_rng(5607); rows = []
for k in range(int(sys.argv[1])):
    d = C[F[k % 4]]; g = [16.6, 17.1, 17.6][k % 3]; P = 10 ** r.uniform(0, 1.2); D1 = r.choice([.3, .6, 1.]); D2 = D1 * r.uniform(.2, .9); s = .0303 * P ** (-2 / 3); t = d.bjd.to_numpy() - N.T0; x = t / P + r.random()
    bell = lambda c: np.exp(-.5 * (((x - c + .5) % 1 - .5) / s) ** 2); m = D1 * bell(0) + D2 * bell(.5); f0 = 10 ** ((16.4 - g) / 2.5); e = np.hypot(d.flux_err.to_numpy(), .02 * f0); f = f0 * 10 ** (-.4 * m) + r.normal(0, e)
    ing = m > .5 * D1; det = f > d.lim.to_numpy(); mag = 16.4 - 2.5 * np.log10(np.maximum(f, 1e-6)); o = dict(g=g, P=P, D1=D1, inside=int(ing.sum()), lost=float((~det[ing]).mean()), lost_out=float((~det[~ing]).mean()))
    for w in ('flux',):
        u = det if w == 'mag' else np.ones(len(d), bool); y = mag if w == 'mag' else -1.0857 * (f / f0 - 1); q = np.column_stack([d.bjd, y, 1.0857 * e / np.maximum(f, 1e-6) if w == 'mag' else 1.0857 * e / f0, d.g, np.zeros(len(d))])[u]; q = np.concatenate([np.column_stack([v[:, 0], v[:, 1] - np.median(v[:, 1]), v[:, 2:]]) for v in (q[q[:, 3] == j] for j in np.unique(q[:, 3])) if len(v) >= 20]); q = q[np.lexsort((q[:, 0], q[:, 3]))]
        k = np.r_[0, np.cumsum((np.diff(q[:, 3]) != 0) | (np.diff(q[:, 0]) > .007))]; W = np.bincount(k, 1 / q[:, 2] ** 2); first = np.r_[0, np.flatnonzero(np.diff(k)) + 1]   # a visit's exposures joined as fluxes first: newp.group drops errors over 0.4, and nights() fails on a group left empty
        q = np.column_stack([np.bincount(k, q[:, 0] / q[:, 2] ** 2) / W, np.bincount(k, q[:, 1] / q[:, 2] ** 2) / W, 1 / np.sqrt(W), q[first, 3], q[first, 4]]); q = q[q[:, 2] < .39]; q = q[np.isin(q[:, 3], [j for j in np.unique(q[:, 3]) if (q[:, 3] == j).sum() >= 25])]
        t0 = time.time(); a = N.join(None, q); c = N.choose(N.solve(a), R); o.update({w: rel(c['freq'], P), w + '_margin': round(c['margin']), w + '_n': len(a), w + '_s': round(time.time() - t0, 1), w + '_depth': round(max(c['d1'], c['d2']), 2)})
    rows.append(o); print(o, flush=True)
D = pd.DataFrame(rows); D.to_csv('sky/review-step3-1228/o56/inject_faint.csv', index=False); two = lambda s: s.isin(['1/1', '1/2', '2/1']).mean(); print(D.groupby('g').agg(n=('P', 'size'), lost=('lost', 'mean'), flux=('flux', two), fm=('flux_margin', 'median')).round(2)); print(D.groupby(['g', 'D1']).lost.mean().round(3).unstack())
