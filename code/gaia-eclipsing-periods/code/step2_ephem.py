"""Ephemerides for step 2's table (design-step2.md, "Ephemerides"): for each answered star its period with an error, and the times of both eclipses, at the cycle where the deeper one's error
and the period's are uncorrelated, for observers. Not part of the frozen search: the scored orbit (step2/run-SET.parquet) is where it starts, and the period's relation to the truth can't change
here. The orbit is fitted once more to every reading of both telescopes on one clock (BJD in TDB): the frequency, the dips' places and the curve's four amplitudes together, by Levenberg-Marquardt
(the widths held), each group of readings about its own level. A dip with fewer than three readings within two widths of its centre is left out, its depth nought and its place the search's: with
no reading in it, its depth would be free (Fable's review found 9 of 595 development rows over 5 magnitudes). Errors come from the fit's curvature, times the misfit per degree of freedom where that
is over one; the error model on top of them is the table's (step2_ephem_check.py, `scaled` and `time_error`). For the checks: the same fit to ZTF's readings alone, and to its halves and its first
and last thirds apart, each part's deeper eclipse (the same dip as the whole fit's) timed at the part's own uncorrelated cycle.
  python step2_ephem.py SET [workers]      -> step2/ephem-SET.parquet (resumable)
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd
import newp as N

JD0, LB, TCB0 = 2455197.5, 1.550519768e-8, 2443144.5003725
CUT, NEAR, DEEP = 3., 2., 4.      # a second dip's place is fitted when its depth is CUT errors or it is the deeper; a dip is seen with 3 readings within NEAR widths; deeper than DEEP mag is no dip
LEAP = ((2456109.5, 35.), (2457204.5, 36.), (2457754.5, 37.))     # TAI - UTC from these dates on (IERS Bulletin C); 34 s from 2009


def tt_utc(jd):
    """TT - UTC in seconds at these UTC Julian dates, 2009 on."""
    out = np.full(np.shape(jd), 32.184 + 34.)
    for d, s in LEAP: out = np.where(np.asarray(jd) >= d, 32.184 + s, out)
    return out


def sun_offset(jd, ra, dec):
    """Seconds a heliocentric time lacks of a barycentric one for light from (ra, dec): the Sun's place about the solar system's barycentre, from Jupiter and Saturn on circular orbits in the
    ecliptic, along the star's direction, over c (up to 4 s; Uranus and Neptune, left out, add up to 1 s)."""
    n = jd - 2451545.0; d = np.radians; eps = d(23.439 - 4e-7 * n); x = y = 0.
    for m, a, L0, rate in ((9.5479e-4, 5.2026, 34.396, .0830853), (2.8589e-4, 9.5549, 49.954, .0334442)): L = d(L0 + rate * n); x, y = x - m * a * np.cos(L), y - m * a * np.sin(L)
    r, de = d(ra), d(dec); return 499.004784 * (x * np.cos(de) * np.cos(r) + y * np.cos(eps) * np.cos(de) * np.sin(r) + y * np.sin(eps) * np.sin(de))


def bjd(hjd_utc, ra, dec):
    """A heliocentric Julian date in UTC (ZTF's through SNAD; OGLE's) as BJD in TDB (TT and TDB differ by 2 ms)."""
    return hjd_utc + (tt_utc(hjd_utc) + sun_offset(hjd_utc, ra, dec)) / 86400


def onclock(gaia, ztf, ra, dec):
    """Both telescopes as BJD_TDB - JD0. Gaia's times are BJD_TCB - JD0, and TCB gains LB a day on TDB from 1977 (IAU 2006 B3): about 20 s by 2017. ZTF's (SNAD's `mjd`, snad.py) are
    heliocentric in UTC, as newp.py says: of the three clocks tried on 80 sharp eclipses of the development stars (12-21), they fit best as they come, and worse by about the same with the light
    time to the barycentre added (sum of misfits 76,340 against 75,466) or taken away (76,494). Whether a time is the start or the middle of ZTF's 30 s exposures is left open (15 s)."""
    if gaia is not None: gaia = gaia.copy(); gaia[:, 0] -= LB * (gaia[:, 0] + JD0 - TCB0)
    if ztf is not None and len(ztf): ztf = ztf.copy(); ztf[:, 0] = bjd(ztf[:, 0], ra, dec)
    return gaia, ztf


def curve(p, t, s):
    """The curve (two bell dips, a wave of half the period whose phase follows the first dip) and its derivatives in F, c1, c2, a1..a4. t about the reference time."""
    F, c1, c2, a1, a2, a3, a4 = p; x = t * F
    u1 = (x - c1 + .5) % 1 - .5; u2 = (x - c2 + .5) % 1 - .5; G1 = np.exp(-.5 * (u1 / s[0]) ** 2); G2 = np.exp(-.5 * (u2 / s[1]) ** 2); A = 4 * np.pi * (x - c1); C, S = np.cos(A), np.sin(A)
    d1 = a1 * u1 / s[0] ** 2 * G1; d2 = a2 * u2 / s[1] ** 2 * G2; dw = 4 * np.pi * (a3 * S - a4 * C)
    return a1 * G1 + a2 * G2 + a3 * C + a4 * S, np.column_stack([-t * (d1 + d2 + dw), d1 + dw, d2, G1, G2, C, S])


def lm(p, free, t, y, w, g, s, iters=60):
    """Levenberg-Marquardt over the parameters listed in `free` (the rest kept as they are), each group's level profiled out. -> parameters, covariance of the free ones (white noise, stated
    weights), chi2, dof."""
    ng = g.max() + 1; W = np.bincount(g, w, ng) + 1e-30
    cen = lambda v: v - (np.bincount(g, w * v, ng) / W)[g] if v.ndim == 1 else v - np.stack([np.bincount(g, w * v[:, k], ng) / W for k in range(v.shape[1])], 1)[g]
    def state(p): m, J = curve(p, t, s); r = cen(y - m); return float(np.sum(w * r * r)), r, cen(J[:, free])
    m, J = curve(p, t, s); amp = [k for k in (3, 4, 5, 6) if k in free]; kept = [k for k in (3, 4, 5, 6) if k not in free]; p = p.copy()
    base = J[:, kept] @ p[kept] if kept else 0.                                             # the kept amplitudes' part of the curve (their columns are the shapes)
    p[amp] = np.linalg.lstsq(cen(J[:, amp]) * np.sqrt(w)[:, None], cen(y - base) * np.sqrt(w), rcond=None)[0]   # the free amplitudes start from least squares
    chi, r, J = state(p); lam = 1e-3
    for _ in range(iters):
        H = J.T @ (J * w[:, None]); D = np.sqrt(np.diag(H)) + 1e-30; step = np.linalg.solve(H / np.outer(D, D) + lam * np.eye(len(D)), (J.T @ (w * r)) / D) / D
        q = p.copy(); q[free] += step; chi2, r2, J2 = state(q)
        if chi2 < chi:
            small = chi - chi2 < 1e-7; p, chi, r, J = q, chi2, r2, J2; lam = max(lam / 3, 1e-10)
            if small: break
        else:
            lam *= 4
            if lam > 1e8: break
    H = J.T @ (J * w[:, None]); return p, np.linalg.inv(H), chi, len(t) - len(free) - ng


def solve(a, p, hold, tref):
    """One fit of readings a (t, y, w, g, s1, s2) from orbit p, phases about time tref of a's frame, the parameters in `hold` kept as they are; a second dip whose place can't be fitted (singular)
    is held where it was. -> dict(p, V: the free parameters' covariance times the misfit per degree of freedom where that is over one, at: each free parameter's index in V, chi, red)"""
    free = [i for i in range(7) if i not in hold]; g = np.unique(a['g'], return_inverse=True)[1]
    try: p, V, chi, dof = lm(p, free, a['t'] - tref, a['y'], a['w'], g, (a['s1'], a['s2']))
    except np.linalg.LinAlgError:
        if 2 in hold: raise
        return solve(a, p, hold | {2}, tref)
    red = chi / max(dof, 1); return dict(p=p, V=V * max(red, 1.), at={k: i for i, k in enumerate(free)}, chi=chi, red=red)


def seen(a, p, s, tref, k):
    """How many readings lie within NEAR widths of dip k's centre (k 0 or 1)."""
    u = ((a['t'] - tref) * p[0] - p[1 + k] + .5) % 1 - .5; return int((np.abs(u) < NEAR * s[k]).sum())


def times(res, prim, tref):
    """The deeper dip's time at the whole cycle nearest the one where its error and the period's are uncorrelated, its error, the correlation of time and period left by rounding to a whole cycle;
    the other dip's time just after, its error; the other's phase after the deeper, its error. Times in a's frame. None if the deeper dip's place wasn't fitted."""
    p, V, at = res['p'], res['V'], res['at']; F = p[0]; i, j = 1 + prim, 2 - prim; f = at[0]
    if i not in at: return None
    c = p[i]; E = np.round(F * V[at[i], f] / V[f, f] - c)

    def when(k, cc):
        T = tref + cc / F; J = np.zeros(len(V)); J[f] = -cc / F ** 2
        if k not in at: return T, np.nan, np.nan
        J[at[k]] = 1 / F; v = float(J @ V @ J); return T, np.sqrt(v), -float(J @ V[:, f]) / np.sqrt(v * V[f, f])     # corr(T, P) = -corr(T, F)
    T1, e1, r1 = when(i, c + E); co = p[j]; T2, e2, _ = when(j, co + np.floor(c + E - co) + 1)
    ge = np.sqrt(V[at[1], at[1]] + V[at[2], at[2]] - 2 * V[at[1], at[2]]) if (1 in at and 2 in at) else np.nan
    return T1, e1, r1, T2, e2, (co - c) % 1, ge


def part(a, mask, s, p, hold, tref, prim):
    """The same fit to the readings in mask: frequency and its error, the deeper dip's time (the whole fit's deeper dip) at the part's uncorrelated cycle and its error, span, readings."""
    if mask.sum() < 40: return None
    b = dict(t=a['t'][mask], y=a['y'][mask], w=a['w'][mask], g=a['g'][mask], s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); q = p.copy(); q[1:3] = p[1:3] + (tref - tb) * p[0]
    if seen(b, q, s, tb, prim) < 3: return None
    r = solve(b, q, hold, tb); w = times(r, prim, tb)
    if w is None: return None
    return dict(F=r['p'][0], sF=np.sqrt(r['V'][0, 0]), T=JD0 + a['start'] + w[0], sT=w[1], span=float(np.ptp(b['t'])), n=int(mask.sum()))


def ephem(job):
    gaia, r = job; o = dict(source_id=r['source_id'], e_flag='ok')
    try:
        ztf = np.load(f"ztf/{r['source_id']}.npz")['a']
        g2, z2 = onclock(gaia, ztf, r['ra'], r['dec']); a = N.pack(N.join(g2, z2)); F = 1 / r['period']; c1 = ((r['t0'] - a['start']) * F) % 1; c2 = c1 + r['gap']; s = (r['sigma1'], r['sigma2'])
        k = N.colours(a, np.array([F, c1, s[0], c2, s[1]])); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; a['s1'], a['s2'] = s
        tref = float(np.sum(a['w'] * a['t']) / np.sum(a['w'])); p0 = np.array([F, c1 - tref * F, c2 - tref * F, 0, 0, 0, 0.])
        unseen = {d for d in (0, 1) if seen(a, p0, s, tref, d) < 3}
        place2 = r['depth2'] / r['depth2_error'] >= CUT or r['depth2'] > r['depth1']
        for turn in range(3):
            if unseen == {0, 1}: o['e_flag'] = 'no dip seen'; return o
            hold = set().union(*({1 + d, 3 + d} for d in unseen)) | (set() if place2 or unseen else {2}); q = p0.copy()          # with the first dip unseen the second's place is fitted
            for d in unseen: q[3 + d] = 0.
            res = solve(a, q, hold, tref); p = res['p']
            bad = {d for d in (0, 1) if d not in unseen and (seen(a, p, s, tref, d) < 3 or p[3 + d] > DEEP)}     # slid into a gap, or deeper than any eclipse here
            if not place2 and 1 not in unseen and p[4] > p[3]: place2 = True; continue                       # the second dip is the deeper after all: its place is fitted
            if not bad: break
            unseen |= bad
        else: o['e_flag'] = 'unsettled'; return o
        prim = 1 if (0 in unseen or (1 not in unseen and p[4] > p[3])) else 0; w = times(res, prim, tref); at, V = res['at'], res['V']
        if w is None: o['e_flag'] = 'deeper dip not placed'; return o
        T1, e1, r1, T2, e2, gap, ge = w; Fe = np.sqrt(V[0, 0]); ae = lambda d: np.sqrt(V[at[3 + d], at[3 + d]]) if 3 + d in at else np.nan
        alike = bool(3 in at and 4 in at and abs(p[3] - p[4]) < 3 * np.sqrt(V[at[3], at[3]] + V[at[4], at[4]] - 2 * V[at[3], at[4]]))
        o.update(e_period=1 / p[0], e_period_error=Fe / p[0] ** 2, e_epoch=JD0 + a['start'] + T1, e_epoch_error=e1, e_epoch_corr=r1, e_epoch2=JD0 + a['start'] + T2, e_epoch2_error=e2,
                 e_primary=prim + 1, e_gap=gap, e_gap_error=ge, e_depth=p[3 + prim], e_depth_error=ae(prim), e_depth2=np.nan if (1 - prim) in unseen else p[4 - prim], e_depth2_error=ae(1 - prim),
                 e_alike=alike, e_unseen=len(unseen), e_shift=(p[0] - F) / Fe, e_chi=res['red'], e_n=len(a['t']), e_span=a['span'], e_cycles=a['span'] * p[0], e_free2=2 in at)
        if not np.isfinite(e1) or e1 > .05 / p[0] or Fe * a['span'] > .05: o['e_flag'] = 'poor'                      # the time unknown to a twentieth of a cycle, or the cycle count over the span
        elif len(unseen): o['e_flag'] = 'one dip unseen'
        z = a['src'] >= 10                                                                  # ZTF's readings (groups 10 and on): all of them alone; its halves; its first and last thirds
        if z.sum() >= 60 and (~z).sum() >= 15:
            x = part(a, z, s, p, hold, tref, prim)
            if x: o.update(z_period=1 / x['F'], z_period_error=x['sF'] / x['F'] ** 2)
        tz = a['t'][z]
        if z.sum() >= 120:
            h, (t1, t2) = np.median(tz), np.quantile(tz, [1 / 3, 2 / 3])
            for name, m in (('h1', z & (a['t'] < h)), ('h2', z & (a['t'] >= h)), ('t1', z & (a['t'] < t1)), ('t3', z & (a['t'] >= t2))):
                x = part(a, m, s, p, hold, tref, prim)
                if x: o.update({f'{name}_{key}': v for key, v in x.items()})
    except Exception as e: o.update(e_flag='error', e_error=repr(e)[:200])
    return o


def lcdir(name): return 'lc/step2' if name == 'known' else f'lc/step2-{name}'


if __name__ == '__main__':
    name = sys.argv[1]; out = f'step2/ephem-{name}.parquet'; D = pd.read_parquet(f'step2/run-{name}.parquet'); D = D[D.route.isin(['witness', 'joint'])]
    old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64))); have = set(old.source_id); D = D.merge(pd.read_parquet(f'step2/{name}.parquet')[['source_id', 'ra', 'dec']], on='source_id')
    from load import load
    G = load(lcdir(name)); cols = ['source_id', 'ra', 'dec', 'period', 't0', 'gap', 'sigma1', 'sigma2', 'depth1', 'depth2', 'depth1_error', 'depth2_error']
    J = [(G.get(r['source_id']), r) for r in D[cols].to_dict('records') if r['source_id'] not in have]
    print(time.strftime('%m-%d %H:%M'), name, len(D), 'answered,', len(have), 'done,', len(J), 'to do', flush=True); t = time.time(); new = []
    def keep(): E = pd.concat([old, pd.DataFrame(new)], ignore_index=True); E.to_parquet(out + '.tmp', index=False); os.replace(out + '.tmp', out); return E
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 1) as pool:
        for k, r in enumerate(pool.imap_unordered(ephem, J, chunksize=8)):
            new.append(r)
            if k % 500 == 499: keep(); print(k + 1, f'{(time.time() - t) / (k + 1):.3f} s each', flush=True)
    E = keep() if new else old; print(time.strftime('%m-%d %H:%M'), 'done:', E.e_flag.value_counts().to_dict(), flush=True)
