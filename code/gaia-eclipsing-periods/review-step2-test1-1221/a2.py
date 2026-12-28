import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit
from step2_known import rel
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60)
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet'); K['right'] = K.one
for D in (T, K): D['blg'] = D.ogle_id.str.contains('BLG'); D['noz'] = D.nz < 60
# the refit's truth: rel() without excuses. does it equal the test's two?
T['rel'] = [rel(1 / p, o) for p, o in zip(T.period, T.known)]; T['two_fit'] = T.rel.isin(['1/1', '1/2', '2/1']); T['one_fit'] = T.rel == '1/1'
print('test: rel-two vs word-two disagree', (T.two_fit != T.two).sum(), ' right', (T.one_fit != T.right).sum())
F = json.load(open('step2/odds.json')); R = json.load(open('step2/odds-test.json'))
jT = T[T.route == 'joint']; jK = K[K.route == 'joint']
chk = fitted(features(jT), jT.two_fit.to_numpy(float), 2.); print('refit joint reproduced', np.allclose(chk, R['joint']), np.round(chk, 3))
chk = fitted(features1(T[T.two_fit]), T.one_fit[T.two_fit].to_numpy(float), 2.); print('refit share reproduced', np.allclose(chk, R['share']), np.round(chk, 3))
def fitse(X, y, hold=2.):
    b = fitted(X, y, hold); p = expit(X @ b); H = np.diag(np.r_[1e-6, np.full(X.shape[1] - 1, 1 / hold ** 2)]); A = X.T @ (X * (p * (1 - p))[:, None]) + H; return b, np.sqrt(np.diag(np.linalg.inv(A)))
def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
print('\njoint fits (level, log margin, P>8, chi>3, P<.5), +/- se; hold 2 and nearly none')
for name, D, y in (('known', jK, jK.two), ('test', jT, jT.two_fit), ('test excused out', jT[~jT.theirs], jT[~jT.theirs].two), ('known disk', jK[~jK.blg], jK[~jK.blg].two), ('known blg', jK[jK.blg], jK[jK.blg].two), ('test disk', jT[~jT.blg], jT[~jT.blg].two_fit), ('test blg', jT[jT.blg], jT[jT.blg].two_fit),
                   ('known ztf', jK[~jK.noz], jK[~jK.noz].two), ('known noz', jK[jK.noz], jK[jK.noz].two), ('test ztf', jT[~jT.noz], jT[~jT.noz].two_fit), ('test noz', jT[jT.noz], jT[jT.noz].two_fit)):
    for h in (2., 100.):
        b, s = fitse(features(D), y.to_numpy(float), h); print(f'  {name:18s} n {len(D):4d} hold {h:5.0f}', ' '.join(f'{x:6.2f}+-{e:4.2f}' for x, e in zip(b, s)))
# is the dev/test difference chance? LR test: pooled vs separate, mild hold
P = pd.concat([jK.assign(y=jK.two.astype(float), s=0), jT.assign(y=jT.two_fit.astype(float), s=1)], ignore_index=True); X = features(P).astype(float); y = P.y.to_numpy()
b0 = fitted(X, y, 100.); l0 = ll(expit(X @ b0), y); l1 = sum(ll(expit(X[m] @ fitted(X[m], y[m], 100.)), y[m]) for m in ((P.s == 0).to_numpy(), (P.s == 1).to_numpy()))
print(f'\npooled vs separate (dev, test): 2 dLL = {2 * (l1 - l0):.1f} on 5 df;   pooled coefficients', np.round(b0, 3))
for col in ('blg', 'noz'):
    m = P[col].to_numpy(); l2 = sum(ll(expit(X[k] @ fitted(X[k], y[k], 100.)), y[k]) for k in (m, ~m)); Xa = np.column_stack([X, m]); ba = fitted(Xa, y, 100.); print(f'pooled, split by {col}: 2 dLL = {2 * (l2 - l0):.1f} on 5 df; one added term {col}: {ba[-1]:.2f}, 2 dLL {2 * (ll(expit(Xa @ ba), y) - l0):.1f}')
Tm = (P.s == 1).to_numpy()
for col in ('blg', 'noz'):
    m = P[col].to_numpy()[Tm]; Xa = np.column_stack([X[Tm], m]); ba, sa = fitse(Xa, y[Tm], 100.); bb = fitted(X[Tm], y[Tm], 100.); print(f'test only, added {col}: {ba[-1]:.2f}+-{sa[-1]:.2f}, 2 dLL {2 * (ll(expit(Xa @ ba), y[Tm]) - ll(expit(X[Tm] @ bb), y[Tm])):.1f}')
# calibration of frozen, refit(in-sample on test), and cross: refit odds on the development stars (out of sample for the refit)
def cal(D, O, y2, y1, label, by=None):
    D = D.copy(); D['p2'], D['p1'] = odds(D, O); D['y2'], D['y1'] = y2, y1; j = D[D.route == 'joint'].copy(); j['g'] = pd.qcut(j.p2.rank(method='first'), 3, labels=False) + 1 if by is None else j[by]
    print(f'\n{label}: joint logloss two {-ll(j.p2, j.y2) / len(j):.4f}  right {-ll(j.p1, j.y1) / len(j):.4f}; all right {-ll(D.p1, D.y1) / len(D):.4f}')
    g = j.groupby('g').agg(n=('y2', 'size'), said=('p2', 'mean'), two=('y2', 'mean'), said_r=('p1', 'mean'), right=('y1', 'mean')); g['se2'] = [np.sqrt((v.p2 * (1 - v.p2)).sum()) / len(v) for _, v in j.groupby('g')]; g['se1'] = [np.sqrt((v.p1 * (1 - v.p1)).sum()) / len(v) for _, v in j.groupby('g')]; print(g.round(3).to_string())
    w = D[D.route == 'witness']; print(f'   witness n {len(w)} said_r {w.p1.mean():.3f} right {w.y1.mean():.3f}')
cal(K, F, K.two, K.one, 'frozen odds on development (in sample)'); cal(K, R, K.two, K.one, 'REFIT odds on development (out of sample for the refit)')
cal(T, F, T.two_fit, T.one_fit, 'frozen odds on test, raw'); cal(T, R, T.two_fit, T.one_fit, 'refit odds on test, raw (in sample)')
for by in ('blg', 'noz'):
    cal(K, R, K.two, K.one, f'refit on development by {by}', by); cal(T, R, T.two_fit, T.one_fit, f'refit on test by {by} (in sample)', by); cal(T, F, T.two_fit, T.one_fit, f'frozen on test by {by}', by)
# pooled fit, and 5-fold cv of: dev-only, test-only, pooled, on the test's disk stars and all
A = pd.concat([K.assign(y2=K.two, y1=K.one, s=0), T.assign(y2=T.two_fit, y1=T.one_fit, s=1)], ignore_index=True); j = (A.route == 'joint').to_numpy()
Opool = dict(joint=fitted(features(A[j]), A.y2[j].to_numpy(float), 2.).tolist(), share=fitted(features1(A[A.y2]), A.y1[A.y2].to_numpy(float), 2.).tolist()); print('\npooled odds', {k: np.round(v, 3).tolist() for k, v in Opool.items()}); json.dump(Opool, open('../../sky/review-step2-test1-1221/odds-pooled.json', 'w'), indent=1)
# share fits with se
print('\nshare fits (level, logit share, joint, both dips seen)')
for name, D, y in (('known', K[K.two], K.one[K.two]), ('test', T[T.two_fit], T.one_fit[T.two_fit]), ('pooled', A[A.y2], A.y1[A.y2]), ('test disk', T[T.two_fit & ~T.blg], T.one_fit[T.two_fit & ~T.blg]), ('test blg', T[T.two_fit & T.blg], T.one_fit[T.two_fit & T.blg])):
    b, s = fitse(features1(D), y.to_numpy(float), 2.); print(f'  {name:10s} n {len(D):4d}', ' '.join(f'{x:6.2f}+-{e:4.2f}' for x, e in zip(b, s)), ' found', round(y.mean(), 3))
