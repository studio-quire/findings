"""Review (Fable 5.2): (1) the halves' z as a core and a tail (two-part mixture) beside one k; (2) the junction test on the best-measured stars, where an epoch floor would show;
(3) Gaia+ZTF against ZTF alone with k and a; (4) OGLE's listed epochs against OGLE's own readings for a few stars. Run from runs/sky."""
import sys; sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd, json
from scipy.optimize import minimize
import step2_ephem_check as C
k0, a0 = C.errors_model(); q = C.q
R = pd.read_parquet('review-ephem-1221/r2_parts.parquet'); R = R[R.g_mag >= 12.5]; W = R[R.nparts == 2].pivot(index='source_id', columns='j').dropna()
d = (W.F[0] - W.F[1]).values; s = np.sqrt(W.vF[0] + W.vF[1]).values; z = d / s
def nll(x):
    f = 1 / (1 + np.exp(-x[0])); k1, k2 = np.exp(x[1]), np.exp(x[1]) + np.exp(x[2]); n = lambda k: np.exp(-.5 * (z / k) ** 2) / k; return -float(np.sum(np.log((1 - f) * n(k1) + f * n(k2))))
r = minimize(nll, [-2., 0., 1.], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8, maxiter=4000)); f = 1 / (1 + np.exp(-r.x[0])); k1 = np.exp(r.x[1]); k2 = k1 + np.exp(r.x[2])
one = minimize(lambda x: -float(np.sum(np.log(np.exp(-.5 * (z / np.exp(x[0])) ** 2) / np.exp(x[0])))), [0.], method='Nelder-Mead'); ka = -float(np.sum(np.log(np.exp(-.5 * d ** 2 / (k0 ** 2 * s ** 2 + a0 ** 2 * (1 / W.span[0] ** 2 + 1 / W.span[1] ** 2))) / np.sqrt(k0 ** 2 + a0 ** 2 * (1 / W.span[0] ** 2 + 1 / W.span[1] ** 2) / s ** 2))))
print(f'(1) halves, {len(z)} stars. one scale: k = {np.exp(one.x[0]):.2f}, -lnL {one.fun:.1f} | k and a (Rowen\'s): -lnL {ka:.1f} | core and tail: {1 - f:.0%} at k = {k1:.2f}, {f:.0%} at k = {k2:.2f}, -lnL {r.fun:.1f}')
print(f'    with the core\'s k alone: {q(z / k1)}')
# (2) junction, best-measured quarter
H = R[R.nparts == 2].pivot(index='source_id', columns='j').dropna(); tj = (H.hi[0] + H.lo[1]) / 2; d1, d2 = tj - H.tb[0], tj - H.tb[1]; dphi = ((H.c[0] - d1 * H.F[0]) - (H.c[1] - d2 * H.F[1]) + .5) % 1 - .5
vfit = H.vc[0] + d1 ** 2 * H.vF[0] - 2 * d1 * H.vFc[0] + H.vc[1] + d2 ** 2 * H.vF[1] - 2 * d2 * H.vFc[1]; fl = a0 ** 2 * ((d1 / H.span[0]) ** 2 + (d2 / H.span[1]) ** 2)
for lab, m in (('best-measured quarter', vfit < vfit.quantile(.25)), ('best-measured tenth', vfit < vfit.quantile(.1)), ('the rest', vfit >= vfit.quantile(.25))):
    print(f'(2) junction of the halves, {lab} (fit error of the phase difference, median {np.sqrt(vfit[m]).median():.5f} cycles; |dphi| median {np.abs(dphi[m]).median():.5f}): k only {q(dphi[m] / (k0 * np.sqrt(vfit[m])))} | k and F floor {q(dphi[m] / np.sqrt(k0 ** 2 * vfit[m] + fl[m]))} | and epoch floors a {q(dphi[m] / np.sqrt(k0 ** 2 * vfit[m] + fl[m] + 2 * a0 ** 2))}')
# (3) nested
D = C.table('known'); n = D.dropna(subset=['z_period']).copy(); T = n.e_cycles * n.e_period; Fz = 1 / n.z_period; Fe = 1 / n.e_period; sz = n.z_period_error * Fz ** 2; se = n.e_period_error * Fe ** 2
v = sz ** 2 - se ** 2; print('(3) Gaia+ZTF against ZTF alone, fit errors (nested):', q(((Fe - Fz) / np.sqrt(np.where(v > 0, v, np.nan)))), '| with k only:', q(((Fe - Fz) / (k0 * np.sqrt(np.where(v > 0, v, np.nan))))))
print('    full fit\'s frequency error over ZTF-alone\'s: median', round(float((se / sz).median()), 2), '| full span over ZTF span: about', round(float((T / (n.h_span1 + n.h_span2)).median()), 2))
print('    floor a/T as a share of the full fit\'s model variance: quartiles', np.round(((a0 / T) ** 2 / ((k0 * se) ** 2 + (a0 / T) ** 2)).quantile([.25, .5, .75, .9]).values, 2), '| epoch: a P against k x fit epoch error, ratio quartiles', np.round((a0 * D.e_period / (k0 * D.e_epoch_error)).quantile([.25, .5, .75, .9]).values, 2))
# (4) OGLE's listed epochs against its own readings
r1 = pd.read_csv('review-ephem-1221/r1_read.csv').merge(D[['ogle_id', 'list_period']], on='ogle_id'); out = []
for e in r1.to_dict('records'):
    o = C.fetch(e['ogle_id']); ph = ((o[:, 0] - e['list_epoch']) / e['list_period'] + .5) % 1 - .5; nb = 50; b = np.floor((ph + .5) * nb).astype(int); m = np.array([np.median(o[b == i, 1]) if (b == i).sum() >= 3 else np.nan for i in range(nb)])
    out.append(dict(ogle_id=e['ogle_id'], faintest_bin_phase=(np.nanargmax(m) + .5) / nb - .5, n=len(o)))
O = pd.DataFrame(out); print('(4) OGLE-IV readings folded on OGLE\'s listed period and epoch: the faintest of 50 phase bins is within 0.03 of phase 0 for', int((O.faintest_bin_phase.abs() <= .03).sum()), 'of', len(O), '; near 0.5 for', int((O.faintest_bin_phase.abs() >= .47).sum()))
