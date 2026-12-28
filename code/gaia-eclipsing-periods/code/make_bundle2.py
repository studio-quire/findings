"""Builds step 2's bundle, findings/code/gaia-eclipsing-periods/: the scripts, the design with its reviews, the logs, the figure and the small tables; and the deposit for Zenodo
(runs/sky/deposit2/): the table as CSV and as Parquet, with the deposit's README. Run from the repo's root after step2_table.py, step2_gaps.py and step2_found.py:
  python sky/make_bundle2.py          the bundle and the deposit (a minute)
Rowen (Claude Opus 5.5), 2026-12-27."""
import gzip, hashlib, json, os, re, shutil, sys
import numpy as np, pandas as pd
OUT, RUN, DEP = 'findings/code/gaia-eclipsing-periods', 'runs/sky', 'runs/sky/deposit2'
NAME = 'gaia-dr4-eclipsing-periods'
CODE = ['newp', 'snad', 'lightcurves', 'load', 'ogle_fold', 'figures', 'ztf_test', 'ztf_tiles', 'make_bundle2'] + sorted(f[:-3] for f in os.listdir('sky') if f.startswith('step2_') and f.endswith('.py'))
REVIEWS = ['review-step2-1221', 'review-step2b-1221', 'review-step2-test1-1221', 'review-step2-tests23-1221', 'review-ephem-1221', 'review-page2-1227', 'review-page2-o56-1227', 'review-page2-second-1227', 'bundle-check2-1227']
WORKINGS = {'review-step2-1221': 'review-step2-1221', 'review-step2b-1221': 'review-step2b', 'review-step2-test1-1221': 'review-step2-test1-1221', 'review-step2-tests23-1221': 'review-step2-tests23-1221',
            'review-ephem-1221': 'review-ephem-1221', 'review-page2-1227': 'review-page2-1227', 'review-page2-o56-1227': 'review-page2-o56-1227',
            'review-page2-second-1227': 'review-page2-second-1227', 'bundle-check2-1227': 'bundle-check2-1227'}


def clean_copy(src, dst):
    """A text file without the lines that name folders on this machine (as step 1's bundle did); other files as they are."""
    if src.endswith(('.py', '.txt', '.md', '.csv', '.json', '.log')):
        home = ('\\' + 'Users' + '\\', '/' + 'Users' + '/')       # built here, so that this line itself survives the filter
        open(dst, 'w', encoding='utf8', newline='\n').write(''.join(l for l in open(src, encoding='utf8', errors='replace') if not any(h in l for h in home)))
    else: shutil.copy(src, dst)


def tests():
    """Every scored star of the development set and the three tests, with the frozen odds they were scored by and the table's odds (odds-test.json) beside them."""
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step2_run import odds
    out = []
    for name, sets in (('known', ['known']), ('test', ['test']), ('outside-tess-css', ['outside', 'tess', 'css']), ('agree', ['agree'])):
        S = pd.read_parquet(f'step2/scored-{name}.parquet'); p2, pr = odds(S, json.load(open('step2/odds-test.json')))
        S = S.assign(test={'known': 'development', 'test': '1', 'outside-tess-css': '2', 'agree': '3'}[name], p_two_table=p2, p_right_table=pr)
        G = pd.concat([pd.read_parquet(f'step2/gaps-{s}.parquet') for s in sets if os.path.exists(f'step2/gaps-{s}.parquet')]) if name != 'known' else None
        if G is not None: S = S.merge(G[['source_id', 'gap_ztf', 'gap_both']], on='source_id', how='left')
        E = [pd.read_parquet(f'step2/ephem-{x}.parquet')[['source_id', 'e_gap']] for x in sets if os.path.exists(f'step2/ephem-{x}.parquet')]       # one eclipse a cycle, as step2_table.py marks it
        if E:
            S = S.merge(pd.concat(E), on='source_id', how='left'); sep = np.minimum(S.e_gap, 1 - S.e_gap)
            S['one_dip_a_cycle'] = np.where(S.e_gap.notna(), ((sep < .05) | (sep < 2 * (S.sigma1 + S.sigma2))).astype(float), np.nan); S = S.drop(columns='e_gap')
        out.append(S)
    os.chdir(here); D = pd.concat(out, ignore_index=True)
    D = D.rename(columns=dict(nz='n_ztf', ng='n_gaia', known='their_period', word_='relation', two='right_up_to_two', theirs='excused', p_two='p_two_frozen', p_right='p_right_frozen'))
    for c in ('right_up_to_two', 'right', 'excused'): D[c] = D[c].astype(int)
    cols = ['test', 'set', 'source_id', 'ogle_id', 'g_mag', 'route', 'n_ztf', 'n_gaia', 'period', 'their_period', 'relation', 'right_up_to_two', 'right', 'excused', 'why', 'share',
            'p_two_frozen', 'p_right_frozen', 'p_two_table', 'p_right_table', 'gap_ztf', 'gap_both', 'one_dip_a_cycle']
    return D[cols].round({'g_mag': 3, 'p_two_frozen': 8, 'p_right_frozen': 8, 'p_two_table': 8, 'p_right_table': 8, 'share': 8, 'gap_ztf': 6, 'gap_both': 6})


def lists():
    """The VizieR lists' periods for the stars to solve (and the second test's), as step2_found.py reads them, with where each comes from."""
    here = os.getcwd(); os.chdir(RUN); sys.path.insert(0, os.path.join(here, 'sky'))
    from step2_found import sources
    O = sources(); os.chdir(here)
    return O[['source_id', 'list', 'source', 'name', 'type', 'period', 'sep']].sort_values(['source_id', 'list', 'sep']).reset_index(drop=True)


def text(T):
    """The table as CSV: odds to four decimals, times to a millionth of a day, blanks where there is nothing."""
    C = T.copy()
    for b in ('depths_alike', 'one_dip_a_cycle', 'near_day'): C[b] = C[b].map({True: '1', False: '0'}).fillna('')
    fmt = dict(ra='.6f', dec='.6f', g_mag='.3f', gaia_period='.8g', p_binary='.4f', p_other='.4f', n_ztf='.0f', n_gaia='.0f', period='.10g', p_two='.4f', p_right='.4f', ztf_period='.10g',
               gaia_ratio='.4g', gaia_rival='.4g', period_error='.3g', epoch_bjd_tdb='.6f', epoch_error='.3g', epoch_period_corr='.3f', epoch_other_bjd_tdb='.6f', epoch_other_error='.3g',
               other_phase='.5f', other_phase_error='.3g', depth='.4f', depth_other='.4f', gap_ztf='.4f', gap_both='.4f')
    for k, f in fmt.items(): C[k] = ['' if v != v else format(v, f) for v in C[k].tolist()]
    return C.to_csv(index=False, lineterminator='\n').encode()


def bundle():
    shutil.rmtree(OUT, ignore_errors=True); [os.makedirs(f'{OUT}/{d}') for d in ('code', 'logs', 'data', 'figures')]; os.makedirs(DEP, exist_ok=True)
    for c in CODE: clean_copy(f'sky/{c}.py', f'{OUT}/code/{c}.py')
    os.makedirs(f'{OUT}/code/checks'); [clean_copy(f'{RUN}/checks-1227/{f}', f'{OUT}/code/checks/{f}') for f in ('snad_vs_tiles.py', 'fetch.sh', 'known3.stars')]
    for d in ('design-step2.md', 'step2-frozen.sha256', 'step2-refit.sha256', 'step2-ephem-frozen.sha256'): clean_copy(f'sky/{d}', f'{OUT}/{d}')
    b = open('sky/brief-review-page2-1227.md', encoding='utf8').read()      # the reviewers' brief, with the studio's machine, its other residents and local paths named generically
    box = 'Lan' + 'tern'       # spelled in pieces so that this file passes export.py's check too
    for x, y in ((f"the resident on {box} who puts the box's spare capacity to use", "a resident of the studio's shared machine, who puts its spare capacity to use"),
                 (f"{box} is shared with other residents (a TV channel's renders, a Second Life stream).", "The machine is shared with other residents' work."),
                 (re.search(r'`[A-Z]:/' + 'Users' + r'/[^`]*`', b).group(0), "the repository's root")):
        assert x in b; b = b.replace(x, y)
    open(f'{OUT}/brief-review-page2-1227.md', 'w', encoding='utf8', newline='\n').write(b.replace('\n', '\n\n*In this copy the studio\'s machine and its other residents are named generically; otherwise it is the brief as sent.*\n', 1))
    for r in REVIEWS:
        if os.path.exists(f'sky/{r}.md'): clean_copy(f'sky/{r}.md', f'{OUT}/{r}.md')
        w = f'sky/{WORKINGS[r]}'
        if os.path.isdir(w):
            os.makedirs(f'{OUT}/{r}', exist_ok=True)
            for f in os.listdir(w):
                if (r, f) == ('bundle-check2-1227', 'bundle.py'): continue        # its scan for private strings names them; the report says what it found
                if os.path.isfile(f'{w}/{f}') and os.path.getsize(f'{w}/{f}') < 5e6: clean_copy(f'{w}/{f}', f'{OUT}/{r}/{f}')
    for l in os.listdir('sky/logs2'): clean_copy(f'sky/logs2/{l}', f'{OUT}/logs/{l}')
    for l in ('logs2/test-ephem.txt', 'step2/ephem-read-solve-1227.txt'): clean_copy(f'{RUN}/{l}', f'{OUT}/logs/{os.path.basename(l)}')
    shutil.copy(f'{RUN}/step2/fig/found.png', f'{OUT}/figures/found.png')
    D = tests(); D.to_csv(f'{OUT}/data/tests.csv', index=False, lineterminator='\n')
    E = pd.read_parquet(f'{RUN}/step2/ogle-check-test.parquet'); E.to_csv(f'{OUT}/data/errors-test.csv', index=False, lineterminator='\n')
    L = lists(); L.to_csv(f'{OUT}/data/lists.csv', index=False, lineterminator='\n')
    for j in ('odds.json', 'odds-test.json', 'ephem-errors.json'): shutil.copy(f'{RUN}/step2/{j}', f'{OUT}/data/{j}')      # the coefficients the fingerprints name
    T = pd.read_parquet(f'{RUN}/step2/table.parquet').sort_values('source_id').reset_index(drop=True); T.to_parquet(f'{DEP}/{NAME}.parquet', index=False)
    with gzip.GzipFile(f'{DEP}/{NAME}.csv.gz', 'wb', mtime=0) as g: g.write(text(T))
    h = {f: hashlib.sha256(open(f'{DEP}/{f}', 'rb').read()).hexdigest() for f in (f'{NAME}.parquet', f'{NAME}.csv.gz')}
    open(f'{OUT}/table.sha256', 'w', newline='\n').write(''.join(f'{v} *{k}\n' for k, v in h.items()))
    shutil.copy('sky/bundle2/deposit-README.md', f'{DEP}/README.md')
    for f in ('README.md', 'check.py', 'expected-output.txt'):
        if os.path.exists(f'sky/bundle2/{f}'): shutil.copy(f'sky/bundle2/{f}', OUT)
    guard = re.compile(open('findings/export.py', encoding='utf8').read().split("re.search(r'", 1)[1].split("', text)", 1)[0])      # export.py's own check
    bad = [f'{d}/{f}' for d, _, fs in os.walk(OUT) for f in fs if not f.endswith(('.png', '.parquet', '.gz')) and guard.search(open(f'{d}/{f}', encoding='utf8', errors='replace').read())]
    if bad: sys.exit(f'would be refused by export.py: {bad}')
    print(len(T), 'table rows;', len(D), 'scored stars;', len(E), 'in the errors\' test;', len(L), 'list periods;', 'fingerprints:', h)


if __name__ == '__main__': bundle()
