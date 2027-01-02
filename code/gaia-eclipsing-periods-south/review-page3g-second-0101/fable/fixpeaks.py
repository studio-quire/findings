"""An intervention: hold the scan's 25 peaks at run 0's and add the noise as before. If the answers then stop moving, the
pick among the scan's ties is the cause; if they still move, something after it is too. Fable, 2027-01-01.
Also: the peaks taken from a float64 scan rounded to 6 significant digits with ties kept in frequency order (not a fix, a second intervention)."""
import os, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import step3_run as R3
import step2_run as S2
from step2_known import prior
N = S2.N
R = prior()
F = pd.read_parquet('step3g/stability-fresh.parquet').set_index('source_id')
same = lambda a, b: abs(a / b - 1) < 1e-3
F = F[F.route_0 == 'joint']
F['ns'] = sum(same(F[f'period_{k}'], F.period_0).astype(int) for k in (1, 2, 3))
ids = F[F.ns == 0].sample(6, random_state=11).index.tolist() + F[F.ns == 1].sample(2, random_state=11).index.tolist()
G, _ = R3.gaia_for(ids)
orig = N.peaks
t0 = time.time(); kept = 0
for sid in ids:
    g0 = G[sid]; a = N.pack(N.join(g0, None)); f = N.grid(max(a['span'], 3000.)); w = a['w']
    v = N.scan(a['t'], w * a['yc'], w, f, N.QS, N.NB, 3 * np.median(w)); p0 = orig(f, v, a['span'], 25)
    out = []
    for k in (0, 1, 2, 3):
        g = g0.copy()
        if k: g[:, 1] += np.random.default_rng(k).normal(0, 1e-7, len(g))
        N.peaks = lambda f_, v_, span, n=60: p0
        c = N.choose(N.solve(N.join(g, None)), R); out.append(1 / c['freq'])
        N.peaks = orig
    ok = all(same(x, out[0]) for x in out); kept += ok
    print(sid, 'frozen runs 0-3:', [round(F.loc[sid, f'period_{k}'], 5) for k in range(4)], '| peaks held at run 0\'s:', [round(x, 5) for x in out], 'same' if ok else 'MOVES', '| run 0 reproduced' if same(out[0], F.loc[sid, 'period_0']) else '| run 0 NOT reproduced', flush=True)
print(kept, 'of', len(ids), 'stop moving with the peaks held;', round(time.time() - t0), 's')
