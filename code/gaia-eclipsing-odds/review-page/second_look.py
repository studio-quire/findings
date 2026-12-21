"""Referee, second look: the 13% not judged; right against half by ZTF; the judge's own 'half' calls on stars whose period OGLE confirms;
the south check recomputed from its saved matches; the gallery's 3.299-day star; OGLE readings of the alias stars. Run from the repo root."""
import pandas as pd, numpy as np
pd.set_option('display.width', 220); t = pd.read_parquet('runs/sky/deposit/gaia-dr4-eclipsing-odds.parquet').set_index('source_id'); SEEN = ('right', 'half', 'right or half')
print('== not judged, by the rule (see >= 0.5 and an outcome of seen or nothing), weighted to the sky')
for name in ('ztf_fresh', 'ztf_random'):
    S = pd.read_parquet(f'runs/sky/{name}.parquet').reset_index(drop=True); q = t.loc[S.source_id]; j = ((S.see >= .5) & S.outcome.isin(SEEN + ('nothing',))).to_numpy(); w = S.weight.to_numpy(); P = q.period.to_numpy(); c = q.gaia_class.to_numpy(); g2 = q.p_good2.to_numpy()
    sh = lambda m: round(1 - np.average(j[m], weights=w[m]), 3); print(name, len(S), 'judged', j.sum(), '; not judged, weighted:', sh(np.ones(len(S), bool)), '; 2G-D', sh(c == '2G-D'), '; P > 5 d', sh(P > 5), '; p_good2 < 0.5', sh(g2 < .5), '| unweighted', round(1 - j.mean(), 3), round(1 - j[c == '2G-D'].mean(), 3), round(1 - j[P > 5].mean(), 3), round(1 - j[g2 < .5].mean(), 3))
print('\n== right against half: stars of both random samples, judged, where ZTF says right or half outright')
J = pd.concat([pd.read_parquet('runs/sky/fresh_scored.parquet'), pd.read_parquet('runs/sky/random_scored.parquet')], ignore_index=True); s = J[J.outcome.isin(['right', 'half'])].copy(); s['h'] = s.p_half / (s.p_half + s.p_right); s['half'] = s.outcome == 'half'
for lo, hi in ((0, .02), (.02, 1.01), (.02, .2), (.2, .8), (.8, 1.01)): d = s[(s.h > lo) & (s.h <= hi)] if lo else s[s.h <= hi]; print(f'  h in ({lo}, {hi}]: {len(d)} stars, ZTF says half for {d.half.sum()}, the odds expect {d.h.sum():.1f}')
d = s[(s.h <= .02) & s.half]; q = t.loc[d.source_id]; print('  the "half" calls among the sure: n nights/readings', d.n.describe().round(0).to_dict() if 'n' in d else '', '; all sure stars n median', s[s.h <= .02].n.median()); print('  their classes', q.gaia_class.value_counts().to_dict(), '; p_good > 0.9 in', (q.p_good > .9).sum(), 'of', len(q))
c = s[s.h <= .02]; cl = t.loc[c.source_id].p_good.to_numpy() > .9; print('  among sure stars in the clean list (p_good > 0.9):', cl.sum(), 'stars, half by ZTF', c.half.to_numpy()[cl].sum())
print('\n== the judge on stars whose period OGLE confirms (known and new sets, listed, Gaia period = OGLE period, shallow fields): how often does it say half?')
L = pd.read_parquet('runs/sky/labels.parquet')[['source_id', 'rel', 'listed']]
for name in ('ztf_known', 'ztf_new', 'ztf_shallow', 'ztf_dr3'):
    try:
        K = pd.read_parquet(f'runs/sky/{name}.parquet'); K = K.drop(columns=[c for c in ('rel', 'listed') if c in K]).merge(L, on='source_id'); k = K[K.listed & (K.rel == '1/1') & K.outcome.isin(['right', 'half'])]; k2 = K[K.listed & (K.rel == '1/2') & K.outcome.isin(['right', 'half'])]; print(f'  {name}: OGLE says 1/1: {len(k)} decided, half by ZTF {(k.outcome == "half").sum()}; OGLE says Gaia lists half: {len(k2)} decided, half by ZTF {(k2.outcome == "half").sum()}')
    except Exception as e: print(name, e)
print('\n== south check, from its saved matches')
M = pd.read_parquet('runs/sky/south_check.parquet'); M['south'] = M.dec < -28; print(len(M), M.south.sum()); print(M.groupby('south').apply(lambda v: pd.Series(dict(n=len(v), said_right=v.p_right.mean(), found_right=(v.rel == 'right').mean(), said_two=v.ptwo.mean(), found_two=(v.rel != 'other').mean(), G05=v.g_mag.quantile(.05), G95=v.g_mag.quantile(.95), known=t.loc[v.source_id].known.mean(), in_dr3=v.in_dr3.mean()))).round(4).to_string())
print('\n== the gallery star 3373769932830751616'); print(t.loc[3373769932830751616].to_dict())
a = pd.read_csv('runs/sky/alias_check.csv'); print('\n== OGLE readings of the alias stars: all', a.ogle_epochs.median(), '; GD', a[a.id.str.contains('-GD-')].ogle_epochs.median(), '; BLG', a[a.id.str.contains('-BLG-')].ogle_epochs.median()); l = pd.read_parquet('runs/sky/labels.parquet'); l = l[l.listed]; print('all matched listed stars, median readings by region:', l.groupby('region').epochs.median().to_dict())
