"""The odds taken from the test stars, as the design says after a failure (design-step2.md, "The test"; the first test failed 15:01 on the joint route's thirds, logs2/test-test.txt).
`step2_run.py fit`'s procedure, unchanged but for the stars: the 1,497 test stars instead of the 600 development ones (OGLE's word as the truth, its mistakes included, the same inputs, prior and caps).
Fixed and committed before the second and third tests were scored, so they show these odds as well as the frozen ones: shown, not judged (the judged scores stay the frozen odds').
  python step2_refit.py fit     step2/odds-test.json; its hash goes into step2-refit.sha256
  python step2_refit.py show    for each later test already scored (scored-outside-tess-css, scored-agree): the test's own verdict and tables with these odds; writes logs2/refit-NAME.txt
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import io, json, os, sys
from contextlib import redirect_stdout
import numpy as np, pandas as pd
from step2_run import BRIGHT, features, features1, fitted, odds
from step2_known import rel
HERE = os.path.dirname(os.path.abspath(__file__))

if sys.argv[1] == 'fit':
    D = pd.read_parquet('step2/run-test.parquet').merge(pd.read_parquet('step2/test.parquet')[['source_id', 'ogle_period', 'ogle_id', 'g_mag']], on='source_id'); D = D[D.route.isin(['witness', 'joint']) & (D.g_mag >= BRIGHT)]
    r = np.array([rel(1 / p, o) for p, o in zip(D.period, D.ogle_period)]); two, one = np.isin(r, ['1/1', '1/2', '2/1']), r == '1/1'; j = (D.route == 'joint').to_numpy()
    O = dict(joint=fitted(features(D[j]), two[j].astype(float), 2.).tolist(), share=fitted(features1(D[two]), one[two].astype(float), 2.).tolist(), n_joint=int(j.sum()), n_two=int(two.sum()))
    json.dump(O, open('step2/odds-test.json', 'w'), indent=1); F = json.load(open('step2/odds.json'))
    for k in ('joint', 'share'): print(k, ' frozen', np.round(F[k], 3).tolist(), ' from the test stars', np.round(O[k], 3).tolist())
    print('stars:', O['n_joint'], 'joint,', O['n_two'], 'right up to two (the frozen fit had', F['n_joint'], 'and', F['n_two'], ')')
    sys.exit()

import step2_test as S
O = json.load(open('step2/odds-test.json'))
for names in (('outside', 'tess', 'css'), ('agree',)):
    f = f"step2/scored-{'-'.join(names)}.parquet"
    if not os.path.exists(f): print(*names, ': not scored yet'); continue
    D = pd.read_parquet(f); D['p_two'], D['p_right'] = odds(D, O); C = D[~D.theirs]; ogle = set(names) <= {'known', 'test', 'agree'}; b = io.StringIO()
    with redirect_stdout(b):
        print(f'{" ".join(names)}, with the odds taken from the test stars (step2/odds-test.json; shown, not judged; the judged score is logs2/test-{names[0]}.txt)'); S.verdict(C, D, names[0], False, ogle)
        g = dict(n=('two', 'size'), said=('p_two', 'mean'), two=('two', 'mean'), said_right=('p_right', 'mean'), right=('right', 'mean'))
        for t, k in (('period found', [pd.cut(C.period, [0, .5, 1, 2, 5, 10, 20, 60, 100]), 'route']), ('G', pd.cut(C.g_mag, [12.5, 14, 15, 16, 17, 18, 19, 19.6], right=False)), ('set', ['set', 'route'])): print(f'\nshown: by {t}\n' + C.groupby(k, observed=True).agg(**g).round(3).to_string())
    print(b.getvalue()); open(f'{HERE}/logs2/refit-{names[0]}.txt', 'w', encoding='utf-8', newline='\n').write(b.getvalue())
