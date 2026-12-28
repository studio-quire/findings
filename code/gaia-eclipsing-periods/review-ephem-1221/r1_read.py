import numpy as np, pandas as pd, json
R = pd.read_parquet('review-ephem-1221/r1_ogle.parquet'); k, a = (json.load(open('step2/ephem-errors.json'))[x] for x in 'ka')
def q(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return f'n={len(v)} med|z| {np.median(np.abs(v)):.2f}, >2: {np.mean(np.abs(v) > 2):.1%}, >3: {np.mean(np.abs(v) > 3):.1%}'
for clock in ('asis', 'tdb'):
    r = R[R.clock == clock].copy(); print('==', clock)
    zP = r.dP / np.hypot(r.Pme, r.Poe); print('periods z:', q(zP))
    Tme = np.sqrt((k * r.t_my_fit) ** 2 + r.t_floor ** 2 + r.t_carry ** 2); Toe = np.hypot(k * r.t_og_fit, a * r.Po); zT = r.dt / np.hypot(Tme, Toe); print('times z:', q(zT))
    dtm = r.dt * 1440; print(f'dt minutes: median {dtm.median():.2f}, mean of central 80% {dtm[(dtm > dtm.quantile(.1)) & (dtm < dtm.quantile(.9))].mean():.2f}; sign test: {np.mean(dtm < 0):.2f} negative')
    w = 1 / (np.hypot(Tme, Toe) * 1440) ** 2; ok = np.abs(zT) < 3; print(f'  weighted mean (|z|<3) {np.sum(w[ok] * dtm[ok]) / w[ok].sum():.3f} +- {1 / np.sqrt(w[ok].sum()):.3f} min; bootstrap median se', round(np.std([np.median(np.random.default_rng(i).choice(dtm, len(dtm))) for i in range(2000)]), 2))
    for lab, m in (('short carry |nc*Pme|<1 min', r.t_carry * 1440 < 1), ('best quarter by error', np.hypot(Tme, Toe) < np.hypot(Tme, Toe).quantile(.25))):
        print(f'  {lab}: n={m.sum()} median dt {dtm[m].median():.2f} min, weighted mean {np.sum(w[m & ok] * dtm[m & ok]) / w[m & ok].sum():.3f} +- {1 / np.sqrt(w[m & ok].sum()):.3f}')
    if clock == 'tdb':
        print('share of the period z\'s variance that is OGLE\'s side: median', round(float((r.Poe ** 2 / (r.Pme ** 2 + r.Poe ** 2)).median()), 2), 'quartiles', np.round((r.Poe ** 2 / (r.Pme ** 2 + r.Poe ** 2)).quantile([.25, .75]).values, 2))
        print('my period error: share that is the floor: median', round(float((r.my_floor ** 2 / r.Pme ** 2).median()), 2), '| OGLE side floor share', round(float((r.og_floor ** 2 / r.Poe ** 2).median()), 2))
        tot = Tme ** 2 + Toe ** 2
        for nm, v in (('my fit (k)', (k * r.t_my_fit) ** 2), ('my floor aP', r.t_floor ** 2), ('carry nc*Pme', r.t_carry ** 2), ('OGLE fit (k)', (k * r.t_og_fit) ** 2), ('OGLE floor aP', (a * r.Po) ** 2)): print(f'  time z variance share, {nm}: median {np.median(v / tot):.2f} mean {np.mean(v / tot):.2f}')
        print('|nc| median', r.nc.abs().median(), ' OGLE mid epoch median', r.ogle_mid.median(), ' my epoch median', r.e_epoch.median(), 'OGLE span', r.span_ogle.median())
        # what the tests can see: z with one side's errors only, and scale needed on my errors if OGLE's are taken as right
        for name, me, og in (('periods', r.Pme, r.Poe), ('times', Tme, Toe)):
            d = r.dP if name == 'periods' else r.dt
            for f in (.5, .7, 1, 1.5, 2): print(f'    {name}: my errors x {f}: med|z| {np.median(np.abs(d / np.hypot(f * me, og))):.2f}', end='')
            print()
        # dominated by mine or by OGLE
        mine = r.Pme > r.Poe; print('periods, my error the larger:', q(zP[mine]), '| OGLE\'s the larger:', q(zP[~mine]))
        print('by route:', {g: q(zP[r.route == g]) for g in r.route.unique()}); print('times by route:', {g: q(zT[r.route == g]) for g in r.route.unique()})
        r['zP'] = zP; r['zT'] = zT; r['dt_min'] = dtm; print(r[(np.abs(zP) > 2.5) | (np.abs(zT) > 2.5)][['ogle_id', 'g_mag', 'route', 'm', 'P', 'n_ogle', 'e_n', 'zP', 'zT', 'dt_min', 'nc', 'amp1', 'amp2', 'e_depth', 'e_depth2', 'ogle_red', 'e_chi']].to_string())
        # OGLE's listed epoch (its primary), against my ephemeris: phase of the listed T0 on my orbit, from my primary
        ph = ((r.list_epoch - r.e_epoch) / r.P + .5) % 1 - .5; ph2 = ((r.list_epoch - r.e_epoch) / r.P - r.e_gap + .5) % 1 - .5
        near = np.where(np.abs(ph) <= np.abs(ph2), ph, ph2); same = np.abs(ph) <= np.abs(ph2)
        print('OGLE listed epoch: lands on my primary for', int(same.sum()), 'of', len(r), '; |phase| to nearest dip median', round(float(np.median(np.abs(near))), 4), '; beyond 0.02:', int((np.abs(near) > .02).sum()))
        print('  OGLE I-band fit: the dip that began as my primary is the deeper for', int((r.amp1 >= r.amp2).sum()), 'of', len(r))
        r.to_csv('review-ephem-1221/r1_read.csv', index=False)
