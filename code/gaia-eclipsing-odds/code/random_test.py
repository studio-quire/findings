"""Step 1's test 5: the sky OGLE never saw, through ZTF (ztf_test.py: 2,400 random table stars, drawn by galactic latitude, brightness and
whether DR3 had them; judged by Gaia's own curve in ZTF's readings). Once, for the fixed model: `python random_test.py NAME` from runs/sky,
after `ztf_test.py judge random`. What ZTF sees is a binary whose listed period is right up to a factor of two, so the model's word is
  g = p_binary x (1 - p_other),  and the share seen should be  v + (tp - v) g,  v = 1%, tp = a - b (1 - see) from the known sets (unlisted.py).
`python random_test.py NAME dry` runs it on made-up answers drawn from the model. `python random_test.py table fresh` is the second test: the published table's own
numbers, corrected after the first (elsewhere.py), against a fresh sample, by the same rule, with tp as refitted there.
Judged are the stars in which a copy of Gaia's curve, put at meaningless frequencies, is found at least half the time (see >= 0.5), whatever was found
in the star itself; 'alias' is left out.
Fixed 12-21, before any was judged. It fails where predicted and seen differ by more than 5 points and 2 standard errors in
  a. all stars together, those that were in DR3, new ones (each weighted back to the sky);  b. any fifth of g among the judged;  c. any latitude band;
  d. stars in the training set of Gaia's classifier, which get one number (their only test). The other tables are shown.
A shortfall by the same ratio in every fifth could also mean that ZTF sees real binaries less often out there than tp says; it counts as a failure all the
same, and then tp gets measured on random stars that ATLAS or ASAS-SN list with Gaia's period, and shown beside it. Expected if the model is right
(from its own g times tp, computed by the reviewer before judging): about 86% seen overall, 90% among DR3's stars, 70% among new ones.
Beside it: whether 'right' against 'half' (alternate eclipses, two humps) leans as p_right and p_half say, among stars seen. Rowen (Claude Opus 5.5)."""
import json, sys
import numpy as np, pandas as pd
import train as tr
import unlisted as U
V = U.V
if __name__ == '__main__':
    fresh = sys.argv[1:3] == ['table', 'fresh']; dry = sys.argv[-1] == 'dry'; which = 'fresh' if fresh else 'random'; R = pd.read_parquet('ztf_sample.parquet').query(f"set == '{which}'").reset_index(drop=True) if dry else pd.read_parquet(f'ztf_{which}.parquet')
    if fresh: Q = pd.read_parquet('table-public.parquet').set_index('source_id').loc[R.source_id.to_numpy()]; tp = json.load(open('models/elsewhere.json'))['tp']
    else: Q = tr.predict(sys.argv[1], pd.read_parquet('inputs.parquet').loc[R.source_id.to_numpy()]); tp = json.load(open('models/leftout.json'))['tp']
    R['g'] = (Q.p_binary * (1 - Q.p_other)).to_numpy(); R['p_right'], R['p_half'], R['p_binary'] = Q.p_right.to_numpy(), Q.p_half.to_numpy(), Q.p_binary.to_numpy(); R['used'] = tr.trained(R.source_id)
    if dry: r = np.random.default_rng(1); R['see'] = np.where(r.random(len(R)) < .35, 0., .5 + .5 * r.random(len(R)) ** .3); R['outcome'] = np.where(R.see < .5, "can't say", np.where(r.random(len(R)) < V + (U.chance(R.see, tp) - V) * R.g, np.where(r.random(len(R)) < .9, 'right', 'half'), 'nothing')); print('A DRY RUN on made-up answers drawn from the model')
    print('outcomes'); print(pd.crosstab(R.D, R.outcome).to_string()); J = R[U.judged(R)].copy(); J['seen'] = J.outcome.isin(U.SEEN).astype(float); J['expected'] = V + (U.chance(J.see, tp) - V) * J.g; print(f'{len(J)} judged; tp = {tp[0]:.3f} - {tp[1]:.3f} (1 - see), mean {U.chance(J.see, tp).mean():.3f}')
    def row(d, w=True):
        w = d.weight.to_numpy() if w else np.ones(len(d)); e, s = np.average(d.expected, weights=w), np.average(d.seen, weights=w); err = np.sqrt(np.sum(w ** 2 * (d.expected * (1 - d.expected)).clip(lower=.01))) / w.sum(); return pd.Series(dict(n=len(d), expected=e, seen=s, diff=s - e, err=err, fails=float(abs(s - e) > .05 and abs(s - e) > 2 * err)))
    def show(title, by, w=True): print('\n' + title); print(J.groupby(by, observed=True).apply(lambda d: row(d, w)).round(3).to_string())
    print('\na. all:', row(J).round(3).to_dict()); print('\n=== what counts'); show('a. in DR3 or new', 'D'); show('b. by fifths of g (unweighted)', pd.qcut(J.g.rank(method='first'), 5, labels=False), False); show('c. by |b| (0-10, 10-30, over 30)', 'bb'); show('d. in the classifier\'s training set or not', 'used'); print('\n=== shown only'); show('by fixed bins of g (unweighted)', pd.cut(J.g, [0, .1, .3, .5, .7, .85, .95, .99, 1.001], right=False), False); show('by |b| and DR3', ['bb', 'D']); show('by G (under 16, 17.5, 18.5, 19.5)', 'gb'); show('by class (unweighted)', 'sample_classification', False)
    s = J[J.outcome.isin(['right', 'half'])]; h = s.p_half / (s.p_half + s.p_right); print('\namong those seen where alternate eclipses decide:', len(s), '; half, by ZTF', (s.outcome == 'half').mean().round(3), ', by the model', h.mean().round(3)); J.to_parquet(f'{which}_scored.parquet', index=False)
    if fresh and not dry: b = J.groupby(pd.cut(J.g, [0, .1, .3, .5, .7, .85, .95, .99, 1.001], right=False), observed=True).apply(lambda d: pd.Series(dict(n=len(d), predicted=d.g.mean(), found=(d.seen.mean() - V) / (U.chance(d.see, tp).mean() - V), err=np.sqrt(max(d.expected.mean() * (1 - d.expected.mean()), .003) / len(d))))); b.to_csv('random-bins.csv', index=False)      # for the page's figure
