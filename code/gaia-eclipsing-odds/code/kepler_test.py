"""Step 1's test 4: table stars among Kepler's targets (design-step1.md). Run from runs/sky: `python kepler_test.py NAME test`, once
for a fixed model (without `test`: made-up answers, for debugging). Kepler would have seen any eclipse Gaia could, so a target outside its binary catalogue is a no. Only targets
observed from its first two quarters count (chosen before anyone knew what varied; later ones were partly added because they
were binaries). Catalogue: Kirk+ 2016, without the stars it lists twice with different periods.
What counts (fixed 12-21): p_binary and 'good up to a factor of two', each for all, DR3's stars and new ones, by 5 points and 2 errors; the total of p_binary was
seen before the last fit, by a slip, so that one line isn't blind. The rest is shown. Rowen (Claude Opus 5.5), 2026-12-20, 12-21."""
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import train as tr
from score import line, table, BINS
from truth import tsv
from truth26 import arcsec, gaia, relation, unit

def stars():
    """Table stars that were early Kepler targets: listed (a binary in the catalogue), its period, and the period's outcome."""
    def ids(path): d = pd.read_csv(path, dtype=str); k = pd.to_numeric(d.kepid, errors='coerce'); return d[k.notna()].assign(kepid=k[k.notna()].astype(int))      # the archive appends a line of its log, which had turned part of the ids into text
    Q = ids('kepler_quarters.csv'); q = Q.st_quarters.str.zfill(17); early = set(Q.kepid[(q.str[0] == '1') | (q.str[1] == '1')]); K = ids('kepler_targets.csv'); K = K[K.kepid.isin(early)].apply(pd.to_numeric, errors='coerce'); assert len(K) == len(early); K = K[K.ra.notna() & K.dec.notna() & K.kepmag.notna()]
    E = tsv('kepler_ebs.tsv'); E['KIC'] = E.KIC.astype(int); E['Per'] = pd.to_numeric(E.Per, errors='coerce'); n = E.groupby('KIC').Per.nunique(); twice = set(n[n > 1].index); E = E.drop_duplicates('KIC').set_index('KIC')
    G = gaia(); G = G[G.ra.between(275, 306) & G.dec.between(35, 54)].reset_index(drop=True); dt = 2000.0 - 2017.5; c = np.cos(np.radians(G.dec)); ra, dec = G.ra + G.pmra.fillna(0) * dt / 3.6e6 / c, G.dec + G.pmdec.fillna(0) * dt / 3.6e6
    d, i = cKDTree(unit(K.ra, K.dec)).query(unit(ra, dec)); G['sep'] = arcsec(d); G['kic'] = K.kepid.to_numpy()[i]; G['kepmag'] = K.kepmag.to_numpy()[i]; G = G[(G.sep < 1.5) & ((G.phot_g_mean_mag - G.kepmag).abs() < 1.0)].sort_values('sep').drop_duplicates('kic')
    G = G[~G.kic.isin(twice)].reset_index(drop=True); G['listed'] = G.kic.isin(E.index); G['per'] = G.kic.map(E.Per).astype(float); G['P'] = 1 / G.frequency; G['rel'] = np.where(G.listed, relation(G.P, G.per), ''); return G

if __name__ == '__main__':
    G = stars(); X = pd.read_parquet('inputs.parquet').loc[G.source_id.to_numpy()]; Q = tr.predict(sys.argv[1], X).reset_index(drop=True); D = X.dr3_listed.to_numpy() > 0; c = np.arange(len(G)); used = tr.trained(G.source_id)
    if len(sys.argv) < 3 or sys.argv[2] != 'test': r = np.random.default_rng(1); G['listed'] = r.random(len(G)) < Q.p_binary.to_numpy(); G['rel'] = np.where(G.listed, np.where(r.random(len(G)) < Q.p_right.to_numpy(), '1/1', 'other'), ''); print('A DRY RUN: made-up answers, drawn from the model itself; `test` as second argument gives the real ones, once')
    good = (G.rel == '1/1').to_numpy(); two = G.rel.isin(['1/1', '1/2', '2/1']).to_numpy(); y = G.listed.to_numpy(); print(len(G), 'table stars were early Kepler targets; in DR3', int(D.sum()), '; in the classifier\'s training set', int(used.sum()))
    for what, m, t, p in (('p_binary', ~used, y, Q.p_binary.to_numpy()), ('p_right (catalogued binaries)', y, good, Q.p_right.to_numpy()), ('right up to a factor of two (catalogued binaries)', y, two, (1 - Q.p_other).to_numpy()), ('p_good = p_binary x p_right', ~used, good, (Q.p_binary * Q.p_right).to_numpy()), ('good up to a factor of two', ~used, two, (Q.p_binary * (1 - Q.p_other)).to_numpy())):
        print(f'\n===== {what}'); R = []
        for k, w in (('all', m), ('in DR3', m & D), ('new in DR4', m & ~D)):
            if w.sum() > 20: r = line(k, t[w], p[w]); e = np.sqrt(np.mean(p[w] * (1 - p[w])).clip(.002) / w.sum()); d = r['found'] - r['predicted']; R.append(dict(r, err=e, **({'FAILS': bool(abs(d) > .05 and abs(d) > 2 * e)} if what in ('p_binary', 'good up to a factor of two') else {'off (shown only)': bool(abs(d) > .05 and abs(d) > 2 * e)})))
        print(pd.DataFrame(R).round(4).to_string(index=False)); print(table(t[m], p[m], c[m], pd.Series(pd.cut(p[m], BINS, right=False)), least=15).to_string()); print(table(t[m], p[m], c[m], G.sample_classification[m], least=15).to_string()); print(table(t[m], p[m], c[m], pd.Series(pd.cut(G.g_median[m], [0, 12, 13, 14, 15, 16, 20]).to_numpy()), least=15).to_string())
