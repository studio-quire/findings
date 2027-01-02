"""Part 5's rows of step 3's public table (design-step3g.md; step3f_public.py is the pattern), and the table's third version.
Part 5 answers from Gaia's readings alone for the 11,409 stars of the rest that 3a and 3a-flux gave no period
(step3g_table.py solve -> step3g/table.parquet): the shape refit's odds, which held on the fresh stars (01-01 12:35).
- `answer` is 'gaia alone' for an answer, 'set apart' otherwise; `apart` says why: Gaia's own period up to two (then
  `p_gaia_period_right`, the chance Gaia DR4's listed period is right up to two after all, shown at the tests and never
  judged), or no period from the search.
- `share_half`, `share_double`: the search's share of its weight at half and at twice the period given. Measured, not in
  the odds; the page prints what was found with and without them (both reviews of the fresh test, 01-01).
- `at_ratio`: the answer stands at 2/3, 1/3 or 4/3 of Gaia's listed period (a term of the odds).
- `runs_same`, `runs_two`: of three reruns of the search with 1e-7 mag of noise on the star's Gaia readings, how many gave
  the table's period (to 0.1%) and how many gave it up to two (step3g_stable_column.py; a look after the fresh test: the
  search isn't a function of its readings for many of these stars, Fable's page review, 01-01); `rerun_fits_better`: the
  best fit of the four runs is a rerun's, at another answer, by over 3 in chi-squared (Opus 5.6's second look, B1).
- No eclipse times or period errors: Gaia's readings alone pin a minimum to a few percent of a cycle at best (design).
- The 714 stars that 3a or 3a-flux set apart get part 5's row instead of their earlier one; `set_apart_before` keeps
  why ('3a: ...' or '3a-flux: ...'), and `n_asassn`, `blend_excess` and `crowding` are carried from the earlier row (the
  rest of it was empty: the earlier parts gave set-apart stars no period). Their earlier rows are in the second version.
- `test_set`: 'pool_edge' for the 365 stars of THE TEST's edge pool (OGLE lists them; their answers were scored against
  OGLE's period, and the shape refit was fitted with them), and 'tess3', 'css3' or 'agree3' for the 17 drawn into step
  3's sets with another survey's period (their Gaia-alone answers were shown beside it at part 5's test).
  python step3g_public.py build [--provisional]   -> step3g/public.parquet, and a count (provisional: the stability
                                   columns left empty, before their job is through)
  python step3g_public.py combine  -> step3/public-v3.parquet: the second version's other rows as published, then these
Run from the repo root. Rowen (Claude Opus 5.5), 2027-01-01."""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
import step3g_odds as Q

NEW = ['share_half', 'share_double', 'at_ratio', 'runs_same', 'runs_two', 'rerun_fits_better', 'p_gaia_period_right', 'set_apart_before']
COUNTS = ('runs_same', 'runs_two')
CARRIED = ['n_asassn', 'blend_excess', 'crowding']


def build():
    T = pd.read_parquet('step3g/table.parquet')
    C = pd.read_parquet('table-public.parquet', columns=['source_id', 'p_binary'])
    V = pd.read_parquet('step3/public-v2.parquet')
    D = T[['source_id', 'ra', 'dec', 'g_mag', 'dr4', 'p_other']].rename(columns={'dr4': 'gaia_period'}).merge(C, on='source_id', how='left')
    a = T.answer.to_numpy()
    D['answer'] = np.where(a, 'gaia alone', 'set apart')
    D['apart'] = T.apart.replace({'': np.nan, "DR4's own period up to two": "Gaia's own period up to two"}).to_numpy()
    for c in ('period', 'p_two', 'p_right'):
        D[c] = np.where(a, T[c], np.nan)
    D['n_gaia'] = T.ng.to_numpy(float)
    D['near_day'] = pd.array(np.where(a, np.any([np.abs(T.period / d - 1) < .003 for d in (1, 2, 3)], axis=0), pd.NA), dtype='boolean')
    D['share_half'] = np.where(a, T.half, np.nan); D['share_double'] = np.where(a, T.double, np.nan)
    D['at_ratio'] = pd.array(np.where(a, Q.at_ratio(T), pd.NA), dtype='boolean')
    if '--provisional' in sys.argv:         # before the stability job is through: the columns empty, for counts only
        print('PROVISIONAL: runs_same and runs_two left empty')
        for c in COUNTS:
            D[c] = pd.array([pd.NA] * len(D), dtype='Int8')
        D['rerun_fits_better'] = pd.array([pd.NA] * len(D), dtype='boolean')
    else:
        R = pd.read_parquet('step3g/stable-column.parquet').set_index('source_id')
        assert set(R.index) == set(T.source_id[a]), 'the stability columns must cover every answer and nothing else'
        for c in COUNTS:
            D[c] = pd.array(T.source_id.map(R[c]).to_numpy(), dtype='Int8')
        D['rerun_fits_better'] = pd.array(T.source_id.map(R['rerun_fits_better']).to_numpy(), dtype='boolean')
    D['p_gaia_period_right'] = np.where(T.dr4same, T.p_dr4_right, np.nan)
    before = V[V.source_id.isin(set(T.source_id))].set_index('source_id')
    assert (before.answer == 'set apart').all() and len(before) == 714, (before.answer.value_counts(), len(before))
    D['set_apart_before'] = D.source_id.map(before.part + ': ' + before.apart)
    for c in CARRIED:                     # what the earlier parts measured of the 714, as the second version has it
        D[c] = D.source_id.map(before[c])
    marks = {}            # the first set a star is in, in step3_public.py's order (a star can be in tess3 and css3)
    for n, f in (('tess3', 'step3/tess3.ids'), ('css3', 'step3/css3.ids'), ('agree3', 'step3/agree3.ids'), ('pool_edge', 'step3g/pool_edge.ids')):
        for l in open(f):
            if l.strip():
                assert n != 'pool_edge' or int(l) not in marks, f"{l.strip()}: an edge pool star in another test set"
                marks.setdefault(int(l), n)
    D['test_set'] = D.source_id.map(marks)
    old = D.source_id.map(before.test_set)
    assert (old.isna() | (old == D.test_set)).all(), "the second version marks a star otherwise"
    D['part'] = 'gaia alone'
    D.to_parquet('step3g/public.parquet', index=False)
    print('step3g/public.parquet:', len(D), 'stars;', D.answer.value_counts().to_dict(), '; apart', D.apart.value_counts().to_dict())
    print('  said 0.9 or more', int((D.p_two >= .9).sum()), '; set apart before', int(D.set_apart_before.notna().sum()),
          '; test_set', D.test_set.value_counts().to_dict())
    return D


def combine():
    """The second version's rows as published, less the 714 set apart that part 5 answers, then part 5's; every column of
    the second version kept in its place, the new ones after."""
    V = pd.read_parquet('step3/public-v2.parquet'); B = pd.read_parquet('step3g/public.parquet')
    keep = V[~V.source_id.isin(set(B.source_id))].copy()
    assert len(keep) == len(V) - 714 and keep.answer.isin(['witness', 'joint']).all()
    cols = list(V.columns) + NEW
    for c in NEW:
        keep[c] = pd.NA if c in ('at_ratio', 'rerun_fits_better') + COUNTS else (None if c == 'set_apart_before' else np.nan)
    for c in cols:
        if c not in B:
            B[c] = np.nan
    D = pd.concat([keep[cols], B[cols]], ignore_index=True)
    for c in ('asassn_agrees', 'depths_alike', 'one_dip_a_cycle', 'near_day', 'at_ratio', 'rerun_fits_better'):
        D[c] = D[c].astype('boolean')
    for c in COUNTS:
        D[c] = D[c].astype('Int8')
    same = D[D.part.isin(['3a', '3a-flux'])][list(V.columns)].reset_index(drop=True)
    pd.testing.assert_frame_equal(same, keep[list(V.columns)].reset_index(drop=True), check_dtype=False)
    assert not D.source_id.duplicated().any() and len(D) == 14955, len(D)
    D.to_parquet('step3/public-v3.parquet', index=False)
    print('step3/public-v3.parquet:', len(D), 'stars;', D.groupby('part').answer.value_counts().unstack(fill_value=0).to_dict('index'),
          "| the second version's answered rows as published")
    return D


if __name__ == '__main__':
    {'build': build, 'combine': combine}[sys.argv[1]]()
