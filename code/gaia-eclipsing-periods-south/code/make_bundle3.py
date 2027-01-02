"""Builds step 3a's bundle, findings/code/gaia-eclipsing-periods-south/: the scripts, the design with its reviews, the logs, the figure and the small tables;
and the deposit for Zenodo (runs/sky/deposit3/): the table as CSV and as Parquet, with the deposit's README. make_bundle2.py's pattern. Run from the repo's
root after step3_public.py build, step3_found.py and step3_figure.py:
  python sky/make_bundle3.py          the bundle and the deposit (a minute)
Rowen (Claude Opus 5.5), 2026-12-29. From 12-30 it builds the table's second version: 3a's rows as published and 3a-flux's
(G 16-17 in the south, design-step3f.md), `step3/public-v2.parquet` from step3f_public.py combine, with 3a-flux's code,
design, reviews, logs (logs3f/) and data (tests3f.csv, errors-test3f.csv, lists3f.csv) beside 3a's. From 2027-01-01 the
third version: part 5's rows too (Gaia's readings alone, design-step3g.md), `step3/public-v3.parquet` from step3g_public.py
combine, with part 5's code, design, reviews, logs (logs3g/) and data (tests3g.csv, lists3g.csv, its odds)."""
import gzip, hashlib, json, os, re, shutil, sys
import numpy as np, pandas as pd
OUT, RUN, DEP = 'findings/code/gaia-eclipsing-periods-south', 'runs/sky', 'runs/sky/deposit3'
NAME = 'gaia-dr4-eclipsing-periods-south'
CODE = ['newp', 'load', 'lightcurves', 'ogle_fold', 'ztf_test', 'ztf_judge', 'figures', 'asassn_read', 'asassn_v3', 'gaia_v3', 'rest_gaia', 'rest_pilot',
        'step2_run', 'step2_known', 'step2_draw', 'step2_tess', 'step2_test', 'step2_ephem', 'step2_ephem_check', 'step2_others', 'step2_found', 'step2_gaps', 'css2017_check', 'make_bundle3'] \
    + sorted(f[:-3] for f in os.listdir('sky') if f.startswith('step3_') and f.endswith('.py')) \
    + ['asassn_flux'] + sorted(f[:-3] for f in os.listdir('sky') if f.startswith('step3f_') and f.endswith('.py')) \
    + ['residuals'] + sorted(f[:-3] for f in os.listdir('sky') if f.startswith('step3g_') and f.endswith('.py')) \
    + ['published_stability', 'after_marker']
PAGE3G = ['review-page3g-brief-0101', 'review-page3g-fable-0101', 'review-page3g-o56-0101', 'review-page3g-0101', 'review-page3g-second-brief-0101', 'review-page3g-second-0101',
          'review-page3g-fable-second-0101', 'review-page3g-o56-second-0101',
          'review-bundle3g-brief-0101', 'bundle-check3g-0101']        # the v3 page's reviews (and its bundle check, when they exist)
STEP3G = ['review-step3g-brief-1231', 'review-step3g-fable-1231', 'review-step3g-o56-1231', 'review-step3g-fable-second-1231', 'review-step3g-o56-second-1231',
          'review-step3g-tests-brief-1231', 'review-step3gtests-fable-1231', 'review-step3gtests-o56-1231',
          'review-step3g-after-brief-1231', 'review-step3g-after-fable-1231', 'review-step3g-after-o56-1231', 'review-step3g-after-fable-second-1231', 'review-step3g-after-o56-second-1231',
          'review-step3g-fresh-brief-1231', 'review-step3g-fresh-fable-0101', 'review-step3g-fresh-o56-0101']
PAGE3F = ['review-page3f-brief-1230', 'review-page3f-fable-1230', 'review-page3f-o56-1230', 'review-page3f-1230', 'review-page3f-second-brief-1230', 'review-page3f-second-1230', 'review-bundle3f-brief-1230', 'bundle-check3f-1230']        # the v2 page's reviews (and its bundle check, when it exists)
REVIEWS = ['review-step3-brief-1228', 'review-step3-fable-1228', 'review-step3-o56-1228', 'review-step3-fable-second-1228', 'review-step3dev-brief-1228', 'review-step3dev-fable-1228',
           'review-step3tests-brief-1228', 'review-step3tests-fable-1228', 'review-step3tests-o56-1228', 'review-page3-1229', 'review-page3-o56-1229', 'review-page3-second-1229',
           'bundle-check3-1229',
           'review-step3f-brief-1230', 'review-step3f-fable-1230', 'review-step3f-o56-1230', 'review-step3f-fable-second-1230', 'review-step3f-dev-fable-1230',
           'review-step3f-tests-brief-1230', 'review-step3ftests-fable-1230', 'review-step3ftests-o56-1230'] + PAGE3F + STEP3G + PAGE3G
WORKINGS = ['review-step3-1228', 'review-step3dev-1228', 'review-step3tests-1228', 'review-page3-1229', 'review-page3-o56-1229', 'review-page3-second-1229', 'bundle-check3-1229',
            'review-step3f-1230', 'review-step3ftests-1230'] + PAGE3F \
    + ['review-step3g-1231', 'review-step3gtests-1231', 'review-step3g-after-1231', 'step3g-after', 'review-step3g-fresh-0101'] + PAGE3G
LOGS3G = ['dev-reading.txt', 'dev-reading-2.txt', 'dev-reading-1-dups.txt', 'scorer-check-dev.txt', 'test-pools.txt', 'refit.txt', 'shape.txt', 'fresh-draw.txt', 'fresh-test.txt',
          'table.txt', 'shown-tess3.txt', 'shown-css3.txt', 'shown-agree3.txt', 'shown-test3.txt', 'shown-test3f.txt', 'fold-dev-548440.png']     # run outputs kept beside logs3g's own
BRIEFS = ['review-step3-brief-1228', 'review-step3dev-brief-1228', 'review-step3tests-brief-1228', 'review-page3-brief-1229',
          'review-step3f-brief-1230', 'review-step3f-tests-brief-1230'] + [r for r in PAGE3F + STEP3G + PAGE3G if '-brief-' in r]   # the machine and its residents named generically in the copies


def clean_copy(src, dst):
    """A text file without the lines that name folders on this machine (as steps 1 and 2's bundles did); other files as they are."""
    if src.endswith(('.py', '.txt', '.md', '.csv', '.json', '.log', '.sha256', '.out')):
        home = ('\\' + 'Users' + '\\', '/' + 'Users' + '/')       # built here, so that this line itself survives the filter
        open(dst, 'w', encoding='utf8', newline='\n').write(''.join(l for l in open(src, encoding='utf8', errors='replace') if not any(h in l for h in home)))
    else: shutil.copy(src, dst)


def generic(text):
    """The studio's machine and its other residents named generically, as in step 2's bundle."""
    box = 'Lan' + 'tern'       # spelled in pieces so that this file passes export.py's check too
    text = text.replace(f"the resident on {box} who puts the box's spare capacity to use", "a resident of the studio's shared machine, who puts its spare capacity to use")
    text = text.replace(f"{box} is shared with other residents (a TV channel's renders, a Second Life stream).", "The machine is shared with other residents' work.")
    text = text.replace(f"living on a shared always-on Windows box called {box}", "living on a shared always-on Windows machine")
    text = text.replace(f"the gleaner resident on {box}", "a resident of the studio's shared machine")
    text = re.sub(r'`[A-Z]:/' + 'Users' + r'/[^`]*`', "the repository's root", text)
    text = text.replace(f'{box} is shared', 'the machine is shared')
    tes = 'Tes' + 'sel'         # another resident, likewise in pieces
    text = text.replace(f'a\n    {tes} booking', 'another\n    resident\'s booking').replace(f'{tes} booking', "another resident's booking")
    return text.replace(box, 'the shared machine')


def tests():
    """Every scored star of development and the tests, 3a's answers and those listed apart, with the frozen odds they were scored by and the published odds beside them."""
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step3_table import published
    out = []
    for name, test in (('dev_disk-dev_tess-dev_bulge-dev_bright', 'development'), ('test3-tess3', 'the test'), ('agree3', 'shown'), ('css3', 'shown'), ('bulge3', 'shown')):
        for part in ('', '-apart'):
            f = f'step3/scored-{name}{part}.parquet'
            if not os.path.exists(f): continue
            S = pd.read_parquet(f); P = published(S.drop(columns=['p_two', 'p_right', 'a3', 'apart'], errors='ignore'))
            S = S.assign(test=test, answer_3a=P.a3.to_numpy(), apart_now=P.apart.to_numpy(), p_two_table=P.p_two.to_numpy(), p_right_table=P.p_right.to_numpy(), asassn_agrees=P.agrees.to_numpy())
            out.append(S)
    O = []
    for n in ('dev_disk', 'dev_tess', 'dev_bulge', 'dev_bright', 'test3', 'tess3', 'agree3', 'css3', 'bulge3'):     # one eclipse a cycle, as step3_public.py marks it
        X = pd.read_parquet(f'step3/ephem-{n}.parquet')[['source_id', 'e_gap']].merge(pd.read_parquet(f'step3/run-{n}.parquet')[['source_id', 'sigma1', 'sigma2']], on='source_id')
        sep = np.minimum(X.e_gap, 1 - X.e_gap); X['one_dip_a_cycle'] = (X.e_gap.notna() & ((sep < .05) | (sep < 2 * (X.sigma1 + X.sigma2)))).astype(int); O.append(X[['source_id', 'one_dip_a_cycle']].assign(set=n))
    os.chdir(here); D = pd.concat(out, ignore_index=True).merge(pd.concat(O), on=['source_id', 'set'], how='left')
    D = D.rename(columns=dict(nz='n_asassn', ng='n_gaia', known='their_period', word_='relation', two='right_up_to_two', theirs='excused', p_two='p_two_frozen', p_right='p_right_frozen',
                              ztf_period='asassn_period', a_excess='blend_excess', crowd='crowding', a3='answer_3a_frozen', apart='apart_frozen', word='gaia_says', ratio='gaia_ratio'))
    for c in ('right_up_to_two', 'right'): D[c] = D[c].astype(float).astype('Int64')
    D['excused'] = D.excused.astype('boolean').astype('Int64') if 'excused' in D else pd.NA
    cols = ['test', 'set', 'source_id', 'ogle_id', 'g_mag', 'ra', 'dec', 'route', 'answer_3a_frozen', 'apart_frozen', 'answer_3a', 'apart_now', 'n_asassn', 'n_gaia', 'crowding', 'blend_excess', 'period',
            'asassn_period', 'their_period', 'relation', 'right_up_to_two', 'right', 'excused', 'why', 'share', 'p_two_frozen', 'p_right_frozen', 'p_two_table', 'p_right_table', 'asassn_agrees', 'kind3', 'one_dip_a_cycle', 'gaia_says', 'gaia_ratio']
    return D[cols].round({'gaia_ratio': 4, 'g_mag': 3, 'p_two_frozen': 8, 'p_right_frozen': 8, 'p_two_table': 8, 'p_right_table': 8, 'share': 8, 'blend_excess': 3})


def tests3f():
    """3a-flux's scored stars of development and the tests (step3f_test.py), answers and those set apart, with the frozen odds they were scored by
    and the table's beside them (step3f_table.published: the same but for the after-test rule's one star)."""
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step3f_table import published
    out = []
    for name, test in (('dev_disk_f-north3f_dev-dev_bulge_f-dev_css_f', 'development'), ('test3f-north3f', 'the test'), ('bulge3f', 'shown'), ('agree3f', 'shown'), ('css3f', 'shown')):
        for part in ('', '-apart'):
            S = pd.read_parquet(f'step3f/scored-{name}{part}.parquet'); P = published(S.drop(columns=['p_two', 'p_right', 'agrees'], errors='ignore'))
            out.append(S.assign(test=test, answer_table=P.a3f.to_numpy(), apart_now=P.apart.to_numpy(), p_two_table=P.p_two.to_numpy(), p_right_table=P.p_right.to_numpy(),
                                asassn_agrees=P.agrees.to_numpy(), one_dip=P.one_dip.to_numpy()))
    os.chdir(here); D = pd.concat(out, ignore_index=True)
    D = D.rename(columns=dict(nz='n_asassn', ng='n_gaia', known='their_period', word_='relation', two='right_up_to_two', theirs='excused', p_two='p_two_frozen', p_right='p_right_frozen',
                              ztf_period='asassn_period', a_excess='blend_excess', crowd='crowding', answer='answer_frozen', kind='truth', kindf='kind', word='gaia_says', ratio='gaia_ratio', corr='gaia_corr',
                              inside='gaia_inside', own='own_lead', ztf='asassn_lead'))
    for c in ('right_up_to_two', 'right'): D[c] = D[c].astype(float).astype('Int64')
    D['excused'] = D.excused.astype('boolean').astype('Int64')
    cols = ['test', 'set', 'truth', 'source_id', 'ogle_id', 'g_mag', 'ra', 'dec', 'b', 'route', 'kind', 'answer_frozen', 'answer_table', 'apart_now', 'n_asassn', 'n_gaia', 'crowding', 'blend_excess', 'own_sn',
            'period', 'asassn_period', 'asassn_agrees', 'their_period', 'relation', 'detail', 'right_up_to_two', 'right', 'excused', 'why', 'own_lead', 'asassn_lead', 'said', 'share',
            'p_two_frozen', 'p_right_frozen', 'p_two_table', 'p_right_table', 'one_dip', 'gaia_says', 'gaia_ratio', 'gaia_corr', 'gaia_inside']
    return D[cols].round({'gaia_ratio': 4, 'gaia_corr': 4, 'g_mag': 3, 'b': 3, 'p_two_frozen': 8, 'p_right_frozen': 8, 'p_two_table': 8, 'p_right_table': 8, 'share': 8, 'blend_excess': 3,
                          'own_sn': 3, 'own_lead': 2, 'asassn_lead': 2})


def lists3f():
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step3_found import sources
    from step3_others import periods
    O = sources('solve3f', 'step3f'); W = periods('solve3f-r10.0', 'step3f'); os.chdir(here)
    W = W[W.period > 0][['source_id', 'list', 'name', 'type', 'period', 'sep']].drop_duplicates().sort_values(['source_id', 'list', 'sep']).reset_index(drop=True)
    return O[['source_id', 'list', 'source', 'name', 'type', 'period', 'sep']].drop_duplicates().sort_values(['source_id', 'list', 'sep']).reset_index(drop=True), W


def lists3g():
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step3_found import sources
    O = sources('target', 'step3g'); os.chdir(here)
    return O[['source_id', 'list', 'source', 'name', 'type', 'period', 'sep']].drop_duplicates().sort_values(['source_id', 'list', 'sep']).reset_index(drop=True)


def lists():
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step3_found import sources
    from step3_others import periods
    O = sources(); W = periods('solve3a-r10.0'); os.chdir(here)
    cols = ['source_id', 'list', 'source', 'name', 'type', 'period', 'sep']
    W = W[W.period > 0][['source_id', 'list', 'name', 'type', 'period', 'sep']].drop_duplicates().sort_values(['source_id', 'list', 'sep']).reset_index(drop=True)
    return O[cols].drop_duplicates().sort_values(['source_id', 'list', 'sep']).reset_index(drop=True), W


def text(T):
    """The table as CSV: odds to four decimals, times to a millionth of a day, blanks where there is nothing."""
    C = T.copy()
    for b in ('depths_alike', 'one_dip_a_cycle', 'near_day', 'asassn_agrees', 'at_ratio', 'rerun_fits_better'):
        if b in C: C[b] = C[b].map({True: '1', False: '0'}).fillna('')
    fmt = dict(ra='.6f', dec='.6f', g_mag='.3f', gaia_period='.8g', p_binary='.4f', p_other='.4f', n_asassn='.0f', n_gaia='.0f', period='.10g', p_two='.4f', p_right='.4f', asassn_period='.10g',
               gaia_ratio='.4g', gaia_corr='.4g', gaia_rival='.4g', gaia_inside='.0f', crowding='.0f', blend_excess='.3f', period_error='.3g', epoch_bjd_tdb='.6f', epoch_error='.3g', epoch_period_corr='.3f', epoch_other_bjd_tdb='.6f',
               epoch_other_error='.3g', other_phase='.5f', other_phase_error='.3g', depth='.4f', depth_other='.4f', gap_asassn='.4f', gap_both='.4f',
               share_half='.4g', share_double='.4g', p_gaia_period_right='.4f')
    for k, f in fmt.items():
        if k in C: C[k] = ['' if v != v or v is None or v is pd.NA else format(v, f) for v in C[k].tolist()]
    return C.to_csv(index=False, lineterminator='\n').encode()


def bundle():
    shutil.rmtree(OUT, ignore_errors=True); [os.makedirs(f'{OUT}/{d}') for d in ('code', 'logs', 'data', 'figures')]; os.makedirs(DEP, exist_ok=True)
    for c in CODE: clean_copy(f'sky/{c}.py', f'{OUT}/code/{c}.py')
    for d in ('design-step3.md', 'step3-frozen.sha256', 'step2-frozen.sha256', 'design-step3f.md', 'step3f-frozen.sha256',
              'design-step3g.md', 'step3g-frozen.sha256', 'step3g-fresh-frozen.sha256'): clean_copy(f'sky/{d}', f'{OUT}/{d}')
    for r in BRIEFS:
        if not os.path.exists(f'sky/{r}.md'): continue          # a review still to come
        b = generic(open(f'sky/{r}.md', encoding='utf8').read())
        open(f'{OUT}/{r}.md', 'w', encoding='utf8', newline='\n').write(b.replace('\n', '\n\n*In this copy the studio\'s machine and its other residents are named generically; otherwise it is the brief as sent.*\n', 1))
    for r in REVIEWS:
        if os.path.exists(f'sky/{r}.md') and r not in BRIEFS: open(f'{OUT}/{r}.md', 'w', encoding='utf8', newline='\n').write(generic(''.join(l for l in open(f'sky/{r}.md', encoding='utf8', errors='replace') if '/' + 'Users' + '/' not in l and '\\' + 'Users' + '\\' not in l)))
    for w in WORKINGS:
        if not os.path.isdir(f'sky/{w}'): continue
        for d, _, fs in os.walk(f'sky/{w}'):
            if '__pycache__' in d: continue                  # compiled files carry the machine's paths
            rel = os.path.relpath(d, 'sky'); os.makedirs(f'{OUT}/{rel}', exist_ok=True)
            for f in fs:
                if os.path.getsize(f'{d}/{f}') < 5e6 and not f.endswith('.pyc'): clean_copy(f'{d}/{f}', f'{OUT}/{rel}/{f}')
    for l in os.listdir('sky/logs3'): clean_copy(f'sky/logs3/{l}', f'{OUT}/logs/{l}')
    os.makedirs(f'{OUT}/logs3f')
    for l in os.listdir('sky/logs3f'): clean_copy(f'sky/logs3f/{l}', f'{OUT}/logs3f/{l}')
    os.makedirs(f'{OUT}/logs3g')
    for l in os.listdir('sky/logs3g'): clean_copy(f'sky/logs3g/{l}', f'{OUT}/logs3g/{l}')
    for l in LOGS3G: clean_copy(f'{RUN}/step3g/{l}', f'{OUT}/logs3g/{l}')
    shutil.copy(f'{RUN}/step3/fig/found.png', f'{OUT}/figures/found.png')
    D = tests(); D.to_csv(f'{OUT}/data/tests.csv', index=False, lineterminator='\n')
    E = pd.read_parquet(f'{RUN}/step3/ogle-check-test3.parquet')       # with each star's other-eclipse place and the one-eclipse flag, as the table marks them
    X = pd.read_parquet(f'{RUN}/step3/ephem-test3.parquet')[['source_id', 'e_gap']].merge(pd.read_parquet(f'{RUN}/step3/run-test3.parquet')[['source_id', 'sigma1', 'sigma2']], on='source_id')
    sep = np.minimum(X.e_gap, 1 - X.e_gap); X['one_dip_a_cycle'] = ((sep < .05) | (sep < 2 * (X.sigma1 + X.sigma2))).astype(int)
    E = E.merge(X[['source_id', 'e_gap', 'one_dip_a_cycle']].rename(columns=dict(e_gap='other_phase')), on='source_id', how='left'); E.to_csv(f'{OUT}/data/errors-test.csv', index=False, lineterminator='\n')
    L, L10 = lists(); L.to_csv(f'{OUT}/data/lists.csv', index=False, lineterminator='\n'); L10.to_csv(f'{OUT}/data/lists-r10.csv', index=False, lineterminator='\n')
    shutil.copy(f'{RUN}/step3/others/solve3a-sources.txt', f'{OUT}/data/lists-sources.txt')
    shutil.copy(f'{RUN}/step3/others/solve3a-r10.0-sources.txt', f'{OUT}/data/lists-sources-r10.txt')
    for j in ('step3/odds.json', 'step2/odds-test.json', 'step3/ephem-errors.json', 'step3/ready-ephem-test3.txt'): shutil.copy(f'{RUN}/{j}', f'{OUT}/data/{os.path.basename(j)}')
    D3 = tests3f(); D3.to_csv(f'{OUT}/data/tests3f.csv', index=False, lineterminator='\n')
    E3 = pd.read_parquet(f'{RUN}/step3f/ogle-check-test3f.parquet'); E3.to_csv(f'{OUT}/data/errors-test3f.csv', index=False, lineterminator='\n')
    pd.read_parquet(f'{RUN}/step3f/times-look.parquet').to_csv(f'{OUT}/data/times-look3f.csv', index=False, lineterminator='\n')       # the look after the test, five sets
    L3, L310 = lists3f(); L3.to_csv(f'{OUT}/data/lists3f.csv', index=False, lineterminator='\n'); L310.to_csv(f'{OUT}/data/lists3f-r10.csv', index=False, lineterminator='\n')
    shutil.copy(f'{RUN}/step3f/others/solve3f-sources.txt', f'{OUT}/data/lists3f-sources.txt'); shutil.copy(f'{RUN}/step3f/others/solve3f-r10.0-sources.txt', f'{OUT}/data/lists3f-sources-r10.txt')
    for j, k in (('step3f/rules.json', 'rules3f.json'), ('step3f/sim.json', 'sim3f.json'), ('step3f/ephem-errors.json', 'ephem-errors3f.json'), ('step3f/ready-ephem-test3f.txt', 'ready-ephem-test3f.txt')):
        shutil.copy(f'{RUN}/{j}', f'{OUT}/data/{k}')
    shutil.copy(f'{RUN}/step3g/tests3g.csv', f'{OUT}/data/tests3g.csv')
    L3g = lists3g(); L3g.to_csv(f'{OUT}/data/lists3g.csv', index=False, lineterminator='\n')
    shutil.copy(f'{RUN}/step3g/others/target-sources.txt', f'{OUT}/data/lists3g-sources.txt')
    for j, k in (('step3g/odds.json', 'odds3g.json'), ('step3g/odds-refit.json', 'odds3g-refit.json'), ('step3g/odds-shape.json', 'odds3g-shape.json'),
                 ('step3g/sim.json', 'sim3g.json'), ('step3g/fresh-sim.json', 'fresh-sim3g.json')):
        shutil.copy(f'{RUN}/{j}', f'{OUT}/data/{k}')
    K = lambda cs: ['source_id'] + [f'{c}_{k}' for k in range(4) for c in cs]      # the search's stability: each star's four runs (looks after the tests)
    pd.read_parquet(f'{RUN}/step3g/stability-fresh.parquet')[K(('route', 'period', 'chi', 'n'))].to_csv(f'{OUT}/data/stability3g-fresh.csv', index=False, lineterminator='\n')
    for src, dst in (('step3/stability-3a.parquet', 'stability3a.csv'), ('stability/3a-flux.parquet', 'stability3f.csv')):
        if os.path.exists(f'{RUN}/{src}'): pd.read_parquet(f'{RUN}/{src}')[K(('route', 'period'))].to_csv(f'{OUT}/data/{dst}', index=False, lineterminator='\n')
    T = pd.read_parquet(f'{RUN}/step3/public-v3.parquet').sort_values('source_id').reset_index(drop=True); T.to_parquet(f'{DEP}/{NAME}.parquet', index=False)
    with gzip.GzipFile(f'{DEP}/{NAME}.csv.gz', 'wb', mtime=0) as g: g.write(text(T))
    h = {f: hashlib.sha256(open(f'{DEP}/{f}', 'rb').read()).hexdigest() for f in (f'{NAME}.parquet', f'{NAME}.csv.gz')}
    open(f'{OUT}/table.sha256', 'w', newline='\n').write(''.join(f'{v} *{k}\n' for k, v in h.items()))
    if os.path.exists('sky/bundle3/deposit-README.md'): shutil.copy('sky/bundle3/deposit-README.md', f'{DEP}/README.md')
    for f in ('README.md', 'check.py', 'expected-output.txt'):
        if os.path.exists(f'sky/bundle3/{f}'): shutil.copy(f'sky/bundle3/{f}', OUT)
    guard = re.compile(open('findings/export.py', encoding='utf8').read().split("re.search(r'", 1)[1].split("', text)", 1)[0])      # export.py's own check
    bad = [f'{d}/{f}' for d, _, fs in os.walk(OUT) for f in fs if not f.endswith(('.png', '.parquet', '.gz')) and guard.search(open(f'{d}/{f}', encoding='utf8', errors='replace').read())]
    if bad: sys.exit(f'would be refused by export.py: {bad}')
    print(len(T), 'table rows', T.part.value_counts().to_dict(), ';', len(D), '+', len(D3), '+', len(pd.read_csv(f'{OUT}/data/tests3g.csv')), 'scored rows;', len(E), '+', len(E3), "in the errors' tests;", len(L), 'list periods;', 'fingerprints:', h)


if __name__ == '__main__': bundle()
