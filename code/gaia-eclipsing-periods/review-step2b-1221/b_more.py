"""Review 2b: the odds refitted with a term for short found periods; ASAS-SN's and TESS's printed precision (list-wide, no test star singled out); the expected share of stars to solve whose Gaia period is right after all."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd
import step2_run as R
pd.set_option('display.width', 250)
D = pd.read_parquet('step2/fit-known.parquet'); j = (D.route == 'joint').to_numpy(); y = D.two.to_numpy(float)
def cv(F, y, hold=2., k=10, seed=0):
    r = np.random.default_rng(seed).permutation(len(y)) % k; ll = 0.
    for i in range(k): b = R.fitted(F[r != i], y[r != i], hold); p = np.clip(R.expit(F[r == i] @ b), 1e-6, .97); ll += np.sum(y[r == i] * np.log(p) + (1 - y[r == i]) * np.log(1 - p))
    return ll
F0 = R.features(D[j]).astype(float); short = (D[j].period < .5).to_numpy(float)[:, None]; noz = (D[j].nz < 60).to_numpy(float)[:, None]
for name, F in (('as frozen', F0), ('+ period < 0.5', np.c_[F0, short]), ('+ no ZTF search', np.c_[F0, noz]), ('+ both', np.c_[F0, short, noz])):
    print(f'{name:18s} cv loglik', [round(cv(F, y[j], seed=s), 1) for s in range(3)], ' coefficients', np.round(R.fitted(F, y[j], 2.), 2))
J = D[j]; print('joint, found period < 0.5 d:', len(J[J.period < .5]), 'stars, right up to two', int(J[J.period < .5].two.sum()), ', stated sum', round(J[J.period < .5].p_two.sum(), 1)); print('their OGLE periods', np.sort(J[J.period < .5].ogle_period.round(2).to_numpy()))
print('OGLE periods under 0.5 d among the 595:', int((D.ogle_period < .5).sum()), 'by route', D[D.ogle_period < .5].route.value_counts().to_dict(), 'found right up to two', int(D[D.ogle_period < .5].two.sum()))
K = pd.read_parquet('step2/known.parquet')[['source_id', 'gaia_class']]; D = D.merge(K, on='source_id'); print(D.groupby(['route', 'gaia_class']).agg(n=('two', 'size'), said_two=('p_two', 'mean'), two=('two', 'mean'), said=('p_right', 'mean'), right=('one', 'mean')).round(3).to_string())

print("\n== stars to solve: what step 1 says of Gaia's listed period")
E = pd.read_parquet('step2/solve.parquet', columns=['g_mag', 'p_right', 'p_half', 'p_double', 'p_other', 'p_binary']); E = E[E.g_mag >= 12.5]; print(len(E), 'mean p_other', E.p_other.mean().round(3), 'p_right', E.p_right.mean().round(3), 'p_half', E.p_half.mean().round(3), 'p_double', E.p_double.mean().round(3), 'p_binary', E.p_binary.mean().round(3))

print("\n== ASAS-SN's periods against Gaia's where step 1 trusts Gaia's (p_other < 0.5: none of these can be in `outside`)")
S = pd.read_parquet('south_check.parquet'); S = S[(S.ptwo > .5) & (S.g_mag > 12.5) & (S.dec > -28)]; f, f0 = 1 / S.period, 1 / S.Per
for k, name in ((1., 'same'), (2., 'Gaia half'), (.5, 'Gaia double')):
    c = (f - f0 * k).abs() * 1900 / np.maximum(k, 1); near = (f / (f0 * k) - 1).abs() < .005; v = c[near]
    print(f'{name:12s} within 0.5%: {int(near.sum()):6d}; off by under 0.25 cycle over 1,900 d: {(v < .25).mean():.3f}, 0.25 to 1: {((v >= .25) & (v < 1)).mean():.3f}, over 1: {(v >= 1).mean():.3f}; median {v.median():.3f}')
print('rel as south_check gave it:', S.rel.value_counts().to_dict()); print('by period, share of near-equal ones (within 0.5%) off by over a quarter cycle:'); c = (f - f0).abs() * 1900; near = (f / f0 - 1).abs() < .005; print(pd.DataFrame(dict(c=c[near] >= .25, P=pd.cut(S.Per[near], [0, .3, .5, 1, 2, 5, 10, 100]))).groupby('P', observed=True).c.agg(['size', 'mean']).round(3).T.to_string())

print("\n== TESS lists: printed digits of the period, and stars in more than one list")
import step2_tess as T
for l in T.LISTS:
    A = pd.read_csv(f'tess/{l}.tsv', sep='\t', comment='#', dtype=str, skip_blank_lines=True); print(l, list(A.columns)); A = A.rename(columns={'Per-TESS': 'Per'}); A = A[A.RAJ2000.str.strip().str.match(r'^\d', na=False)]; p = A.Per.str.strip(); dec = p.str.extract(r'\.(\d+)')[0].str.len().fillna(0); v = pd.to_numeric(p, errors='coerce'); print('   rows', len(A), 'period > 0:', int((v > 0).sum()), ' decimals printed:', dec.value_counts().sort_index().to_dict(), ' rounding step over period above 0.25%:', round(float(((10. ** -dec / 2 / v) > .0025).mean()), 4), ' periods', v.quantile([.01, .5, .9, .99]).round(2).tolist())
L = T.lists(); L['tic'] = L.TIC.str.strip(); g = L.groupby('tic'); m = g.tess_period.agg(['min', 'max', 'size']); m = m[m['size'] > 1]; r = m['max'] / m['min']; print('stars in more than one list (or twice in one):', len(m), '; their periods agree within 0.5%:', int((r < 1.005).sum()), '; differ by two (0.5%):', int(((r / 2 - 1).abs() < .005).sum()), '; otherwise:', int(((r >= 1.005) & ((r / 2 - 1).abs() >= .005)).sum()))
