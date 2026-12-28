import numpy as np, pandas as pd, json
from scipy.optimize import minimize
k0, a0 = (json.load(open('step2/ephem-errors.json'))[x] for x in 'ka')
def q(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return f'n={len(v)} med|z| {np.median(np.abs(v)):.2f}, >2: {np.mean(np.abs(v) > 2):.1%}, >3: {np.mean(np.abs(v) > 3):.1%}'
def pairs(R, nparts, gap=1):
    W = R[R.nparts == nparts].pivot(index='source_id', columns='j'); out = []
    for j in range(nparts - gap):
        A = pd.DataFrame({c + '1': W[c][j] for c in ('F', 'c', 'tb', 'vF', 'vc', 'vFc', 'span', 'lo', 'hi', 'n')}); B = pd.DataFrame({c + '2': W[c][j + gap] for c in ('F', 'c', 'tb', 'vF', 'vc', 'vFc', 'span', 'lo', 'hi', 'n')})
        X = pd.concat([A, B, W['P'][j].rename('P'), W['g_mag'][j].rename('g')], axis=1).dropna(); out.append(X)
    return pd.concat(out)
def fitka(d, s2, T2inv, x0=(0., np.log(1e-3))):
    var = lambda x: np.exp(2 * x[0]) * s2 + np.exp(2 * x[1]) * T2inv; nll = lambda x: float(np.sum(.5 * d ** 2 / var(x) + .5 * np.log(var(x))))
    r = minimize(nll, x0, method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8)); return np.exp(r.x[0]), np.exp(r.x[1]), r.fun, var(r.x)
def boot(X, f, n=300):
    rng = np.random.default_rng(1); ids = X.index.unique().values; out = []
    for i in range(n): out.append(f(X.loc[rng.choice(ids, len(ids))]))
    return np.percentile(np.array(out), [16, 84], axis=0)
R = pd.read_parquet('review-ephem-1221/r2_parts.parquet'); R = R[R.g_mag >= 12.5]
print('=== 1. frequency differences between ZTF parts: k and a by likelihood')
res = {}
for name, X in (('halves', pairs(R, 2)), ('thirds, neighbours', pairs(R, 3)), ('thirds, first and last', pairs(R, 3, 2))):
    d = (X.F1 - X.F2).values; s2 = (X.vF1 + X.vF2).values; Ti = (1 / X.span1 ** 2 + 1 / X.span2 ** 2).values
    k, a, nll, var = fitka(d, s2, Ti); res[name] = X
    ci = boot(X, lambda Y: fitka((Y.F1 - Y.F2).values, (Y.vF1 + Y.vF2).values, (1 / Y.span1 ** 2 + 1 / Y.span2 ** 2).values)[:2])
    print(f'{name}: {len(X)} pairs, span median {np.median(X.span1):.0f} d; k = {k:.2f} [{ci[0][0]:.2f}, {ci[1][0]:.2f}], a = {a:.2e} [{ci[0][1]:.2e}, {ci[1][1]:.2e}]; fit errors: {q(d / np.sqrt(s2))}; own k,a: {q(d / np.sqrt(var))}; Rowen\'s k,a: {q(d / np.sqrt(k0 ** 2 * s2 + a0 ** 2 * Ti))}')
# the floor's power of T, on halves and thirds together: floor = a * (T/1000)^-p / 1000
X = pd.concat([pairs(R, 2), pairs(R, 3)]); d = (X.F1 - X.F2).values
def nllp(x, X=X, d=d): v = np.exp(2 * x[0]) * (X.vF1 + X.vF2).values + np.exp(2 * x[1]) * ((X.span1 / 1000.) ** (-2 * x[2]) + (X.span2 / 1000.) ** (-2 * x[2])).values / 1e6; return float(np.sum(.5 * d ** 2 / v + .5 * np.log(v)))
r = minimize(nllp, [0., np.log(1e-3), 1.], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8, maxiter=4000)); print(f'halves and thirds together, floor ~ T^-p: k = {np.exp(r.x[0]):.2f}, a(1000 d) = {np.exp(r.x[1]):.2e}, p = {r.x[2]:.2f}; -lnL {r.fun:.1f}')
for p in (0., .5, 1., 1.5, 2.):
    r1 = minimize(lambda x: nllp([x[0], x[1], p]), [0., np.log(1e-3)], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8)); print(f'   p = {p}: -lnL {r1.fun:.1f}, k = {np.exp(r1.x[0]):.2f}, a(1000 d) = {np.exp(r1.x[1]):.2e}')
# is the floor relative to the fit error or absolute? who are the outliers
H = res['halves']; d = (H.F1 - H.F2); s = np.sqrt(H.vF1 + H.vF2); z = d / s; cyc = d * (H.span1 + H.span2) / 2
print('halves: |dF| x span in cycles, quantiles 50/84/95/99:', np.round(np.abs(cyc).quantile([.5, .84, .95, .99]).values, 5), '| fit error x span:', np.round((s * (H.span1 + H.span2) / 2).quantile([.1, .5, .9]).values, 5))
for lo, hi in ((0, .001), (.001, .003), (.003, .01), (.01, 1)):
    m = ((s * H.span1) >= lo) & ((s * H.span1) < hi); zz = d[m] / np.sqrt(k0 ** 2 * s[m] ** 2 + a0 ** 2 * (1 / H.span1[m] ** 2 + 1 / H.span2[m] ** 2)); print(f'   fit error x span in [{lo}, {hi}) cycles: raw {q(z[m])} | with k,a {q(zz)}')

print('=== 2. one part\'s ephemeris carried to the next part\'s middle, against the eclipse phase found there (cycles)')
for name in ('halves', 'thirds, neighbours', 'thirds, first and last'):
    X = res[name]; dt = X.tb2 - X.tb1; pred = X.c1 - dt * X.F1                   # phase of the dip about tb2, by part 1: dip where (t - tb1) F1 = c1 -> (t - tb2) F1 = c1 - dt F1
    dphi = (pred - X.c2 + .5) % 1 - .5; vfit = X.vc1 + dt ** 2 * X.vF1 - 2 * dt * X.vFc1 + X.vc2
    vmod = k0 ** 2 * vfit + a0 ** 2 * (1 + (dt / X.span1) ** 2 + 1)
    print(f'{name}: carried {np.median(dt):.0f} d = {np.median(dt / X.span1):.2f} spans; |dphi| median {np.median(np.abs(dphi)):.4f} cycles; fit errors: {q(dphi / np.sqrt(vfit))}; with k, a (floors a/T on F, a on each epoch): {q(dphi / np.sqrt(vmod))}')
    print(f'      in minutes for the star: median |dt| {np.median(np.abs(dphi) * X.P) * 1440:.1f}, model error median {np.median(np.sqrt(vmod) * X.P) * 1440:.1f}; share of model variance: fit {np.median(k0 ** 2 * vfit / vmod):.2f}, F floor {np.median(a0 ** 2 * (dt / X.span1) ** 2 / vmod):.2f}, epoch floors {np.median(2 * a0 ** 2 / vmod):.2f}')
    X = X.assign(dphi=dphi, z=dphi / np.sqrt(vmod)); res[name] = X
print('=== 3. the two parts\' eclipse phases at the junction between them (epoch floors matter most here)')
for name in ('halves', 'thirds, neighbours'):
    X = res[name]; tj = (X.hi1 + X.lo2) / 2; d1, d2 = tj - X.tb1, tj - X.tb2; dphi = ((X.c1 - d1 * X.F1) - (X.c2 - d2 * X.F2) + .5) % 1 - .5
    vfit = X.vc1 + d1 ** 2 * X.vF1 - 2 * d1 * X.vFc1 + X.vc2 + d2 ** 2 * X.vF2 - 2 * d2 * X.vFc2
    for lab, ep in (('floor a on each epoch', 1.), ('no epoch floor', 0.), ('epoch floor 0.3 a', .3)):
        vmod = k0 ** 2 * vfit + a0 ** 2 * ((d1 / X.span1) ** 2 + (d2 / X.span2) ** 2 + 2 * ep ** 2); print(f'{name}, {lab}: {q(dphi / np.sqrt(vmod))}')
    # likelihood for a separate epoch floor b, k and a held
    f = lambda x: float(np.sum(.5 * dphi ** 2 / (k0 ** 2 * vfit + a0 ** 2 * ((d1 / X.span1) ** 2 + (d2 / X.span2) ** 2) + 2 * np.exp(2 * x[0])) + .5 * np.log(k0 ** 2 * vfit + a0 ** 2 * ((d1 / X.span1) ** 2 + (d2 / X.span2) ** 2) + 2 * np.exp(2 * x[0]))))
    r = minimize(f, [np.log(3e-4)], method='Nelder-Mead'); print(f'   epoch floor by likelihood (k, a held): b = {np.exp(r.x[0]):.2e} cycles (a = {a0:.2e}); -lnL {r.fun:.1f} against {f([np.log(a0)]):.1f} at b = a and {f([-30]):.1f} at none')
print('=== 4. OGLE-IV halves of the development stars: do k and a hold on OGLE\'s side?')
O = pd.read_parquet('review-ephem-1221/r2_ogle_halves.parquet'); W = O.pivot(index='ogle_id', columns='j'); d = (W.F[0] - W.F[1]).values; s2 = (W.vF[0] + W.vF[1]).values; Ti = (1 / W.span[0] ** 2 + 1 / W.span[1] ** 2).values; ok = np.isfinite(d) & np.isfinite(s2)
k, a, nll, var = fitka(d[ok], s2[ok], Ti[ok]); print(f'{ok.sum()} stars, half spans median {np.nanmedian(W.span[0]):.0f} d, {np.nanmedian(W.n[0]):.0f} readings; fit errors {q(d / np.sqrt(s2))}; Rowen\'s k,a: {q(d / np.sqrt(k0 ** 2 * s2 + a0 ** 2 * Ti))}; own: k = {k:.2f}, a = {a:.2e}: {q(d[ok] / np.sqrt(var))}')
