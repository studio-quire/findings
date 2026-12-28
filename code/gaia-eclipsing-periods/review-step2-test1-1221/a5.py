import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, '../../sky')
from step2_run import features, features1, fitted, odds, expit, logit
from step2_known import rel
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60)
T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet'); K['right'] = K.one
R = json.load(open('step2/odds-test.json'))
for D in (T, K): D['blg'] = D.ogle_id.str.contains('BLG'); D['noz'] = D.nz < 60; D['r2'], D['r1'] = odds(D, R)
C = T[~T.theirs]
w = T[(T.route == 'witness') & ~T.two & ~T.theirs]; print('witness, wrong, kept: cycles off OGLE period over 1900 d'); print(w.assign(cyc=(1 / w.period - 1 / w.known).abs() * 1900, ratio=w.period / w.known)[['ogle_id', 'period', 'known', 'ratio', 'cyc']].round(4).to_string(index=False))
print('\nmedian nz: test all', T.nz.median(), ' dev all', K.nz.median(), '; test joint', T[T.route == 'joint'].nz.median(), ' dev joint', K[K.route == 'joint'].nz.median(), '; disk share test', (~T.blg).mean().round(3))
def se_fit(D, y, hold=2.):
    X = features(D).astype(float); b = fitted(X, y, hold); p = expit(X @ b); H = np.diag(np.r_[1e-6, np.full(4, 1 / hold ** 2)]); return b, np.sqrt(np.diag(np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]) + H)))
jT = T[T.route == 'joint']; jK = K[K.route == 'joint']
print('\nslope in log margin by ZTF readings (test, then development)')
for nm, D in (('test', jT), ('dev', jK)):
    for lab, m in (('<60', D.nz < 60), ('60-500', (D.nz >= 60) & (D.nz < 500)), ('>=500', D.nz >= 500)):
        b, s = se_fit(D[m], D.two[m].to_numpy(float)); print(f'  {nm} nz {lab:7s} n {m.sum():4d} slope {b[1]:.2f}+-{s[1]:.2f}  said(frozen) {D.p_two[m].mean():.3f} found {D.two[m].mean():.3f}')
print('\nfrozen odds on test joint (excused out), field x ZTF coverage'); j = C[C.route == 'joint']
g = j.groupby(['blg', 'noz']).agg(n=('two', 'size'), said=('p_two', 'mean'), two=('two', 'mean'), refit=('r2', 'mean'), said_r=('p_right', 'mean'), right=('right', 'mean'), refit_r=('r1', 'mean')); g['se'] = [np.sqrt((v.p_two * (1 - v.p_two)).sum()) / len(v) for _, v in j.groupby(['blg', 'noz'])]; print(g.round(3))
print('share of nz<60 among all test stars', T.noz.mean().round(3), ' among dev', K.noz.mean().round(3))
# raw thirds, excused in
j = T[T.route == 'joint'].copy(); j['g'] = pd.qcut(j.p_two.rank(method='first'), 3, labels=False) + 1; print('\nraw thirds of joint, the excused star in'); print(j.groupby('g').agg(n=('two', 'size'), said=('p_two', 'mean'), two=('two', 'mean'), said_r=('p_right', 'mean'), right=('right', 'mean')).round(4))
# dev vs test at fixed margin, by coverage
for D, nm in ((jK, 'dev'), (jT, 'test')):
    print(f'\n{nm}: found two by margin and coverage'); print(D.groupby([pd.cut(D.margin, [-1e9, 3, 10, 30, 100, 1e9]), 'noz'], observed=True).two.agg(['size', 'mean']).round(3).unstack())
# Rowen's E, redone
rng = np.random.default_rng(22121); h = rng.random(len(T)) < .5; rows = []; T['raw_two'] = T.two
for a in (True, False):
    A, B = T[(h == a) & (T.route == 'joint')], T[(h != a)]; b = fitted(features(A), A.raw_two.astype(float).to_numpy(), 2.); B = B[(B.route == 'joint') & ~B.theirs].copy(); B['p'] = np.minimum(expit(features(B) @ b), .97); rows.append(B)
E = pd.concat(rows); E['third'] = pd.qcut(E.p.rank(method='first'), 3, labels=False) + 1; print('\nE redone'); print(E.groupby('third').agg(n=('two', 'size'), said=('p', 'mean'), found=('two', 'mean')).round(3))
# F with the refit odds (in sample) and on development (out of sample)
for nm, D in (('test (in sample)', C), ('development (out of sample)', K)):
    Q = D[D.two].copy(); Q['q'] = Q.r1 / Q.r2; Q['f'] = Q.p_right / Q.p_two; Q['sb'] = pd.cut(Q.share, [0, .6, .8, .95, .999, 1.01], right=False); print(f'\nP(right | two), refit odds, {nm}'); g = Q.groupby(['route', 'sb'], observed=True).agg(n=('right', 'size'), frozen=('f', 'mean'), refit=('q', 'mean'), found=('right', 'mean')); g['se'] = [np.sqrt((v.q * (1 - v.q)).sum()) / len(v) for _, v in Q.groupby(['route', 'sb'], observed=True)]; print(g.round(3))
# refit p_right thirds on test joint, top third; and witness by share bins of p_right
j = C[C.route == 'joint'].copy(); j['g'] = pd.qcut(j.r2.rank(method='first'), 3, labels=False) + 1; print(j.groupby('g').agg(n=('two', 'size'), said=('r2', 'mean'), two=('two', 'mean'), said_r=('r1', 'mean'), right=('right', 'mean')).round(3))
