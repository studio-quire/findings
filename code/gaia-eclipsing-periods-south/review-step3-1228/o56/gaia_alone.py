"""What step 2's own scored stars say about (a) Gaia alone and (b) Gaia as a witness, by k as rest_pilot.py counts it: stars already searched and scored, nothing new searched.
Run from the repo root. Claude Opus 5.6, 2026-12-28."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('sky')); from load import load
S = 'runs/sky/'; KB = [-1, 1, 3, 5, 7, 10, 10 ** 6]; KL = ['0-1', '2-3', '4-5', '6-7', '8-10', '11+']
def ks(lc):
    out = {}
    for i, x in lc.items():
        g = x[x[:, 3] == 0]
        if len(g) < 5: continue
        m, e = g[:, 1], g[:, 2]; b = m[m <= np.quantile(m, .8)]; s = max(np.median(e), 1.4826 * np.median(np.abs(b - np.median(b)))); out[i] = (int((m > np.median(m) + max(4 * s, .02)).sum()), len(g))
    return out
def add(D, folder): k = ks(load(folder)); D['k'] = D.source_id.map(lambda i: k.get(i, (0, 0))[0]); D['ngg'] = D.source_id.map(lambda i: k.get(i, (0, 0))[1]); D['kb'] = pd.cut(D.k, KB, labels=KL); return D
P = pd.read_csv(S + 'rest/pilot.csv'); P['kb'] = pd.cut(P.k, KB, labels=KL)
rows = [add(pd.read_parquet(S + 'step2/scored-test.parquet'), S + 'lc/step2-test')]
Q = pd.read_parquet(S + 'step2/scored-outside-tess-css.parquet'); lc = {}
for n in ('outside', 'tess', 'css'): lc.update(ks(load(S + f'lc/step2-{n}')))
Q['k'] = Q.source_id.map(lambda i: lc.get(i, (0, 0))[0]); Q['kb'] = pd.cut(Q.k, KB, labels=KL); rows.append(Q); C = [add(pd.read_parquet(S + 'step2/scored-agree.parquet'), S + 'lc/step2-agree')]
for nm, D in (('test (OGLE)', rows[0]), ('outside+tess+css', rows[1]), ('agree', C[0])):
    D = D[~D.theirs]; g = D[(D.route == 'joint') & (D.nz < 60)]; z = D[D.nz >= 60]
    print(f'\n== {nm}: Gaia alone (joint, under 60 ZTF readings), {len(g)}'); print(g.groupby('kb', observed=False).agg(n=('two', 'size'), two=('two', 'mean'), right=('right', 'mean')).round(2).T.to_string())
    print(f'   witness share where ZTF was searched, {len(z)}'); print(z.groupby('kb', observed=False).agg(n=('two', 'size'), yes=('route', lambda r: (r == 'witness').mean())).round(2).T.to_string())
g = rows[0]; g = g[~g.theirs & (g.route == 'joint') & (g.nz < 60)]; r = g.groupby('kb', observed=False)[['two', 'right']].mean(); w = P[P.part.str.contains('south')].kb.value_counts(normalize=True).reindex(KL); print('\npilot south k', w.round(3).to_dict(), 'n', int(P.part.str.contains('south').sum())); print('Gaia alone by newp.py, reweighted to the pilot south: up to two', round((r.two * w).sum(), 3), 'exact', round((r.right * w).sum(), 3))
g = g.assign(gb=pd.cut(g.g_mag, [12, 16, 18.5, 19.6])); print(g.groupby(['gb', 'kb'], observed=True).two.agg(['size', 'mean']).round(2).unstack().to_string())
print('stated odds of these', g.p_two.mean().round(3))
