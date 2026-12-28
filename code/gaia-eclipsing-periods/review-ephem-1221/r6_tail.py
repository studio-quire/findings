"""Review (Fable 5.2): (1) who the halves' tail stars are; (2) the OGLE time comparison with and without the epoch floor a P (clock put right). Run from runs/sky."""
import sys; sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import step2_ephem_check as C
k0, a0 = C.errors_model(); q = C.q
R = pd.read_parquet('review-ephem-1221/r2_parts.parquet'); R = R[R.g_mag >= 12.5]; W = R[R.nparts == 2].pivot(index='source_id', columns='j').dropna()
z = ((W.F[0] - W.F[1]) / np.sqrt(W.vF[0] + W.vF[1])).rename('z'); D = C.table('known').set_index('source_id').join(z, how='inner')
D['red_half'] = np.maximum(W.red[0], W.red[1]); D['fiterr_cyc'] = np.sqrt(W.vF[0] + W.vF[1]) * W.span[0]; D['ratio'] = D.e_depth2 / D.e_depth; D['az'] = D.z.abs()
print(len(D), 'stars; share with |z| over 2.5 (fit errors) in thirds of each feature, low to high:')
for c in ('g_mag', 'e_period', 'e_chi', 'red_half', 'e_depth', 'ratio', 'sigma1', 'e_n', 'fiterr_cyc', 'e_cycles'):
    t = pd.qcut(D[c], 3, duplicates='drop'); print(f'  {c:11s}', ' '.join(f'{v:.0%}' for v in (D.az > 2.5).groupby(t, observed=True).mean()), '| median |z|', ' '.join(f'{v:.2f}' for v in D.az.groupby(t, observed=True).median()), '| cuts', [round(float(x.right), 4) for x in t.cat.categories[:-1]])
print('  by route:', (D.az > 2.5).groupby(D.route).mean().round(3).to_dict(), '| contact-like (sigma1 over 0.06):', round(float((D.az[D.sigma1 > .06] > 2.5).mean()), 3), 'n', int((D.sigma1 > .06).sum()), '| narrower:', round(float((D.az[D.sigma1 <= .06] > 2.5).mean()), 3))
r = pd.read_parquet('review-ephem-1221/r1_ogle.parquet'); r = r[r.clock == 'tdb']
for lab, ep in (('floor a P on both', 1.), ('floor 0.3 a P', .3), ('no epoch floor', 0.)):
    Tme = np.sqrt((k0 * r.t_my_fit) ** 2 + (ep * r.t_floor) ** 2 + r.t_carry ** 2); Toe = np.hypot(k0 * r.t_og_fit, ep * a0 * r.Po); zT = r.dt / np.hypot(Tme, Toe); print(f'OGLE times, {lab}: {q(zT)}')
    m = r.t_floor > k0 * r.t_my_fit; print(f'      stars whose stated time error is mostly floor (n={int(m.sum())}): {q(zT[m])}; |dt| median {np.median(np.abs(r.dt[m])) * 1440:.2f} min, a P median {np.median(r.t_floor[m]) * 1440:.2f} min')
