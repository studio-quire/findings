import json, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60); pd.set_option('display.max_rows', 200)
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet'); K['right'] = K.one; K['known'] = K.ogle_period
F = json.load(open('step2/odds.json')); R = json.load(open('step2/odds-test.json')); P = json.load(open('../../sky/review-step2-test1-1221/odds-pooled.json'))
for D in (T, K): D['blg'] = D.ogle_id.str.contains('BLG'); D['noz'] = D.nz < 60; D['r2'], D['r1'] = odds(D, R); D['q2'], D['q1'] = odds(D, P); D['f2'], D['f1'] = odds(D, F)
print('nz values among joint, test:', T[T.route == 'joint'].nz.describe().round(0).to_dict(), ' share nz==0', (T[T.route == 'joint'].nz == 0).mean().round(3), ' ztf_period missing', T[T.route == 'joint'].ztf_period.isna().mean().round(3))
def thirds(j, p2, p1, label):
    j = j.copy(); j['g'] = pd.qcut(j[p2].rank(method='first'), 3, labels=False) + 1; g = j.groupby('g').agg(n=('two', 'size'), said=(p2, 'mean'), two=('two', 'mean'), said_r=(p1, 'mean'), right=('right', 'mean')); g['se2'] = [np.sqrt((v[p2] * (1 - v[p2])).sum()) / len(v) for _, v in j.groupby('g')]; g['se1'] = [np.sqrt((v[p1] * (1 - v[p1])).sum()) / len(v) for _, v in j.groupby('g')]; print('\n' + label + f'  all: n {len(j)} said {j[p2].mean():.3f} two {j.two.mean():.3f} said_r {j[p1].mean():.3f} right {j.right.mean():.3f}'); print(g.round(3).to_string())
jT = T[T.route == 'joint']; jK = K[K.route == 'joint']
for nm, m in (('with ZTF', ~jT.noz), ('Gaia only', jT.noz)):
    thirds(jT[m], 'f2', 'f1', f'test joint {nm}, FROZEN'); thirds(jT[m], 'r2', 'r1', f'test joint {nm}, refit (in sample)')
for nm, m in (('with ZTF', ~jK.noz), ('Gaia only', jK.noz)):
    thirds(jK[m], 'f2', 'f1', f'dev joint {nm}, frozen (in sample)'); thirds(jK[m], 'r2', 'r1', f'dev joint {nm}, REFIT (out of sample)')
# joint with ZTF: why joint? witness said no, or period >= 20
z = jT[~jT.noz]; print('\ntest joint with ZTF: word', z.word.value_counts(dropna=False).to_dict(), ' ztf_period>=20', (z.ztf_period >= 20).sum())
print(z.groupby([z.word.fillna('none'), z.ztf_period >= 20]).agg(n=('two', 'size'), f2=('f2', 'mean'), r2=('r2', 'mean'), two=('two', 'mean'), f1=('f1', 'mean'), r1=('r1', 'mean'), right=('right', 'mean')).round(3))
# short periods
for nm, D in (('dev', K), ('test', T)):
    s = D[D.period < .5]; print(f'\n{nm} found period < 0.5 d'); print(s.groupby(['route', 'noz']).agg(n=('two', 'size'), f2=('f2', 'mean'), r2=('r2', 'mean'), two=('two', 'mean'), right=('right', 'mean'), margin=('margin', 'median')).round(3))
    s = D[D.known < .5]; print(f'{nm} OGLE period < 0.5 d (truth)'); print(s.groupby(['route', 'noz']).agg(n=('two', 'size'), two=('two', 'mean'), right=('right', 'mean')).round(3))
s = T[(T.period < .5) & (T.route == 'joint')]; print(s.assign(lm=np.log(s.margin.clip(1, 2000))).groupby([pd.cut(s.margin, [-1e9, 10, 100, 1e9]), 'noz'], observed=True).agg(n=('two', 'size'), f2=('f2', 'mean'), r2=('r2', 'mean'), two=('two', 'mean')).round(3))
# high-margin misses
for nm, D in (('dev', K), ('test', T)):
    h = D[(D.route == 'joint') & (D.margin > 100)]; print(f'\n{nm} joint margin > 100: n {len(h)}, wrong beyond two {(~h.two).sum()}'); print(h[~h.two][['ogle_id', 'g_mag', 'nz', 'period', 'known', 'margin', 'chi', 'f2', 'r2'] + (['own', 'ztf', 'said', 'theirs'] if 'own' in h else [])].round(3).to_string(index=False))
# witness: wrong and not excused; near misses
w = T[(T.route == 'witness') & ~T.two]; w = w.assign(ratio_pk=w.period / w.known); print('\ntest witness wrong beyond two:'); print(w[['ogle_id', 'g_mag', 'period', 'known', 'ratio_pk', 'own', 'own_n', 'ztf', 'said', 'theirs', 'why', 'liked', 'ratio']].round(4).to_string(index=False))
x = T[~T.two].copy(); best = np.array([min((abs(np.log(p / k / r)), r) for r in (.5, 1, 2)) for p, k in zip(x.period, x.known)]); x['off'] = best[:, 0]; x['near'] = best[:, 1]; print('\ncounted wrong but within 1% of known, half or double:'); print(x[x.off < .01][['ogle_id', 'route', 'period', 'known', 'near', 'off', 'own', 'own_n', 'ztf', 'said', 'theirs', 'f2']].round(4).to_string(index=False))
# excuse (i) at 50-150: own_n
e = T[T.theirs]; print('\nexcused:'); print(e[['ogle_id', 'route', 'period', 'known', 'own', 'own_n', 'ztf', 'said', 'why', 'liked']].assign(r=e.period / e.known).round(3).to_string(index=False))
# would-be excuses nearly made: own between 10 and 50 or own>50 ... ; joint wrong with own > 10
print('\nwrong, not excused, own > 10:'); print(T[~T.two & ~T.theirs & (T.own > 10)][['ogle_id', 'route', 'period', 'known', 'own', 'own_n', 'ztf', 'said', 'f2']].round(3).to_string(index=False))
# refit vs pooled vs frozen, how different are they on the test's ZTF joint stars (closest to the stars to solve)
z = T[(T.route == 'joint') & ~T.noz]; print('\njoint with ZTF, test: mean |refit - pooled| p_two', (z.r2 - z.q2).abs().mean().round(3), ' |refit - frozen|', (z.r2 - z.f2).abs().mean().round(3), ' p_right', (z.r1 - z.q1).abs().mean().round(3), (z.r1 - z.f1).abs().mean().round(3))
# witness p_right by route under each
for nm, D in (('dev', K), ('test', T)):
    w = D[D.route == 'witness']; print(nm, 'witness p_right frozen', w.f1.mean().round(3), 'refit', w.r1.mean().round(3), 'pooled', w.q1.mean().round(3), 'found', w.right.mean().round(3), 'n', len(w))
S = pd.read_parquet('step2/solve.parquet'); S = S[S.g_mag >= 12.5]; print('\nsolve:', len(S), 'cols', [c for c in S.columns][:40]); print('gal lat |b| quantiles' if 'b' in S else '', S.dec.describe().round(1).to_dict())
have = [os.path.exists(f'ztf/{i}.npz') for i in S.source_id[:3000]]; print('first 3000 of solve with a ztf file:', sum(have))
n = [len(np.load(f'ztf/{i}.npz')['a']) for i, h in zip(S.source_id[:3000], have) if h][:1500]; print('of the first', len(n), 'files: fewer than 60 readings', sum(x < 60 for x in n), ' zero', sum(x == 0 for x in n))
print('solve period (Gaia) <0.5:', (S.period < .5).mean().round(3) if 'period' in S else '')
