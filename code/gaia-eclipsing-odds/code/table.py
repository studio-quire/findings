"""The table people get: every star of gaiadr4.vari_eclipsing_binary with its odds (train.publish), and OGLE's word where it has one.
  source_id    Gaia DR4
  ra, dec      degrees, Gaia DR4 (epoch 2017.5); empty for the 4,480 stars without a row in gaia_source
  g_mag        median G; period (days, 1 / frequency) and gaia_class (sample_classification) as Gaia lists them
  p_binary     it is an eclipsing or ellipsoidal binary
  p_right, p_half, p_double, p_other   if it is one: the listed period is the orbital one, half of it, twice it, or neither (they sum to one)
  p_good       p_binary x p_right: the entry can be used as it stands
  p_good2      p_binary x (1 - p_other): right up to a factor of two
  in_dr3       it was in DR3's table of eclipsing binaries too
  known        it was in the training set of Gaia's own classifier (a known variable of the literature); p_binary is then one number for all
  sky          'ogle' inside OGLE's bulge and disk fields, where the odds were learned; 'clouds' in its Magellanic fields; 'else' elsewhere
  ogle_id, ogle_period, ogle_relation  OGLE's binary within 0.5 arcsec, its period in days, and the listed period as a fraction of it (1/1, 1/2 ...;
               'alias' where OGLE's is one cycle a day off, see the page)
Outside OGLE's fields p_binary has been corrected with ZTF's first random sample (elsewhere.py), and a second one judged the result.
Run from runs/sky after `train.py publish public`: `python table.py [MODEL]`; then elsewhere.py; then again. Rowen (Claude Opus 5.5), 2026-12-21."""
import json, os, sys
import numpy as np, pandas as pd
import footprint as fp
from alias_check import aliases
from elsewhere import corrected
from truth26 import gaia
import train as tr

if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'public'; X = pd.read_parquet('inputs.parquet'); Q = pd.concat([tr.predict(name, X.iloc[a:a + 200000]) for a in range(0, len(X), 200000)]); own = pd.read_parquet(f'models/{name}-own.parquet').set_index('source_id'); Q.loc[own.index] = own[Q.columns].to_numpy(); T = Q.copy(); T['in_dr3'] = X.dr3_listed > 0; T['known'] = tr.trained(T.index)
    G = gaia().set_index('source_id').reindex(T.index); L = pd.read_parquet('labels.parquet').set_index('source_id').reindex(T.index); inside, who = fp.cover(G.ra1.fillna(0).to_numpy(), G.dec1.fillna(-90).to_numpy(), np.load('ogle_fields/footprint.npz')); names = np.load('ogle_fields/footprint.npz')['names']; f = pd.Series(np.where((inside > 0) & (who >= 0), names[who], ''), T.index); T['sky'] = np.select([f == '', f.str.startswith(('LMC', 'SMC', 'MBR'))], ['else', 'clouds'], 'ogle')
    if os.path.exists('models/elsewhere.json'): E = json.load(open('models/elsewhere.json')); e = (T.sky == 'else') & ~T.known; T.loc[e, 'p_binary'] = corrected(T.p_binary[e].to_numpy(), E); T['p_binary'] = T.p_binary.clip(upper=E['cap']); print('outside OGLE\'s fields p_binary carries the correction from ZTF\'s first sample (elsewhere.py)')
    T['p_good'], T['p_good2'] = T.p_binary * T.p_right, T.p_binary * (1 - T.p_other)
    y = L.sep < .5; T['ogle_id'] = L.id.where(y); T['ogle_period'] = L.per.where(y); T['ogle_relation'] = L.rel.where(y); T.loc[(aliases(L.assign(rel=L.rel.fillna('')), (1, 2, 3)) & y).to_numpy(), 'ogle_relation'] = 'alias'; T['ra'], T['dec'], T['g_mag'], T['period'], T['gaia_class'] = G.ra.round(6), G.dec.round(6), G.g_median.astype(float).round(3), (1 / G.frequency).round(8), G.sample_classification
    T = T[['p_binary', 'p_right', 'p_half', 'p_double', 'p_other', 'p_good', 'p_good2', 'in_dr3', 'known', 'sky', 'ogle_id', 'ogle_period', 'ogle_relation', 'ra', 'dec', 'g_mag', 'period', 'gaia_class']]; T.iloc[:, :7] = T.iloc[:, :7].astype(np.float32).round(4); assert len(T) == 2392500 and T.index.is_unique and T.iloc[:, :7].notna().all().all(); T.reset_index()[['source_id', 'ra', 'dec', 'g_mag', 'period', 'gaia_class', *T.columns[:13]]].to_parquet(f'table-{name}.parquet', index=False)
    P = 1 / G.frequency; c = G.sample_classification; print(f'{len(T)} stars; expected binaries {T.p_binary.sum():.0f}, with the right period {T.p_good.sum():.0f}, right up to a factor of two {T.p_good2.sum():.0f}')
    show = lambda t, by: print('\n' + t + '\n' + T.groupby(by, observed=True).agg(n=('p_binary', 'size'), binary=('p_binary', 'mean'), right=('p_right', 'mean'), good=('p_good', 'mean'), good2=('p_good2', 'mean')).round(3).to_string())
    show('in DR3 or new', T.in_dr3); show('class', c); show('period', pd.cut(P, [0, .3, .5, 1, 2, 5, 10, 20, 50, 1e5])); show('sky', T.sky); show('brightness', pd.cut(G.g_median, [0, 13, 14, 15, 16, 17, 18, 19, 20, 22])); show('period, new stars', pd.cut(P, [0, .3, .5, 1, 2, 5, 10, 20, 50, 1e5]).where(~T.in_dr3)); k = T.p_good.to_numpy(); print('\nkeep stars above a threshold on p_good: how many, how many of them wrong'); print(pd.DataFrame([dict(above=t, stars=int((k > t).sum()), share_of_good=round(k[k > t].sum() / k.sum(), 3), wrong=round(1 - k[k > t].mean(), 4)) for t in (.5, .8, .9, .95, .98, .99)]).to_string(index=False))
