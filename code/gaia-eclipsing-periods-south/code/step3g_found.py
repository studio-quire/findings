"""What part 5's table found, for the page (step3_found.py's pattern). Run after step3g_public.py build; the lists' lookups were
job step3g-others (step3_others.py get target --dir step3g, 12-31, before any answer was read):
  python step3g_found.py        -> printed; kept as sky/logs3g/found.txt
1. answers and stars set apart, by part (south, faint north, no position, the brighter north);
2. the odds: how many said 0.9 or more, expected right, by brightness and latitude, at the ratio, over 8 d, readings,
   the search's support (outside the odds);
3. the found period against Gaia's listed one (step2_found.relation);
4. who had them before (VizieR's lists: VSX, ATLAS's variables, ZTF's periodic variables, ASAS-SN's catalogue, Gaia
   DR3's eclipsing binaries), the test stars apart; new against the lists and DR4;
5. a relative look, not a test: where a list naming another survey's own period has one.
Not part of the method or its tests; nothing here goes back into either. Run from the repo root. Rowen (Claude Opus 5.5),
2027-01-01."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
from step2_found import relation, chance_days, same_up_to_two, TOL
from step3_found import sources
from ztf_test import latitude

GB = [0, 17, 18, 19, 19.5, 30]
BB = [0, 10, 30, 91]
pd.set_option('display.width', 250)


def main():
    T = pd.read_parquet('step3g/public.parquet')
    P = pd.read_parquet('step3g/target.parquet', columns=['source_id', 'part']).rename(columns={'part': 'where'})
    T = T.merge(P, on='source_id', how='left')
    T['where'] = T['where'].replace({'north, in reach': 'brighter north', 'bright north': 'brighter north'})
    T['b'] = latitude(T.ra, T.dec)
    T['G'] = pd.cut(T.g_mag, GB, right=False); T['lat'] = pd.cut(T.b.abs(), BB, right=False)
    A = T[T.answer == 'gaia alone'].copy(); s = A.p_two >= .9; S = A[s]

    print('1. ANSWERS:', len(T), 'stars;', T.answer.value_counts().to_dict(), '| set apart:', T.apart.value_counts().to_dict())
    print(T.groupby('where').agg(stars=('source_id', 'size'), answers=('answer', lambda x: int((x == 'gaia alone').sum())),
                                 said_09=('p_two', lambda x: int((x >= .9).sum())), gaia_own=('apart', lambda x: int((x == "Gaia's own period up to two").sum())),
                                 none=('apart', lambda x: int((x == 'no period from the search').sum()))).to_string())
    print('   test stars:', T.test_set.value_counts().to_dict(), '| answered:', A.test_set.value_counts().to_dict(), '| said 0.9 or more:', S.test_set.value_counts().to_dict())
    print('   set apart before by 3a / 3a-flux:', int(T.set_apart_before.notna().sum()), '| of them answered:', int(A.set_apart_before.notna().sum()),
          '| said 0.9 or more:', int(S.set_apart_before.notna().sum()))
    print('   the stars set apart as Gaia\'s own period: p_gaia_period_right mean', round(float(T.p_gaia_period_right.mean()), 3),
          '| quantiles .1 .5 .9', np.round(T.p_gaia_period_right.quantile([.1, .5, .9]).to_numpy(), 3).tolist(),
          '| summed (expected right up to two):', round(float(T.p_gaia_period_right.sum())))

    print('\n2. ODDS: answers', len(A), '| said 0.9 or more', int(s.sum()), f'({s.mean():.1%})', '| mean p_two', round(A.p_two.mean(), 3), '| mean p_right', round(A.p_right.mean(), 3))
    print('   summed p_binary x p_two, all answers:', round(float((A.p_binary * A.p_two).sum())), '| over 0.9:', round(float((S.p_binary * S.p_two).sum())),
          '| summed p_binary x p_right over 0.9:', round(float((S.p_binary * S.p_right).sum())), '| p_binary of the target: mean', round(float(T.p_binary.mean()), 3))
    g = A.groupby(['G', 'lat'], observed=False)
    print('   by G (rows) and |galactic latitude|:')
    print(pd.DataFrame(dict(n=g.size(), mean_p_two=g.p_two.mean().round(3), said_09=g.p_two.apply(lambda x: int((x >= .9).sum())))).to_string())
    for name, by in (('where', A['where']), ('at the ratio', A.at_ratio.astype(bool)), ('period over 8 d', A.period > 8), ('readings under 60', A.n_gaia < 60),
                     ('support (share_half + share_double over 1e-3)', (A.share_half + A.share_double) > 1e-3)):
        v = A.assign(by=by.to_numpy()).groupby('by')
        print(f'   by {name}:', {k: dict(answers=len(x), said_09=int((x.p_two >= .9).sum()), mean_p_two=round(float(x.p_two.mean()), 3)) for k, x in v})
    t = S.assign(ratio=S.at_ratio.astype(bool), long=S.period > 8)
    print('   the top by ratio and over 8 d:', t.groupby(['ratio', 'long']).size().to_dict())
    print('   period, days, all answers: quantiles .1 .5 .9', np.round(np.quantile(A.period, [.1, .5, .9]), 2).tolist(), '| over 0.9:', np.round(np.quantile(S.period, [.1, .5, .9]), 2).tolist(),
          '| under 0.5 d among over 0.9:', int((S.period < .5).sum()), '| near a day among over 0.9:', int(S.near_day.fillna(False).sum()))

    print("\n3. THE FOUND PERIOD AGAINST GAIA'S LISTED ONE (to 0.2%; a day off: a whole number of sidereal days apart at f or 2f)")
    A['rel'] = relation(A.period.to_numpy(), A.gaia_period.to_numpy())
    order = ['own', 'twice', 'half', '2/3', '3/2', 'another n/m', 'a day off', 'none']
    print(pd.DataFrame(dict(all=A.rel.value_counts(), said_09=A[s].rel.value_counts())).reindex(order).fillna(0).astype(int).to_string())
    print('   a day off by chance:', chance_days(A.period.to_numpy(), A.gaia_period.to_numpy()))

    print('\n4. WHO HAD THEM BEFORE (answers said 0.9 or more; a list period agreeing to 0.2%: "the found one"; or its half or double: "up to two")')
    O = sources('target', 'step3g')
    for head, k in (('the stars to solve alone', S.test_set.isna()), ('the test stars among them', S.test_set.notna())):
        D = S[k]; M = O.merge(D[['source_id', 'period']].rename(columns={'period': 'found'}), on='source_id'); r = M.period / M.found
        M['same'] = np.abs(r - 1) < TOL; M['two'] = same_up_to_two(M.period, M.found)
        print(f'  {head}: {len(D)}')
        rows = []
        for src, v in M.groupby('source'):
            q = v.groupby('source_id')[['same', 'two']].any()
            rows.append(dict(source=src, stars_with_a_period=len(q), the_found_one=int(q.same.sum()), up_to_two=int(q.two.sum()), share_up_to_two=round(q.two.mean(), 3)))
        print(pd.DataFrame(rows).set_index('source').to_string() if rows else '    none')
        q = M.groupby('source_id')[['same', 'two']].any(); nobody = ~D.source_id.isin(q.index[q.two])
        own2 = same_up_to_two(D.period, D.gaia_period).to_numpy(); new = nobody & ~own2
        print(f'    any list: a period for {len(q)}, the found one for {int(q.same.sum())}, up to two for {int(q.two.sum())}; nobody had it up to two: {int(nobody.sum())} of {len(D)} ({nobody.mean():.1%});'
              f' no list had any period: {int((~D.source_id.isin(q.index)).sum())}')
        print(f'    of those nobody had, Gaia DR4\'s own period up to two: {int((nobody & own2).sum())}; new against the lists and DR4: {int(new.sum())} of {len(D)} ({new.mean():.1%});'
              f' expected right up to two {float((D[new].p_binary * D[new].p_two).sum()):.0f}, exactly {float((D[new].p_binary * D[new].p_right).sum()):.0f}')
        if head.startswith('the stars'):
            print('    new, by where:', D[new].groupby('where').size().to_dict())

    print("\n5. A RELATIVE LOOK (not a test): answers said 0.9 or more, stars to solve alone, where a list naming another survey's own period has one")
    D = S[S.test_set.isna()]
    for head, J in (("VSX's entries from other surveys, ASAS-SN's left out", O[O.source == 'vsx: another survey']), ("ATLAS's classed entries", O[O.source == 'atlas: a class']),
                    ("ASAS-SN's own (its catalogue and VSX's ASASSN-V entries)", O[O.asassn_own]), ("ZTF's periodic variables", O[O.list == 'ztf'])):
        M = J.merge(D[['source_id', 'period', 'gaia_period', 'where']].rename(columns={'period': 'found'}), on='source_id')
        M['two'] = same_up_to_two(M.period, M.found); M['sides'] = same_up_to_two(M.period, M.gaia_period)
        q = M.groupby('source_id').agg(two=('two', 'any'), sides=('sides', 'any'), where=('where', 'first'))
        if not len(q):
            print(f'   {head}: none'); continue
        print(f'   {head}: {len(q)} stars, the found one up to two {q.two.mean():.1%} | where the list says Gaia\'s listing is wrong ({int((~q.sides).sum())}):'
              f' {q[~q.sides].two.mean():.1%} | by where: ' + ', '.join(f'{w} {v.two.mean():.0%} of {len(v)}' for w, v in q.groupby('where')))


if __name__ == '__main__':
    main()
