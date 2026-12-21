"""Step 1's labels: how clearly OGLE would have seen what Gaia claims of each star (S), and who counts as a yes, a no or
neither (design-step1.md, "A person's no"). Run from runs/sky: `python labels.py` writes labels.parquet beside truth.parquet.
  S    folded signal-to-noise of Gaia's own curve in OGLE's data: sqrt(readings of the field x variance of the curve over
       phase) / OGLE's error at the star's I. Readings and errors come from light curves of listed stars (depth_data.py).
  sg   Gaia's own: sqrt(readings) x its stated signal-to-noise (scatter over error), for comparison
  I    the star's I magnitude, from Gaia's G, BP and RP by a relation fitted on listed stars of training cells
Rowen (Claude Opus 5.5), 2026-12-20."""
import sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
import footprint as fp
G = 'geom_model_gaussian{}_{}'.format; COS = 'geom_model_cosine_half_period_'
NOT = ('rrlyr', 'dsct', 'cep', 't2cep', 'lpv')      # OGLE's kinds that a binary isn't; 'rot' overlaps with ellipsoidal and RS CVn stars

def spread(T, n=256):
    """Standard deviation over phase of each star's published curve, magnitudes."""
    ph = (np.arange(n) + .5) / n; out = np.empty(len(T))
    for a in range(0, len(T), 50000):
        d = T.iloc[a:a + 50000]; m = np.zeros((len(d), n))
        for k in (1, 2):
            D, c, s = (d[G(k, q)].to_numpy(float)[:, None] for q in ('depth', 'phase', 'sigma')); u = (ph - c + .5) % 1 - .5; m += np.nan_to_num(D * np.exp(-u * u / (2 * s * s)))
        A, c = (d[COS + q].to_numpy(float)[:, None] for q in ('amplitude', 'phase')); m += np.nan_to_num(A * np.cos(4 * np.pi * (ph - c))); out[a:a + 50000] = m.std(1)
    return out

def fields():
    """Per OGLE field: its I-band readings, and whether it's one of the deep ones (100 s exposures; the rest 25 s)."""
    E = pd.read_csv('ogle_fields/epochs.csv'); E = E[E.n > 0]; return E, E.groupby('field').agg(n=('n', 'median'), curves=('n', 'size'), first=('first', 'min'), last=('last', 'max'))

def survey(field, deep):
    """Which exposures a field had: 'deep' (100 s, the standard bulge fields), 'mc' (150 s, the Magellanic Clouds), 'shallow' (25 s, the rest)."""
    f = pd.Series(np.asarray(field, dtype=object)).fillna(''); return np.select([f.isin(deep), f.str.startswith(('LMC', 'SMC', 'MBR'))], ['deep', 'mc'], 'shallow')

def noise(E, deep):
    """OGLE's stated I error against magnitude, for each exposure: medians in half magnitudes, joined by lines. (Until 12-21 the Clouds'
    curves were pooled with the shallow fields', which made those look better than they are where they're faint.)"""
    out = {}; s = survey(E.field, deep)
    for k in ('deep', 'shallow', 'mc'):
        e = E[s == k]; b = np.arange(11, 21.6, .5); g = e.groupby(pd.cut(e.imag, b, labels=b[:-1] + .25), observed=True).err; m = g.median()[g.size() >= 5]; x, y = m.index.to_numpy(float), np.maximum(m.to_numpy(float), 0.004); j = np.arange(1, 6); out[k] = (np.r_[x, x[-1] + .5 * j], np.r_[y, y[-1] * 1.5 ** j])      # past the last well-measured half magnitude: 1.5 times a step, as the Clouds' curve goes from 19 to 21
    return out

if __name__ == '__main__':
    src, out = (sys.argv[1:3] if len(sys.argv) > 2 else ('truth.parquet', 'labels.parquet')); T = pd.read_parquet(src); t = ds.dataset('eb/data', format='parquet').to_table(columns=['source_id', *(G(k, q) for k in (1, 2) for q in ('depth', 'phase', 'sigma')), COS + 'amplitude', COS + 'phase'], filter=ds.field('source_id').isin(T.source_id.to_numpy())).to_pandas()
    T['rms'] = pd.Series(spread(t), t.source_id).reindex(T.source_id).to_numpy(); E, F = fields(); deep = fp.deep_fields(pd.read_parquet('ogle_fields/listed.parquet'))
    # is the split by number right? 100 s against 25 s shows as the error at one magnitude
    e = E[(E.imag > 17.5) & (E.imag < 18.5)].groupby('field').err.median(); print('error at I = 18 in fields taken for deep / shallow:', {k: e[[f in deep for f in e.index] if k == 'deep' else [f not in deep for f in e.index]].quantile([.1, .5, .9]).round(3).tolist() for k in ('deep', 'shallow')})
    T['deep'] = T.field.isin(deep); T['epochs'] = T.field.map(F.n); m = (T.sep < .5) & (T.part == 'train') & T.imag.notna(); col = T.phot_bp_mean_mag - T.phot_rp_mean_mag
    ok = m & col.between(-.5, 6); A = lambda d, c: np.c_[np.ones(len(d)), c, c ** 2, c ** 3]; w = np.linalg.lstsq(A(T[ok], col[ok].to_numpy()), (T.imag - T.phot_rp_mean_mag)[ok].to_numpy(), rcond=None)[0]; T['I'] = np.where(col.between(-.5, 6), T.phot_rp_mean_mag + A(T, col.clip(-.5, 6).fillna(0).to_numpy()) @ w, np.nan)
    g = T.g_median - np.median((T.g_median - T.imag)[m]); T['I'] = T.I.where(T.I.notna() & ((T.I - T.g_median).abs() < 5), g); r = (T.I - T.imag)[m]; print('I from Gaia, error on listed stars: median', round(r.median(), 3), 'scatter', round(1.4826 * (r - r.median()).abs().median(), 3))
    N = noise(E, deep); v = survey(T.field, deep); sig = np.select([v == k for k in N], [np.interp(T.I, *N[k]) for k in N]); print('error by I:', {k: dict(zip(N[k][0].tolist(), N[k][1].round(3).tolist())) for k in N}); T['S'] = np.sqrt(T.epochs) * T.rms / sig; T['sg'] = np.sqrt(T.g_num_obs) * T.g_signal_to_noise
    T['inrange'] = np.where(v == 'shallow', T.I.between(12.5, 18.5), T.I.between(13.5, 20.5)); T['covered'] = T.inside > fp.INSIDE; T['listed'] = T.sep < .5; T['near'] = ~T.listed & (T.sep < 3); T['not_kind'] = T.other.isin(NOT) & ~T.listed; T['rot'] = (T.other == 'rot') & ~T.listed
    T.to_parquet(out, index=False); print(len(T), 'stars; well covered', T.covered.groupby(v).sum().to_dict(), T[T.covered].groupby(v[T.covered]).S.quantile([.05, .25, .5, .75]).round(1).unstack().to_string())
