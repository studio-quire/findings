"""Checks of step2_ephem.py's periods, eclipse times and errors, and the error model the table puts on them (design-step2.md, "Ephemerides").
  python step2_ephem_check.py clock [N]          which clock ZTF's times are on: N development stars' sharp eclipses fitted with ZTF's readings as they come, with the light time to the
                                                 barycentre added, and taken away (the right clock fits best)
  python step2_ephem_check.py errors             the period's error model, k and a, by likelihood on the development stars' ZTF halves -> step2/ephem-errors.json
  python step2_ephem_check.py read SET           ZTF's halves, Gaia's years against ZTF alone, ZTF's parts carried forward (the observer's question) and, in OGLE's sky, OGLE's listed periods
  python step2_ephem_check.py ogle SET N SEED    N stars of SET right up to two by OGLE's listing, G 12.5 and fainter: OGLE-IV's own I readings (fetched once into ogle_phot/) fitted from my
                                                 orbit and from OGLE's listed period, the better fit kept; periods and eclipse times against mine. For SET test it is the test: run it once.
The error model: a period's error from the frequency's, sqrt((k s)^2 + (a/T)^2), s the fit's and T the span; an eclipse time's sqrt((k s)^2 + (20 s)^2), 20 s for the clocks and whether ZTF's
times are the start or the middle of an exposure.
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import glob, json, os, sys, time, urllib.request
import numpy as np, pandas as pd
import newp as N, step2_ephem as E

OGLE = 'https://www.astrouw.edu.pl/ogle/ogle4/OCVS/'; BRIGHT = 12.5; CLOCK = 20 / 86400; GOOD = ('ok', 'one dip unseen', 'poor')


def q(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return f'n={len(v)}, median |z| {np.median(np.abs(v)):.2f} (0.67 if honest), beyond 2: {np.mean(np.abs(v) > 2):.1%} (4.6%), beyond 3: {np.mean(np.abs(v) > 3):.1%} (0.3%)'


def errors_model():
    M = json.load(open('step2/ephem-errors.json')); return M['k'], M['a']


def scaled(P, Pe, T, k, a):
    """A period's error under the model: the frequency's is k times the fit's, with a floor of a cycles over the span T."""
    F = 1 / P; return np.sqrt((k * Pe * F ** 2) ** 2 + (a / T) ** 2) / F ** 2


def time_error(Te, k): return np.hypot(k * Te, CLOCK)


def table(name):
    """Each answered star of SET with an ephemeris: the ephemeris, the scored run's row, the set's own columns and OGLE's listed period where it has one."""
    D = pd.read_parquet(f'step2/ephem-{name}.parquet').merge(pd.read_parquet(f'step2/run-{name}.parquet')[['source_id', 'route', 'sigma1', 'sigma2']], on='source_id')
    D = D.merge(pd.read_parquet(f'step2/{name}.parquet')[['source_id', 'ra', 'dec', 'g_mag', 'ogle_id', 'ogle_period']], on='source_id')
    D = D[D.e_flag.isin(GOOD) & (D.g_mag >= BRIGHT)].copy(); has = D.ogle_period.notna()
    D['m'] = np.nan; D.loc[has, 'm'] = [min((abs(p - o * f), f) for f in (1, .5, 2))[1] for p, o in zip(D.e_period[has], D.ogle_period[has])]
    D['two'] = has & (np.abs(D.e_period / (D.ogle_period * D.m) - 1) < 3e-3); return D


def clock(n=80):
    R = pd.read_parquet('step2/run-known.parquet').merge(pd.read_parquet('step2/known.parquet')[['source_id', 'ra', 'dec', 'g_mag']], on='source_id')
    R = R[(R.route == 'witness') & (R.nz >= 400) & (R.g_mag >= BRIGHT)]; R = R[np.maximum(R.depth1 / R.depth1_error, R.depth2 / R.depth2_error) > 20].head(n); out = []
    for r in R.to_dict('records'):
        z = np.load(f"ztf/{r['source_id']}.npz")['a']; F = 1 / r['period']; row = []
        for sign in (0, 1, -1):
            zz = z.copy(); zz[:, 0] += sign * romer(zz[:, 0], r['ra'], r['dec']) / 86400; a = N.pack(N.join(None, zz)); c1 = ((r['t0'] - a['start']) * F) % 1; c2 = c1 + r['gap']; s = (r['sigma1'], r['sigma2'])
            k = N.colours(a, np.array([F, c1, s[0], c2, s[1]])); a['y'], a['w'] = a['y'] / k, a['w'] * k ** 2; a['s1'], a['s2'] = s; tref = float(np.sum(a['w'] * a['t']) / np.sum(a['w']))
            try: row.append(E.solve(a, np.array([F, c1 - tref * F, c2 - tref * F, 0, 0, 0, 0.]), set(), tref)['chi'])
            except Exception: row.append(np.nan)
        out.append(row)
    D = pd.DataFrame(out, columns=['as_is', 'plus', 'minus']).dropna(); print(len(D), 'stars; summed misfit: as they come', round(D.as_is.sum()), '| light time added', round(D.plus.sum()), '| taken away', round(D.minus.sum()))


def romer(jd, ra, dec):
    """Seconds a geocentric time lacks of a barycentric one (Earth about the Sun by the Astronomical Almanac's low-precision formulae, plus the Sun's offset): for the clock test only."""
    n = jd - 2451545.0; d = np.radians; g = d(357.528 + .9856003 * n); lam = d(280.460 + .9856474 * n) + d(1.915) * np.sin(g) + d(.020) * np.sin(2 * g)
    R = 1.00014 - .01671 * np.cos(g) - .00014 * np.cos(2 * g); eps = d(23.439 - 4e-7 * n); x, y = -R * np.cos(lam), -R * np.sin(lam); r, de = d(ra), d(dec)
    return 499.004784 * (x * np.cos(de) * np.cos(r) + y * np.cos(eps) * np.cos(de) * np.sin(r) + y * np.sin(eps) * np.sin(de)) + E.sun_offset(jd, ra, dec)


def halves(D):
    H = D.dropna(subset=['h1_F', 'h2_F']); return H, H.h1_F - H.h2_F, H.h1_sF, H.h2_sF, H.h1_span, H.h2_span


def errors():
    from scipy.optimize import minimize
    H, d, sa, sb, Ta, Tb = halves(table('known'))
    var = lambda x: np.exp(2 * x[0]) * (sa ** 2 + sb ** 2) + np.exp(2 * x[1]) * (1 / Ta ** 2 + 1 / Tb ** 2)
    r = minimize(lambda x: float(np.sum(.5 * d ** 2 / var(x) + .5 * np.log(var(x)))), [0., np.log(1e-3)], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8)); k, a = np.exp(r.x)
    print(f'{len(H)} development stars with both halves: k = {k:.3f}, a = {a:.2e} cycles'); print('halves, the fit\'s errors:', q(d / np.hypot(sa, sb))); print('halves, with k and a:   ', q(d / np.sqrt(var(r.x))))
    json.dump(dict(k=k, a=a, n=int(len(H)), how='step2_ephem_check.py errors: likelihood of the development stars\' ZTF halves, 2026-12-21'), open('step2/ephem-errors.json', 'w'), indent=1)


def carried(D, A, B, k, a):
    """Part A's ephemeris carried to part B's eclipse: z of B's time against the prediction, with the error model on both; how far it was carried, in A's spans; the miss in minutes."""
    X = D.dropna(subset=[f'{A}_F', f'{B}_F']); PA = 1 / X[f'{A}_F']; n = np.round((X[f'{B}_T'] - X[f'{A}_T']) / PA); pred = X[f'{A}_T'] + n * PA
    sP = scaled(PA, X[f'{A}_sF'] * PA ** 2, X[f'{A}_span'], k, a); s = np.sqrt(time_error(X[f'{A}_sT'], k) ** 2 + (n * sP) ** 2 + time_error(X[f'{B}_sT'], k) ** 2)
    return (X[f'{B}_T'] - pred) / s, np.abs(n * PA) / X[f'{A}_span'], np.abs(X[f'{B}_T'] - pred) * 1440


def read(name):
    D = table(name); k, a = errors_model(); print(name, len(D), 'stars with an ephemeris, G 12.5 and fainter; flags', D.e_flag.value_counts().to_dict())
    H, d, sa, sb, Ta, Tb = halves(D); print('ZTF halves, the fit\'s errors:', q(d / np.hypot(sa, sb))); print('ZTF halves, with k and a:   ', q(d / np.sqrt(k ** 2 * (sa ** 2 + sb ** 2) + a ** 2 * (1 / Ta ** 2 + 1 / Tb ** 2))))
    n = D.dropna(subset=['z_period']); v = n.z_period_error ** 2 - n.e_period_error ** 2; zn = (n.e_period - n.z_period) / np.sqrt(np.where(v > 0, v, np.nan))
    print('with Gaia against ZTF alone, nested, the fit\'s errors:', q(zn)); print('                                     with k (no floor):', q(zn / k))
    for A, B in (('h1', 'h2'), ('t1', 't3')):
        z, spans, miss = carried(D, A, B, k, a); print(f'carried forward {A} -> {B} ({np.median(spans):.2f} spans, median miss {np.median(miss):.0f} min):', q(z))
    t = D[D.two]
    if len(t):
        T = t.e_cycles * t.e_period; err = scaled(t.e_period, t.e_period_error, T, k, a); d = t.e_period - t.ogle_period * t.m
        print('against OGLE\'s listed period, with k and a:', q(d / np.hypot(err, 2.9e-8 * t.m)), '| relative difference, median', f'{np.median(np.abs(d / t.e_period)):.2e}', '| my relative error, median', f'{np.median(err / t.e_period):.2e}')
    print('depths alike within 3 errors:', int(D.e_alike.sum()), 'of', len(D), '| a dip unseen:', int((D.e_unseen > 0).sum()), '| time and period correlated at the chosen cycle, |r| median',
          round(float(np.nanmedian(np.abs(D.e_epoch_corr))), 3), 'max', round(float(np.nanmax(np.abs(D.e_epoch_corr))), 3), '| deepest dip', round(float(D.e_depth.max()), 2), 'mag')


def fetch(i):
    f = f'ogle_phot/{i}-I4.dat'
    if not os.path.exists(f):
        field = i.split('-')[1]; url = f'{OGLE}{field.lower()}/ecl/phot_ogle4/I/{i}.dat'      # ellipsoidal stars' readings sit in ecl/ too
        for turn in range(3):
            try: b = urllib.request.urlopen(url, timeout=60).read(); break
            except Exception: time.sleep(5)
        else: return None
        if not b.strip() or b.lstrip()[:1] == b'<': return None
        open(f, 'wb').write(b); time.sleep(.5)
    d = np.loadtxt(f, ndmin=2); return d[d[:, 2] < .2] if len(d) else None


def ogle(name, n, seed):
    """Fit OGLE-IV's own readings (HJD in UTC, put on BJD in TDB) of n stars, from my orbit and from OGLE's listed period, the lower misfit kept; compare the period, and the time of the same dip
    (my deeper one) at OGLE's own uncorrelated cycle with my ephemeris carried there."""
    os.makedirs('ogle_phot', exist_ok=True); D = table(name); D = D[D.two & D.ogle_id.notna()].sample(n, random_state=seed); k, a = errors_model(); rows = []
    print(time.strftime('%m-%d %H:%M'), name, n, 'stars drawn with seed', seed, flush=True)
    for e in D.to_dict('records'):
        d = fetch(e['ogle_id'])
        if d is None or len(d) < 30: rows.append(dict(ogle_id=e['ogle_id'], status='no readings')); continue
        t = E.bjd(d[:, 0], e['ra'], e['dec']) - E.JD0; y, er = d[:, 1] - np.median(d[:, 1]), np.maximum(d[:, 2], .003); prim = e['e_primary'] - 1
        s = (e['sigma1'], e['sigma2']) if prim == 0 else (e['sigma2'], e['sigma1'])                       # my deeper dip first
        b = dict(t=t - t.min(), y=y, w=1 / er ** 2, g=np.zeros(len(t), int), s1=s[0], s2=s[1]); tb = float(np.sum(b['w'] * b['t']) / np.sum(b['w'])); ref = t.min() + tb
        other = e['e_epoch2'] if np.isfinite(e['e_epoch2']) else e['e_epoch'] + e['e_gap'] * e['e_period']
        hold = ({2, 4} if not np.isfinite(e['e_depth2']) else set()) | ({2} if not np.isfinite(e['e_gap_error']) else set())   # the other dip unseen or its place held, as in my fit
        fits = {}
        for start, F in (('mine', 1 / e['e_period']), ('listed', 1 / (e['ogle_period'] * e['m']))):
            p0 = np.array([F, ((e['e_epoch'] - E.JD0 - ref) * F) % 1, ((other - E.JD0 - ref) * F) % 1, 0, 0, 0, 0.])
            try: fits[start] = E.solve(b, p0, hold, tb)
            except Exception: pass
        if not fits: rows.append(dict(ogle_id=e['ogle_id'], status='fit failed')); continue
        best = min(fits, key=lambda x: fits[x]['chi']); r = fits[best]; w = E.times(r, 0, tb)
        if w is None: rows.append(dict(ogle_id=e['ogle_id'], status='no time')); continue
        Fo = r['p'][0]; Po = 1 / Fo; span = float(np.ptp(t)); Poe = scaled(Po, np.sqrt(r['V'][0, 0]) / Fo ** 2, span, k, a); To = t.min() + w[0] + E.JD0; Toe = time_error(w[1], k)
        Pm = e['e_period']; Pme = scaled(Pm, e['e_period_error'], e['e_cycles'] * Pm, k, a); nc = np.round((To - e['e_epoch']) / Pm); Tm = e['e_epoch'] + nc * Pm
        Tme = np.hypot(time_error(e['e_epoch_error'], k), nc * Pme)
        apart = (1 / fits['listed']['p'][0] - 1 / fits['mine']['p'][0]) / (np.sqrt(fits['mine']['V'][0, 0]) / fits['mine']['p'][0] ** 2) if len(fits) == 2 else np.nan
        rows.append(dict(ogle_id=e['ogle_id'], status='ok', g_mag=e['g_mag'], route=e['route'], m=e['m'], P=Pm, P_err=Pme, P_ogle_data=Po, P_ogle_data_err=Poe, P_listed=e['ogle_period'] * e['m'],
                         n_ogle=len(t), span_ogle=span, best=best, starts_apart=apart, mine_larger=Pme > Poe, z_P=(Po - Pm) / np.hypot(Poe, Pme), z_listed=(e['ogle_period'] * e['m'] - Pm) / np.hypot(Pme, 2.9e-8),
                         dt_min=(To - Tm) * 1440, dt_err_min=np.hypot(Toe, Tme) * 1440, z_T=(To - Tm) / np.hypot(Toe, Tme), cycles=nc))
    R = pd.DataFrame(rows); R.to_parquet(f'step2/ogle-check-{name}.parquet', index=False); ok = R[R.status == 'ok']
    print('status:', R.status.value_counts().to_dict(), '| the better fit came from OGLE\'s listed period for', int((ok.best == 'listed').sum()), '| the two starts more than 0.2 errors apart for', int((np.abs(ok.starts_apart) > .2).sum()))
    print('periods, OGLE-IV\'s readings against mine:', q(ok.z_P)); print('eclipse times, the same:              ', q(ok.z_T))
    for lab, g in [*((f'route {x}', ok[ok.route == x]) for x in ('witness', 'joint')), ('my error the larger', ok[ok.mine_larger]), ('OGLE\'s error the larger', ok[~ok.mine_larger]), *((f'OGLE\'s listing times {m:g}', ok[ok.m == m]) for m in sorted(ok.m.unique()))]:
        print(f'  {lab}: periods', q(g.z_P), '| times', q(g.z_T))
    print('mine against OGLE\'s listed periods (a look):', q(ok.z_listed)); print('eclipse times: median offset', round(float(ok.dt_min.median()), 2), 'min; OGLE-IV span median', round(float(ok.span_ogle.median())), 'd,', int(ok.n_ogle.median()), 'readings')
    print('note: half of each z\'s variance is OGLE\'s side, so a median |z| over 0.85 needs my errors more than about twice too small (Fable\'s review): this measures the tail, not the size')
    found = {w: dict(median=float(np.median(np.abs(ok[c]))), beyond2=float(np.mean(np.abs(ok[c]) > 2)), beyond3=float(np.mean(np.abs(ok[c]) > 3)), n=int(len(ok))) for w, c in (('periods', 'z_P'), ('times', 'z_T'))}
    for w in found: found[w]['factor'] = round(found[w]['median'] / .674, 3) if found[w]['median'] > .85 else 1.      # the design's rule: errors change only if typical ones are too small
    print('the calibration found:', json.dumps(found))
    if name == 'test': open('ready-ephem-test.txt', 'w').write(json.dumps(found)); print('THE TEST (scored once): errors multiplied by', {w: found[w]['factor'] for w in found})


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'clock': clock(int(sys.argv[2]) if len(sys.argv) > 2 else 80)
    elif cmd == 'errors': errors()
    elif cmd == 'read': read(sys.argv[2])
    elif cmd == 'ogle': ogle(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
