"""Ephemerides for 3a-flux's table (design-step3f.md, "Ephemerides"): step3_ephem.py's, with ASAS-SN read through the flux
reader (asassn_flux.read) and step3f's files. The fit is step3_ephem.ephem itself, unchanged: that module's reader is set
to the flux reader in each worker just before the call (`ephem` below). Not part of the search: each answer's scored
orbit is where the fit starts, and it can't change the period's relation to the truth.
- Clocks, flags, the parts (ASAS-SN alone, its halves, its first and last thirds), the error model's form and the OGLE-IV
  comparison are step3_ephem's; k and a are fitted again on 3a-flux's development halves (`errors`).
- Checked rows are 3a-flux's answers only (step3f_table.published's `a3f`, the after-test rule included); every answered
  row is fitted.

  python step3f_ephem.py fit SET[,SET...] [workers]  -> step3f/ephem-SET.parquet (resumable)
  python step3f_ephem.py errors                      k and a from the development sets' halves -> step3f/ephem-errors.json
  python step3f_ephem.py read SET[,SET...]           halves, Gaia with ASAS-SN against ASAS-SN alone, parts carried
                                                     forward, OGLE's listed periods where the set has them
  python step3f_ephem.py ogle SET N SEED             OGLE-IV's own I readings of N stars right up to two by OGLE's
                                                     listing (N 0: all of them); for test3f it is the test: run once

Run from the repo root (fit as a CPU share job). Rowen (Claude Opus 5.5), 2026-12-30."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import hashlib, json, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_ephem as E3                   # chdir to runs/sky
import step2_ephem as E, step2_ephem_check as C
from step3_ephem import CURVES, q, scaled, halves, place, time_error
from asassn_flux import read as read_flux

DEV = ('dev_disk_f', 'north3f_dev', 'dev_bulge_f', 'dev_css_f', 'dev_out_f')
TEST = 'test3f'
READY = f'step3f/ready-ephem-{TEST}.txt'


def ephem(job):
    E3.read_asassn = read_flux
    return E3.ephem(job)


def fit(name, workers):
    from step3_run import gaia_for
    out = f'step3f/ephem-{name}.parquet'; D = pd.read_parquet(f'step3f/run-{name}.parquet'); D = D[D.route.isin(['witness', 'joint'])].merge(place()[['source_id', 'ra', 'dec']], on='source_id')
    old = pd.read_parquet(out) if os.path.exists(out) else pd.DataFrame(dict(source_id=np.array([], np.int64))); have = set(old.source_id)
    cols = ['source_id', 'ra', 'dec', 'period', 't0', 'gap', 'sigma1', 'sigma2', 'depth1', 'depth2', 'depth1_error', 'depth2_error']
    todo = [r for r in D[cols].to_dict('records') if r['source_id'] not in have]; G, _ = gaia_for([r['source_id'] for r in todo])
    J = [(G.get(r['source_id']), f"{CURVES}/{r['source_id']}.csv", r) for r in todo]
    print(time.strftime('%m-%d %H:%M'), name, len(D), 'answered,', len(have), 'done,', len(J), 'to do;', sum(g is None for g, _, _ in J), 'without Gaia readings', flush=True); t = time.time(); new = []
    def keep(): X = pd.concat([old, pd.DataFrame(new)], ignore_index=True); X.to_parquet(out + '.tmp', index=False); os.replace(out + '.tmp', out); return X
    with Pool(workers) as pool:
        for k, r in enumerate(pool.imap_unordered(ephem, J, chunksize=4)):
            new.append(r)
            if k % 500 == 499: keep(); print(k + 1, f'{(time.time() - t) / (k + 1):.3f} s each', flush=True)
    X = keep() if new else old; print(time.strftime('%m-%d %H:%M'), name, 'done:', X.e_flag.value_counts().to_dict(), flush=True)


def table(name):
    """A set's ephemerides of 3a-flux's answers with a usable flag, beside the run's rows, place and brightness, and OGLE's listed period where the set has
    one: `m` the factor (1, 1/2, 2) nearest mine, `two` mine within 0.3% of it."""
    from step3f_table import published
    R = published(pd.read_parquet(f'step3f/run-{name}.parquet'))
    D = pd.read_parquet(f'step3f/ephem-{name}.parquet').merge(R[['source_id', 'route', 'sigma1', 'sigma2', 'a3f', 'p_two', 'agrees']], on='source_id').merge(place(), on='source_id', how='left')
    S = pd.read_parquet(f'step3f/{name}.parquet'); D = D.merge(S[[c for c in ('source_id', 'ogle_id', 'ogle_period') if c in S]], on='source_id', how='left')
    for c in ('ogle_id', 'ogle_period'):
        if c not in D: D[c] = np.nan
    D = D[D.e_flag.isin(C.GOOD) & D.a3f].copy(); has = D.ogle_period.notna()
    D['m'] = np.nan; D.loc[has, 'm'] = [min((abs(p - o * f), f) for f in (1, .5, 2))[1] for p, o in zip(D.e_period[has], D.ogle_period[has])]
    D['two'] = has & (np.abs(D.e_period / (D.ogle_period * D.m) - 1) < 3e-3); return D


def errors_model():
    M = json.load(open('step3f/ephem-errors.json')); return M['k'], M['a']


def errors():
    from scipy.optimize import minimize
    from scipy.special import expit
    from scipy.stats import norm
    H, d, sa, sb, Ta, Tb = halves(pd.concat([table(n) for n in DEV], ignore_index=True))
    var = lambda x: np.exp(2 * x[0]) * (sa ** 2 + sb ** 2) + np.exp(2 * x[1]) * (1 / Ta ** 2 + 1 / Tb ** 2)
    r = minimize(lambda x: float(np.sum(.5 * d ** 2 / var(x) + .5 * np.log(var(x)))), [0., np.log(1e-3)], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8)); k, a = np.exp(r.x)
    print(f'{len(H)} development stars with both ASAS-SN halves: k = {k:.3f}, a = {a:.2e} cycles'); print("halves, the fit's errors:", q(d / np.hypot(sa, sb))); print('halves, with k and a:   ', q(d / np.sqrt(var(r.x))))
    json.dump(dict(k=k, a=a, n=int(len(H)), sets=DEV, how="step3f_ephem.py errors: likelihood of the development stars' ASAS-SN halves (flux reader), 2026-12-30"), open('step3f/ephem-errors.json', 'w'), indent=1)
    z = (d / np.hypot(sa, sb)).to_numpy(float); nll = lambda x: -float(np.sum(np.log(expit(x[0]) * norm.pdf(z, 0, np.exp(x[1])) + (1 - expit(x[0])) * norm.pdf(z, 0, np.exp(x[2])))))
    m = minimize(nll, [1.4, 0., 1.], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8, maxiter=4000)); f, k1, k2 = expit(m.x[0]), np.exp(m.x[1]), np.exp(m.x[2])
    one = minimize(lambda x: float(np.sum(.5 * z ** 2 / np.exp(2 * x[0]) + x[0])), [0.], method='Nelder-Mead').fun + len(z) * .5 * np.log(2 * np.pi)
    print(f'as a core and a tail (a description, not the model): {f:.0%} at {k1:.2f} times the fit\'s error, {1 - f:.0%} at {k2:.2f}; better than one factor by {one - m.fun:.1f} in log likelihood')


def tail(D):
    """3a's page's split of the times' tail: one dip a cycle (the table's rule), eccentric (the other dip over 0.02 of a cycle from half), the rest."""
    sep = np.minimum(D.e_gap, 1 - D.e_gap); one = D.e_gap.notna() & ((sep < .05) | (sep < 2 * (D.sigma1 + D.sigma2)))
    ecc = D.e_gap.notna() & ((D.e_gap - .5).abs() > .02) & ~one
    return np.select([one, ecc], ['one dip a cycle', 'eccentric'], 'the rest')


def read(names):
    D = pd.concat([table(n).assign(set=n) for n in names], ignore_index=True); k, a = errors_model()
    print('+'.join(names), len(D), "3a-flux answers with an ephemeris; flags", D.e_flag.value_counts().to_dict(), '| by route', D.route.value_counts().to_dict())
    H, d, sa, sb, Ta, Tb = halves(D); print("ASAS-SN halves, the fit's errors:", q(d / np.hypot(sa, sb))); print('ASAS-SN halves, with k and a:   ', q(d / np.sqrt(k ** 2 * (sa ** 2 + sb ** 2) + a ** 2 * (1 / Ta ** 2 + 1 / Tb ** 2))))
    n = D.dropna(subset=['z_period']); v = n.z_period_error ** 2 - n.e_period_error ** 2; zn = (n.e_period - n.z_period) / np.sqrt(np.where(v > 0, v, np.nan))
    print("with Gaia against ASAS-SN alone, nested, the fit's errors:", q(zn)); print('                                         with k (no floor):', q(zn / k))
    D['tail'] = tail(D)
    for A, B in (('h1', 'h2'), ('t1', 't3')):
        z, spans, miss = E3.carried(D, A, B, k, a); print(f'carried forward {A} -> {B} ({np.median(spans):.2f} spans, median miss {np.median(miss):.0f} min):', q(z))
        for r in ('witness', 'joint'):
            zr, _, mr = E3.carried(D[D.route == r], A, B, k, a); print(f'   {r}: median miss {np.median(mr):.0f} min,', q(zr))
        for lab in ('eccentric', 'one dip a cycle', 'the rest'):
            zr, _, mr = E3.carried(D[D['tail'] == lab], A, B, k, a); print(f'   {lab}: median miss {np.median(mr):.1f} min,', q(zr))
    t = D[D.two]
    if len(t):
        T = t.e_cycles * t.e_period; err = scaled(t.e_period, t.e_period_error, T, k, a); dd = t.e_period - t.ogle_period * t.m
        print("against OGLE's listed period, with k and a:", q(dd / np.hypot(err, 2.9e-8 * t.m)), '| relative difference, median', f'{np.median(np.abs(dd / t.e_period)):.2e}', '| my relative error, median', f'{np.median(err / t.e_period):.2e}')
    T = D.e_cycles * D.e_period; rel = scaled(D.e_period, D.e_period_error, T, k, a) / D.e_period; te = time_error(D.e_epoch_error, k) * 1440
    print('the table\'s errors: period, relative, median', f'{np.median(rel):.2e}', '| deeper eclipse\'s time, minutes, median', round(float(np.median(te)), 1), 'quartiles', np.round(np.quantile(te, [.25, .75]), 1).tolist(),
          '| span, years, median', round(float(np.median(D.e_span)) / 365.25, 1))
    print('depths alike within 3 errors:', int(D.e_alike.sum()), 'of', len(D), '| a dip unseen:', int((D.e_unseen > 0).sum()), '| time and period correlated at the chosen cycle, |r| median',
          round(float(np.nanmedian(np.abs(D.e_epoch_corr))), 3), 'max', round(float(np.nanmax(np.abs(D.e_epoch_corr))), 3), '| deepest dip', round(float(D.e_depth.max()), 2), 'mag')


def fingerprints():
    files = [os.path.join(HERE, f) for f in ('step3f_ephem.py', 'step3_ephem.py', 'step2_ephem.py', 'step2_ephem_check.py', 'asassn_flux.py', 'step3f_table.py', 'design-step3f.md')]
    files += ['step3f/ephem-errors.json', f'step3f/ephem-{TEST}.parquet', 'step3f/rules.json']
    for f in files:
        print('  ', hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16], os.path.relpath(f))


def ogle(name, n, seed):
    """step3_ephem.ogle's comparison on step3f's files: OGLE-IV's own readings (HJD in UTC, put on BJD in TDB) of n stars fitted from my orbit and from
    OGLE's listed period, the lower misfit kept; the period, and the time of the same dip (my deeper one) at OGLE's own uncorrelated cycle against my
    ephemeris carried there. For the test set it runs once (the ready file stops a second run)."""
    if name == TEST:
        if os.path.exists(READY): sys.exit(f'{READY} exists: the test has been scored, and is not rerun')
        print('THE TEST of the ephemerides (design-step3f.md, "Ephemerides"), fingerprints:'); fingerprints()
    os.makedirs('ogle_phot', exist_ok=True); D = table(name); D['tail'] = tail(D); D = D[D.two & D.ogle_id.notna()]; D = D.sample(n if n else len(D), random_state=seed); k, a = errors_model(); rows = []
    print(time.strftime('%m-%d %H:%M'), name, len(D), 'stars drawn with seed', seed, '; error model k', round(k, 3), 'a', f'{a:.2e}', flush=True)
    for e in D.to_dict('records'):
        d = C.fetch(e['ogle_id'])
        if d is None or len(d) < 30: rows.append(dict(ogle_id=e['ogle_id'], status='no readings')); continue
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
        if not fits: rows.append(dict(ogle_id=e['ogle_id'], status='fit failed')); continue
        best = min(fits, key=lambda x: fits[x]['chi']); r = fits[best]; w = E.times(r, 0, tb)
        if w is None: rows.append(dict(ogle_id=e['ogle_id'], status='no time')); continue
        Fo = r['p'][0]; Po = 1 / Fo; span = float(np.ptp(t)); Poe = scaled(Po, np.sqrt(r['V'][0, 0]) / Fo ** 2, span, k, a); To = t.min() + w[0] + E.JD0; Toe = time_error(w[1], k)
        Pm = e['e_period']; Pme = scaled(Pm, e['e_period_error'], e['e_cycles'] * Pm, k, a); nc = np.round((To - e['e_epoch']) / Pm); Tm = e['e_epoch'] + nc * Pm
        Tme = np.hypot(time_error(e['e_epoch_error'], k), nc * Pme)
        apart = (1 / fits['listed']['p'][0] - 1 / fits['mine']['p'][0]) / (np.sqrt(fits['mine']['V'][0, 0]) / fits['mine']['p'][0] ** 2) if len(fits) == 2 else np.nan
        rows.append(dict(ogle_id=e['ogle_id'], source_id=e['source_id'], status='ok', g_mag=e['g_mag'], route=e['route'], m=e['m'], tail=e['tail'], P=Pm, P_err=Pme, P_ogle_data=Po, P_ogle_data_err=Poe,
                         P_listed=e['ogle_period'] * e['m'], n_ogle=len(t), span_ogle=span, best=best, starts_apart=apart, mine_larger=Pme > Poe, time_mine_larger=Tme > Toe, z_P=(Po - Pm) / np.hypot(Poe, Pme),
                         z_listed=(e['ogle_period'] * e['m'] - Pm) / np.hypot(Pme, 2.9e-8), dt_min=(To - Tm) * 1440, dt_err_min=np.hypot(Toe, Tme) * 1440, z_T=(To - Tm) / np.hypot(Toe, Tme), cycles=nc))
    R = pd.DataFrame(rows); R.to_parquet(f'step3f/ogle-check-{name}.parquet', index=False); ok = R[R.status == 'ok']
    print('status:', R.status.value_counts().to_dict(), "| the better fit came from OGLE's listed period for", int((ok.best == 'listed').sum()), '| the two starts more than 0.2 errors apart for', int((np.abs(ok.starts_apart) > .2).sum()))
    print("periods, OGLE-IV's readings against mine:", q(ok.z_P)); print('eclipse times, the same:              ', q(ok.z_T))
    print('my error the larger: periods', int(ok.mine_larger.sum()), 'of', len(ok), '| times', int(ok.time_mine_larger.sum()), 'of', len(ok))
    for lab, g in [*((f'route {x}', ok[ok.route == x]) for x in ('witness', 'joint')), ('my error the larger', ok[ok.mine_larger]), ("OGLE's error the larger", ok[~ok.mine_larger]),
                   *((f"OGLE's listing times {m:g}", ok[ok.m == m]) for m in sorted(ok.m.unique())), *((f'tail: {x}', ok[ok['tail'] == x]) for x in ('eccentric', 'one dip a cycle', 'the rest'))]:
        print(f'  {lab} ({len(g)}): periods', q(g.z_P), '| times', q(g.z_T))
    print("mine against OGLE's listed periods (a look):", q(ok.z_listed)); print('eclipse times: median offset', round(float(ok.dt_min.median()), 2), 'min; OGLE-IV span median', round(float(ok.span_ogle.median())), 'd,', int(ok.n_ogle.median()), 'readings')
    # over the stars with a z (3a's code took the median over all, so one star without OGLE's time error made its recorded median NaN)
    zs = {w: np.abs(ok[c].dropna().to_numpy(float)) for w, c in (('periods', 'z_P'), ('times', 'z_T'))}
    found = {w: dict(median=float(np.median(v)), beyond2=float(np.mean(v > 2)), beyond3=float(np.mean(v > 3)), n=int(len(v)), of=int(len(ok))) for w, v in zs.items()}
    for w in found: found[w]['factor'] = round(found[w]['median'] / .674, 3) if found[w]['median'] > .85 else 1.
    print('the calibration found:', json.dumps(found))
    if name == TEST: open(READY, 'w').write(json.dumps(found)); print('THE TEST (scored once): errors multiplied by', {w: found[w]['factor'] for w in found})


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'fit':
        for nm in sys.argv[2].split(','): fit(nm, int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    elif cmd == 'errors': errors()
    elif cmd == 'read': read(sys.argv[2].split(','))
    elif cmd == 'ogle': ogle(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
