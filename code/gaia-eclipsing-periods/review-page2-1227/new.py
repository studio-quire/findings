"""Of the answers 'no list had', how many are Gaia DR4's own listed period up to two? Run from runs/sky (Fable 5.2 review)."""
import glob, numpy as np, pandas as pd
T = pd.read_parquet('step2/table.parquet'); S = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9) & (T.found_in == 'solve')].copy(); found = dict(zip(S.source_id, S.period))
f = lambda s: pd.to_numeric(s.str.strip(), errors='coerce'); R = []
for k, col in (('vsx', 'Period'), ('ztf', 'Per'), ('asassn', 'Per'), ('gaiadr3', 'Freq'), ('atlas', None)):
    D = pd.concat([pd.read_csv(x, sep='\t', dtype=str, keep_default_na=False) for x in glob.glob(f'step2/others/solve-{k}-*.tsv')], ignore_index=True)
    P = f(D['fp-period']).fillna(f(D['fp-lngfitper'])).fillna(f(D['ls-Pday'])) if k == 'atlas' else (1 / f(D.Freq) if k == 'gaiadr3' else f(D[col])); R.append(pd.DataFrame(dict(source_id=D.source_id.astype('int64'), P=P)))
O = pd.concat(R); O = O[(O.P > 0) & O.source_id.isin(found)]; r = O.P / O.source_id.map(found); two = (np.abs(r - 1) < .002) | (np.abs(r - 2) < .004) | (np.abs(r - .5) < .001); had = set(O.source_id[two])
N = S[~S.source_id.isin(had)]; r = N.period / N.gaia_period; own = np.abs(r - 1) < .002; up2 = own | (np.abs(r / 2 - 1) < .002) | (np.abs(r * 2 - 1) < .002)
print('nobody had (five lists):', len(N), '| of them the found period is DR4\'s listed one:', own.sum(), '| up to two:', up2.sum(), '| left, new against DR4 too:', (~up2).sum(), f'{(~up2).sum() / len(S):.3f} of {len(S)}')
print('   expected right up to two among those left (p_binary x p_two):', (N[~up2].p_binary * N[~up2].p_two).sum())
r = S.period / S.gaia_period; u = (np.abs(r - 1) < .002) | (np.abs(r / 2 - 1) < .002) | (np.abs(r * 2 - 1) < .002); print('all 23036: found = DR4 listed up to two:', u.sum(), '; and in some list up to two:', (u & S.source_id.isin(had)).sum())
A = T[T.answer.isin(['witness', 'joint'])]; print('n_gaia quantiles', A.n_gaia.quantile([0, .01, .5, .99, 1]).to_dict(), 'n_ztf', A.n_ztf.quantile([.05, .25, .5, .75]).to_dict())
