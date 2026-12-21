"""Step 1's truth: each star of Gaia DR4's eclipsing binary table against OGLE's lists (design-step1.md). Run from runs/sky:
`python truth26.py` writes truth.parquet, one row per table star that lies in or near an OGLE field, with
  part       train / calibrate / test (split.py), by sky cell; nobody looks at outcomes of 'test' before the model is fixed
  region     blg, gd, lmc, smc; field, inside (arcsec inside the nearest chip edge), deep (one of the standard bulge fields)
  id sep     the nearest OGLE binary and its distance (arcsec) at OGLE's epoch; kind (C, NC, CV, ELL), per, imag, d1, d2; old: in
             the edition made before any Gaia variability list (2016, and 2013 for the disk)
  other      class of the nearest OGLE variable of another kind within 0.5 arcsec, if any
  rel        the listed period against OGLE's: 1/1, 1/2 (Gaia's is half), 2/1, 1/3 ..., other; '' if not a listed binary
Rowen (Claude Opus 5.5), 2026-12-20."""
import glob, os, re, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree
import footprint as fp
from split import part
from truth import RATIOS
OLD = {'OGLE-BLG-ECL': 425193, 'OGLE-BLG-ELL': 25405, 'OGLE-GD-ECL': 11589, 'OGLE-LMC-ECL': 40204, 'OGLE-LMC-ELL': 1152, 'OGLE-SMC-ECL': 8401, 'OGLE-SMC-ELL': 409}
EPOCH, SPAN, MATCH = 2012.0, 1900.0, 0.5

def listed():
    """Every binary of OGLE's current collection, with its parameters."""
    out = []
    for r in ('blg', 'gd', 'lmc', 'smc'):
        stem = f'ogle26/{r}-' if r in ('blg', 'gd') else f'ogle_other/{r}-ecl-'; I = fp.ident(stem + 'ident.dat')
        E = pd.concat([pd.read_csv(stem + f, sep=r'\s+', header=None, names='id imag vmag per t0 d1 d2'.split(), na_values='-') for f in ('ecl.dat', 'ell.dat')]); I = I.merge(E, on='id', how='left', validate='1:1'); I['region'] = r; out.append(I)
    L = pd.concat(out, ignore_index=True); k = L.id.str.extract(r'^(.*)-(\d+)$'); L['old'] = k[1].astype(int) <= k[0].map(OLD); return L

def others():
    """OGLE's variables of other kinds: class, position."""
    out = []
    for f in sorted(glob.glob('ogle_other/*-ident.dat')):
        c = os.path.basename(f).split('-')[1]
        if c in ('ecl', 'hb', 'transits'): continue
        for l in open(f, encoding='latin1'):
            m = re.match(r'^(OGLE-\S+)\s+(.*?)(\d\d):(\d\d):(\d\d\.\d+)\s+([+-])(\d\d):(\d\d):(\d\d\.\d+)', l)
            if m: i, t, h, mi, s, sg, d, am, sec = m.groups(); out.append((i, c, t.strip(), 15 * (int(h) + int(mi) / 60 + float(s) / 3600), (-1 if sg == '-' else 1) * (int(d) + int(am) / 60 + float(sec) / 3600)))
    return pd.DataFrame(out, columns=['id', 'cls', 'sub', 'ra', 'dec'])

def gaia():
    """The table with positions carried to OGLE's epoch (proper motion where known)."""
    G = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('eb_gaia/*.csv'))], ignore_index=True); G = pq.read_table('eb_core.parquet').to_pandas().merge(G, on='source_id', how='left', validate='1:1')
    dt = EPOCH - 2017.5; c = np.cos(np.radians(G.dec)); G['ra1'] = (G.ra + G.pmra.fillna(0) * dt / 3.6e6 / c) % 360; G['dec1'] = G.dec + G.pmdec.fillna(0) * dt / 3.6e6; return G

def unit(ra, dec): r, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float)); return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
def arcsec(chord): return np.degrees(2 * np.arcsin(np.clip(chord, 0, 2) / 2)) * 3600

def relation(p, true, drift=0.25):
    """'n/m' where the period is n/m of the true one to within a quarter cycle over Gaia's span, else 'other'; '' without a true one."""
    out = np.where(np.isfinite(true), 'other', '').astype(object); f, f0 = 1 / np.asarray(p, float), 1 / np.asarray(true, float)
    for n, m in RATIOS: out[(np.abs(f - f0 * m / n) * SPAN < drift) & (out == 'other')] = f'{n}/{m}'
    return out

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'truth.parquet'; G = gaia(); L = listed(); O = others(); F = np.load('ogle_fields/footprint.npz'); print(len(G), 'table stars,', G.ra.isna().sum(), 'without a position;', len(L), 'OGLE binaries,', len(O), 'of other kinds', O.cls.value_counts().to_dict(), flush=True)
    G = G[G.ra.notna()].reset_index(drop=True); Tl, To = cKDTree(unit(L.ra, L.dec)), cKDTree(unit(O.ra, O.dec)); X = unit(G.ra1, G.dec1)
    near = np.flatnonzero(np.isfinite(Tl.query(X, distance_upper_bound=np.radians(0.25))[0])); G = G.iloc[near].reset_index(drop=True); X = X[near]; print(len(G), 'within a quarter degree of a listed binary', flush=True)
    d, i = Tl.query(X); G['sep'] = arcsec(d); m = L.iloc[i].reset_index(drop=True)
    for c in ('id', 'type', 'region', 'per', 'imag', 'vmag', 'd1', 'd2', 'old'): G[{'type': 'kind'}.get(c, c)] = m[c].values
    d2 = Tl.query(X, k=2)[0][:, 1]; G['sep2'] = arcsec(d2); do, io = To.query(X); G['other'] = np.where(arcsec(do) < MATCH, O.cls.values[io], ''); G['sep_other'] = arcsec(do)
    inside, who = fp.cover(G.ra1.values, G.dec1.values, F); G['inside'] = inside; G['field'] = np.where(who >= 0, F['names'][who], '')
    G['P'] = 1 / G.frequency; G['rel'] = np.where(G.sep < MATCH, relation(G.P, G.per), ''); G['part'] = part(G.source_id); G.to_parquet(out, index=False)
    V = G[G.part != 'test']; print('cells outside the test part only. Separation to the nearest listed binary, 0.1 arcsec bins to 2:', np.histogram(V.sep, np.arange(0, 2.05, .1))[0].tolist()); b = V
    print('matched', (V.sep < MATCH).groupby(V.region).sum().to_dict(), '; well covered', (b.inside > fp.INSIDE).groupby(b.region).sum().to_dict(), '; stars per part', G.part.value_counts().to_dict())
