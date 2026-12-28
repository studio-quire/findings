"""Review (Fable 5.2, 2026-12-21): does starting the OGLE-readings fit at my orbit pull it toward mine? For each development star with OGLE-IV readings at hand: chi2 on a grid of
frequencies around the first fit's (+-1.5 cycles over OGLE's span, steps of 0.35 of the narrower dip's sigma over the span; the phase at OGLE's weighted middle held where the first fit found
it, amplitudes by least squares), then the full fit from the 6 best grid points. The lowest chi2 of all is OGLE's own answer in that window. (A first version ran the full fit from every grid
point and was far too slow; stopped.) Run from runs/sky."""
import os, sys
sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import step2_ephem as E, step2_ephem_check as C
D = C.table('known'); D = D[D.two & D.ogle_id.notna()]; D = D[[os.path.exists(f'ogle_phot/{i}-I4.dat') for i in D.ogle_id]]; k, a = C.errors_model(); rows = []
for e in D.to_dict('records'):
    d = C.fetch(e['ogle_id'])
    if d is None or len(d) < 30: continue
    t, y, er = d[:, 0] - E.JD0, d[:, 1] - np.median(d[:, 1]), np.maximum(d[:, 2], .003); s = (e['sigma1'], e['sigma2']) if e['e_primary'] == 1 else (e['sigma2'], e['sigma1'])
    b = dict(t=t - t.min(), y=y, w=1 / er ** 2, g=np.zeros(len(t), int), s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); free2 = bool(e['e_primary'] == 2 or e['e_free2']); span = np.ptp(t)
    def fit(F, cp=None):
        if cp is None: cp = ((t.min() + tb - (e['e_epoch'] - E.JD0)) * F) % 1
        p, V, at, red = E.solve(b, np.array([F, -cp, -cp + e['e_gap'], 0, 0, 0, 0.]), free2, tb); return p, V, at, red
    try: pm, Vm, atm, redm = fit(1 / e['e_period'])
    except Exception: continue
    try: pl, Vl, atl, redl = fit(1 / (e['ogle_period'] * e['m']))
    except Exception: pl, redl = None, np.nan
    # cheap first: chi2 on a grid of frequencies with the phase at OGLE's middle as its first fit found it, amplitudes by least squares (lm with no steps); then the full fit from the 6 best
    step = .35 * min(s) / span; n = int(np.ceil(1.5 / span / step)); g = np.zeros(len(t), int); best = (redm, pm, Vm); prof = []
    for j in range(-n, n + 1):
        q = pm.copy(); q[0] = pm[0] + j * step
        try: prof.append((E.lm(q, [0, 1, 3, 4, 5, 6], b['t'] - tb, b['y'], b['w'], g, s, iters=0)[2], j))
        except Exception: pass
    for chi, j in sorted(prof)[:6]:
        try: p, V, at, red = fit(pm[0] + j * step, -pm[1])
        except Exception: continue
        if red < best[0] * (1 - 1e-9) and min(p[3], p[4]) > -.02: best = (red, p, V)
    sF = np.sqrt(Vm[0, 0]); Pm = e['e_period']; Pme = C.scaled(Pm, e['e_period_error'], e['e_cycles'] * Pm, k, a)
    def z(p, V): Po = 1 / p[0]; return (Po - Pm) / np.hypot(C.scaled(Po, np.sqrt(V[0, 0]) / p[0] ** 2, span, k, a), Pme)
    rows.append(dict(ogle_id=e['ogle_id'], route=e['route'], m=e['m'], P=Pm, n_ogle=len(t), span=span, nstarts=2 * n, red_mine=redm, red_listed=redl, red_best=best[0], dchi_best=(redm - best[0]) * (len(t) - 8), dchi_listed=(redm - redl) * (len(t) - 8),
                     shift_listed=np.nan if pl is None else (pl[0] - pm[0]) / sF, shift_best=(best[1][0] - pm[0]) / sF, shift_best_cyc=(best[1][0] - pm[0]) * span, z_mine=z(pm, Vm), z_best=z(best[1], best[2])))
R = pd.DataFrame(rows); R.to_parquet('review-ephem-1221/r3_starts.parquet', index=False); pd.set_option('display.width', 250)
q = C.q; print(len(R), 'stars; starts per star median', R.nstarts.median())
print('z from my start:', q(R.z_mine)); print('z from the best chi2 of all starts:', q(R.z_best))
mv = R[np.abs(R.shift_best) > .2]; print('a better OGLE fit elsewhere (moved by more than 0.2 errors) for', len(mv), 'stars; of them with chi2 better by more than 10:', int((mv.dchi_best > 10).sum()))
print(mv.sort_values('dchi_best', ascending=False)[['ogle_id', 'route', 'm', 'P', 'n_ogle', 'red_mine', 'red_best', 'dchi_best', 'dchi_listed', 'shift_listed', 'shift_best', 'shift_best_cyc', 'z_mine', 'z_best']].to_string())
print('listed start differs by >0.2 errors:', int((np.abs(R.shift_listed) > .2).sum())); print(R[np.abs(R.shift_listed) > .2][['ogle_id', 'route', 'dchi_listed', 'dchi_best', 'shift_listed', 'shift_best', 'z_mine', 'z_best']].to_string())
