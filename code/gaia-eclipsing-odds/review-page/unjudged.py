"""Referee: the fresh sample's stars that ZTF could not judge, by the table's own odds. Run from the repo root."""
import pandas as pd, numpy as np
t = pd.read_parquet('runs/sky/deposit/gaia-dr4-eclipsing-odds.parquet').set_index('source_id'); pd.set_option('display.width', 200)
for name in ('ztf_fresh', 'ztf_random'):
    S = pd.read_parquet(f'runs/sky/{name}.parquet'); q = t.loc[S.source_id].reset_index(); S = S.reset_index(drop=True); S['g2'], S['pg'], S['pb'], S['P'], S['cls'] = q.p_good2, q.p_good, q.p_binary, q.period, q.gaia_class
    S['state'] = np.where(S.outcome == "can't say", "can't say", np.where(S.outcome == 'alias', 'alias', 'judged')); print('\n', name, len(S))
    print(S.groupby('state').agg(n=('g2', 'size'), p_good2=('g2', 'mean'), p_good=('pg', 'mean'), p_binary=('pb', 'mean'), median_P=('P', 'median'), share_P_over_5=('P', lambda x: (x > 5).mean()), new=('D', lambda x: 1 - x.mean())).round(3).to_string())
    print('weighted to the sky: share not judged', round(np.average(S.state != 'judged', weights=S.weight), 3), '; mean p_good2 judged', round(np.average(S.g2[S.state == 'judged'], weights=S.weight[S.state == 'judged']), 3), ', not judged', round(np.average(S.g2[S.state != 'judged'], weights=S.weight[S.state != 'judged']), 3))
    print('not judged by class:', S[S.state != 'judged'].cls.value_counts().head(6).to_dict(), '; share of each class not judged:', S.groupby('cls').apply(lambda x: (x.state != 'judged').mean()).round(2).to_dict())
    print('p_good2 < 0.5: judged', ((S.g2 < .5) & (S.state == 'judged')).sum(), 'not judged', ((S.g2 < .5) & (S.state != 'judged')).sum())
e = t[(t.sky == 'else')]; ok = e[(e.g_mag < 19.5) & (e.dec > -28)]; print('\nsky else tested range:', len(ok), 'mean p_good2', ok.p_good2.mean().round(4), 'p_good', ok.p_good.mean().round(4)); un = e.drop(ok.index); print('untested corner:', len(un), 'mean p_good2', un.p_good2.mean().round(4), '; new share', (~un.in_dr3).mean().round(3), 'vs', (~ok.in_dr3).mean().round(3), '; faint (G>19.5) part', (un.g_mag > 19.5).sum(), 'new share', (~un.in_dr3[un.g_mag > 19.5]).mean().round(3), 'mean p_good2', un.p_good2[un.g_mag > 19.5].mean().round(3), '; p_good>0.9 in the untested corner', (un.p_good > .9).sum())
print('clean list p_good>0.9 by sky:', t[t.p_good > .9].sky.value_counts().to_dict(), '; expected wrong by sky:', t[t.p_good > .9].groupby('sky').p_good.apply(lambda x: round(1 - x.mean(), 4)).to_dict())
print('ra/dec missing:', t.ra.isna().sum(), 'their sky:', t[t.ra.isna()].sky.value_counts().to_dict(), 'mean p_good', t[t.ra.isna()].p_good.mean().round(3))
print('ogle_relation blank rows:'); print(t[t.ogle_relation == ''].T if (t.ogle_relation == '').any() else 'none'); print('ogle_id set but ogle_period missing:', (t.ogle_id.notna() & t.ogle_period.isna()).sum())
print('odds of exact 0 or 1 among p_*:', {c: (int((t[c] == 0).sum()), int((t[c] >= 1).sum())) for c in ['p_binary', 'p_right', 'p_half', 'p_double', 'p_other', 'p_good', 'p_good2']})
print('p_binary at cap:', (t.p_binary >= .9979).sum(), 'by sky', t[t.p_binary >= .9979].sky.value_counts().to_dict())
print('else & not known: p_binary quantiles', e[~e.known].p_binary.quantile([.01, .05, .1, .25, .5]).round(3).tolist(), '; ogle & not known', t[(t.sky == 'ogle') & ~t.known].p_binary.quantile([.01, .05, .1, .25, .5]).round(3).tolist())
