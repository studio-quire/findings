"""Review (Fable 5.2, 2026-12-21): ZTF's readings of the development stars cut in 2 and in 3 by count; each part fitted as step2_ephem.py fits its halves, keeping frequency AND the
primary dip's phase with their covariance, so that (1) the floor's a/T scaling can be asked (halves against thirds), (2) one part's ephemeris can be carried to the next and compared in phase:
the observer's question, with no truth needed. Also OGLE-IV's readings (already fetched) cut in halves, to ask whether k and a hold on OGLE's side of the OGLE check. Run from runs/sky."""
import os, sys
sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import newp as N, step2_ephem as E, step2_ephem_check as C
from load import load

def part_fit(b, p, tref, free2):
    """p: full-fit parameters about tref (a's frame). -> F, c (primary's phase about tb), tb, cov of (F, c), n, span, red"""
    tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); q = p.copy(); q[1:3] = p[1:3] + (tref - tb) * p[0]; q, U, at, red = E.solve(b, q, free2, tb)
    prim = 1 if p[4] > p[3] else 0                    # the full fit's primary, kept as itself in every part
    if 1 + prim not in at: return None
    i = [at[0], at[1 + prim]]; return dict(F=q[0], c=q[1 + prim], tb=tb, V=U[np.ix_(i, i)], n=len(b['t']), span=np.ptp(b['t']), red=red, a1=q[3], a2=q[4])

D = pd.read_parquet('step2/run-known.parquet'); D = D[D.route.isin(['witness', 'joint'])].merge(pd.read_parquet('step2/known.parquet')[['source_id', 'ra', 'dec', 'g_mag', 'ogle_id']], on='source_id')
Ep = pd.read_parquet('step2/ephem-known.parquet').set_index('source_id'); G = load('lc/step2'); rows = []; orow = []
for r in D.to_dict('records'):
    sid = r['source_id']
    try:
        ztf = np.load(f'ztf/{sid}.npz')['a']; g2, z2 = E.onclock(G.get(sid), ztf, r['ra'], r['dec']); a = N.pack(N.join(g2, z2)); F = 1 / r['period']; c1 = ((r['t0'] - a['start']) * F) % 1; c2 = c1 + r['gap']; s = (r['sigma1'], r['sigma2'])
        k = N.colours(a, np.array([F, c1, s[0], c2, s[1]])); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; a['s1'], a['s2'] = s
        free2 = r['depth2'] / r['depth2_error'] >= E.CUT or r['depth2'] > r['depth1']; tref = float(np.sum(a['w'] * a['t']) / np.sum(a['w'])); p0 = np.array([F, c1 - tref * F, c2 - tref * F, 0, 0, 0, 0.])
        p, V, at, red = E.solve(a, p0, free2, tref)
        if not free2 and p[4] > p[3]: free2 = True; p, V, at, red = E.solve(a, p0, free2, tref)
        assert abs(1 / p[0] / Ep.e_period[sid] - 1) < 1e-9, 'not the same fit as ephem-known'
        z = a['src'] >= 10
        if z.sum() < 120: continue
        tz = np.sort(a['t'][z])
        for nparts in (2, 3):
            cuts = [-np.inf] + [tz[len(tz) * j // nparts] for j in range(1, nparts)] + [np.inf]
            for j in range(nparts):
                h = z & (a['t'] >= cuts[j]) & (a['t'] < cuts[j + 1]); b = dict(t=a['t'][h], y=a['y'][h], w=a['w'][h], g=a['g'][h], s1=s[0], s2=s[1])
                try: f = part_fit(b, p, tref, free2)
                except Exception as x: f = None
                if f is None: continue
                rows.append(dict(source_id=sid, g_mag=r['g_mag'], route=r['route'], P=1 / p[0], nparts=nparts, j=j, F=f['F'], c=f['c'], tb=f['tb'], vF=f['V'][0, 0], vc=f['V'][1, 1], vFc=f['V'][0, 1], n=f['n'], span=f['span'], red=f['red'], a1=f['a1'], a2=f['a2'],
                                 lo=float(a['t'][h].min()), hi=float(a['t'][h].max())))
    except Exception as x: print('fail', sid, repr(x)[:100])
pd.DataFrame(rows).to_parquet('review-ephem-1221/r2_parts.parquet', index=False); print(len(rows), 'ZTF part fits')

# OGLE's side: halves of OGLE-IV's readings, development stars already fetched
T = C.table('known'); T = T[T.two & T.ogle_id.notna()]; T = T[[os.path.exists(f'ogle_phot/{i}-I4.dat') for i in T.ogle_id]]
for e in T.to_dict('records'):
    d = C.fetch(e['ogle_id'])
    if d is None or len(d) < 80: continue
    t, y, er = d[:, 0] - E.JD0, d[:, 1] - np.median(d[:, 1]), np.maximum(d[:, 2], .003); s = (e['sigma1'], e['sigma2']) if e['e_primary'] == 1 else (e['sigma2'], e['sigma1'])
    b = dict(t=t - t.min(), y=y, w=1 / er ** 2, g=np.zeros(len(t), int), s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); F = 1 / e['e_period']; cp = ((t.min() + tb - (e['e_epoch'] - E.JD0)) * F) % 1; free2 = bool(e['e_primary'] == 2 or e['e_free2'])
    try:
        p, V, at, red = E.solve(b, np.array([F, -cp, -cp + e['e_gap'], 0, 0, 0, 0.]), free2, tb); cut = np.median(b['t'])
        for j, h in enumerate((b['t'] < cut, b['t'] >= cut)):
            bb = dict(t=b['t'][h], y=y[h], w=b['w'][h], g=b['g'][h], s1=s[0], s2=s[1]); t2 = float(np.sum(bb['w'] * bb['t']) / np.sum(bb['w'])); q = p.copy(); q[1:3] = p[1:3] + (tb - t2) * p[0]; q, U, at2, red2 = E.solve(bb, q, free2, t2)
            orow.append(dict(ogle_id=e['ogle_id'], j=j, P=1 / p[0], F=q[0], c=q[1], tb=t2, vF=U[0, 0], vc=U[at2[1], at2[1]], vFc=U[0, at2[1]], n=int(h.sum()), span=np.ptp(bb['t']), red=red2))
    except Exception as x: print('ogle fail', e['ogle_id'], repr(x)[:100])
pd.DataFrame(orow).to_parquet('review-ephem-1221/r2_ogle_halves.parquet', index=False); print(len(orow), 'OGLE half fits')
