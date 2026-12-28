"""Reading the first test of step 2 (logs2/test-test.txt) after it was scored: where the joint route's odds went wrong, beside the development stars. Reads only; changes nothing frozen.
  python step2_read.py        from runs/sky; prints, and writes sky/logs2/read-test.txt
Rowen (Claude Opus 5.5), 2026-12-21, after the test was scored at 15:01."""
import sys
import numpy as np, pandas as pd
from step2_run import features, features1, fitted, expit, odds, CAP1
from step2_known import rel

out = []
def say(*a): s = ' '.join(str(x) for x in a); print(s); out.append(s)

def table(D, by, q='p_two', y='two'):
    g = D.groupby(by, observed=True)
    T = pd.DataFrame(dict(n=g.size(), said=g[q].mean(), found=g[y].mean(), se=g[q].apply(lambda v: np.sqrt(np.sum(v * (1 - v))) / len(v))))
    T['diff'] = T.found - T.said; return T.round(3).to_string()

T = pd.read_parquet('step2/scored-test.parquet'); K = pd.read_parquet('step2/fit-known.parquet')
T['raw_two'] = np.isin([rel(1 / p, o) for p, o in zip(T.period, T.known)], ['1/1', '1/2', '2/1'])      # as `fit` counts: OGLE's word, its mistakes included
C = T[~T.theirs]; J = C[C.route == 'joint'].copy(); KJ = K[K.route == 'joint'].copy()
say(f'test: {len(T)} with answers, {int(T.theirs.sum())} excused; joint {len(J)} (excused out); development joint {len(KJ)}')
say('\nA. joint, fifths of stated p_two: test (excused out)'); J['fifth'] = pd.qcut(J.p_two.rank(method='first'), 5, labels=False) + 1; say(table(J, 'fifth'))
say('\n   development, the same cut points (in-sample: these stars fitted the odds)'); cuts = [0] + list(J.groupby('fifth').p_two.max().iloc[:-1]) + [1]; KJ['fifth'] = pd.cut(KJ.p_two, cuts, labels=False) + 1; say(table(KJ, 'fifth'))
say('\nB. joint on test by each input of the odds (stated against found, excused out)')
J['margin_bin'] = pd.cut(J.margin, [0, 3, 10, 30, 100, 300, 1e9]); say(table(J, 'margin_bin'))
for f, v in (('period > 8', J.period > 8), ('chi > 3', J.chi > 3), ('period < 0.5', J.period < .5)): say(f'\n  {f}\n' + table(J.assign(k=v), 'k'))
say('\nC. who the joint stars are, development against test (shares, medians)')
for name, D in (('development', KJ), ('test', T[T.route == 'joint'])): say(f'  {name:12s} n {len(D):4d}  period>8 {np.mean(D.period > 8):.3f}  chi>3 {np.mean(D.chi > 3):.3f}  period<0.5 {np.mean(D.period < .5):.3f}  median margin {D.margin.median():7.1f}  median G {D.g_mag.median():.2f}  median nz {D.nz.median():.0f}  median ng {D.ng.median():.0f}  no ZTF period {D.ztf_period.isna().mean():.3f}  right up to two {np.mean(D.two):.3f}')
say('\nD. the joint fit, its procedure unchanged, on other stars (OGLE\'s word with its mistakes, as `fit` counts)')
TJ = T[T.route == 'joint']; bd = fitted(features(KJ), KJ.two.astype(float).to_numpy(), 2.); bt = fitted(features(TJ), TJ.raw_two.astype(float).to_numpy(), 2.)
KT = pd.concat([KJ.assign(raw_two=KJ.two), TJ]); bb = fitted(features(KT), KT.raw_two.astype(float).to_numpy(), 2.)
say('  inputs:        level   log margin  period>8   chi>3  period<0.5'); [say(f'  {n:13s} ' + ' '.join(f'{x:8.3f}' for x in b)) for n, b in (('development', bd), ('test', bt), ('both', bb))]
say('\nE. two halves of the test: fitted on one half, stated against found on the other (joint, excused out), thirds as in the test')
rng = np.random.default_rng(22121); h = rng.random(len(T)) < .5; rows = []
for a in (True, False):
    A, B = T[(h == a) & (T.route == 'joint')], T[(h != a)]; b = fitted(features(A), A.raw_two.astype(float).to_numpy(), 2.)
    B = B[(B.route == 'joint') & ~B.theirs].copy(); B['p'] = np.minimum(expit(features(B) @ b), .97); rows.append(B)
E = pd.concat(rows); E['third'] = pd.qcut(E.p.rank(method='first'), 3, labels=False) + 1; say(table(E, 'third', 'p'))
say('   the frozen odds on the same stars, the same way'); E['third0'] = pd.qcut(E.p_two.rank(method='first'), 3, labels=False) + 1; say(table(E, 'third0'))
say('\nF. P(right) among stars right up to two: stated (p_right / p_two) against found, by route and share (excused out)')
R = C[C.two].copy(); R['q'] = R.p_right / R.p_two; R['share_bin'] = pd.cut(R.share, [0, .6, .8, .95, .999, 1.01], right=False); say(table(R, ['route', 'share_bin'], 'q', 'right'))
open(__file__.replace('step2_read.py', 'logs2/read-test.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
