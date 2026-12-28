"""Review (Fable 5.2): in the full fit, how correlated are the frequency and the primary's eclipse time at the chosen epoch, and how far is the epoch where they are not? Run from runs/sky."""
import sys; sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import newp as N, step2_ephem as E
from load import load
D = pd.read_parquet('step2/run-known.parquet'); D = D[D.route.isin(['witness', 'joint'])].merge(pd.read_parquet('step2/known.parquet')[['source_id', 'ra', 'dec', 'g_mag']], on='source_id'); D = D[D.g_mag >= 12.5]; G = load('lc/step2'); rows = []
for r in D.to_dict('records'):
    sid = r['source_id']
    try:
        g2, z2 = E.onclock(G.get(sid), np.load(f'ztf/{sid}.npz')['a'], r['ra'], r['dec']); a = N.pack(N.join(g2, z2)); F = 1 / r['period']; c1 = ((r['t0'] - a['start']) * F) % 1; c2 = c1 + r['gap']; s = (r['sigma1'], r['sigma2'])
        k = N.colours(a, np.array([F, c1, s[0], c2, s[1]])); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; a['s1'], a['s2'] = s
        free2 = r['depth2'] / r['depth2_error'] >= E.CUT or r['depth2'] > r['depth1']; tref = float(np.sum(a['w'] * a['t']) / np.sum(a['w'])); p0 = np.array([F, c1 - tref * F, c2 - tref * F, 0, 0, 0, 0.])
        p, V, at, red = E.solve(a, p0, free2, tref)
        if not free2 and p[4] > p[3]: free2 = True; p, V, at, red = E.solve(a, p0, free2, tref)
        prim = 1 if p[4] > p[3] else 0; i = at[1 + prim]; c = p[1 + prim]; n0 = -np.round(c)
        # eclipse time T_n = (c + n) / F: var = vc/F^2 + (c+n)^2 vF/F^4 - 2 (c+n) vFc / F^3; least at c + n = F vFc / vF
        nbest = p[0] * V[0, i] / V[0, 0]; var = lambda x: V[i, i] / p[0] ** 2 + x ** 2 * V[0, 0] / p[0] ** 4 - 2 * x * V[0, i] / p[0] ** 3
        dep = np.sqrt(np.diag(V))[[at[3], at[4]]]; rows.append(dict(source_id=sid, route=r['route'], P=1 / p[0], corr=V[0, i] / np.sqrt(V[0, 0] * V[i, i]), shift_days=nbest / p[0], span=a['span'], err_at_epoch=np.sqrt(var(c + n0)), err_at_best=np.sqrt(max(var(nbest), 0)),
                                                            d1=p[3], d2=p[4], dd_sig=abs(p[3] - p[4]) / np.sqrt(V[at[3], at[3]] + V[at[4], at[4]] - 2 * V[at[3], at[4]]), n=len(a['t']), nz=int((a['src'] >= 10).sum())))
    except Exception as x: print('fail', sid, repr(x)[:80])
R = pd.DataFrame(rows); R.to_parquet('review-ephem-1221/r7_cov.parquet', index=False); R = R[np.isfinite(R['corr'])]
print(len(R), 'stars. corr(frequency, primary\'s phase) at the weighted middle: median |r|', round(float(R['corr'].abs().median()), 2), ', quartiles', np.round(R['corr'].abs().quantile([.25, .75, .9]).values, 2))
print('the epoch where they are uncorrelated is off the chosen one by (days): median |shift|', round(float(R.shift_days.abs().median())), ', 90th pct', round(float(R.shift_days.abs().quantile(.9))), '; eclipse-time error there over the error at the chosen epoch: median', round(float((R.err_at_best / R.err_at_epoch).median()), 2), ', 10th pct', round(float((R.err_at_best / R.err_at_epoch).quantile(.1)), 2))
print('depths: the two differ by under 2 of the fit\'s errors for', int((R.dd_sig < 2).sum()), ', under 3 for', int((R.dd_sig < 3).sum()), 'of', len(R), '(the fit\'s errors, before k)')
