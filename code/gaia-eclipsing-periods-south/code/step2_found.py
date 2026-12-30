"""What step 2's table found, for the page's "What it found". Run from runs/sky after step2_table.py, with step2_others.py's lists fetched (get solve):
  python step2_found.py       -> printed; the page's numbers come from this output (kept as sky/logs2/found.txt)
1. the answers by route, and the stars without one, with why;
2. the odds over the table: means, how many over 0.9, by brightness and by galactic latitude (step 1's bands, ztf_test.py);
3. the found period against Gaia's listed one: Gaia's own, twice, half, other simple ratios, a whole cycle a day apart, none of these; beside it the first page's word
   (its mean 1 - p_other: the share whose listed period it expected to be right up to two);
4. who had them before (VizieR's lists, step2_others.py), each list's periods by where they come from: VSX's by the name (Gaia DR3's, or another survey's), ATLAS's by class
   (`dubious` or a class); for answers said right up to two at over 0.9, the stars to solve alone and the second test's apart (drawn because another survey had them);
   nobody had it, and how many of those the odds expect right (p_binary x p_two);
5. a relative look, not a test: where a survey of its own (not Gaia DR3's, not ATLAS's `dubious`) has a period, how often it is the found one up to two, by brightness and latitude.
Not part of the method or its tests; nothing here goes back into either. Rowen (Claude Opus 5.5), 2026-12-27."""
import glob, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step2_others import periods
from ztf_test import latitude, GB, BB

DAY, TOL, YR = 1.0027379, .002, 1 / 365.25
pd.set_option('display.width', 250)


def same_up_to_two(p, q):
    r = p / q; return (np.abs(r - 1) < TOL) | (np.abs(r * 2 - 1) < TOL) | (np.abs(r / 2 - 1) < TOL)


def relation(found, listed):
    """One word for found against listed (both in days): own, twice, half, 2/3, 3/2, another n/m (n, m up to 6), a day off (a whole number of sidereal days apart, at f or 2f, to a
    tenth of a cycle a year: alias_check.py's tolerance), none."""
    r = found / listed; out = np.full(len(r), 'none', object); df = np.abs(1 / found - 1 / listed)
    day = np.zeros(len(r), bool)
    for k in (1, 2, 3, 4): day |= (np.abs(df - k * DAY) < .1 * YR) | (np.abs(2 * df - k * DAY) < .1 * YR)
    out[day] = 'a day off'
    simple = np.zeros(len(r), bool)
    for n in range(1, 7):
        for m in range(1, 7): simple |= np.abs(r / (n / m) - 1) < TOL
    out[simple] = 'another n/m'
    for word, v in (('2/3', 2 / 3), ('3/2', 1.5), ('half', .5), ('twice', 2.), ('own', 1.)): out[np.abs(r / v - 1) < TOL] = word
    return out


def chance_days(found, listed):
    """The same day test at k + 1/2 cycles a day instead of k: how many fall there by chance."""
    df = np.abs(1 / found - 1 / listed); hit = np.zeros(len(found), bool)
    for k in (1, 2, 3, 4): hit |= (np.abs(df - (k - .5) * DAY) < .1 * YR) | (np.abs(2 * df - (k - .5) * DAY) < .1 * YR)
    return int(hit.sum())


def sources():
    """Every list's period for a star of solve.parquet (which holds the second test's stars too), with where it comes from."""
    O = periods('solve'); O = O[O.period > 0].copy()
    V = pd.concat([pd.read_csv(f, sep='\t', dtype=str) for f in glob.glob('step2/others/solve-vsx-*.tsv')], ignore_index=True)
    V = pd.DataFrame(dict(source_id=V.source_id.astype('int64'), sep=pd.to_numeric(V.sep, errors='coerce'), name=V.Name.str.strip()))
    O = O.merge(V, on=['source_id', 'sep'], how='left') if len(V) else O.assign(name=np.nan)
    O['source'] = O.list
    v = O.list == 'vsx'; O.loc[v, 'source'] = np.where(O.loc[v, 'name'].fillna('').str.startswith('Gaia DR3'), 'vsx: Gaia DR3', 'vsx: another survey')
    a = O.list == 'atlas'; O.loc[a, 'source'] = np.where(O.loc[a, 'type'] == 'dubious', 'atlas: dubious', 'atlas: a class')
    O['own'] = ~O.source.isin(['gaiadr3', 'vsx: Gaia DR3', 'atlas: dubious'])       # a survey's own period
    return O


if __name__ == '__main__':
    T = pd.read_parquet('step2/table.parquet'); T['b'] = latitude(T.ra, T.dec)
    T['G'] = pd.cut(T.g_mag, GB, right=False); T['lat'] = pd.cut(T.b.abs(), BB, right=False)
    ans = T.answer.isin(['witness', 'joint']); A = T[ans].copy()

    print('1. ANSWERS:', len(T), 'stars to solve;', T.answer.value_counts().to_dict())
    print("   can't say:", T[~ans][['source_id', 'g_mag', 'n_ztf', 'n_gaia']].to_dict('records'), '(fewer than 60 ZTF readings, and too few readings for a joint search)')
    print('   by set (found_in):', A.groupby('found_in').answer.value_counts().unstack(fill_value=0).to_dict('index'))
    print('   ephemeris flags among the answers:', A.ephemeris.value_counts(dropna=False).to_dict(), '| with a period error:', int(A.period_error.notna().sum()))

    print('\n2. ODDS: mean p_two', round(A.p_two.mean(), 3), '| mean p_right', round(A.p_right.mean(), 3), '| p_two over 0.9:', int((A.p_two > .9).sum()), 'of', len(A),
          f'({(A.p_two > .9).mean():.1%})', '| by route, p_two over 0.9:', A[A.p_two > .9].answer.value_counts().to_dict(), '| witness answers:', int((A.answer == 'witness').sum()))
    print('   mean p_binary x p_two (expected right up to two, a binary or not):', round((A.p_binary * A.p_two).mean(), 3), '| summed:', round(float((A.p_binary * A.p_two).sum())))
    g = A.groupby(['G', 'lat'], observed=False)
    tab = pd.DataFrame(dict(n=g.size(), mean_p_two=g.p_two.mean().round(3), over_09=g.p_two.apply(lambda s: int((s > .9).sum())), witness=g.answer.apply(lambda s: round(float((s == 'witness').mean()), 3))))
    print('   by G (rows) and |galactic latitude| in degrees:'); print(tab.to_string())
    print('   share of the answers in the plane (|b| < 10):', f'{(A.b.abs() < 10).mean():.1%}', '| fainter than G 16 and off the plane (|b| 10 or more):', int(((A.g_mag >= 16) & (A.b.abs() >= 10)).sum()), 'of', len(A))

    print("\n3. THE FOUND PERIOD AGAINST GAIA'S LISTED ONE (to 0.2%; a day off: a whole number of sidereal days apart at f or 2f, to 0.1 cycle a year)")
    A['rel'] = relation(A.period.to_numpy(), A.gaia_period.to_numpy()); s = A.p_two > .9
    order = ['own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none']
    print(pd.DataFrame(dict(all=A.rel.value_counts(), p_two_over_09=A[s].rel.value_counts())).reindex(order).fillna(0).astype(int).to_string())
    print('   a day off by chance (the same test at k - 1/2 cycles a day):', chance_days(A.period.to_numpy(), A.gaia_period.to_numpy()))
    up2 = A.rel.isin(['own', 'twice', 'half'])
    print("   listed period right up to two after all, by the found one: all answers", f'{up2.mean():.1%}', '| p_two over 0.9', f'{up2[s].mean():.1%}',
          "| the first page's word, mean 1 - p_other: all", f'{(1 - A.p_other).mean():.1%}', '| p_two over 0.9', f'{(1 - A[s].p_other).mean():.1%}')
    print('   Gaia listed less than the found period (ratio found / listed over 1):', int((A.period > A.gaia_period).sum()), 'of', len(A))

    print('\n4. WHO HAD THEM BEFORE (answers with p_two over 0.9; a list period agreeing to 0.2%: "the found one"; or its half or double too: "up to two")')
    O = sources(); S = A[s]
    for head, k in (('the stars to solve alone', S.found_in == 'solve'), ("the second test's stars (drawn because another survey had them)", S.found_in != 'solve')):
        D = S[k]; M = O.merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id'); r = M.period / M.found
        M['same'] = np.abs(r - 1) < TOL; M['two'] = same_up_to_two(M.period, M.found)
        print(f'  {head}: {len(D)}')
        rows = []
        for src, v in M.groupby('source'):
            q = v.groupby('source_id')[['same', 'two']].any(); rows.append(dict(source=src, stars_with_a_period=len(q), the_found_one=int(q.same.sum()), up_to_two=int(q.two.sum()), share_up_to_two=round(q.two.mean(), 3)))
        print(pd.DataFrame(rows).set_index('source').to_string())
        q = M.groupby('source_id')[['same', 'two']].any(); qo = M[M.own].groupby('source_id')[['same', 'two']].any()
        nobody = ~D.source_id.isin(q.index[q.two])
        print(f'    any list: a period for {len(q)}, the found one for {int(q.same.sum())}, up to two for {int(q.two.sum())}; a survey of its own (not DR3, not dubious): a period for {len(qo)}, up to two for {int(qo.two.sum())}')
        print(f'    nobody had it up to two: {int(nobody.sum())} of {len(D)} ({nobody.mean():.1%}); no list had any period: {int((~D.source_id.isin(q.index)).sum())};'
              f' only Gaia DR3 or ATLAS dubious had one: {int((D.source_id.isin(q.index) & ~D.source_id.isin(qo.index)).sum())}')
        print(f'    expected right up to two among those nobody had, by the odds (sum of p_binary x p_two): {float((D[nobody].p_binary * D[nobody].p_two).sum()):.0f}; exactly (p_binary x p_right): {float((D[nobody].p_binary * D[nobody].p_right).sum()):.0f}')

    print('\n5. A RELATIVE LOOK (not a test): answers with p_two over 0.9, stars to solve alone, where a survey that names its own period has one: is it the found one up to two?')
    print('   judges: ASAS-SN, ZTF\'s list (Chen et al.) and VSX\'s entries from other surveys; ATLAS\'s classed entries apart, as they agree with the second test\'s stars only 60% of the time')
    J = O[O.source.isin(['asassn', 'ztf', 'vsx: another survey'])]; JA = O[O.source == 'atlas: a class']
    def look(D, J):
        M = J.merge(D[['source_id', 'period', 'G', 'lat', 'answer']].rename(columns={'period': 'found'}), on='source_id'); M['two'] = same_up_to_two(M.period, M.found)
        return M.groupby('source_id').agg(two=('two', 'any'), G=('G', 'first'), lat=('lat', 'first'), answer=('answer', 'first'))
    D = S[S.found_in == 'solve']; q = look(D, J); g = q.groupby(['G', 'lat'], observed=False)
    print(pd.DataFrame(dict(n=g.size(), agree_up_to_two=g.two.mean().round(3))).to_string())
    faint_off = (q.G.astype(str) != '[0.0, 16.0)') & (q.lat.astype(str) != '[0, 10)')
    print(f'   brighter than G 16: {int((q.G.astype(str) == "[0.0, 16.0)").sum())} stars, {q[q.G.astype(str) == "[0.0, 16.0)"].two.mean():.1%}; G 16 and fainter: {int((q.G.astype(str) != "[0.0, 16.0)").sum())}, {q[q.G.astype(str) != "[0.0, 16.0)"].two.mean():.1%};'
          f' of those, 10 degrees or more off the plane: {int(faint_off.sum())}, {q[faint_off].two.mean():.1%}')
    for w, v in q.groupby('answer'): print(f'   route {w}: {len(v)} stars, agree up to two {v.two.mean():.1%}')
    qa = look(D, JA); print(f'   ATLAS\'s classed entries alone: {len(qa)} stars, agree up to two {qa.two.mean():.1%}; brighter than G 16 {qa[qa.G.astype(str) == "[0.0, 16.0)"].two.mean():.1%} of {int((qa.G.astype(str) == "[0.0, 16.0)").sum())}')
    D2 = S[S.found_in != 'solve']; q2 = look(D2, J); qa2 = look(D2, JA)
    print(f"   for scale, the second test's stars (scored right up to two 96 to 98% for Gaia's yes; drawn because such a survey had them): the same judges {len(q2)} stars, {q2.two.mean():.1%};"
          f' route witness {q2[q2.answer == "witness"].two.mean():.1%} of {int((q2.answer == "witness").sum())}, joint {q2[q2.answer == "joint"].two.mean():.1%} of {int((q2.answer == "joint").sum())}; ATLAS\'s classed {len(qa2)}, {qa2.two.mean():.1%}')

    print('\n6. NUMBERS ADDED AFTER THE REVIEWS OF 12-27 (review-page2-1227.md, review-page2-o56-1227.md)')
    own2 = same_up_to_two(A.period, A.gaia_period); A['own2'] = own2; S = A[s]; D = S[S.found_in == 'solve']
    M = O.merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id'); had = set(M[same_up_to_two(M.period, M.found)].source_id); nob = D[~D.source_id.isin(had)]; new = nob[~nob.own2]
    print(f'   answers that differ from Gaia\'s listed period by more than two: {int((~own2).sum())} (over 0.9: {int((~own2 & s).sum())}); Gaia\'s own up to two: {int(own2.sum())}')
    print(f'   stars to solve over 0.9 that no list had up to two: {len(nob)}, of them Gaia DR4\'s own period up to two {int(nob.own2.sum())}; new against the lists and DR4: {len(new)} of {len(D)} ({len(new) / len(D):.1%});'
          f' expected right up to two {float((new.p_binary * new.p_two).sum()):.0f}, exactly {float((new.p_binary * new.p_right).sum()):.0f}')
    nr = ~A.rel.isin(['own', 'twice', 'half', '2/3', '3/2', 'another n/m']); f_, g_ = A.period.to_numpy(), A.gaia_period.to_numpy()
    def day_at(off): df = np.abs(1 / f_ - 1 / g_); return np.any([(np.abs(df - (k + off) * DAY) < .1 * YR) | (np.abs(2 * df - (k + off) * DAY) < .1 * YR) for k in (0, 1, 2, 3, 4) if k + off > 0], axis=0)
    print('   a whole number of cycles a day apart, simple ratios left out:', int((day_at(0) & nr).sum()), '| the same count at k + 0.25, 0.3, 0.5, 0.7, 0.75:', [int((day_at(o) & nr).sum()) for o in (.25, .3, .5, .7, .75)])
    lr = np.log(A.period / A.gaia_period).to_numpy(); main = [1, 2, .5, 2 / 3, 1.5]; tg = sorted({n / m for n in range(1, 7) for m in range(1, 7)} - set(main))
    hit = lambda sh: int(np.any([np.abs(lr - np.log(t) - sh) < TOL for t in tg], axis=0).sum())
    print(f"   'another n/m': {hit(0)}; the same windows moved by 0.6% and 1% either way, by chance: {[hit(np.log(1 + d)) for d in (-.01, -.006, .006, .01)]}")
    Vn = O.copy(); indep = Vn.source.isin(['asassn']) | ((Vn.source == 'vsx: another survey') & ~Vn.name.fillna('').str.startswith('ZTF'))
    def look2(D, J, lfl=False):
        M = J.merge(D[['source_id', 'period', 'gaia_period', 'G', 'lat']].rename(columns={'period': 'found'}), on='source_id'); M['two'] = same_up_to_two(M.period, M.found); M['sides'] = same_up_to_two(M.period, M.gaia_period)
        q = M.groupby('source_id').agg(two=('two', 'any'), sides=('sides', 'any'), G=('G', 'first'))
        return q[~q.sides] if lfl else q
    faint = lambda q: q.G.astype(str) != '[0.0, 16.0)'
    qi = look2(D, Vn[indep]); print(f'   judges not built on ZTF\'s readings (ASAS-SN, VSX\'s other surveys but its ZTF names): faint {int(faint(qi).sum())}, {qi[faint(qi)].two.mean():.1%}; bright {int((~faint(qi)).sum())}, {qi[~faint(qi)].two.mean():.1%}')
    J3 = O[O.source.isin(['asassn', 'ztf', 'vsx: another survey'])]; ql = look2(D, J3, True); q2 = look2(S[S.found_in != 'solve'], J3, True)
    print(f'   like for like, where the judge says Gaia\'s listed period is wrong (as in test 2): {len(ql)} stars, {ql.two.mean():.1%} (faint {ql[faint(ql)].two.mean():.1%} of {int(faint(ql).sum())}); the second test\'s stars the same way: {len(q2)}, {q2.two.mean():.1%}')
    X2 = A[A.found_in != 'solve']; f2 = X2[X2.g_mag >= 16]; Sc = pd.read_parquet('step2/scored-outside-tess-css.parquet')[['source_id', 'two']]; f2 = f2.merge(Sc, on='source_id', how='left')
    print(f"   test 2's stars at G 16 or fainter: {len(f2)} ({f2.found_in.value_counts().to_dict()}), right up to two {int(f2.two.sum())}, 10 degrees or more off the plane {int((f2.b.abs() >= 10).sum())}")
    print(f"   one eclipse a cycle (one_dip_a_cycle): {int((A.one_dip_a_cycle == True).sum())}, over 0.9 {int(((A.one_dip_a_cycle == True) & s).sum())}, witness {int(((A.one_dip_a_cycle == True) & (A.answer == 'witness')).sum())}")
    nd = A.near_day == True; print(f"   near a whole day (near_day): {int(nd.sum())}, by route {A[nd].answer.value_counts().to_dict()}")
    jz = A[(A.answer == 'joint') & A.ztf_period.notna()]; wz = A[A.answer == 'witness']
    def pile(v, d): x = np.abs(v.period / d - 1); return int((x < .003).sum()), int(((x >= .003) & (x < .018)).sum()) / 5      # near_day's own rule, and five bands of its width either side
    print('   within 0.3% of 1, 2, 3, 4 days, with the bands of the same width either side for comparison: joint with a ZTF search', [pile(jz, d) for d in (1, 2, 3, 4)], '| witness', [pile(wz, d) for d in (1, 2, 3, 4)])
    print(f"   ephemeris flags now: {A.ephemeris.value_counts().to_dict()}; |epoch_period_corr| over 0.1: {int((A.epoch_period_corr.abs() > .1).sum())}")
    e = A[A.epoch_error.notna() & A.period_error.notna() & A.ephemeris.isin(['ok', 'one dip unseen'])]; n = np.round((2461771.5 - e.epoch_bjd_tdb) / e.period); sm = np.sqrt(e.epoch_error ** 2 + (n * e.period_error) ** 2) * 1440
    for r_ in ('witness', 'joint'): v = sm[e.answer == r_]; print(f'   {r_}: the deeper eclipse carried to the end of 2027, stated error in minutes, median {np.median(v):.0f}, 90% under {np.quantile(v, .9):.0f} ({len(v)} answers, ephemeris ok or one dip unseen)')
    from scipy.spatial import cKDTree
    P = pd.read_parquet('table-public.parquet', columns=['source_id', 'ra', 'dec', 'period']); P = P[P.ra.notna() & P.dec.notna()].reset_index(drop=True)
    xyz = lambda R: np.c_[np.cos(np.radians(R.dec)) * np.cos(np.radians(R.ra)), np.cos(np.radians(R.dec)) * np.sin(np.radians(R.ra)), np.sin(np.radians(R.dec))]
    Ai = A.reset_index(drop=True); L = cKDTree(xyz(P)).query_ball_point(xyz(Ai), 2 * np.sin(np.radians(20 / 3600) / 2)); pairs = [(i, j) for i, js in enumerate(L) for j in js if P.source_id[j] != Ai.source_id[i]]
    same = [same_up_to_two(P.period[j], Ai.period[i]) for i, j in pairs]
    print(f'   other DR4 eclipsing binaries within 20 arcsec of an answered star: {len(pairs)}; listing the found period up to two: {int(np.sum(same))}')
    for (i, j), sm in zip(pairs, same):
        if sm: d = np.degrees(np.arccos(np.clip(float(np.dot(xyz(Ai.iloc[[i]])[0], xyz(P.iloc[[j]])[0])), -1, 1))) * 3600; print(f'     {Ai.source_id[i]} (G {Ai.g_mag[i]:.2f}, found {Ai.period[i]:.6f}) and {P.source_id[j]} (listed {P.period[j]:.6f}, ratio {P.period[j] / Ai.period[i]:.5f}), {d:.2f} arcsec apart')
    Gp = pd.read_parquet('step2/gaps.parquet')[['source_id', 't_first', 't_last']]; E2 = A.merge(Gp, on='source_id'); out = (E2.epoch_bjd_tdb < E2.t_first) | (E2.epoch_bjd_tdb > E2.t_last)
    print(f'   eclipse times outside the star\'s own readings: {int(out.sum())}, by route {E2[out].answer.value_counts().to_dict()}')
    U = A.merge(pd.read_parquet('step2/gaps.parquet')[['source_id', 'n_ztf_used']], on='source_id'); print(f'   answers whose search used no ZTF reading: {int((U.n_ztf_used == 0).sum())} ({(U.n_ztf_used == 0).mean():.1%}); no ZTF reading at all: {int((U.n_ztf == 0).sum())}')
