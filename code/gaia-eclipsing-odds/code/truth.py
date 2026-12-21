"""Known eclipsing binaries with periods from long, dense monitoring, matched to Gaia's table by sky pixel and brightness."""
import numpy as np, pandas as pd
from hpx import ang2pix_nest
RATIOS = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (3, 4), (4, 3)]

def tsv(path, table=0):
    """One table of a VizieR asu-tsv file (header, units and rule lines, then rows)."""
    parts, cur = [], []
    for l in open(path, encoding='utf8'):
        if l.startswith('#Table'): cur = []; parts.append(cur)
        elif l.strip() and not l.startswith('#'): cur.append(l.rstrip('\n').split('\t'))
    L = parts[table]; return pd.DataFrame(L[3:], columns=L[0]).apply(lambda c: c.str.strip())

def match(K, T, lo, hi, rad=1.0, shift=0.0):
    """K: id, ra, dec, per, mag. T: Gaia's table with pix. Pairs whose G minus K's magnitude is in (lo, hi), closest first."""
    C = []
    for dx, dy in [(0, 0)] + [(rad / 3600 * np.cos(a), rad / 3600 * np.sin(a)) for a in np.arange(8) * np.pi / 4]:
        C.append(K.assign(pix=ang2pix_nest((K.ra.values + shift + dx / np.cos(np.radians(K.dec.values))) % 360, K.dec.values + dy)).merge(T, on='pix'))
    C = pd.concat(C).drop_duplicates(['id', 'source_id']); C['dm'] = C.g_median - C.mag
    C = C[(C.dm > lo) & (C.dm < hi)].assign(off=lambda d: (d.dm - d.dm.median()).abs()).sort_values('off')
    return C.drop_duplicates('id').drop_duplicates('source_id').reset_index(drop=True)

def relation(p_gaia, p_true, span=2000.0, drift=0.25):
    """'n/m' where Gaia's period is n/m of the true one to within a quarter cycle of drift over Gaia's span, else 'other'."""
    out = np.full(len(p_true), 'other', object); f = 1 / np.asarray(p_gaia); f0 = 1 / np.asarray(p_true)
    for n, m in RATIOS: out[(np.abs(f - f0 * m / n) * span < drift) & (out == 'other')] = f'{n}/{m}'
    return out

def table(by, C, least=20):
    t = (pd.crosstab(by, C.cls, normalize='index') * 100).round(1); t['n'] = by.value_counts().reindex(t.index).values
    print(t[t.n >= least].to_string(), '\n')
