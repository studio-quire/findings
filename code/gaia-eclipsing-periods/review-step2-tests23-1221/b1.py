"""Recompute the numbers in design-step2.md's second/third test sections from the scored parquets. Fable 5.2, 12-21."""
import json, numpy as np, pandas as pd
from step2_run import odds
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
def thirds(C):
    j = C[C.route == 'joint']; return pd.qcut(j.p_two.rank(method='first'), 3, labels=False)
def se(v, q): return np.sqrt(np.sum(v[q] * (1 - v[q]))) / len(v)
O = json.load(open('step2/odds-test.json'))
for name in ('outside-tess-css', 'agree'):
    D = pd.read_parquet(f'step2/scored-{name}.parquet'); print('=====', name, len(D)); print(D.columns.tolist())
    print(pd.crosstab(D.set, D.route)); print('excused', D[D.theirs].groupby(['route', 'why']).size().to_dict(), 'not two', int((~D.two).sum()), (~D.two).groupby(D.route).sum().to_dict())
    for lab, od in (('frozen', None), ('test-stars', O)):
        E = D.copy()
        if od: E['p_two'], E['p_right'] = odds(E, od)
        C = E[~E.theirs]; w = C[C.route == 'witness']; rw = E[E.route == 'witness']; j = C[C.route == 'joint'].copy(); j['t'] = thirds(C)
        print(lab, 'witness', len(w), int(w.two.sum()), round(w.two.mean(), 4), 'raw', len(rw), int(rw.two.sum()), round(rw.two.mean(), 4))
        for q, y in (('p_two', 'two'), ('p_right', 'right')):
            print(' ', q, 'all', round(C[q].mean(), 3), round(C[y].mean(), 3), ' witness', round(w[q].mean(), 3), round(w[y].mean(), 3), ' joint', len(j), round(j[q].mean(), 3), round(j[y].mean(), 3))
            for t, v in j.groupby('t'): d = v[y].mean() - v[q].mean(); print('    third', t + 1, len(v), round(v[q].mean(), 3), round(v[y].mean(), 3), 'se', round(se(v, q), 3), 'short' if d < -.05 and -d > 2 * se(v, q) else '')
            for s, v in C.groupby(['set', 'route']): print('    ', s, len(v), round(v[q].mean(), 3), round(v[y].mean(), 3))
        s5 = j[j.period <= .5]; print('  joint <=0.5 d', len(s5), round(s5.p_two.mean(), 3), int(s5.two.sum()), int(s5.right.sum()))
        if name != 'agree':
            # coverage split: with ZTF search or not; Gaia's word
            print('  cols for coverage:', [c for c in E.columns if 'n' in c.lower()][:40])
    if name == 'agree': print('agree joint two', D[D.route=='joint'].two.mean(), 'all two', D.two.mean(), 'witness right', D[D.route=='witness'].right.mean(), 'joint right', D[D.route=='joint'].right.mean())
