"""Review (Fable 5.2, 2026-12-21): the OGLE-IV comparison on development stars, redone with OGLE's times put on my clock (HJD UTC -> BJD TDB),
and with the error budget of each z split into its parts. Uses only OGLE files already in ogle_phot/. Run from runs/sky."""
import os, sys
sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import step2_ephem as E, step2_ephem_check as C

def tt_utc(jd): return (32.184 + 34 + (jd >= 2456109.5) + (jd >= 2457204.5) + (jd >= 2457754.5)) / 86400

D = C.table('known'); K = pd.read_parquet('step2/known.parquet')[['source_id', 'ra', 'dec']]; D = D.merge(K, on='source_id')
D = D[D.two & D.ogle_id.notna()]; D = D[[os.path.exists(f'ogle_phot/{i}-I4.dat') for i in D.ogle_id]]
k, a = C.errors_model(); rows = []
for e in D.to_dict('records'):
    d = C.fetch(e['ogle_id'])
    if d is None or len(d) < 30: continue
    for clock in ('asis', 'tdb'):
        jd = d[:, 0] + (tt_utc(d[:, 0]) + E.sun_offset(d[:, 0], e['ra'], e['dec']) / 86400 if clock == 'tdb' else 0)
        t, y, er = jd - E.JD0, d[:, 1] - np.median(d[:, 1]), np.maximum(d[:, 2], .003); s = (e['sigma1'], e['sigma2']) if e['e_primary'] == 1 else (e['sigma2'], e['sigma1'])
        b = dict(t=t - t.min(), y=y, w=1 / er ** 2, g=np.zeros(len(t), int), s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w']))
        F = 1 / e['e_period']; cp = ((t.min() + tb - (e['e_epoch'] - E.JD0)) * F) % 1
        try: p, V, at, red = E.solve(b, np.array([F, -cp, -cp + e['e_gap'], 0, 0, 0, 0.]), bool(e['e_primary'] == 2 or e['e_free2']), tb)
        except Exception as x: print('fail', e['ogle_id'], x); continue
        Fo = p[0]; Po = 1 / Fo; span = np.ptp(t); so = np.sqrt(V[0, 0]) / Fo ** 2; Poe = C.scaled(Po, so, span, k, a)
        c = p[1]; Eo = -np.round(c); J = np.zeros(len(V)); J[at[0]] = -(c + Eo) / Fo ** 2; J[at[1]] = 1 / Fo; To = t.min() + tb + (c + Eo) / Fo + E.JD0; To_fit = np.sqrt(J @ V @ J)
        Pm = e['e_period']; Pme = C.scaled(Pm, e['e_period_error'], e['e_cycles'] * Pm, k, a); nc = np.round((To - e['e_epoch']) / Pm); Tm = e['e_epoch'] + nc * Pm
        rows.append(dict(ogle_id=e['ogle_id'], source_id=e['source_id'], clock=clock, g_mag=e['g_mag'], route=e['route'], m=e['m'], P=Pm, Po=Po, n_ogle=len(t), span_ogle=span, ogle_mid=t.min() + tb + E.JD0, ogle_red=red,
                         my_fit=e['e_period_error'], my_floor=a / (e['e_cycles'] * Pm) * Pm ** 2, og_fit=so, og_floor=a / span * Po ** 2, Pme=Pme, Poe=Poe, dP=Po - Pm,
                         dt=To - Tm, nc=nc, t_my_fit=e['e_epoch_error'], t_floor=a * Pm, t_og_fit=To_fit, t_carry=abs(nc) * Pme, my_cycles=e['e_cycles'], e_n=e['e_n'], e_chi=e['e_chi'],
                         amp1=p[3], amp2=p[4], e_depth=e['e_depth'], e_depth2=e['e_depth2'], list_epoch=e['list_epoch'], e_epoch=e['e_epoch'], e_gap=e['e_gap'], e_primary=e['e_primary']))
R = pd.DataFrame(rows); R.to_parquet('review-ephem-1221/r1_ogle.parquet', index=False); print(len(R) // 2, 'stars')
