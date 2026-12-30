"""Fable: does the gap between the two eclipses differ between OGLE-IV's readings and Rowen's fit, for the stars whose
eclipse time is off? Apsidal motion moves the two eclipses opposite ways, so it changes the gap; a wrong error on one
time doesn't. Rowen's ogle() fit repeated (his functions, cached OGLE files only, nothing of his written)."""
import os, sys
OUT=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(OUT)))
import numpy as np, pandas as pd
import step3_ephem as S3          # chdirs to runs/sky
E, C = S3.E, S3.C
D = S3.table('test3'); D = D[D.two & D.ogle_id.notna()]; k, a = S3.errors_model(); rows = []
for e in D.to_dict('records'):
    f = f"ogle_phot/{e['ogle_id']}-I4.dat"
    if not os.path.exists(f): continue
    d = np.loadtxt(f, ndmin=2); d = d[d[:, 2] < .2]
    t = E.bjd(d[:, 0], e['ra'], e['dec']) - E.JD0; y, er = d[:, 1] - np.median(d[:, 1]), np.maximum(d[:, 2], .003); prim = e['e_primary'] - 1
    s = (e['sigma1'], e['sigma2']) if prim == 0 else (e['sigma2'], e['sigma1'])
    b = dict(t=t - t.min(), y=y, w=1 / er ** 2, g=np.zeros(len(t), int), s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); ref = t.min() + tb
    other = e['e_epoch2'] if np.isfinite(e['e_epoch2']) else e['e_epoch'] + e['e_gap'] * e['e_period']
    hold = ({2, 4} if not np.isfinite(e['e_depth2']) else set()) | ({2} if not np.isfinite(e['e_gap_error']) else set())
    fits = {}
    for start, F in (('mine', 1 / e['e_period']), ('listed', 1 / (e['ogle_period'] * e['m']))):
        p0 = np.array([F, ((e['e_epoch'] - E.JD0 - ref) * F) % 1, ((other - E.JD0 - ref) * F) % 1, 0, 0, 0, 0.])
        try: fits[start] = E.solve(b, p0, hold, tb)
        except Exception: pass
    if not fits: continue
    best = min(fits, key=lambda x: fits[x]['chi']); r = fits[best]; w = E.times(r, 0, tb)
    if w is None: continue
    ph = ((t - (w[0] + t.min())) * r['p'][0]) % 1; g1 = float(w[5])
    n1 = int((np.minimum(ph, 1 - ph) < 2 * s[0]).sum()); n2 = int((np.abs(ph - g1) < 2 * s[1]).sum())
    rows.append(dict(source_id=e['source_id'], ogle_gap=g1, ogle_gap_err=float(w[6]), my_gap=e['e_gap'], my_gap_err=e['e_gap_error'], t_ogle_mean=ref + E.JD0, t_ogle_first=t.min()+E.JD0, t_ogle_last=t.max()+E.JD0,
                     my_epoch=e['e_epoch'], n_dip1=n1, n_dip2=n2, sig1=s[0], sig2=s[1], depth1_ogle=r['p'][3], depth2_ogle=r['p'][4], T_ogle=t.min()+w[0]+E.JD0, red=r['red']))
pd.DataFrame(rows).to_parquet(os.path.join(OUT, 'gap.parquet'), index=False); print(len(rows))
