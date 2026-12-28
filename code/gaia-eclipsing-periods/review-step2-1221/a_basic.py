import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
K = known(); L = gaia(); R = cands(); P = K2.prior()
have = [i for i in K.index if os.path.exists(f'ztf/{i}.npz')]; print(len(K), 'known;', len(have), 'ztf files;', len([i for i in K.index if i in L]), 'gaia;', len(R), 'searched', sum(isinstance(v, dict) for v in R.values()), 'dicts')
D = pd.read_parquet('step2/known-ztf.parquet'); W = pd.read_parquet('step2/witness.parquet')
D['relx'] = [relx(f, o) for f, o in zip(D.freq, D.ogle_period)]; print(D.relx.value_counts().to_dict())
print('wrong (not two) by relx:', D[~D.two].relx.value_counts().to_dict())
print('wrong & margin>20:'); print(D[~D.two & (D.margin > 20)][['source_id', 'ogle_id', 'freq', 'ogle_period', 'margin', 'n', 'relx', 'g_mag', 'chi']].assign(P=lambda d: 1 / d.freq).to_string())
print('chi quantiles', D.chi.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), 'share chi<0.7:', (D.chi < .7).mean().round(2))
print('ogle period quantiles', K.ogle_period.quantile([0, .01, .1, .5, .9, .99, 1]).round(3).tolist())
E = pd.read_parquet('step2/solve.parquet'); print('solve: G', E.g_mag.quantile([.1, .5, .9]).tolist(), 'known G', K.g_mag.quantile([.1, .5, .9]).tolist(), 'listed period solve', E.period.quantile([.1, .5, .9]).round(2).tolist(), 'known', K.period.quantile([.1, .5, .9]).round(2).tolist()); print(E.gaia_class.value_counts(normalize=True).round(3).to_dict()); print(K.gaia_class.value_counts(normalize=True).round(3).to_dict())
# nights(): how long are the chains it merges
rows = []
for i in have:
    z = ztf(i)
    if len(z) < 20: rows.append((i, len(z), 0, 0, 0, 0)); continue
    long = 0; n_long = 0; tot = 0
    for o in np.unique(z[:, 3]):
        t = np.sort(z[z[:, 3] == o, 0]); k = np.r_[0, np.cumsum(np.diff(t) > .007)]; d = np.bincount(k, t * 0 + 1); lo = np.minimum.reduceat(t, np.r_[0, np.flatnonzero(np.diff(k)) + 1]); hi = np.maximum.reduceat(t, np.r_[0, np.flatnonzero(np.diff(k)) + 1]); long = max(long, (hi - lo).max()); n_long += int(((hi - lo) > .02).sum()); tot += int(d[(hi - lo) > .02].sum())
    rows.append((i, len(z), len(np.unique(z[:, 3])), long, n_long, tot))
Z = pd.DataFrame(rows, columns=['source_id', 'n', 'objects', 'longest', 'chains_over_30min', 'readings_in_them']); Z.to_parquet(f'{OUT}/chains.parquet')
print('ZTF readings: quantiles', Z.n.quantile([.1, .25, .5, .75, .9]).tolist(), '; empty', (Z.n == 0).sum(), '; under 100:', (Z.n < 100).sum())
print('stars with a merged chain over 30 min:', (Z.chains_over_30min > 0).sum(), 'of', len(Z), '; longest chain (h) quantiles among them', (Z.longest[Z.chains_over_30min > 0] * 24).quantile([.5, .9, 1]).round(2).tolist(), '; share of their readings in such chains', (Z.readings_in_them / Z.n)[Z.chains_over_30min > 0].median().round(2))
# rival near kin
rows = []
for i, S in R.items():
    if not isinstance(S, dict): continue
    C = S['cand']; c = N.choose(S, P); L_ = -.5 * C[:, 0] / (max(C[:, 0].min() / max(S['n'] - 10, 10), 1.)) + N.lnprior(C, P); F = C[:, 1]; kin = np.zeros(len(C), bool)
    for m in N.FAMILY: kin |= np.abs(F - c['freq'] * m) < 1. / S['span']
    if (~kin).any():
        j = np.flatnonzero(~kin)[np.argmax(L_[~kin])]; dist = min(abs(F[j] - c['freq'] * m) for m in N.FAMILY) * S['span']; rows.append((i, c['margin'], dist, F[j], c['freq'], relx(F[j], K.ogle_period[i]), K2.rel(c['freq'], K.ogle_period[i])))
V = pd.DataFrame(rows, columns=['source_id', 'margin', 'dist', 'frival', 'f', 'rival_rel', 'rel']); print('rival within 5/span of a kin frequency:', (V.dist < 5).sum(), 'of', len(V)); print(V[V.dist < 5].round(3).to_string()); V.to_parquet(f'{OUT}/rivals.parquet')
print('rival relation to truth, where the answer is right up to two:'); print(V[V.rel.isin(['1/1', '1/2', '2/1'])].rival_rel.value_counts().head(15).to_dict())
