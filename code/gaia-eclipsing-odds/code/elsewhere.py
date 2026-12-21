"""The sky OGLE never saw: a correction of p_binary there, from ZTF's first random sample (test 5, 12-21 06:36, which the model failed on the cautious
side). Two numbers, logit p' = level + slope logit p, by the likelihood of what ZTF saw, seen = v + (tp x two - v) p', on the published model's odds, held
near 0 and 1 by a mild prior (1.5 in level, 0.4 in ln slope: unheld, the slope runs off, since few stars there have small odds); the
period's odds are left alone (they came out right in the bulge, the disk and Kepler's field). ZTF's detection rate tp = a - b (1 - see) is refitted too,
on the known stars of OGLE's disk fields together with the random stars the table is sure of (p_good2 over 0.99): out there it misses fewer.
p_binary is then capped at 0.998 everywhere: none of the tests can tell more (of Kepler's stars at 0.98 or more, 2 of 382 look like false alarms).
Run from runs/sky after `table.py public` was run once without the correction: `python elsewhere.py`; writes models/elsewhere.json, which table.py then
applies to every star outside OGLE's fields. A fresh random sample judges the result (`ztf_test.py draw_fresh`, `random_test.py table fresh`).
Rowen (Claude Opus 5.5), 2026-12-21."""
import json, os
import numpy as np, pandas as pd
from scipy.optimize import minimize
import train as tr
import unlisted as U
CAP = .998

def seen(p, two, see, tp): return np.clip(U.V + (two * U.chance(see, tp) - U.V) * p, 1e-6, 1 - 1e-6)
def corrected(p, E): return np.minimum(tr.expit(E['level'] + E['slope'] * tr.logit(p)), CAP)
def fit(J, tp):
    z, s, two, see = tr.logit(J.p_binary.to_numpy()), J.seen.to_numpy(float), J.two.to_numpy(), J.see.to_numpy(); g = lambda b: (lambda q: -np.sum(s * np.log(q) + (1 - s) * np.log(1 - q)))(seen(np.minimum(tr.expit(b[0] + np.exp(b[1]) * z), CAP), two, see, tp)); r = minimize(lambda b: g(b) + b[0] ** 2 / (2 * 1.5 ** 2) + b[1] ** 2 / (2 * .4 ** 2), [0., 0.], method='Nelder-Mead'); return np.array([r.x[0], np.exp(r.x[1])]), g(r.x), g([0., 0.])

if __name__ == '__main__':
    assert not os.path.exists('models/elsewhere.json'), 'already fitted: the table on disk would carry the correction'
    R = pd.read_parquet('ztf_random.parquet').join(pd.read_parquet('table-public.parquet').set_index('source_id')[['p_binary', 'p_other', 'p_good2', 'in_dr3', 'known']], on='source_id'); J = R[U.judged(R)].copy(); J['seen'] = J.outcome.isin(U.SEEN); J['two'] = 1 - J.p_other
    K = U.load('final', ('known', 'new')); K = K[K.judged & K.listed & K.rel.isin(['1/1', '1/2']) & ~K.deep]; tp = U.power(pd.concat([K[['see', 'seen']], J.loc[J.p_good2 > .99, ['see', 'seen']]])); J = J[~J.known]; b, new, old = fit(J, tp); B = np.array([fit(J.sample(frac=1, replace=True, random_state=i), tp)[0] for i in range(100)])
    E = dict(level=float(b[0]), slope=float(b[1]), cap=CAP, tp=list(map(float, tp)), n=len(J)); print(f'tp = {tp[0]:.3f} - {tp[1]:.3f} (1 - see); logit p2 = {b[0]:.3f} + {b[1]:.3f} logit p, errors {B.std(0).round(2).tolist()}; -log L {old:.1f} -> {new:.1f} on {len(J)} stars'); print('p to p2:', {p: round(float(corrected(np.array([p]), E)[0]), 3) for p in (.05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .98)})
    J['before'], J['after'] = seen(J.p_binary, J.two, J.see, tp), seen(corrected(J.p_binary.to_numpy(), E), J.two, J.see, tp); J['broad'] = J.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B'])
    for by in ('in_dr3', 'broad', 'bb', 'gb', pd.cut(J.p_binary, [0, .3, .5, .7, .8, .9, .95, .98, 1.001], right=False)): print(J.groupby(by, observed=True).agg(n=('seen', 'size'), before=('before', 'mean'), after=('after', 'mean'), seen=('seen', 'mean')).round(3).to_string())
    json.dump(E, open('models/elsewhere.json', 'w'))
