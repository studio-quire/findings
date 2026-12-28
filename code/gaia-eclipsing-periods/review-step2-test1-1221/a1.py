import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60)
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet')
print(T.columns.tolist()); print(K.columns.tolist())
T['blg'] = T.ogle_id.str.contains('BLG'); K['blg'] = K.ogle_id.str.contains('BLG')
K['right'] = K.one
print('test blg share', T.blg.mean(), len(T), ' known', K.blg.mean(), len(K))
f = dict(n=('two', 'size'), said=('p_two', 'mean'), two=('two', 'mean'), said_r=('p_right', 'mean'), right=('right', 'mean'))
C = T[~T.theirs]
for name, D in (('known(fit rel, no excuses)', K), ('test (excused out)', C), ('test raw', T)):
    print('\n', name); print(D.groupby(['route', 'blg']).agg(**f).round(3))
# joint thirds by field
j = C[C.route == 'joint'].copy(); j['third'] = pd.qcut(j.p_two.rank(method='first'), 3, labels=False) + 1
print(j.groupby(['third', 'blg']).agg(**f).round(3))
kj = K[K.route == 'joint'].copy(); kj['third'] = pd.qcut(kj.p_two.rank(method='first'), 3, labels=False) + 1
print(kj.groupby(['third', 'blg']).agg(**f).round(3))
# features dist
for name, D in (('known', K[K.route == 'joint']), ('test', T[T.route == 'joint'])):
    X = features(D); print(name, 'joint feature means', X.mean(0).round(3), 'nz==0 share', (D.nz == 0).mean().round(3) if 'nz' in D else '', 'by blg:')
    for b in (False, True):
        m = (D.blg == b).to_numpy(); print('   blg', b, m.sum(), X[m].mean(0).round(3), 'nz<60', (D.nz[m] < 60).mean().round(3), 'two', D.two[m].mean().round(3))
# deciles of p_two in joint, test
j['dec'] = pd.qcut(j.p_two.rank(method='first'), 10, labels=False); print(j.groupby('dec').agg(**f, lo=('p_two', 'min'), hi=('p_two', 'max')).round(3))
print(j.groupby(pd.cut(j.margin, [-1e9, 1, 3, 10, 30, 100, 300, 1000, 1e9])).agg(**f).round(3))
kj['two'] = kj.two; print(kj.groupby(pd.cut(kj.margin, [-1e9, 1, 3, 10, 30, 100, 300, 1000, 1e9])).agg(**f).round(3))
