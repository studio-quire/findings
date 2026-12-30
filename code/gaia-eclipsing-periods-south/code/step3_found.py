"""What step 3a's table found, for the page's "What it found" (step2_found.py's pattern). Run after step3_public.py build and step3_others.py get solve3a:
  python step3_found.py        -> printed; the page's numbers come from this output (kept as sky/logs3/found.txt)
  python step3_found.py 3a-flux    the same for 3a-flux's rows (step3f_public.py build, step3_others.py get solve3f --dir step3f;
                                   kept as sky/logs3f/found.txt), by G 16-16.5 and 16.5-17 (12-30)
1. the answers by route, the stars set apart with why, ephemeris flags;
2. the odds: means, how many over 0.9, the sum the odds expect right, by brightness and galactic latitude, by part (the south, the bright north);
3. the found period against Gaia's listed one (step2_found.relation);
4. who had them before (VizieR's lists, step3_others.py), each list's periods by where they come from; the stars to solve alone and the test stars apart
   (tess3, css3 and agree3's TESS part were drawn from the stars to solve because another survey had them); new against the lists and DR4;
5. a relative look, not a test: where a list that names another survey's own period has one. ASAS-SN's catalogue and VSX's entries from it are
   ASAS-SN's own readings, as 3a's answers are, so they are shown apart and are no judge here.
Not part of the method or its tests; nothing here goes back into either. Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-29."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
from step2_found import relation, chance_days, same_up_to_two, TOL
from step3_others import periods
from ztf_test import latitude

GB, BB = [0, 12.5, 14, 15, 16], [0, 10, 30, 91]
pd.set_option('display.width', 250)


def sources(name='solve3a', folder='step3'):
    """Every list's period for a star of the set, with where it comes from; `asassn_own`: ASAS-SN's own readings (its catalogue, VSX's ASASSN-V entries)."""
    O = periods(name, folder); O = O[O.period > 0].copy(); O['source'] = O.list
    v = O.list == 'vsx'; nm = O.name.fillna('')
    O.loc[v, 'source'] = np.select([nm[v].str.startswith('Gaia DR3'), nm[v].str.startswith('ASASSN-V')], ['vsx: Gaia DR3', 'vsx: ASAS-SN'], 'vsx: another survey')
    a = O.list == 'atlas'; O.loc[a, 'source'] = np.where(O.loc[a, 'type'] == 'dubious', 'atlas: dubious', 'atlas: a class')
    O['asassn_own'] = O.source.isin(['asassn', 'vsx: ASAS-SN'])
    O['own'] = ~O.source.isin(['gaiadr3', 'vsx: Gaia DR3', 'atlas: dubious'])
    return O


def main(public='step3/public.parquet', name='solve3a', folder='step3', gb=GB):
    T = pd.read_parquet(public); T['b'] = latitude(T.ra, T.dec)
    T['G'] = pd.cut(T.g_mag, gb, right=False); T['lat'] = pd.cut(T.b.abs(), BB, right=False); T['part'] = np.where(T.dec < -28, 'south', 'bright north')
    ans = T.answer.isin(['witness', 'joint']); A = T[ans].copy(); solve = A.test_set.isna()

    print('1. ANSWERS:', len(T), 'stars to solve;', T.answer.value_counts().to_dict(), '| set apart:', T.apart.value_counts().to_dict())
    print('   by part:', T.groupby('part').answer.value_counts().unstack(fill_value=0).to_dict('index'))
    print('   test stars among them (drawn from the stars to solve):', T.test_set.value_counts().to_dict(), '| answered:', A.test_set.value_counts().to_dict())
    print('   ephemeris flags among the answers:', A.ephemeris.value_counts(dropna=False).to_dict(), '| with a period error:', int(A.period_error.notna().sum()),
          '| one dip a cycle:', int(A.one_dip_a_cycle.fillna(False).sum()), '| near a day:', int(A.near_day.fillna(False).sum()))

    print('\n2. ODDS: mean p_two', round(A.p_two.mean(), 3), '| mean p_right', round(A.p_right.mean(), 3), '| p_two over 0.9:', int((A.p_two > .9).sum()), 'of', len(A),
          f'({(A.p_two > .9).mean():.1%})', '| by route, over 0.9:', A[A.p_two > .9].answer.value_counts().to_dict(), '| joint at the cap (0.97):', int(((A.answer == 'joint') & (A.p_two >= .97 - 1e-9)).sum()))
    print('   summed p_binary x p_two (expected right up to two, a binary or not):', round(float((A.p_binary * A.p_two).sum())), '| summed p_binary x p_right:', round(float((A.p_binary * A.p_right).sum())))
    j = A[A.answer == 'joint']; print('   joint: agrees with ASAS-SN\'s own period up to two:', int(j.asassn_agrees.fillna(False).sum()), 'of', len(j), '| mean p_two where it agrees', round(float(j[j.asassn_agrees.fillna(False)].p_two.mean()), 3), 'and where not', round(float(j[~j.asassn_agrees.fillna(False)].p_two.mean()), 3))
    g = A.groupby(['G', 'lat'], observed=False)
    print('   by G (rows) and |galactic latitude|:'); print(pd.DataFrame(dict(n=g.size(), mean_p_two=g.p_two.mean().round(3), over_09=g.p_two.apply(lambda s: int((s > .9).sum())), witness=g.answer.apply(lambda s: round(float((s == 'witness').mean()), 3)))).to_string())
    for p, v in A.groupby('part'): print(f'   {p}: {len(v)} answers, witness {int((v.answer == "witness").sum())}, p_two over 0.9 {int((v.p_two > .9).sum())}, mean p_two {v.p_two.mean():.3f}, G {v.g_mag.min():.1f}-{v.g_mag.max():.1f}')
    print('   crowding (V3, % of the aperture\'s flux from other stars), quantiles .5 .9:', np.round(np.nanquantile(A.crowding, [.5, .9]), 1).tolist(), '| over 50%:', int((A.crowding > 50).sum()), '| no record:', int(A.crowding.isna().sum()))
    print('   period, days: quantiles .1 .5 .9', np.round(np.quantile(A.period, [.1, .5, .9]), 2).tolist(), '| under a day:', int((A.period < 1).sum()), '| over 20 d:', int((A.period > 20).sum()), '| over 40 d:', int((A.period > 40).sum()),
          '| Gaia\'s listed period under a day:', f'{(T.gaia_period < 1).mean():.1%}', 'of all', len(T))

    print("\n3. THE FOUND PERIOD AGAINST GAIA'S LISTED ONE (to 0.2%; a day off: a whole number of sidereal days apart at f or 2f, to 0.1 cycle a year)")
    A['rel'] = relation(A.period.to_numpy(), A.gaia_period.to_numpy()); s = A.p_two > .9
    order = ['own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none']
    print(pd.DataFrame(dict(all=A.rel.value_counts(), p_two_over_09=A[s].rel.value_counts())).reindex(order).fillna(0).astype(int).to_string())
    print('   a day off by chance (the same test at k - 1/2 cycles a day):', chance_days(A.period.to_numpy(), A.gaia_period.to_numpy()))
    up2 = A.rel.isin(['own', 'twice', 'half'])
    print("   Gaia's listed period right up to two after all: all answers", f'{up2.mean():.1%}', '| over 0.9', f'{up2[s].mean():.1%}', "| the first page's word, mean 1 - p_other: all", f'{(1 - A.p_other).mean():.1%}', '| over 0.9', f'{(1 - A[s].p_other).mean():.1%}')
    lr = np.log(A.period / A.gaia_period).to_numpy(); tg = sorted({n / m for n in range(1, 7) for m in range(1, 7)} - {1, 2, .5, 2 / 3, 1.5})
    hit = lambda sh: int(np.any([np.abs(lr - np.log(t) - sh) < TOL for t in tg], axis=0).sum())
    print(f"   'another n/m': {hit(0)}; the same windows moved by 0.6% and 1% either way, by chance: {[hit(np.log(1 + d)) for d in (-.01, -.006, .006, .01)]}")

    print('\n4. WHO HAD THEM BEFORE (answers over 0.9; a list period agreeing to 0.2%: "the found one"; or its half or double too: "up to two")')
    O = sources(name, folder); S = A[s]
    for head, k in (('the stars to solve alone', S.test_set.isna()), ('the test stars among them (drawn because another survey had them)', S.test_set.notna())):
        D = S[k]; M = O.merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id'); r = M.period / M.found
        M['same'] = np.abs(r - 1) < TOL; M['two'] = same_up_to_two(M.period, M.found)
        print(f'  {head}: {len(D)}')
        rows = []
        for src, v in M.groupby('source'):
            q = v.groupby('source_id')[['same', 'two']].any(); rows.append(dict(source=src, stars_with_a_period=len(q), the_found_one=int(q.same.sum()), up_to_two=int(q.two.sum()), share_up_to_two=round(q.two.mean(), 3)))
        print(pd.DataFrame(rows).set_index('source').to_string() if rows else '    none')
        q = M.groupby('source_id')[['same', 'two']].any(); nobody = ~D.source_id.isin(q.index[q.two])
        own2 = same_up_to_two(D.period, D.gaia_period); new = nobody & ~own2.to_numpy()
        print(f'    any list: a period for {len(q)}, the found one for {int(q.same.sum())}, up to two for {int(q.two.sum())}; nobody had it up to two: {int(nobody.sum())} of {len(D)} ({nobody.mean():.1%});'
              f' no list had any period: {int((~D.source_id.isin(q.index)).sum())}')
        print(f'    of those nobody had, Gaia DR4\'s own period up to two: {int((nobody & own2.to_numpy()).sum())}; new against the lists and DR4: {int(new.sum())} of {len(D)} ({new.mean():.1%});'
              f' expected right up to two {float((D[new].p_binary * D[new].p_two).sum()):.0f}, exactly {float((D[new].p_binary * D[new].p_right).sum()):.0f}')

    print("\n5. A RELATIVE LOOK (not a test): answers over 0.9, stars to solve alone, where a list naming another survey's own period has one: is it the found one up to two?")
    D = S[S.test_set.isna()]
    for head, J in (("VSX's entries from other surveys, ASAS-SN's left out", O[(O.source == 'vsx: another survey')]), ("ATLAS's classed entries", O[O.source == 'atlas: a class']),
                    ("ASAS-SN's own (its catalogue and VSX's ASASSN-V entries): not independent of 3a", O[O.asassn_own])):
        M = J.merge(D[['source_id', 'period', 'gaia_period', 'answer', 'part']].rename(columns={'period': 'found'}), on='source_id')
        M['two'] = same_up_to_two(M.period, M.found); M['sides'] = same_up_to_two(M.period, M.gaia_period)
        q = M.groupby('source_id').agg(two=('two', 'any'), sides=('sides', 'any'), answer=('answer', 'first'), part=('part', 'first'))
        if not len(q): print(f'   {head}: none'); continue
        print(f'   {head}: {len(q)} stars, the found one up to two {q.two.mean():.1%} | where the list says Gaia\'s listing is wrong ({int((~q.sides).sum())}): {q[~q.sides].two.mean():.1%}'
              f' | witness {q[q.answer == "witness"].two.mean():.1%} of {int((q.answer == "witness").sum())}, joint {q[q.answer == "joint"].two.mean():.1%} of {int((q.answer == "joint").sum())}'
              f' | south {q[q.part == "south"].two.mean():.1%} of {int((q.part == "south").sum())}, bright north {q[q.part == "bright north"].two.mean():.1%} of {int((q.part == "bright north").sum())}')

    print('\n6. THE SAME AT 10 ARCSECONDS (Fable\'s sensitivity check of the 2 arcsecond match, for VSX and ASAS-SN\'s catalogue; step3_others.py get solve3a 10 asassn,vsx)')
    W = periods(f'{name}-r10.0', folder)
    if len(W):
        W = W[W.period > 0]; D = S[S.test_set.isna()]
        def had(O_):
            M = O_.merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id'); return set(M[same_up_to_two(M.period, M.found)].source_id)
        base = had(O); wide = had(pd.concat([O, W], ignore_index=True)); more = wide - base
        own2 = set(D.source_id[same_up_to_two(D.period, D.gaia_period).to_numpy()])
        new_b = len(set(D.source_id) - base - own2); new_w = len(set(D.source_id) - wide - own2)
        print(f'   rows at 10 arcsec: {len(W)}; stars with the found period up to two in some list: at 2 arcsec {len(base)}, adding VSX and ASAS-SN at 10 arcsec {len(wide)} ({len(more)} more)')
        print(f'   new against the lists and DR4: at 2 arcsec {new_b} of {len(D)} ({new_b / len(D):.1%}); with the wider match {new_w} ({new_w / len(D):.1%})')
        print('   the stars gained, nearest matching entry:'); M = W.merge(D[['source_id', 'period', 'g_mag']].rename(columns={'period': 'found'}), on='source_id'); M = M[M.source_id.isin(more) & same_up_to_two(M.period, M.found)]
        print(M.sort_values('sep').drop_duplicates('source_id')[['source_id', 'list', 'name', 'sep', 'period', 'found', 'g_mag']].to_string(index=False))


if __name__ == '__main__':
    if sys.argv[1:] == ['3a-flux']: main('step3f/public.parquet', 'solve3f', 'step3f', [16, 16.5, 17.01])
    else: main()
